from datetime import datetime, timedelta, timezone

from flask import (
    Response, stream_with_context, request, render_template
)
from pypuppetdb.QueryBuilder import (AndOperator,
                                     EqualsOperator, NullOperator, OrOperator,
                                     LessEqualOperator)

from puppetboard import data
from puppetboard.core import get_app, get_puppetdb, environments, stream_template, REPORTS_COLUMNS
from puppetboard.utils import (yield_or_stop, check_env, get_or_abort, resource_totals)

app = get_app()
puppetdb = get_puppetdb()


# the facts node_details() reads
# uptime is the legacy name of system_uptime.uptime, still sent unless legacy facts are off
NODE_DETAIL_FACTS = ['os', 'kernelrelease', 'networking', 'processors', 'memory', 'virtual',
                     'is_virtual', 'system_uptime', 'uptime', 'puppetversion']


def node_details(facts):
    """(label, value) rows for the node page; rows whose facts are missing are left out."""
    def dig(*path):
        value = facts
        for key in path:
            value = value.get(key) if isinstance(value, dict) else None
        return value

    # "Red Hat Enterprise Linux release 10.1 (Coughlan)" -> without "release"; distro is Linux only
    os_name = dig('os', 'distro', 'description')
    if isinstance(os_name, str):
        os_name = os_name.replace(' release ', ' ')
    if not os_name:
        os_name = ' '.join(str(v) for v in (dig('os', 'name'), dig('os', 'release', 'full')) if v)
        codename = dig('os', 'distro', 'codename')
        if os_name and codename:
            os_name += f' ({codename})'
    # "2 × AMD EPYC 9354 32-Core Processor"; the first model stands for all
    cpus = dig('processors', 'count')
    models = dig('processors', 'models')
    model = models[0] if isinstance(models, list) and models else None
    cpu = ' × '.join(str(v) for v in (cpus, model) if v)
    # facter says "physical" on bare metal, else the hypervisor or container (kvm, vmware, docker)
    virtual = dig('virtual')
    if virtual == 'physical' or dig('is_virtual') is False:
        virtual = 'Physical'
    # by relevance: who and where, what runs on it, what it runs on, then the rest
    rows = [('Name', dig('networking', 'fqdn')), ('IP Address', dig('networking', 'ip')),
            ('Operating System', os_name), ('Puppet Version', dig('puppetversion')),
            ('Virtualization', virtual), ('CPUs', cpu),
            ('Memory', dig('memory', 'system', 'total')),
            ('Uptime', dig('system_uptime', 'uptime') or dig('uptime')),
            ('Kernel', dig('kernelrelease'))]
    return [(label, value) for label, value in rows if value]


# how many of the latest runs the node page shows as a strip
NODE_RUNS = 24


def recent_runs(reports):
    """Oldest first: (status, end_time, hash) of the given newest-first reports.
    A noop run with pending changes counts as noop, as everywhere in puppetboard."""
    return [('noop' if r.get('noop') and r.get('noop_pending') else r['status'],
             r.get('end_time'), r['hash'])
            for r in reversed(reports)]


def head_status(runs, unresponsive_hours, now=None):
    """Status for the node head: the newest run's, or unreported when that run is older
    than UNRESPONSIVE_HOURS (or has no end time), as on the overview."""
    if not runs:
        return None
    status, end_time, _ = runs[-1]
    try:
        ended = datetime.fromisoformat(end_time)
    except (TypeError, ValueError):
        return 'unreported'
    now = now or datetime.now(timezone.utc)
    return 'unreported' if now - ended > timedelta(hours=unresponsive_hours) else status


@app.route('/nodes', defaults={'env': app.config['DEFAULT_ENVIRONMENT']})
@app.route('/<env>/nodes')
def nodes(env):
    """Fetch all (active) nodes from PuppetDB and stream a table displaying
    those nodes.

    Downside of the streaming aproach is that since we've already sent our
    headers we can't abort the request if we detect an error. Because of this
    we'll end up with an empty table instead because of how yield_or_stop
    works. Once pagination is in place we can change this but we'll need to
    provide a search feature instead.

    :param env: Search for nodes in this (Catalog and Fact) environment
    :type env: :obj:`string`
    """
    envs = environments()
    status_arg = request.args.get('status', '')
    check_env(env, envs)

    query = AndOperator()

    if env != '*':
        query.add(EqualsOperator("catalog_environment", env))

    if status_arg in ['failed', 'changed', 'unchanged']:
        query.add(EqualsOperator('latest_report_status', status_arg))
    elif status_arg == 'unreported':
        unreported = datetime.now()
        unreported = (unreported -
                      timedelta(hours=app.config['UNRESPONSIVE_HOURS']))
        unreported = unreported.replace(microsecond=0).isoformat()

        unrep_query = OrOperator()
        unrep_query.add(NullOperator('report_timestamp', True))
        unrep_query.add(LessEqualOperator('report_timestamp', unreported))

        query.add(unrep_query)

    if len(query.operations) == 0:
        query = None

    nodelist = puppetdb.nodes(
        query=query,
        unreported=app.config['UNRESPONSIVE_HOURS'],
        with_status=True,
        with_event_numbers=app.config['WITH_EVENT_NUMBERS'])
    nodes = []
    for node in yield_or_stop(nodelist):
        if status_arg:
            if node.status == status_arg:
                nodes.append(node)
        else:
            nodes.append(node)
    return Response(stream_with_context(
        stream_template('nodes.html',
                        nodes=nodes,
                        resource_totals=resource_totals(puppetdb, env, [n.name for n in nodes]),
                        envs=envs,
                        current_env=env)))


@app.route('/node/<node_name>', defaults={'env': app.config['DEFAULT_ENVIRONMENT']})
@app.route('/<env>/node/<node_name>')
def node(env, node_name):
    """Display a dashboard for a node showing as much data as we have on that
    node. This includes facts and reports but not Resources as that is too
    heavy to do within a single request.

    :param env: Ensure that the node, facts and reports are in this environment
    :type env: :obj:`string`
    """
    envs = environments()
    check_env(env, envs)
    query = AndOperator()

    if env != '*':
        query.add(EqualsOperator("environment", env))

    query.add(EqualsOperator("certname", node_name))

    node = get_or_abort(puppetdb.node, node_name)
    details = node_details(data.node_facts(node.name, NODE_DETAIL_FACTS))
    runs = recent_runs(data.node_reports(node.name, min(NODE_RUNS, app.config['API_MAX_LIMIT'])))

    return render_template(
        'node.html',
        node=node,
        runs=runs,
        status=head_status(runs, app.config['UNRESPONSIVE_HOURS']),
        # the head shows the facts as chips; the name is the certname's job there
        chips=[(label, value) for label, value in details if label != 'Name'],
        details=details,
        envs=envs,
        current_env=env,
        columns=REPORTS_COLUMNS[:2])

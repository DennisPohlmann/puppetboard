import logging
import re
import socket
import threading
import time
from importlib import import_module
from importlib.metadata import version

from flask import Flask
from markupsafe import escape
from flask_caching import Cache
from werkzeug.middleware.proxy_fix import ProxyFix
from pypuppetdb import connect

from puppetboard.utils import (get_or_abort, jsonprint, natural_key,
                               url_for_field, quote_columns_data)
from puppetboard.version import __version__ as own_version

REPORTS_COLUMNS = [
    {'attr': 'end', 'filter': 'end_time',
     'name': 'End time', 'type': 'datetime'},
    {'attr': 'status', 'name': 'Status', 'type': 'status'},
    {'attr': 'certname', 'name': 'Certname', 'type': 'node'},
    {'attr': 'version', 'filter': 'configuration_version',
     'name': 'Configuration version'},
    {'attr': 'agent_version', 'filter': 'puppet_version',
     'name': 'Agent version'},
]

CATALOGS_COLUMNS = [
    {'attr': 'certname', 'name': 'Certname', 'type': 'node'},
    {'attr': 'catalog_timestamp', 'name': 'Compile Time'},
    {'attr': 'form', 'name': 'Compare'},
]

APP = None
PUPPETDB = None
CACHE = None
SCHEDULER = None
SCHEDULER_STOP = threading.Event()


def get_app():
    global APP

    if APP is None:
        app = Flask(__name__)
        app.config.from_object('puppetboard.default_settings')
        app.config.from_envvar('PUPPETBOARD_SETTINGS', silent=True)
        app.secret_key = app.config['SECRET_KEY']

        logging.basicConfig(level=app.config['LOGLEVEL'].upper())

        # The *.json.tpl templates build HTML for DataTables cells: escape them too
        app.jinja_env.autoescape = lambda name: name is None or name.endswith(
            ('.html', '.htm', '.xml', '.xhtml', '.svg', '.tpl'))
        app.jinja_env.trim_blocks = True
        app.jinja_env.lstrip_blocks = True
        app.jinja_env.filters['jsonprint'] = jsonprint
        app.jinja_env.globals['url_for_field'] = url_for_field
        app.jinja_env.globals['quote_columns_data'] = quote_columns_data
        app.jinja_env.add_extension('jinja2.ext.do')
        # Trust one level of proxy headers (e.g. X-Forwarded-Proto from Traefik)
        # so Flask generates correct https:// URLs and doesn't issue http:// redirects
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

        @app.after_request
        def nosniff(response):
            # browsers must not guess a type: the JSON endpoints must never render as HTML
            response.headers.setdefault('X-Content-Type-Options', 'nosniff')
            return response

        APP = app

    return APP


def get_puppetdb():
    global PUPPETDB

    if PUPPETDB is None:
        app = get_app()
        puppetdb = connect(host=app.config['PUPPETDB_HOST'],
                           port=app.config['PUPPETDB_PORT'],
                           ssl_verify=app.config['PUPPETDB_SSL_VERIFY'],
                           ssl_key=app.config['PUPPETDB_KEY'],
                           ssl_cert=app.config['PUPPETDB_CERT'],
                           timeout=app.config['PUPPETDB_TIMEOUT'],
                           protocol=app.config['PUPPETDB_PROTO'], )

        requests_version = version("requests")
        user_agent_header = {
            "user-agent": f"puppetboard/{own_version} (r/{requests_version})",
        }
        puppetdb.session.headers = {**puppetdb.session.headers, **user_agent_header}

        PUPPETDB = puppetdb

    return PUPPETDB


def get_cache():
    global CACHE

    if CACHE is None:
        app = get_app()
        cache = Cache()
        cache.init_app(app)

        CACHE = cache

    return CACHE


def job_func(job):
    """Resolve a SCHEDULER_JOBS entry's 'module:function' to the function."""
    if job.get('trigger', 'interval') != 'interval':
        raise ValueError(f"scheduler job {job.get('id')}: only the 'interval' trigger is supported")
    module, _, name = job['func'].partition(':')
    return getattr(import_module(module), name)


def run_job(app, func, seconds, stop):
    """Run func every seconds until stop is set.

    The first run comes after one interval, as with APScheduler's interval
    trigger. A failing run is logged and the next one still happens.
    """
    while not stop.wait(seconds):
        try:
            with app.app_context():
                func()
        except Exception:  # pylint: disable=broad-exception-caught
            logging.exception('scheduler job %s failed', func.__name__)


def get_scheduler():
    global SCHEDULER

    if SCHEDULER is None:
        app = get_app()
        if not app.config['SCHEDULER_ENABLED']:
            return SCHEDULER

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.bind(('127.0.0.1', app.config['SCHEDULER_LOCK_BIND_PORT']))
        except socket.error:
            print('scheduler already running: socket.error')
            return SCHEDULER
        else:
            print('scheduler enabled')
            # resolve all jobs first, so a bad entry fails the start and not a thread
            jobs = [(job, job_func(job)) for job in app.config['SCHEDULER_JOBS']]
            # the bound socket stays open as the lock: keep a reference to it
            SCHEDULER = {'lock': sock, 'threads': []}
            for job, func in jobs:
                thread = threading.Thread(target=run_job,
                                          args=(app, func, job['seconds'], SCHEDULER_STOP),
                                          name=f"scheduler-{job.get('id')}", daemon=True)
                thread.start()
                SCHEDULER['threads'].append(thread)

    return SCHEDULER


# Every page lists the environments; they change rarely, so ask PuppetDB at
# most once a minute per process instead of on every request.
ENVIRONMENTS_TTL = 60
_environments_cache: dict = {}


def environment_names() -> list:
    cached = _environments_cache.get('names')
    if cached and time.monotonic() - cached[0] < ENVIRONMENTS_TTL:
        return cached[1]
    names = sorted((env['name'] for env in get_or_abort(get_puppetdb().environments)), key=natural_key)
    _environments_cache['names'] = (time.monotonic(), names)
    return names


def environments() -> dict:
    envs = {}
    envs_from_db = environment_names()

    # Adding all environments
    envs['All Environments'] = {
        'url': url_for_field('env', '*'),
        'icon': 'server',
        'divider': True
    }

    # Adding favorite envs
    favorite_envs = [
        env
        for env in get_app().config.get('FAVORITE_ENVS')
        if env in envs_from_db
    ]

    divider = True
    for env in favorite_envs:
        envs[env] = {
            'url': url_for_field('env', env),
            'icon': 'star',
            'divider': divider
        }
        # Only the first envs from this group should have a divider
        divider = False

    # Adding other envs
    divider = True
    for env in envs_from_db:
        if env in favorite_envs:
            continue

        envs[env] = {
            'url': url_for_field('env', env),
            'icon': '',
            'divider': divider
        }
        # Only the first envs from this group should have a divider
        divider = False

    return envs


# as documented in
# https://flask.palletsprojects.com/en/2.0.x/patterns/streaming/#streaming-from-templates
def stream_template(template_name, **context):
    app = get_app()
    app.update_template_context(context)
    t = app.jinja_env.get_template(template_name)
    rv = t.stream(context)
    # about 100 template events per chunk (~10 KB) instead of 5 (~120 bytes):
    # thousands of tiny writes were the main cost of big streamed pages
    rv.enable_buffering(100)
    return rv


def get_raw_error(source: str, message: str) -> str:
    """Report log entry as HTML; the node-controlled text is escaped."""
    # prefix with source, if it's not trivial
    if source != 'Puppet':
        message = source + "\n\n" + message
    message = str(escape(message))

    if '\n' in message:
        message = f"<pre>{message}</pre>"

    return message


def get_friendly_error(source: str, message: str, certname: str) -> str:
    # NOTE: the order of the below operations matters in some cases!

    # prefix with source, if it's not trivial
    if source != 'Puppet':
        message = source + "\n\n" + message

    # shorten the file paths
    code_prefix_to_remove = get_app().config['CODE_PREFIX_TO_REMOVE']
    message = re.sub(f'file: {code_prefix_to_remove}', 'file: …', message)

    # remove some unuseful parts
    too_long_prefix = "Could not retrieve catalog from remote server: " \
                      "Error 500 on SERVER: " \
                      "Server Error: "
    message = re.sub(f'^{too_long_prefix}', '', message)

    message = re.sub(r"(Evaluation Error: Error while evaluating a )",
                     r"Error while evaluating a ", message)

    # remove redundant certnames
    # certnames contain dots and come from the report, so match them literally
    redundant_certname = re.escape(f" on node {certname}")
    message = re.sub(f'{redundant_certname}$', '', message)

    redundant_certname = re.escape(f" for {certname}")
    message = re.sub(f'{redundant_certname} ', ' ', message)

    # add extra line breaks for readability
    message = re.sub(r"(Error while evaluating a .*?),",
                     r"\1:\n\n", message)

    message = re.sub(r"( returned \d+:) ",
                     r"\1\n\n", message)

    # reformat and rephrase ending expression that says where in the code is the error
    # NOTE: this has to be done AFTER removing " on node ..."
    # but BEFORE replacing spaces with &nbsp;
    message = re.sub(r"(\S)\s+\(file: ([0-9a-zA-Z/_\-.…]+, line: \d+, column: \d+)\)\s*$",
                     r"\1\n\n…in \2.", message)

    message = re.sub(r"(\S)\s+\(file: ([0-9a-zA-Z/_\-.…]+, line: \d+)\)\s*$",
                     r"\1\n\n…in \2.", message)

    return message


def to_html(message: str) -> str:
    """Plain text (e.g. from get_friendly_error) as HTML; the text is escaped."""
    message = str(escape(message))

    # replace \n with <br/> to not have to use <pre> which breaks wrapping
    message = re.sub(r"\n", "<br/>", message)

    # prevent line breaking inside expressions that provide code location
    message = re.sub(r"\(file: (.*?), line: (.*?), column: (.*?)\)",
                     r"(file:&nbsp;\1,&nbsp;line:&nbsp;\2,&nbsp;column:&nbsp;\3)", message)
    message = re.sub(r"\(file: (.*?), line: (.*?)\)",
                     r"(file:&nbsp;\1,&nbsp;line:&nbsp;\2)", message)

    return message

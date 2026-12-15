import pytest
from bs4 import BeautifulSoup

import re
from pathlib import Path

from puppetboard.views.nodes import NODE_DETAIL_FACTS, NODE_RUNS, node_details, recent_runs


@pytest.fixture(autouse=True)
def no_reports(mocker):
    # the node page reads the latest runs for its strip; no PuppetDB in tests
    return mocker.patch('puppetboard.data.node_reports', return_value=[])


def test_default_node_view(client, mocker,
                           mock_puppetdb_environments,
                           mock_puppetdb_default_nodes):
    rv = client.get('/nodes')
    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'

    for label in ['failed', 'changed', 'unreported', 'noop']:
        vals = soup.find_all('a',
                             {"class": "ui %s label status" % label})
        assert len(vals) == 1
        assert 'node-%s' % label in vals[0].attrs['href']
        # label and counts share one flex row that fills the status cell
        assert 'status-row' in vals[0].parent['class']

    # same boxes as the report lists: resource total first, then the events
    changed = soup.find('a', {"class": "ui changed label status"}).parent
    assert [c['class'][-1] for c in changed.select('.count.label')][0] == 'total'
    assert len(changed.select('.count.label')) == 5
    assert changed.select_one('.resources.total').get_text(strip=True) == '10'

    headers = [header.get_text(strip=True)
               for header in soup.select('#main-table thead th')]
    assert 'Facts' in headers
    facts_column_index = headers.index('Facts')

    assert 'very-compact' in soup.select_one('#main-table')['class']

    rows = soup.select('#main-table tbody tr')
    assert len(rows) >= 5

    facts_cells = [row.select('td')[facts_column_index] for row in rows]
    assert all(cell.get('data-order') for cell in facts_cells)
    assert all(cell.find('a') is not None for cell in facts_cells)

    assert rv.status_code == 200


def test_node_view(client, mocker,
                   mock_puppetdb_environments,
                   mock_puppetdb_default_nodes):
    node_facts = mocker.patch('puppetboard.data.node_facts', return_value={})
    rv = client.get('/node/node-failed')
    assert rv.status_code == 200
    node_facts.assert_called_once()
    assert node_facts.call_args.args[1] == NODE_DETAIL_FACTS

    soup = BeautifulSoup(rv.data, 'html.parser')
    # a node page marks Nodes in the menu
    assert [a.get_text() for a in soup.select('#main-menu > a.active.item')] == ['Nodes']
    # breadcrumb back to the node list
    crumbs = soup.select('nav.breadcrumb li')
    assert [c.get_text() for c in crumbs[:2]] == ['Overview', 'Nodes'] and len(crumbs) == 3
    assert [c.a['href'] for c in crumbs[:2]] == ['/', '/nodes']
    assert crumbs[-1].span['aria-current'] == 'page'
    assert soup.title.contents[0] == 'Puppetboard'

    vals = soup.find_all('table', {"id": "facts_table"})
    assert len(vals) == 1
    assert 'very-compact' in vals[0]['class']

    vals = soup.find_all('table', {"id": "reports_table"})
    assert len(vals) == 1
    # report rows as compact as on the overview
    assert 'very-compact' in vals[0]['class']
    # half-width column: the date may wrap
    assert 'nowrap-date' not in vals[0]['class']
    # same full pager as the reports page (first/last, page numbers), not the simple one
    assert "'pagingType': 'simple'" not in rv.data.decode()
    # no page size menu (the box fits the reports), Show All goes into the box header
    assert '"lengthChange": false' in rv.data.decode()
    # one row: the short entry count left, the pages and "Page [n] of N" right
    assert ('"layout": {"bottomStart": null, "bottomEnd": null, "bottom2Start": "info", '
            '"bottom2End": [{"paging": {"buttons": 5, "firstLast": false}}, tablePageJump]}') in rv.data.decode()
    assert '"language": {"info": "_START_–_END_ of _TOTAL_"}' in rv.data.decode()
    box = vals[0].find_parent('section')
    show_all = box.select_one(':scope > a.header-tool')
    assert show_all.get_text() == 'Show All' and show_all['href'].startswith('/reports/')
    assert not box.select('.panel-footer')
    # as many reports as fit next to Graphs
    assert "tableFitBox($('#reports_table').DataTable(), document.querySelector('.node-graphs > section'))" in rv.data.decode()
    scripts = [t['src'] for t in soup.select('script[src]')]
    assert scripts.count('/static/js/dailychart.js') == 1
    assert scripts.count('/static/js/runtimes.js') == 1
    charts = soup.select('.run-times-chart')
    # in the order of an agent run, all for this node
    assert [c['data-metric'] for c in charts] == ['fact_generation', 'config_retrieval', 'catalog_application']
    assert all(c['data-certname'] for c in charts)
    # every graph sits in a card, as on the overview
    assert all('chart-card' in c.parent['class'] for c in charts)
    assert soup.select_one('.node-graphs #dailyReportsChartContainer')
    assert 'chart-card' in soup.select_one('#dailyReportsChartContainer')['class']
    # Details with the reports below them next to Graphs, then Facts over the full width
    rows = [[[h.get_text() for h in col.select('h1')] for col in row.select(':scope > .column')]
            for row in soup.select('.ui.grid > .row')]
    assert rows == [[['Details', 'Reports'], ['Graphs']], [['Facts']]]
    assert 'one' in soup.select('.ui.grid > .row')[1]['class']


RHEL_FACTS = {
    'os': {'name': 'RedHat', 'release': {'full': '10.3', 'major': '10'},
           'distro': {'codename': 'Coughlan',
                      'description': 'Red Hat Enterprise Linux release 10.3 (Coughlan)'}},
    'kernelrelease': '6.12.0-55.el10.x86_64',
    'networking': {'fqdn': 'web01.example.com', 'ip': '192.0.2.10'},
    'processors': {'count': 4, 'models': ['Intel(R) Xeon(R) Gold 6338 CPU @ 2.00GHz'] * 4},
    'memory': {'system': {'total': '15.39 GiB', 'total_bytes': 16525533184}},
    'virtual': 'kvm', 'is_virtual': True,
    'system_uptime': {'uptime': '12 days', 'days': 12},
    'puppetversion': '8.10.0',
}


def test_node_details_rows():
    assert node_details(RHEL_FACTS) == [
        ('Name', 'web01.example.com'),
        ('IP Address', '192.0.2.10'),
        ('Operating System', 'Red Hat Enterprise Linux 10.3 (Coughlan)'),
        ('Puppet Version', '8.10.0'),
        ('Virtualization', 'kvm'),
        ('CPUs', '4 × Intel(R) Xeon(R) Gold 6338 CPU @ 2.00GHz'),
        ('Memory', '15.39 GiB'),
        ('Uptime', '12 days'),
        ('Kernel', '6.12.0-55.el10.x86_64'),
    ]


def test_node_details_hardware_edge_cases():
    # bare metal, no CPU model, empty model list
    assert node_details({'virtual': 'physical', 'is_virtual': False,
                         'processors': {'count': 8}}) == [('Virtualization', 'Physical'), ('CPUs', '8')]
    assert node_details({'is_virtual': False, 'processors': {'models': []}}) == [
        ('Virtualization', 'Physical')]
    # legacy uptime fact when system_uptime is missing
    assert node_details({'uptime': '3 days'}) == [('Uptime', '3 days')]
    # a model without a count still says something
    assert node_details({'processors': {'models': ['ARM Neoverse-N1']}}) == [('CPUs', 'ARM Neoverse-N1')]


def test_node_details_skip_missing_facts():
    assert node_details({}) == []
    # no codename, no networking, os.release not a dict
    assert node_details({'os': {'name': 'windows', 'release': '2022'},
                         'networking': None}) == [('Operating System', 'windows')]
    assert node_details({'os': {'release': {'full': '12.8'}}}) == [('Operating System', '12.8')]
    # without distro.description: name, full version and codename
    assert node_details({'os': {'name': 'RedHat', 'release': {'full': '10.3'},
                                'distro': {'codename': 'Coughlan'}}}) == [
        ('Operating System', 'RedHat 10.3 (Coughlan)')]
    assert node_details({'os': {'distro': {'description': 'Ubuntu 24.04.1 LTS'}}}) == [
        ('Operating System', 'Ubuntu 24.04.1 LTS')]
    # codename alone says nothing
    assert node_details({'os': {'distro': {'codename': 'bookworm'}}}) == []


def test_node_view_details_rows(client, mocker,
                                 mock_puppetdb_environments,
                                 mock_puppetdb_default_nodes):
    mocker.patch('puppetboard.data.node_facts', return_value=RHEL_FACTS)
    rv = client.get('/node/node-failed')
    soup = BeautifulSoup(rv.data, 'html.parser')
    rows = [(tr.th.get_text(strip=True), tr.td.get_text(strip=True))
            for tr in soup.select('h1 + table tbody tr')]
    trs = soup.select('h1 + table tbody tr')
    # the certname comes first and bold, the name (FQDN) below it is not
    assert rows[0][0] == 'Certname' and trs[0].td.b is not None
    assert rows[1] == ('Name', 'web01.example.com') and trs[1].td.b is None
    assert rows[1:10] == node_details(RHEL_FACTS)
    assert rows[10][0] == 'Facts'


def test_node_view_escapes_fact_values(client, mocker,
                                       mock_puppetdb_environments,
                                       mock_puppetdb_default_nodes):
    mocker.patch('puppetboard.data.node_facts',
                 return_value={'kernelrelease': '<script>alert(1)</script>'})
    rv = client.get('/node/node-failed')
    assert b'<script>alert(1)</script>' not in rv.data
    assert b'&lt;script&gt;alert(1)&lt;/script&gt;' in rv.data


def _report(status, hour, noop=False, noop_pending=False):
    return {'hash': f'h{hour}', 'status': status, 'noop': noop, 'noop_pending': noop_pending,
            'end_time': f'2026-12-11T{hour:02d}:00:00.000Z'}


def test_recent_runs_newest_first_with_noop():
    newest_first = [_report('failed', 12), _report('unchanged', 11, noop=True, noop_pending=True),
                    _report('unchanged', 10, noop=True), _report('changed', 9)]
    assert recent_runs(newest_first) == [
        ('failed', '2026-12-11T12:00:00.000Z', 'h12'),
        ('noop', '2026-12-11T11:00:00.000Z', 'h11'),
        # a noop run without pending changes is just unchanged
        ('unchanged', '2026-12-11T10:00:00.000Z', 'h10'),
        ('changed', '2026-12-11T09:00:00.000Z', 'h9'),
    ]
    assert recent_runs([]) == []


def test_node_head_with_buttons_and_runs(client, mocker, no_reports,
                                         mock_puppetdb_environments,
                                         mock_puppetdb_default_nodes):
    mocker.patch('puppetboard.data.node_facts', return_value=RHEL_FACTS)
    mocker.patch.dict('puppetboard.app.app.config', {'ENABLE_CATALOG': True})
    no_reports.return_value = [_report('failed', 12), _report('changed', 11), _report('unchanged', 10)]
    soup = BeautifulSoup(client.get('/node/node-failed').data, 'html.parser')
    head = soup.select_one('.ui.segment.node-head')
    certname = head.select_one('h1.node-name').get_text(strip=True)
    assert no_reports.call_args.args == (certname, NODE_RUNS)
    # the certname alone, no status label: the run strip shows the latest status
    main = head.select_one('.node-head-main')
    assert [t.name for t in main.find_all(recursive=False)] == ['h1']
    assert head.select_one('.ui.label.status') is None
    assert certname.startswith('node-')
    # no fact chips: the Details table already lists them
    assert head.select('.chip') == []
    buttons = [a.get_text(strip=True) for a in head.select('.node-actions a.ui.button')]
    assert buttons == ['Facts', 'Catalog', 'Latest report']
    # one bar per run, newest left, each a link to its report
    runs = head.select('.node-runs .run-strip a.run')
    assert [r['class'][-1] for r in runs] == ['failed', 'changed', 'unchanged']
    assert runs[0]['href'] == f'/report/{certname}/h12'
    assert runs[-1]['data-localise-title'] == '2026-12-11T10:00:00.000Z'
    # both ends labelled with their time: newest left, oldest right
    legend = [span.get_text(strip=True) for span in head.select('.run-legend span')]
    assert legend == ['2026-12-11T12:00:00.000Z', '2026-12-11T10:00:00.000Z']
    # three runs fit on a phone: no extra phone time
    assert head.select_one('.run-legend .oldest-phone') is None
    assert head.select_one('.node-runs h4').get_text(strip=True) == 'Last 3 runs'


def test_run_legend_names_the_twelfth_run_for_phones(client, mocker, no_reports,
                                                     mock_puppetdb_environments,
                                                     mock_puppetdb_default_nodes):
    mocker.patch('puppetboard.data.node_facts', return_value={})
    no_reports.return_value = [_report('unchanged', hour) for hour in range(23, 3, -1)]
    soup = BeautifulSoup(client.get('/node/node-failed').data, 'html.parser')
    legend = soup.select_one('.node-head .run-legend')
    assert legend.select_one('.oldest').get_text(strip=True) == '2026-12-11T04:00:00.000Z'
    assert legend.select_one('.oldest-phone').get_text(strip=True) == '2026-12-11T12:00:00.000Z'


def test_run_legend_with_one_run_names_its_time_once(client, mocker, no_reports,
                                                     mock_puppetdb_environments,
                                                     mock_puppetdb_default_nodes):
    mocker.patch('puppetboard.data.node_facts', return_value={})
    no_reports.return_value = [_report('changed', 9)]
    soup = BeautifulSoup(client.get('/node/node-failed').data, 'html.parser')
    legend = [span.get_text(strip=True) for span in soup.select('.node-head .run-legend span')]
    assert legend == ['2026-12-11T09:00:00.000Z']


def test_node_head_without_reports_and_catalogs(client, mocker,
                                                mock_puppetdb_environments,
                                                mock_puppetdb_default_nodes):
    mocker.patch('puppetboard.data.node_facts', return_value={})
    mocker.patch.dict('puppetboard.app.app.config', {'ENABLE_CATALOG': False})
    soup = BeautifulSoup(client.get('/node/node-failed').data, 'html.parser')
    head = soup.select_one('.node-head')
    assert head.select_one('.ui.label.status') is None
    assert head.select_one('.node-runs') is None
    assert [a.get_text(strip=True) for a in head.select('.node-actions a')] == ['Facts', 'Latest report']


def test_run_strip_marks_the_newest_run_and_keeps_it_on_phones():
    css = (Path(__file__).parents[2] / 'puppetboard/static/css/puppetboard.css').read_text()
    newest = re.search(r'\.run-strip \.run:first-child \{([^}]*)\}', css)
    assert newest and 'outline: 2px solid' in newest.group(1)
    # phones hide the oldest runs (from the 13th on), not the newest
    assert '.run-strip .run:nth-child(n + 13)' in css
    assert 'nth-last-child(n + 13)' not in css

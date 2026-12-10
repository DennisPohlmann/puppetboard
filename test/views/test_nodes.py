from bs4 import BeautifulSoup

from puppetboard.views.nodes import NODE_DETAIL_FACTS, node_details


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
    scripts = [t['src'] for t in soup.select('script[src]')]
    assert scripts.count('/static/js/dailychart.js') == 1
    assert scripts.count('/static/js/runtimes.js') == 1
    charts = soup.select('.run-times-chart')
    # in the order of an agent run, all for this node
    assert [c['data-metric'] for c in charts] == ['fact_generation', 'config_retrieval', 'catalog_application']
    assert all(c['data-certname'] for c in charts)
    # Details next to Graphs, Reports next to Facts
    rows = [[h.get_text() for h in row.select('h1')] for row in soup.select('.ui.grid > .row')]
    assert rows == [['Details', 'Graphs'], ['Reports', 'Facts']]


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

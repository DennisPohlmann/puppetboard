from bs4 import BeautifulSoup

from puppetboard import app
from test import MockDbQuery


def test_get_index(client, mocker,
                   mock_puppetdb_environments,
                   mock_puppetdb_default_nodes):
    query_data = {
        'nodes': [[{'count': 10}]],
        'resources': [[{'count': 40}]],
    }

    dbquery = MockDbQuery(query_data)

    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    rv = client.get('/')
    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'
    assert rv.status_code == 200
    # DataTables drops the second "very" from the class list, so the
    # compact row padding hangs on the extra very-compact class
    assert 'very-compact' in soup.select_one('#main-table')['class']
    # Report is the last column, so its sort arrow sits at the right edge;
    # the reports icon lives inside the Report cell
    headers = [th.get_text(strip=True) for th in soup.select('#main-table thead th')]
    assert headers == ['Status', 'Certname', 'Report']
    for row in soup.select('#main-table tbody tr'):
        assert len(row.find_all('td', recursive=False)) == 3
    assert soup.select('#main-table td:last-child .report-cell a.reports-link')
    charts = [c['data-metric'] for c in soup.select('.run-times-chart')]
    # in the order of an agent run
    assert charts == ['fact_generation', 'config_retrieval', 'catalog_application']
    # each chart script once, or every chart is drawn and fetched twice
    scripts = [t['src'] for t in soup.select('script[src]')]
    assert scripts.count('/static/js/dailychart.js') == 1
    assert scripts.count('/static/js/runtimes.js') == 1
    # one range switch drives the daily chart and the run time charts
    assert [b['data-range-value'] for b in soup.select('[data-range-value]')] == ['today', 'days']

    # the eight numbers are one bar; the five status counts link to the filtered node list
    numbers = soup.select('.ui.segment.number-bar > .number')
    assert [n.span.get_text() for n in numbers] == [
        'failed', 'pending', 'changed', 'unchanged', 'unreported',
        'Population', 'Resources managed', 'Avg. resources/node']
    links = [n['href'] for n in numbers if n.name == 'a']
    assert links == ['/nodes?status=' + s for s in ('failed', 'noop', 'changed', 'unchanged', 'unreported')]
    assert all(n.b['data-count'] == n.b.get_text() for n in numbers)
    assert 'unreported in the last' in numbers[4]['title']
    # only the zero counts are marked, so they can step back
    assert [('zero' in n['class']) for n in numbers[:5]] == [n.b.get_text() == '0' for n in numbers[:5]]
    # every chart sits in a card; each run time chart has its "latest" line right above it
    assert soup.select_one('#dailyReportsChartContainer.ui.segment.chart-card .daily-reports-chart-toolbar h4').get_text() == 'Daily reports'
    for chart in soup.select('.run-times-chart'):
        assert 'chart-card' in chart.parent['class']
        assert 'run-times-latest' in chart.find_previous_sibling()['class']
    assert soup.select_one('[data-metric="config_retrieval"]').parent.h4.get_text(' ', strip=True) == \
        'Catalog retrieval time (compile and download)'


def test_index_all(client, mocker,
                   mock_puppetdb_environments,
                   mock_puppetdb_default_nodes):
    # starting with v6.9.1 they changed the metric API to v2
    # and a totally different format
    base_str = 'puppetlabs.puppetdb.population:'
    query_data = {
        'version': [{'version': '6.9.1'}],
        'metrics': [
            {
                'validate': {
                    'data': {
                        'value': {'Value': 10}
                    },
                    'checks': {
                        'path': '%sname=num-nodes' % base_str
                    }
                }
            },
            {
                'validate': {
                    'data': {
                        'value': {'Value': 63}
                    },
                    'checks': {
                        'path': '%sname=num-resources' % base_str
                    }
                }
            },
            {
                'validate': {
                    'data': {
                        'value': {'Value': 6.3}
                    },
                    'checks': {
                        'path': '%sname=avg-resources-per-node' % base_str
                    }
                }
            }
        ]
    }
    dbquery = MockDbQuery(query_data)
    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    rv = client.get('/%2A/')

    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'
    vals = soup.select('.number-bar > div.number b')

    assert len(vals) == 3
    assert vals[0].string == '10'
    assert vals[1].string == '63'
    # the average comes padded from the view; the bar shows it trimmed
    assert vals[2].string == '6' and vals[2]['data-count'] == '6'

    assert rv.status_code == 200


def test_index_division_by_zero(client, mocker,
                                mock_puppetdb_environments,
                                mock_puppetdb_default_nodes):
    query_data = {
        'nodes': [[{'count': 0}]],
        'resources': [[{'count': 40}]],
    }

    dbquery = MockDbQuery(query_data)

    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)

    rv = client.get('/')

    assert rv.status_code == 200

    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'

    vals = soup.select('.number-bar > div.number b')
    assert len(vals) == 3
    assert vals[2].string == '0'

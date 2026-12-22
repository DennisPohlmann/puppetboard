import json

import pytest
from bs4 import BeautifulSoup

from puppetboard import app
from test import MockDbQuery


def test_json_report_ok(client, mocker, input_data,
                        mock_puppetdb_environments,
                        mock_puppetdb_default_nodes):
    query_response = json.loads(input_data)

    query_data = {
        'reports': [
            {
                'validate': {
                    'data': query_response[:100],
                    'checks': {
                        'limit': 100,
                        'offset': 0
                    }
                }
            }
        ]
    }

    dbquery = MockDbQuery(query_data)

    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    app.puppetdb.last_total = 499

    rv = client.get('/reports/json')

    assert rv.status_code == 200
    result_json = json.loads(rv.data.decode('utf-8'))

    assert 'data' in result_json
    assert len(result_json['data']) == 100
    status = BeautifulSoup(result_json['data'][0][1], 'html.parser')
    assert status.select_one('.status-row > a.label.status')
    assert status.select('.status-row > .count.label')


def test_reports__a_report(client, mocker,
                           mock_puppetdb_environments,
                           ):
    query_data = {
        'reports': [[
            {
                "hash": '1234567',
                "receive_time": '2022-05-11T04:00:00.000Z',
                "report_format": 12,
                "puppet_version": "1.2.3",
                "start_time": '1948-09-07T00:00:01.000Z',
                "end_time": '2022-05-11T04:00:00.000Z',
                "producer_timestamp": '2022-05-11T04:00:00.000Z',
                "producer": 'foobar',
                "transaction_uuid": 'foobar',
                "status": 'failed',
                "noop": False,
                "noop_pending": False,
                "environment": 'production',
                "configuration_version": '123',
                "certname": 'node-failed',
                "code_id": 'foobar',
                "catalog_uuid": 'foobar',
                "cached_catalog_status": 'not_used',
                "resource_events": [],
                "metrics": {"data": []},
                "logs": {"data": []},
            },
        ]],
        'events': [[
        ]]
    }

    dbquery = MockDbQuery(query_data)

    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    app.puppetdb.last_total = 499

    rv = client.get('/report/node-failed/1234567')
    assert rv.status_code == 200

    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'
    # a single report marks Reports in the menu
    assert [a.get_text() for a in soup.select('#main-menu > a.active.item')] == ['Reports']
    # breadcrumb: the report sits in the node's report list, named by its end time
    crumbs = soup.select('nav.breadcrumb li')
    assert [c.get_text() for c in crumbs[:3]] == ['Overview', 'Reports', 'node-failed']
    assert [c.a['href'] for c in crumbs[:3]] == ['/', '/reports', '/reports/node-failed']
    assert crumbs[3].span.get_text().startswith('2022-05-11')
    assert crumbs[3].span['data-localise'] in ('true', 'false')

    vals = soup.find_all('table', {"id": "logs_table"})
    assert len(vals) == 1

    vals = soup.find_all('table', {"id": "events_table"})
    assert len(vals) == 1


def test_reports_list_rows_are_compact(client, mock_puppetdb_environments):
    soup = BeautifulSoup(client.get('/reports').data, 'html.parser')
    classes = soup.select_one('#reports_table')['class']
    assert 'very-compact' in classes
    # full-width page: the date stays on one line
    assert 'nowrap-date' in classes


def test_json_report_rejects_bad_order_dir(client, mock_puppetdb_environments):
    rv = client.get('/reports/json?order[0][dir]=desc"}]')
    assert rv.status_code == 400


def test_json_report_accepts_asc(client, mocker, mock_puppetdb_environments,
                                 mock_puppetdb_default_nodes):
    dbquery = MockDbQuery({'reports': [[]]})
    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    app.puppetdb.last_total = 0
    rv = client.get('/reports/json?order[0][dir]=asc')
    assert rv.status_code == 200


def test_json_report_rejects_unbounded_paging(client, mocker, mock_puppetdb_environments):
    # length=1e9 made one request load every report into the worker
    query = mocker.patch.object(app.puppetdb, '_query')
    for args in ('length=1000000000', 'length=0', 'length=-1', 'start=-5', 'length=abc', 'start=x'):
        assert client.get('/reports/json?draw=1&' + args).status_code == 400, args
    query.assert_not_called()


def test_reports_list_takes_page_and_length_from_the_url(client, mock_puppetdb_environments):
    html = client.get('/reports?page=3&length=50').data.decode()
    # read in the browser, so a linked page opens there; the server page is the same for every page
    assert 'var pageState = tablePageFromUrl(location.search, [10, 20, 50, 100, 500], 100);' in html
    assert '"pageLength": pageState.length,' in html
    assert '"displayStart": pageState.page * pageState.length,' in html
    assert 'tableUrlSync(table, [10, 20, 50, 100, 500], 100);' in html
    # the filters go into the first load instead of a second draw that would reset the page
    assert '"searchCols": [{"search": date_filter()}, {"search": status_filter()}],' in html
    assert 'deferLoading' not in html
    assert 'table.draw(' not in html


def test_reports_filter_change_starts_on_page_one(client, mock_puppetdb_environments):
    html = client.get('/reports').data.decode()
    assert "table.column(1).search(status_filter()).draw();" in html
    assert "table.column(0).search(date_filter()).draw();" in html


def test_reports_list_pager_with_page_jump(client, mock_puppetdb_environments):
    html = client.get('/reports').data.decode()
    # phones get five page buttons without first/last (the numbers 1 and N stay), so the pager fits
    assert "var phone = window.matchMedia('(max-width: 767px)').matches;" in html
    assert ('"layout": {"bottomEnd": [{"paging": {"buttons": phone ? 5 : 7, "firstLast": !phone}}, '
            'tablePageJump]},') in html


def test_json_report_page_past_the_end_keeps_the_total(client, mocker, mock_puppetdb_environments,
                                                       mock_puppetdb_default_nodes):
    # a linked page past the end: no rows, but the total lets the table go to the last page
    dbquery = MockDbQuery({'reports': [[]]})
    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    app.puppetdb.last_total = 499
    result = json.loads(client.get('/reports/json?draw=1&start=99900&length=100').data)
    assert result['recordsTotal'] == 499
    assert result['data'] == []


def test_reports_filter_picks_date_and_time(client, mock_puppetdb_environments):
    soup = BeautifulSoup(client.get('/reports').data, 'html.parser')
    box = soup.select_one('section.ui.segment.panel.report-filters')
    assert box.select_one('h1.panel-header').text == 'Filter'
    for field in ('min', 'max'):
        field = box.select_one('input#' + field)
        assert field['type'] == 'datetime-local'
        assert field['data-localise'] == 'true'
        assert box.select_one(f'label[for="{field["id"]}"]')
    assert box.select_one('button#dates-clear')
    assert [c['id'] for c in box.select('input[type=checkbox]')] == ['failed', 'changed', 'unchanged', 'noop']
    html = str(soup)
    assert "filterTime($('#max').prop('value'), utc, true)" in html


def _reports_query(client, mocker, dates):
    query = mocker.patch.object(app.puppetdb, '_query', return_value=[])
    app.puppetdb.last_total = 0
    rv = client.get('/reports/json', query_string={'columns[0][search][value]': dates})
    return rv, query


@pytest.mark.parametrize('dates', [
    '{"min": "2026-12-15T07:30:00.000Z", "max": "2026-12-15T08:30:59.999Z"}',
    '{"min": "2026-12-15"}',
    '{}',
])
def test_json_report_time_filter(client, mocker, mock_puppetdb_environments,
                                 mock_puppetdb_default_nodes, dates):
    rv, query = _reports_query(client, mocker, dates)
    assert rv.status_code == 200
    sent = str(query.call_args.kwargs['query'])
    for op, key in ((">=", 'min'), ("<=", 'max')):
        value = json.loads(dates).get(key)
        assert (f'["{op}", "end_time", "{value}"]' in sent) == (value is not None), sent


@pytest.mark.parametrize('dates', [
    'not json', '[]', '{"min": "yesterday"}', '{"max": 5}', '{"from": "2026-12-15"}',
])
def test_json_report_rejects_bad_time_filter(client, mocker, mock_puppetdb_environments, dates):
    rv, query = _reports_query(client, mocker, dates)
    assert rv.status_code == 400
    query.assert_not_called()


def _report_page(client, mocker, levels):
    logs = [{'time': '2026-12-22T12:00:00.000Z', 'level': level, 'source': 'Puppet', 'tags': [level],
             'message': 'text', 'file': None, 'line': None} for level in levels]
    dbquery = MockDbQuery({'reports': [[{
        'hash': '1234567', 'receive_time': '2026-12-22T12:00:00.000Z', 'report_format': 12, 'puppet_version': '8.10.0',
        'start_time': '2026-12-22T12:00:00.000Z', 'end_time': '2026-12-22T12:00:00.000Z',
        'producer_timestamp': '2026-12-22T12:00:00.000Z', 'producer': 'foobar', 'transaction_uuid': 'foobar',
        'status': 'failed', 'noop': False, 'noop_pending': False, 'environment': 'production',
        'configuration_version': '123', 'certname': 'node-failed', 'code_id': None, 'catalog_uuid': 'foobar',
        'cached_catalog_status': 'not_used', 'resource_events': [], 'metrics': {'data': []},
        'logs': {'data': logs}}]], 'events': [[]]})
    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    rv = client.get('/report/node-failed/1234567')
    assert rv.status_code == 200
    return BeautifulSoup(rv.data, 'html.parser')


def test_report_log_level_filter(client, mocker, mock_puppetdb_environments):
    soup = _report_page(client, mocker, ['notice', 'err', 'notice', 'warning'])
    boxes = soup.select('#log-levels input[type=checkbox]')
    # one per level of this report, most severe first, all on
    assert [b['value'] for b in boxes] == ['err', 'warning', 'notice']
    assert all(b.has_attr('checked') for b in boxes)
    assert [soup.select_one(f'label[for="{b["id"]}"]').text for b in boxes] == ['Err', 'Warning', 'Notice']
    html = str(soup)
    # whole words only, on the level column, by the unchecked boxes
    assert "logs_table.column('level:name').search('^(?!(' + hidden.join('|') + ')$)', true, false).draw();" in html
    assert "$('#log-levels input').on('change', filter_levels);" in html


@pytest.mark.parametrize('levels', [[], ['notice', 'notice']])
def test_report_without_levels_to_choose_has_no_filter(client, mocker, mock_puppetdb_environments, levels):
    assert not _report_page(client, mocker, levels).select('#log-levels')

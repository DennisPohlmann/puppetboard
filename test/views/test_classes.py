import json

from bs4 import BeautifulSoup

from puppetboard import app
from test import MockDbQuery

import pprint
import logging


def test_classes_disabled(client, mocker,
                          mock_puppetdb_environments,
                          mock_puppetdb_default_nodes):
    app.app.config['ENABLE_CLASS'] = False
    rv = client.get('/classes')
    assert rv.status_code == 403


def test_classes_view(client, mocker,
                      mock_puppetdb_environments,
                      mock_puppetdb_default_nodes):
    app.app.config['ENABLE_CLASS'] = True

    rv = client.get('/classes')
    assert rv.status_code == 200
    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'


def test_class_resource_view(client, mocker,
                             mock_puppetdb_environments,
                             mock_puppetdb_default_nodes):
    app.app.config['ENABLE_CLASS'] = True

    rv = client.get('/class_resource/My::Class')
    assert rv.status_code == 200

    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'
    vals = soup.find_all('h1', {"id": "class_name"})
    assert len(vals) == 1
    assert 'My::Class' in vals[0].string


def test_class_json_endpoints_disabled(client, mock_puppetdb_environments):
    # the JSON endpoints query PuppetDB per node: they must honour ENABLE_CLASS like the pages
    app.app.config['ENABLE_CLASS'] = False
    assert client.get('/classes/json').status_code == 403
    assert client.get('/class_resource/My::Class/json').status_code == 403


def test_classes_json_caches_reports_without_events(client, mocker, mock_puppetdb_environments):
    # event-less reports were never cached: every request queried each converged node again
    from types import SimpleNamespace
    from puppetboard.core import get_cache
    from puppetboard.views import classes
    get_cache().clear()
    nodes = [SimpleNamespace(name=f'n{i}', latest_report_hash=f'h{i}', status='unchanged') for i in range(3)]
    mocker.patch.object(app.puppetdb, 'nodes', side_effect=lambda **kw: iter(nodes))
    event = SimpleNamespace(item={'class': 'Foo'}, status='success')
    get_events = mocker.patch.object(classes, 'get_events',
                                      side_effect=lambda h, env: iter([event] if h == 'h0' else []))
    app.app.config['ENABLE_CLASS'] = True
    try:
        for _ in range(2):
            rv = client.get('/classes/json?draw=1')
            assert rv.status_code == 200
            assert json.loads(rv.data)['recordsTotal'] == 1
    finally:
        app.app.config['ENABLE_CLASS'] = False
    assert get_events.call_count == 3


def test_class_resource_json_does_not_cache_unknown_classes(client, mocker, mock_puppetdb_environments):
    from puppetboard.core import get_cache
    get_cache().clear()
    mocker.patch.object(app.puppetdb, 'nodes', side_effect=lambda **kw: iter([]))
    app.app.config['ENABLE_CLASS'] = True
    try:
        for i in range(3):
            assert client.get(f'/class_resource/Nope{i}/json?draw=1').status_code == 200
    finally:
        app.app.config['ENABLE_CLASS'] = False
    assert not get_cache().get('classes_resource_production')
    assert not get_cache().get('class_resource_empty_production')


def test_classes_json_warm_request_reads_each_cached_class_once(client, mocker, mock_puppetdb_environments):
    # the warm path looked up every node in every cached class: nodes x classes steps per request
    from types import SimpleNamespace
    from puppetboard.core import get_cache
    from puppetboard.views import classes
    get_cache().clear()
    n_nodes, n_classes = 50, 40
    nodes = [SimpleNamespace(name=f'n{i}', latest_report_hash=f'h{i}', status='unchanged') for i in range(n_nodes)]
    mocker.patch.object(app.puppetdb, 'nodes', side_effect=lambda **kw: iter(nodes))
    # node i has one event in class C(i mod n_classes)
    mocker.patch.object(classes, 'get_events', side_effect=lambda h, env: iter(
        [SimpleNamespace(item={'class': f'C{int(h[1:]) % n_classes}'}, status='success')]))
    app.app.config['ENABLE_CLASS'] = True
    try:
        assert json.loads(client.get('/classes/json?draw=1').data)['recordsTotal'] == n_classes

        class CountingDict(dict):
            reads = 0

            def items(self):
                CountingDict.reads += 1
                return super().items()

            def __contains__(self, key):
                CountingDict.reads += 1
                return super().__contains__(key)

        cache_get = classes.cache.get
        warm = {name: CountingDict(entries) for name, entries in cache_get('classes_resource_production').items()}
        mocker.patch.object(classes.cache, 'get',
                            side_effect=lambda key: warm if key == 'classes_resource_production' else cache_get(key))
        data = json.loads(client.get('/classes/json?draw=1').data)
    finally:
        app.app.config['ENABLE_CLASS'] = False
    assert data['recordsTotal'] == n_classes
    assert CountingDict.reads == n_classes


def test_class_resource_json_caches_reports_without_events(client, mocker, mock_puppetdb_environments):
    # reports without events in the class were never cached: two PuppetDB queries per node on every request
    from types import SimpleNamespace
    from requests.exceptions import ConnectionError as RequestsConnectionError
    from puppetboard.core import get_cache
    from puppetboard.views import classes
    get_cache().clear()
    nodes = [SimpleNamespace(name=f'n{i}', latest_report_hash=f'h{i}', status='unchanged', deactivated=None)
             for i in range(3)]
    mocker.patch.object(app.puppetdb, 'nodes', side_effect=lambda **kw: iter(nodes))
    event = SimpleNamespace(item={'class': 'Foo'}, status='success')
    calls = []

    def events(report_hash, env):
        calls.append(report_hash)
        if report_hash == 'h2' and calls.count('h2') == 1:
            raise RequestsConnectionError('PuppetDB down')
        yield from ([event] if report_hash == 'h0' else [])

    mocker.patch.object(classes, 'get_events', side_effect=events)
    app.app.config['ENABLE_CLASS'] = True
    try:
        for _ in range(3):
            rv = client.get('/class_resource/Foo/json?draw=1')
            assert json.loads(rv.data)['recordsTotal'] == 1
    finally:
        app.app.config['ENABLE_CLASS'] = False
    # h1 had no events and is asked once; the failed read of h2 is asked again once
    assert sorted(calls) == ['h0', 'h1', 'h2', 'h2']


def test_classes_json_does_not_remember_reports_on_puppetdb_errors(client, mocker, mock_puppetdb_environments):
    # a failed events read is unknown, not empty: the next request must ask PuppetDB again
    from types import SimpleNamespace
    from requests.exceptions import ConnectionError as RequestsConnectionError
    from puppetboard.core import get_cache
    from puppetboard.views import classes
    get_cache().clear()
    nodes = [SimpleNamespace(name='n0', latest_report_hash='h0', status='unchanged')]
    mocker.patch.object(app.puppetdb, 'nodes', side_effect=lambda **kw: iter(nodes))
    event = SimpleNamespace(item={'class': 'Foo'}, status='success')
    calls = []

    def events(report_hash, env):
        calls.append(report_hash)
        if len(calls) == 1:
            raise RequestsConnectionError('PuppetDB down')
        yield event

    mocker.patch.object(classes, 'get_events', side_effect=events)
    app.app.config['ENABLE_CLASS'] = True
    try:
        assert json.loads(client.get('/classes/json?draw=1').data)['recordsTotal'] == 0
        assert json.loads(client.get('/classes/json?draw=1').data)['recordsTotal'] == 1
    finally:
        app.app.config['ENABLE_CLASS'] = False
    assert calls == ['h0', 'h0']


def test_get_events_lets_puppetdb_errors_through(mocker):
    from requests.exceptions import HTTPError
    from pypuppetdb.errors import EmptyResponseError
    from puppetboard.views import classes
    reports = mocker.patch.object(app.puppetdb, 'reports', side_effect=HTTPError('500'))
    try:
        list(classes.get_events('h0', 'production'))
        assert False, 'HTTPError swallowed'
    except HTTPError:
        pass
    reports.side_effect = EmptyResponseError()
    assert not list(classes.get_events('h0', 'production'))

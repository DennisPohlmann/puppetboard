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

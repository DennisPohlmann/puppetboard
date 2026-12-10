import os

import pytest
from mockey.fixture import MockAutospecFixture
from pypuppetdb.types import Node

from puppetboard import app, core


@pytest.fixture(autouse=True)
def clear_environments_cache():
    core._environments_cache.clear()


@pytest.fixture(autouse=True, scope="function")
def mock_autospec():
    fixture = MockAutospecFixture()
    fixture.setUp()
    yield
    fixture.cleanUp()


@pytest.fixture
def mock_puppetdb_version(mocker):
    return mocker.patch.object(app.puppetdb, 'current_version',
                               return_value='5.9.999')


@pytest.fixture
def mock_puppetdb_environments(mocker):
    environments = [
        {'name': 'production'},
        {'name': 'staging'}
    ]
    return mocker.patch.object(app.puppetdb, 'environments',
                               return_value=environments)


@pytest.fixture
def mock_puppetdb_default_nodes(mocker):
    node_list = [
        Node('_', 'node-unreported',
             report_timestamp='2013-08-01T09:57:00.000Z',
             latest_report_hash='1234567',
             catalog_timestamp='2013-08-01T09:57:00.000Z',
             facts_timestamp='2013-08-01T09:57:00.000Z',
             status_report='unreported'),
        Node('_', 'node-changed',
             report_timestamp='2013-08-01T09:57:00.000Z',
             latest_report_hash='1234567',
             catalog_timestamp='2013-08-01T09:57:00.000Z',
             facts_timestamp='2013-08-01T09:57:00.000Z',
             status_report='changed'),
        Node('_', 'node-failed',
             report_timestamp='2013-08-01T09:57:00.000Z',
             latest_report_hash='1234567',
             catalog_timestamp='2013-08-01T09:57:00.000Z',
             facts_timestamp='2013-08-01T09:57:00.000Z',
             status_report='failed'),
        Node('_', 'node-noop',
             report_timestamp='2013-08-01T09:57:00.000Z',
             latest_report_hash='1234567',
             catalog_timestamp='2013-08-01T09:57:00.000Z',
             facts_timestamp='2013-08-01T09:57:00.000Z',
             status_report='noop'),
        Node('_', 'node-unchanged',
             report_timestamp='2013-08-01T09:57:00.000Z',
             latest_report_hash='1234567',
             catalog_timestamp='2013-08-01T09:57:00.000Z',
             facts_timestamp='2013-08-01T09:57:00.000Z',
             status_report='unchanged'),
    ]
    # the node lists also fetch the resource total of every node
    totals = {node.name: 10 for node in node_list}
    mocker.patch('puppetboard.views.index.resource_totals', return_value=totals)
    mocker.patch('puppetboard.views.nodes.resource_totals', return_value=totals)
    return mocker.patch.object(app.puppetdb, 'nodes',
                               side_effect=lambda *a, **kw: iter(node_list))


@pytest.fixture
def input_data(request):
    data_path = os.path.join(os.path.dirname(os.path.realpath(__file__)),
                             'data')
    with open('%s/%s' % (data_path, request.function.__name__), "r") as fp:
        data = fp.read()
    return data


@pytest.fixture
def client():
    app.app.config['TESTING'] = True
    app.app.config['SECRET_KEY'] = 'test_secret_key_for_testing'
    client = app.app.test_client()
    return client

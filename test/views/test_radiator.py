import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

from puppetboard import app
from test import MockDbQuery


def test_radiator_view(client, mocker,
                       mock_puppetdb_environments,
                       mock_puppetdb_default_nodes):
    query_data = {
        'nodes': [[{'count': 10}]],
        'resources': [[{'count': 40}]],
    }

    dbquery = MockDbQuery(query_data)

    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)

    rv = client.get('/radiator')

    assert rv.status_code == 200

    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'
    assert soup.h1 != 'Not Found'
    total = soup.find(class_='total')

    assert '10' in total.text
    # the top menu of the other pages, with Radiator marked and the env picker leading to radiators
    menu = soup.find(id='main-menu')
    assert menu.find(class_='active').get_text(strip=True) == 'Radiator'
    picker = menu.find(class_='select-environment')
    assert picker['title'] == 'production'
    items = picker.select('.menu > .item')
    assert items[0].get_text() == 'All Environments' and items[0]['data-value'] == '/*/radiator'
    assert soup.find(id='theme-toggle') and soup.find(id='menu-toggle')
    assert not soup.select('select.env')
    # same look as there: the main stylesheet, and the radiator leaves the root font size alone
    assert soup.find('link', href='/static/css/puppetboard.css')
    css = (Path(app.__file__).parent / 'static' / 'css' / 'radiator.css').read_text()
    assert not re.search(r'^html\s*,', css, re.M)  # the old reset list began with html,
    # and Fomantic's taller paragraph line would push the Total row out of the window
    assert 'table.node_summary p {line-height:inherit;}' in css
    # the menu floats and folds away, the top edge brings it back; light mode follows the theme switch
    assert soup.find(class_='radiator_peek').find_next_sibling(id='main-menu')
    assert 'html.radiator-menu-away body.radiator_controller #main-menu {transform:translateY(calc(-100% - 2px));}' in css
    assert '.radiator_peek:hover ~ #main-menu' in css
    light = css.split('[data-theme="light"] {')[1].split('}')[0]
    assert '--radiator-bg: var(--color-bg);' in light and '--radiator-strong:' in light
    assert '#fff;' not in css.split('[data-theme="light"]')[1].replace('--radiator-strong: #fff;', '')


def test_radiator_view_all(client, mocker,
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
                        'value': {'Value': '50'}
                    },
                    'checks': {
                        'path': '%sname=num-nodes' % base_str
                    }
                }
            },
            {
                'validate': {
                    'data': {
                        'value': {'Value': '60'}
                    },
                    'checks': {
                        'path': '%sname=num-resources' % base_str
                    }
                }
            },
            {
                'validate': {
                    'data': {
                        'value': {'Value': 60.3}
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

    rv = client.get('/%2A/radiator')

    assert rv.status_code == 200

    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'
    assert soup.h1 != 'Not Found'
    total = soup.find(class_='total')

    assert '50' in total.text


def test_radiator_view_json(client, mocker,
                            mock_puppetdb_environments,
                            mock_puppetdb_default_nodes):
    query_data = {
        'nodes': [[{'count': 10}]],
        'resources': [[{'count': 40}]],
    }

    dbquery = MockDbQuery(query_data)

    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)

    rv = client.get('/radiator', headers={'Accept': 'application/json'})

    assert rv.status_code == 200
    json_data = json.loads(rv.data.decode('utf-8'))

    assert json_data['unreported'] == 1
    assert json_data['noop'] == 1
    assert json_data['failed'] == 1
    assert json_data['changed'] == 1
    assert json_data['unchanged'] == 1


def test_radiator_view_bad_env(client, mocker,
                               mock_puppetdb_environments,
                               mock_puppetdb_default_nodes):
    query_data = {
        'nodes': [[{'count': 10}]],
        'resources': [[{'count': 40}]],
    }

    dbquery = MockDbQuery(query_data)

    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)

    rv = client.get('/nothere/radiator')

    assert rv.status_code == 404
    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'
    assert soup.h1.text == 'Not Found'


def test_radiator_view_division_by_zero(client, mocker,
                                        mock_puppetdb_environments,
                                        mock_puppetdb_default_nodes):
    query_data = {
        'nodes': [[{'count': 0}]],
        'resources': [[{'count': 40}]],
    }

    dbquery = MockDbQuery(query_data)

    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)

    rv = client.get('/radiator')

    assert rv.status_code == 200

    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'

    total = soup.find(class_='total')
    assert '0' in total.text


def _radiator(client, mocker, **config):
    dbquery = MockDbQuery({'nodes': [[{'count': 10}]], 'resources': [[{'count': 40}]]})
    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    mocker.patch.dict(app.app.config, config)
    rv = client.get('/radiator')
    assert rv.status_code == 200
    return BeautifulSoup(rv.data, 'html.parser')


def test_radiator_keeps_its_rows_with_the_bar_behind_the_name(client, mocker,
                                                               mock_puppetdb_environments,
                                                               mock_puppetdb_default_nodes):
    soup = _radiator(client, mocker, REFRESH_RATE=0)
    rows = soup.select('table.node_summary tr')
    assert [r['class'][0] for r in rows] == ['failed', 'unreported', 'noop', 'changed', 'unchanged', 'total']
    failed = rows[0]
    # the count stays on the left; the bar comes first so the name is drawn on top of it
    assert failed.select_one('td.count_column .count').get_text() == '1'
    cell = failed.select('td')[1].div
    assert [p['class'] for p in cell.find_all('p')] == [['percent'], ['label']]
    assert cell.select_one('.percent')['style'] == 'width:10%'
    assert cell.select_one('.percent').get_text() == ''
    assert cell.select_one('.label span').get_text() == 'Failed'
    assert cell.select_one('.label em').get_text() == '10%'
    # failed nodes make the number blink
    assert 'alert' in failed['class']
    assert rows[-1].select_one('.count').get_text() == '10'
    assert rows[-1].select_one('.percent') is None
    # bar under the menu: the clock, no countdown without a refresh rate
    bar = soup.select_one('.radiator_bar')
    assert bar['data-refresh'] == '0'
    assert bar.select_one('#radiator-clock') is not None
    assert soup.select_one('.countdown') is None and soup.select_one('.radiator_progress') is None
    assert soup.find('meta', attrs={'http-equiv': 'refresh'}) is None


def test_radiator_counts_down_to_the_reload(client, mocker,
                                            mock_puppetdb_environments,
                                            mock_puppetdb_default_nodes):
    soup = _radiator(client, mocker, REFRESH_RATE=30)
    assert soup.select_one('.radiator_bar')['data-refresh'] == '30'
    assert soup.select_one('#radiator-left').get_text() == '30'
    assert soup.select_one('.radiator_progress i')['style'] == 'animation-duration: 30s'
    assert soup.find('meta', attrs={'http-equiv': 'refresh'})['content'] == '30'


def test_radiator_no_blink_without_failures(client, mocker,
                                            mock_puppetdb_environments):
    mocker.patch.object(app.puppetdb, 'nodes', return_value=[])
    soup = _radiator(client, mocker)
    assert 'alert' not in soup.select_one('tr.failed')['class']


def test_radiator_style_is_dark_and_readable():
    css = (Path(app.__file__).parent / 'static' / 'css' / 'radiator.css').read_text()
    assert '--radiator-bg: #000;' in css
    assert 'background-color:color-mix(in srgb, var(--c) 32%, transparent);border-left:6px solid var(--c);' in css
    assert 'tr.failed.alert .count {animation:radiator-blink 2s ease-in-out infinite;}' in css
    reduced = css.split('@media (prefers-reduced-motion: reduce) {')[1].split('}')[0]
    assert 'tr.failed.alert .count' in reduced and '.radiator_progress i' in reduced

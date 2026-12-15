"""Section headings are the header of their box, not a title above it."""
import re
from pathlib import Path

from bs4 import BeautifulSoup

from puppetboard import app
from test import MockDbQuery

TEMPLATES = Path(__file__).parent.parent / 'puppetboard' / 'templates'
CSS = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css' / 'puppetboard.css').read_text()

# pages whose headings sit on a box (error pages and the plain /metrics list have no box)
BOXED = ['index.html', 'node.html', 'report.html', 'catalog.html', 'class.html',
         'fact.html', 'metric.html', 'query.html']


def test_every_section_heading_is_a_box_header():
    for name in BOXED:
        src = (TEMPLATES / name).read_text()
        # the node name already heads its own box
        headings = [h for h in re.findall(r'<h[12]\b[^>]*>', src) if 'node-name' not in h]
        assert headings, name
        assert all('class="panel-header"' in h for h in headings), (name, headings)
        # each box is closed again
        assert src.count('<section class="ui segment panel">') == src.count('</section>'), name


def test_box_header_css():
    panel = CSS.split('\n.ui.segment.panel {\n')[1].split('\n}\n')[0]
    assert 'padding: 0;' in panel and 'font-size: inherit;' in panel
    header = CSS.split('\n.ui.segment.panel > .panel-header {\n')[1].split('\n}\n')[0]
    assert 'border-bottom: 1px solid var(--color-border);' in header
    # the table inside is no second box
    inner = CSS.split('\n.ui.segment.panel .ui.table.table {\n')[1].split('\n}\n')[0]
    assert 'box-shadow: none;' in inner
    # the old page-header class is gone with the metric page header
    assert '.page-header' not in CSS


def _boxes(soup):
    return {s.select_one('.panel-header').get_text(' ', strip=True): s for s in soup.select('section.panel')}


def test_overview_nodes_box(client, mocker, mock_puppetdb_environments, mock_puppetdb_default_nodes):
    dbquery = MockDbQuery({'nodes': [[{'count': 10}]], 'resources': [[{'count': 40}]]})
    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    soup = BeautifulSoup(client.get('/').data, 'html.parser')
    (title, box), = _boxes(soup).items()
    assert title.startswith('Nodes, except with status unchanged (')
    assert box.select_one('#main-table')


def test_report_boxes(client, mocker, mock_puppetdb_environments):
    report = {
        'hash': '1234567', 'receive_time': '2022-05-11T04:00:00.000Z', 'report_format': 12,
        'puppet_version': '1.2.3', 'start_time': '2022-05-11T03:59:00.000Z',
        'end_time': '2022-05-11T04:00:00.000Z', 'producer_timestamp': '2022-05-11T04:00:00.000Z',
        'producer': 'foobar', 'transaction_uuid': 'foobar', 'status': 'failed', 'noop': False,
        'noop_pending': False, 'environment': 'production', 'configuration_version': '123',
        'certname': 'node-failed', 'code_id': 'foobar', 'catalog_uuid': 'foobar',
        'cached_catalog_status': 'not_used', 'resource_events': [], 'metrics': {'data': []},
        'logs': {'data': []},
    }
    dbquery = MockDbQuery({'reports': [[report]], 'events': [[]]})
    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    soup = BeautifulSoup(client.get('/report/node-failed/1234567').data, 'html.parser')
    boxes = _boxes(soup)
    assert list(boxes) == ['Summary', 'Logs', 'Events', 'Metrics']
    assert boxes['Logs'].select_one('#logs_table') and boxes['Events'].select_one('#events_table')
    # the head buttons, as on the node page, find their sections
    assert soup.select_one('.node-head .node-name').text == 'node-failed'
    assert soup.select_one('.node-head .status').text == 'FAILED'
    buttons = soup.select('.node-head .node-actions a.ui.button')
    assert [(b.text, b['href']) for b in buttons] == [
        ('Logs', '#logs'), ('Events', '#events'), ('Metrics', '#metrics')]
    assert [h['id'] for h in soup.select('.panel-header[id]')] == ['logs', 'events', 'metrics']
    assert 'Scroll to' not in soup.text


def test_class_box(client, mock_puppetdb_environments, mock_puppetdb_default_nodes):
    app.app.config['ENABLE_CLASS'] = True
    soup = BeautifulSoup(client.get('/class_resource/My::Class').data, 'html.parser')
    box = soup.select_one('#class_name').parent
    assert box.name == 'section' and 'panel' in box['class']
    assert box.select_one('#class_table')


def test_box_pager_wraps_below_the_info():
    # a full pager in a half-width box (node page Reports) goes to its own line instead of overflowing
    assert '\n.ui.segment.panel .dt-layout-row:not(.dt-layout-table) {\n  flex-wrap: wrap;\n}\n' in CSS


def test_fitted_box_keeps_its_pager_at_the_bottom():
    # node page Reports (tableFitBox): the part of a row left over goes under the rows, not under the pager
    utils = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'js' / 'utils.js').read_text()
    assert 'box.classList.add("fit-box")' in utils
    assert '.ui.segment.panel.fit-box > .dt-container,\n.ui.segment.panel.fit-box .dt-layout-table {\n  flex-grow: 1;\n}' in CSS
    assert '.ui.segment.panel.fit-box > .dt-container {\n  display: flex;\n  flex-direction: column;\n}' in CSS
    assert '.ui.segment.panel.fit-box .dt-layout-table {\n  align-items: flex-start;\n}' in CSS
    # count, pages and page field fit one row of the half-width box
    assert '.ui.segment.panel.fit-box .dt-page-jump.ui.form input[type="number"] {\n  width: 4em;\n}' in CSS

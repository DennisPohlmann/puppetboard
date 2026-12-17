"""Table search, buttons and box toggles move into the header of their box (static/js/utils.js toolsIntoHeader), run in Node."""
import json
import shutil
import subprocess  # nosec B404
from pathlib import Path

import pytest

UTILS = Path(__file__).parent.parent / 'puppetboard' / 'static' / 'js' / 'utils.js'
CSS = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css' / 'puppetboard.css').read_text()
NODE = shutil.which('node')

SCRIPT = """
const vm = require('vm');
// a tiny DOM: elements know their tag, classes and children; selectors are the few utils.js asks for
class El {
  constructor(tag, cls, text) { this.tag = tag; this.classes = new Set((cls || '').split(' ').filter(Boolean));
    this.childNodes = []; this.parent = null; this.text = text;
    this.classList = {add: c => this.classes.add(c)}; }
  set className(c) { this.classes = new Set(c.split(' ')); }
  append(...nodes) { for (const n of nodes) { if (n.parent) n.parent.childNodes.splice(n.parent.childNodes.indexOf(n), 1);
    n.parent = this; this.childNodes.push(n); } }
  matches(sel) { return sel === 'section.panel' ? this.tag === 'section' && this.classes.has('panel')
    : (!/^[a-z]+\\./.test(sel) || sel.startsWith(this.tag + '.')) && this.classes.has(sel.replace(/^.*\\./, '')); }
  closest(sel) { for (let e = this; e; e = e.parent) if (e.matches(sel)) return e; return null; }
  querySelector(sel) {
    const direct = sel.startsWith(':scope > ');
    sel = sel.replace(':scope > ', '');
    for (const c of this.childNodes) { if (c.matches && c.matches(sel)) return c;
      const d = !direct && c.querySelector && c.querySelector(sel); if (d) return d; }
    return null; }
  querySelectorAll(sel) {
    const direct = sel.startsWith(':scope > ');
    const sels = sel.replace(':scope > ', '').split(', ');
    const found = [];
    const walk = e => { for (const c of e.childNodes) { if (c.matches && sels.some(x => c.matches(x))) found.push(c);
      if (!direct && c.childNodes) walk(c); } };
    walk(this);
    return found; }
  shape() { return this.text !== undefined ? this.text
    : {[this.tag + '.' + [...this.classes].join('.')]: this.childNodes.map(c => c.shape())}; }
}
const handlers = {};
const styled = [];
const $ = target => ({on(name, fn) { handlers[name] = fn; }, ready() {},
  // styleMovedTools: notes what it styles in which bar
  find(sel) { const found = {addClass: () => found};
    for (const name of ['dropdown', 'removeClass', 'wrap'])
      found[name] = () => { styled.push([Object.keys(target.shape())[0], sel, name]); return found; };
    return found; }});
$.fn = {};
const document = {createElement: tag => new El(tag)};
const ctx = vm.createContext({$, jQuery: $, document, Date, String, Number, Math, isNaN, URL, URLSearchParams});
vm.runInContext(require('fs').readFileSync(process.argv[1], 'utf8'), ctx);

function box(withSearch, withTools) {
  const section = new El('section', 'ui segment panel');
  const header = new El('h1', 'panel-header');
  header.append(new El('#text', '', 'Facts'), new El('small', 'note'));
  const container = new El('div', 'dt-container');
  const row = new El('div', 'dt-layout-row');
  if (withTools) row.append(new El('div', 'ui buttons dt-buttons'));
  if (withSearch) { const search = new El('div', 'dt-search'); search.append(new El('input', 'dt-search')); row.append(search); }
  const table = new El('table', 'dataTable');
  container.append(row, table);
  section.append(header);
  if (withTools) section.append(new El('div', 'header-tool'));
  section.append(container);
  return {section, table};
}

const tools = box(true, true);
handlers['preInit.dt']({target: tools.table});
const moved = box(true);
handlers['preInit.dt']({target: moved.table});
handlers['preInit.dt']({target: moved.table});   // a second init does not move anything twice
const none = box(false);
handlers['preInit.dt']({target: none.table});
const loose = new El('div', 'dt-container');
const looseTable = new El('table');
loose.append(new El('div', 'dt-search'), looseTable);
handlers['preInit.dt']({target: looseTable});
// /reports: the table sits below the Filter box; its page size goes into that box's header
const filter = new El('section', 'ui segment panel');
const fheader = new El('h1', 'panel-header');
fheader.append(new El('#text', '', 'Filter'));
filter.append(fheader);
const reports = new El('div', 'dt-container');
const lrow = new El('div', 'dt-layout-row');
lrow.append(new El('div', 'dt-length'), new El('div', 'dt-search'));
reports.append(lrow);
ctx.toolsIntoHeader(reports, filter, 'div.dt-length, div.dt-search');
console.log(JSON.stringify({styled, filter: filter.shape(), reports: reports.shape(), tools: tools.section.shape(), moved: moved.section.shape(), none: none.section.shape(), loose: loose.shape()}));
"""


@pytest.fixture(scope='module')
def out():
    if NODE is None:
        pytest.skip('node not installed')
    res = subprocess.run([NODE, '-e', SCRIPT, str(UTILS)],  # nosec B603
                         capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_search_moves_into_the_box_header(out):
    header, container = out['moved']['section.ui.segment.panel']
    assert header == {'h1.panel-header': [
        {'span.panel-title': ['Facts', {'small.note': []}]},
        # the input has the class dt-search too and stays inside its div
        {'span.panel-tools': [{'div.dt-search': [{'input.dt-search': []}]}]},
    ]}
    # the controls row the search came from is left empty (CSS hides it)
    assert container['div.dt-container'][0] == {'div.dt-layout-row': []}


def test_toggle_and_buttons_join_the_search_in_the_header(out):
    header, container = out['tools']['section.ui.segment.panel']
    assert header['h1.panel-header'][1] == {'span.panel-tools': [
        {'div.header-tool': []}, {'div.ui.buttons.dt-buttons': []}, {'div.dt-search': [{'input.dt-search': []}]}]}
    assert container == {'div.dt-container': [{'div.dt-layout-row': []}, {'table.dataTable': []}]}


def test_header_without_search_stays_as_it_is(out):
    header = out['none']['section.ui.segment.panel'][0]
    assert header == {'h1.panel-header': ['Facts', {'small.note': []}]}


def test_table_outside_a_box_keeps_its_search(out):
    assert out['loose'] == {'div.dt-container': [{'div.dt-search': []}, {'table.': []}]}


def test_box_header_css():
    header = CSS.split('\n.ui.segment.panel > .panel-header {\n')[1].split('\n}\n')[0]
    assert 'font-size: 1.4rem;' in header
    # the header band stands off from the content
    assert 'background: var(--color-panel-header);' in header
    # a stronger tint than the other fills, in light and in dark mode
    assert '  --color-panel-header: #76768038;' in CSS and '  --color-panel-header:     #7676805c;' in CSS
    with_search = CSS.split('\n.ui.segment.panel > .panel-header:has(> .panel-tools) {\n')[1].split('\n}\n')[0]
    assert 'display: flex;' in with_search and 'justify-content: space-between;' in with_search
    # the moved input keeps the dark theme colours it had in the table controls
    assert '[data-theme="dark"] .panel-tools input,' in CSS


def test_one_gap_between_boxes_and_under_the_header():
    # a DataTables table starts under the header like a plain table, without DataTables' 0.75em row margin
    dt = CSS.split('\n.ui.segment.panel .dt-container div.dt-layout-row.dt-layout-table {\n')[1].split('\n}\n')[0]
    assert dt.strip() == 'margin: 0;'
    # node page grid: across and down the boxes keep the one --gap, as on the overview
    grid = CSS.split('\n.ui.stackable.grid:has(section.panel) {\n')[1].split('\n}\n')[0]
    assert 'margin: 0 calc(var(--gap) / -2);' in grid
    column = CSS.split('\n.ui.stackable.grid:has(section.panel) > .row > .column {\n')[1].split('\n}\n')[0]
    assert 'padding: 0 calc(var(--gap) / 2) !important;' in column
    row = CSS.split('\n.ui.stackable.grid:has(section.panel) > .row {\n')[1].split('\n}\n')[0]
    assert 'padding: 0 !important;' in row


def test_one_column_header_height_in_every_box():
    th = CSS.split('\n.ui.segment.panel .ui.table > thead > tr > th {\n')[1].split('\n}\n')[0]
    assert 'padding-top: 0.8em !important;' in th and 'padding-bottom: 0.8em !important;' in th


def test_reports_page_size_goes_into_the_filter_box_header(out):
    assert out['filter'] == {'section.ui.segment.panel': [{'h1.panel-header': [
        {'span.panel-title': ['Filter']}, {'span.panel-tools': [{'div.dt-length': []}, {'div.dt-search': []}]}]}]}
    assert out['reports'] == {'div.dt-container': [{'div.dt-layout-row': []}]}
    src = (Path(__file__).parent.parent / 'puppetboard' / 'templates' / 'reports.html').read_text()
    assert "$(document).on('preInit.dt'" in src
    assert "styleMovedTools(toolsIntoHeader(e.target.closest('.dt-container'), document.querySelector('.report-filters'), 'div.dt-length, div.dt-search'))" in src
    assert 'min-width: 0;' in CSS.split('\n.panel-tools .dt-length .ui.selection.dropdown {\n')[1].split('\n}\n')[0]


def test_controls_move_before_the_first_load_and_keep_the_fomantic_look(out):
    # moved on preInit (before the ajax load), so DataTables' own styling on init no longer reaches them
    assert '$(document).on("preInit.dt"' in UTILS.read_text() and '$(document).on("init.dt"' not in UTILS.read_text()
    assert ['span.panel-tools', 'div.dt-length select', 'dropdown'] in out['styled']
    assert ['span.panel-tools', 'div.dt-search.ui.input', 'removeClass'] in out['styled']
    assert ['span.panel-tools', 'div.dt-search input', 'wrap'] in out['styled']

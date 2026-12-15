"""Table paging in the URL and the page jump box (static/js/utils.js), run in Node."""
import json
import shutil
import subprocess  # nosec B404
from pathlib import Path

import pytest

UTILS = Path(__file__).parent.parent / 'puppetboard' / 'static' / 'js' / 'utils.js'
NODE = shutil.which('node')

SCRIPT = """
const vm = require('vm');
const $ = () => ({on() {}, ready() {}});
$.fn = {};
const listeners = {};
const location = {href: 'https://pb.example/reports?page=3#top', search: '?page=3'};
const calls = [];
const history = {
  replaceState(s, t, href) { calls.push(['replace', href]); location.href = href; location.search = new URL(href).search; },
  pushState(s, t, href) { calls.push(['push', href]); location.href = href; location.search = new URL(href).search; },
};
const window = {addEventListener(name, fn) { listeners[name] = fn; }};
const DataTable = {Api: function (settings) { return settings; }};
const document = {createElement: tag => ({tag})};
const ctx = vm.createContext({$, jQuery: $, document, DataTable, Date, String, Number, Math, isNaN,
                              URL, URLSearchParams, location, history, window});
vm.runInContext(require('fs').readFileSync(process.argv[1], 'utf8'), ctx);

// a DataTable with 371 pages that remembers what it was told
function fakeTable(paging) {
  const t = {state: {page: 2, length: 100, pages: 371}, drawn: [], handlers: {},
    init: () => ({paging}), s: {}, settings: () => [t.s],
    on(name, fn) { t.handlers[name] = fn; },
    draw(how) { t.drawn.push(how); t.handlers['draw.dt'](); return t; }};
  t.page = n => { t.state.page = n === 'last' ? t.state.pages - 1 : n; return t; };
  t.page.info = () => ({page: t.state.page, length: t.state.length, pages: t.state.pages});
  t.page.len = n => { t.state.length = n; t.state.pages = Math.ceil(37100 / n); return t; };
  return t;
}

const lengths = [10, 20, 50, 100, 500];
const from = s => ctx.tablePageFromUrl(s, lengths, 100);
const url = (p, l) => ctx.tablePageUrl('https://pb.example/reports?x=1#facts', p, l, 100);

const t = fakeTable(undefined);
ctx.tableUrlSync(t, lengths, 100);
t.handlers['draw.dt']();               // first draw, page 3 from the URL: nothing to change
t.page(9).draw('page');                // page 10
t.page.len(50); t.page(0).draw();      // other length, back to page 1
location.href = 'https://pb.example/reports?page=10'; location.search = '?page=10';
listeners.popstate();                  // Back
const back = Object.assign({}, t.state);
t.page(500); t.handlers['draw.dt']();  // past the end
const past = Object.assign({}, t.state);

// a length fitted to the page counts as the default: not in the URL, a picked 100 is
const before = calls.length;
location.href = 'https://pb.example/node/a'; location.search = '';
const fitted = fakeTable(undefined);
ctx.tableUrlSync(fitted, lengths, 100);
fitted.s.fitLength = 8;
fitted.page.len(8); fitted.page(0).draw('page');
fitted.page.len(100); fitted.page(0).draw();
const fittedCalls = calls.splice(before);

const off = fakeTable(false);
ctx.tableUrlSync(off, lengths, 100);

console.log(JSON.stringify({
  plain: from(''), page: from('?page=371'), both: from('?page=2&length=50'),
  bad: [from('?page=0'), from('?page=-3'), from('?page=abc'), from('?page=2.5'), from('?length=7'), from('?length=-1')],
  urls: [url(0, 100), url(370, 100), url(1, 50)],
  keeps: ctx.tablePageUrl('https://pb.example/reports?page=4&length=50&q=a', 0, 100, 100),
  jump: ['250', '1', '0', '-4', '99999', '12.6', '', 'abc'].map(v => ctx.tableJumpTarget(v, 371)),
  jumpNoPages: ctx.tableJumpTarget('5', 0),
  calls, back, past, pastDrawn: t.drawn.slice(-1)[0], offHandlers: Object.keys(off.handlers),
  jumpOff: ctx.tablePageJump(fakeTable(false)),
  fittedCalls,
  // shown, row height, gap to the box beside it, all rows, page length
  fit: [[10, 36, -44, 401, 10], [10, 36, 0, 401, 10], [10, 36, 80, 401, 10], [8, 36, 20, 401, 8],
        [3, 36, 500, 3, 10], [10, 36, -900, 401, 10], [10, 36, 900, 12, 10]].map(a => ctx.tableFitLength(...a)),
}));
"""


@pytest.fixture(scope='module')
def out():
    if NODE is None:
        pytest.skip('node not installed')
    res = subprocess.run([NODE, '-e', SCRIPT, str(UTILS)],  # nosec B603
                         capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_page_and_length_from_the_url(out):
    assert out['plain'] == {'page': 0, 'length': 100}
    assert out['page'] == {'page': 370, 'length': 100}
    assert out['both'] == {'page': 1, 'length': 50}
    # nonsense falls back to page 1 and the default length, never to an unlisted length
    assert out['bad'] == [{'page': 0, 'length': 100}] * 6


def test_url_for_a_page_keeps_other_parameters(out):
    assert out['urls'] == [
        'https://pb.example/reports?x=1#facts',
        'https://pb.example/reports?x=1&page=371#facts',
        'https://pb.example/reports?x=1&page=2&length=50#facts',
    ]
    assert out['keeps'] == 'https://pb.example/reports?q=a'


def test_page_changes_are_history_entries(out):
    assert out['calls'] == [
        # the first draw only replaces (here nothing changed, so no call), later pages push
        ['push', 'https://pb.example/reports?page=10#top'],
        ['push', 'https://pb.example/reports?length=50#top'],
        # the page past the end is corrected in place
        ['replace', 'https://pb.example/reports?page=371'],
    ]


def test_back_restores_page_and_length(out):
    assert out['back'] == {'page': 9, 'length': 100, 'pages': 371}


def test_page_past_the_end_goes_to_the_last_page(out):
    assert out['past']['page'] == 370
    assert out['pastDrawn'] == 'page'


def test_tables_without_paging_leave_the_url_alone(out):
    assert out['offHandlers'] == []


def test_jump_box_page_stays_within_the_table(out):
    # pages from 0; too small goes to the first, too large to the last, nonsense to the first
    assert out['jump'] == [249, 0, 0, 0, 370, 12, 0, 0]
    assert out['jumpNoPages'] == 0


def test_jump_box_of_a_table_without_paging_is_an_empty_node(out):
    # null in the DataTables layout broke the facts table of the node page (paging off)
    assert out['jumpOff'] == {'tag': 'span'}


def test_fitted_length_stays_out_of_the_url(out):
    # the node page fits 8 reports: no ?length=8 (no history entry), a picked 100 gets one
    assert out['fittedCalls'] == [['push', 'https://pb.example/node/a?length=100']]


def test_fit_length_to_the_box_beside(out):
    assert out['fit'] == [
        8,   # 44 px too long: two rows fewer
        10,  # ends level: as it is
        12,  # room for two more rows
        8,   # less than a row left: as it is
        10,  # all 3 reports shown and room left: the length stays
        1,   # far too long: at least one row
        12,  # lots of room: no more than there are reports
    ]

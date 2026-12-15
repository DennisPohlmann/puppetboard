"""Loading feedback: skeleton rows, the ring in a clicked link, busy forms (utils.js, CSS, templates)."""
import json
import shutil
import subprocess  # nosec B404
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent / 'puppetboard'
UTILS = ROOT / 'static' / 'js' / 'utils.js'
CSS = (ROOT / 'static' / 'css' / 'puppetboard.css').read_text()
MACROS = (ROOT / 'templates' / '_macros.html').read_text()
MENU = (ROOT / 'templates' / '_menu.html').read_text()
NODE = shutil.which('node')

SCRIPT = """
const vm = require('vm');
const $ = () => ({on() {}, ready() {}});
$.fn = {};
const ctx = vm.createContext({$, jQuery: $, document: {}, URL});
vm.runInContext(require('fs').readFileSync(process.argv[1], 'utf8'), ctx);

const here = new URL('https://pb.example/reports?page=2');
const link = (href, attrs = {}) => { const u = new URL(href, here);
  return {origin: u.origin, pathname: u.pathname, search: u.search, hash: u.hash, target: attrs.target || '',
          getAttribute: () => href, hasAttribute: n => n in attrs}; };
const click = (more = {}) => Object.assign({button: 0, isDefaultPrevented: () => false}, more);
const go = (href, attrs, e) => ctx.navigatesHere(link(href, attrs), click(e), here);
console.log(JSON.stringify({
  rows: ctx.skeletonRows(2, 3),
  yes: [go('/node/a'), go('https://pb.example/'), go('?page=3'), go('/x', {target: '_self'})],
  no: [go('#top'), go(''), go('/reports?page=2#facts'), go('https://other.example/'), go('/x', {target: '_blank'}),
       go('/x', {download: ''}), go('/x', {}, {ctrlKey: true}), go('/x', {}, {metaKey: true}),
       go('/x', {}, {button: 1}), go('/x', {}, {isDefaultPrevented: () => true}), go('javascript:void(0)')],
}));
"""


@pytest.fixture(scope='module')
def out():
    if NODE is None:
        pytest.skip('node not installed')
    res = subprocess.run([NODE, '-e', SCRIPT, str(UTILS)],  # nosec B603
                         capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_skeleton_rows_have_one_bar_per_cell(out):
    row = '<tr class="skeleton" aria-hidden="true">' + '<td><span class="skel-line"></span></td>' * 3 + '</tr>'
    assert out['rows'] == row * 2


def test_ring_only_when_the_click_loads_a_page_here(out):
    assert out['yes'] == [True] * 4
    assert out['no'] == [False] * 11


def block(selector):
    return CSS.split('\n' + selector + ' {\n')[1].split('\n}\n')[0]


def test_skeleton_css():
    line = block('.skeleton .skel-line')
    for rule in ('height: 11px;', 'margin: 9px 0;', 'border-radius: 3px;',
                 'background: color-mix(in srgb, var(--color-text) 12%, transparent);'):
        assert rule in line
    assert '@keyframes skel-breathe { to { opacity: 0.45; } }' in CSS
    assert 'animation: skel-breathe 1.4s ease-in-out infinite alternate;' in CSS
    ring = block('.link-pending')
    assert 'width: 0.8em;' in ring and 'animation: pending-spin 0.7s linear infinite;' in ring
    assert 'border-top-color: var(--color-text);' in ring
    busy = block('.ui.dropdown[aria-busy="true"]')
    assert 'opacity: 0.55;' in busy and 'cursor: progress;' in busy
    # no motion when the system asks for less
    reduced = CSS.split('@media (prefers-reduced-motion: reduce) {\n  .skeleton,')[1]
    assert 'animation: none;' in reduced.split('}')[0]


def test_tables_show_skeleton_rows_not_the_processing_box():
    assert '"processing": false,' in MACROS
    assert "on('preXhr.dt'" in MACROS and 'skeletonRows(' in MACROS
    # the old Fomantic spinner on the environment menu is gone
    assert "addClass('loading')" not in MENU and "attr('aria-busy', 'true')" in MENU
    assert '.select-environment.loading' not in CSS
    # the fact tree shows the same ring while it loads children
    assert '⏳' not in (ROOT / 'templates' / 'facts.html').read_text()


def test_busy_never_outlasts_ten_seconds():
    assert 'const PENDING_MAX_MS = 10000' in UTILS.read_text()

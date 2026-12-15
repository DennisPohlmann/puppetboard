"""A filter field and the controls next to it have one height (/nodes, /reports filter box, box headers)."""
from pathlib import Path

TEMPLATES = Path(__file__).parent.parent / 'puppetboard' / 'templates'
CSS = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css' / 'puppetboard.css').read_text()


def _rule(selector):
    return CSS.split('\n' + selector + ' {\n')[1].split('\n}\n')[0]


def test_nodes_filter_field_and_status_menu_share_one_row():
    src = (TEMPLATES / 'nodes.html').read_text()
    bar = src.split('<div class="filter-bar">')[1].split('<table')[0]
    assert 'id="main-table-search"' in bar and 'Filter By Status' in bar
    # no grid columns any more: the narrow column wrapped the menu text onto two lines
    assert 'wide column' not in bar and 'large' not in bar
    assert 'align-items: stretch;' in _rule('.filter-bar')
    menu = _rule('.filter-bar > .ui.dropdown.button')
    assert 'white-space: nowrap;' in menu and 'align-items: center;' in menu
    # the field may shrink, so on phones the menu stays in the same row instead of a shorter one below
    assert 'min-width: 0;' in _rule('.filter-bar > .ui.input > input')


def test_buttons_stretch_to_the_field_next_to_them():
    assert 'align-self: stretch;' in _rule('.report-filters .filter-controls > .ui.button')
    assert 'align-self: stretch;' in _rule('.panel-tools > .dt-buttons')

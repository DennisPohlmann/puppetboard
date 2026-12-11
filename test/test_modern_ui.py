"""The modern look: system font, grouped surfaces, material top bar, tinted status pills."""
from pathlib import Path

from bs4 import BeautifulSoup

STATIC = Path(__file__).parent.parent / 'puppetboard' / 'static'


def _css(name='puppetboard.css'):
    return (STATIC / 'css' / name).read_text()


def _rule(css, selector):
    """Body of the first rule that starts with this exact selector line."""
    return css.split('\n' + selector + ' {\n')[1].split('\n}\n')[0]


def test_system_font_with_lato_fallback():
    css = _css()
    stack = '--font-ui: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", Lato,'
    assert stack in css
    # icons and code keep their own fonts
    assert 'body :not(i, .icon, pre, pre *, code, code *, kbd, samp, textarea, .code) {' in css


def test_grouped_surface_colours():
    css = _css()
    light = css.split(':root {')[1].split('\n}\n')[0]
    dark = css.split('[data-theme="dark"] {')[1].split('\n}\n')[0]
    assert '--color-bg: #F2F2F7;' in light and '--color-surface: #ffffff;' in light
    assert '--color-border: #3c3c434a;' in light
    assert '--color-bg:               #000000;' in dark
    assert '--color-surface:          #1C1C1E;' in dark
    assert '--color-border:           #54545899;' in dark
    # the status colours stay what they were
    for colour in ('--color-failed: #AA4643;', '--color-changed: #4572A7;',
                   '--color-unchanged: #89A54E;', '--color-unreported: #3D96AE;',
                   '--color-noop: #DB843D;'):
        assert colour in light


def test_top_bar_is_a_material_not_a_coloured_band(client, mock_puppetdb_environments,
                                                   mock_puppetdb_default_nodes):
    soup = BeautifulSoup(client.get('/nodes').data, 'html.parser')
    menu = soup.find(id='main-menu')
    assert 'inverted' not in menu['class'] and 'darkblue' not in menu['class']
    # the Vox Pupuli puppet stays the logo
    logo = menu.select_one('.title.item img')
    assert logo['src'] == '/static/favicon.svg' and logo['alt'] == ''
    rule = _rule(_css(), '#main-menu')
    assert 'position: sticky;' in rule
    assert 'backdrop-filter: saturate(180%) blur(20px);' in rule
    assert 'background: color-mix(in srgb, var(--color-surface) 78%, transparent);' in rule
    assert 'background: var(--color-fill);' in _rule(_css(), '#main-menu > a.active.item')
    # environment pill with a green dot
    assert 'background: #34C759;' in _rule(
        _css(), '#main-menu .ui.select-environment.selection.dropdown > .text::before')


def test_status_pills_are_tinted_capsules():
    css = _css()
    pill = _rule(css, '.status-row > .ui.label,\n.ui.label.status')
    assert 'border-radius: 999px;' in pill
    assert 'background-color: color-mix(in srgb, var(--c) 16%, transparent) !important;' in pill
    assert 'color: color-mix(in srgb, var(--c) 72%, #000) !important;' in pill
    dark = _rule(css, '[data-theme="dark"] .status-row > .ui.label,\n[data-theme="dark"] .ui.label.status')
    assert 'color: color-mix(in srgb, var(--c) 70%, #fff) !important;' in dark
    assert '.ui.label.failed, .ui.label.failure, .ui.label.events.failure { --c: var(--color-failed); }' in css


def test_cards_and_chart_switches():
    css = _css()
    card = _rule(css, '.ui.segment,\n.ui.message,\n.ui.cards > .card,\n.ui.card')
    assert 'border-radius: 12px;' in card and 'box-shadow: none;' in card
    seg = _rule(css, '.ui.buttons.daily-reports-chart-range-toggle,\n.ui.buttons.daily-reports-chart-mode-toggle')
    assert 'background: var(--color-fill);' in seg
    # no shine anywhere
    assert 'linear-gradient' not in css.split('/* ===== Modern look')[1]

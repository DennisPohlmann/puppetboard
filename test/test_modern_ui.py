"""The modern look: system font, grouped surfaces, material top bar, solid status pills."""
import json
import re
import shutil
import subprocess  # nosec B404
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

STATIC = Path(__file__).parent.parent / 'puppetboard' / 'static'


def _css(name='puppetboard.css'):
    return (STATIC / 'css' / name).read_text()


def _rule(css, selector):
    """Body of the first rule that starts with this exact selector line."""
    return css.split('\n' + selector + ' {\n')[1].split('\n}\n')[0]


def test_system_font_with_lato_fallback():
    css = _css()
    stack = '--font-ui: -apple-system, BlinkMacSystemFont, "Segoe UI", "SF Pro Text", "Helvetica Neue", Lato,'
    assert stack in css
    # the platform's own text rendering (ClearType, subpixel), not Fomantic's grey antialiasing
    body = _rule(css, 'body')
    assert '-webkit-font-smoothing: auto;' in body and '-moz-osx-font-smoothing: auto;' in body
    # icons and code keep their own fonts
    assert ('body :not(i, .icon, pre, pre *, code, code *, kbd, samp, textarea, .code, '
            '.error_message, .error_message *) {') in css
    # error messages on /failures stay monospace
    assert 'td.error_message,\ntd.code {\n  font-family: "Cousine", monospace;' in css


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
    # logo and name lead to the overview of the current environment
    title = menu.select_one('a.title.item')
    assert title['href'] == '/' and title.img is logo
    rule = _rule(_css(), '#main-menu')
    assert 'position: sticky;' in rule
    assert 'backdrop-filter: saturate(180%) blur(20px);' in rule
    assert 'background: color-mix(in srgb, var(--color-surface) 78%, transparent);' in rule
    assert 'background: var(--color-fill);' in _rule(_css(), '#main-menu > a.active.item')
    # environment pill with a green dot
    assert 'background: #34C759;' in _rule(
        _css(), '#main-menu .ui.select-environment.selection.dropdown > .text::before')


def test_status_pills_are_solid_capsules():
    """Pills and non-zero counts keep the solid status colours from before the modern look."""
    css = _css()
    pill = _rule(css, '.status-row > .ui.label,\n.ui.label.status')
    assert 'border-radius: var(--radius);' in pill
    assert 'background' not in pill and 'color:' not in pill
    assert 'color-mix(in srgb, var(--c)' not in css
    for selector, colour in [
        ('.ui.label.failed, .ui.label.failure, .ui.label.events.failure', 'failed'),
        ('.ui.label.changed, .ui.label.success, .ui.label.events.success', 'changed'),
        ('.ui.label.unreported', 'unreported'),
        ('.ui.label.noop, .ui.label.events.noop', 'noop'),
        ('.ui.label.unchanged', 'unchanged'),
    ]:
        assert f'background-color: var(--color-{colour});' in _rule(css, selector)
    assert 'color: #fff;' in css.split('[data-theme="dark"] .ui.label.skipped {\n')[1].split('}')[0]


def test_cards_and_chart_switches():
    css = _css()
    card = _rule(css, '.ui.segment,\n.ui.message,\n.ui.cards > .card,\n.ui.card')
    assert 'border-radius: var(--radius);' in card and 'box-shadow: var(--shadow-box);' in card
    # a barely visible shadow, a little more under the pointer; cards rise only without reduced motion
    assert '--shadow-box: 0 1px 3px rgba(0, 0, 0, 0.12)' in _rule(css, ':root')
    assert 'box-shadow: var(--shadow-box-hover);' in css
    lift = css.split('@media (prefers-reduced-motion: no-preference) {\n  .ui.segment.chart-card:hover')[1]
    assert lift.split('}')[0].strip().endswith('transform: translateY(-1px);')
    seg = _rule(css, '.ui.buttons.daily-reports-chart-range-toggle,\n.ui.buttons.daily-reports-chart-mode-toggle')
    assert 'background: var(--color-fill);' in seg
    # no shine anywhere
    assert 'linear-gradient' not in css.split('/* ===== Modern look')[1]


JS = STATIC / 'js'


def test_overview_number_bar_wraps_on_smaller_screens():
    css = _css()
    assert 'grid-template-columns: repeat(8, minmax(0, 1fr));' in _rule(css, '.ui.segment.number-bar')
    small = css.split('@media only screen and (max-width: 1199px) {\n  .ui.segment.number-bar {')[1]
    assert small.startswith('\n    grid-template-columns: repeat(4, minmax(0, 1fr));')
    phone = css.split('@media only screen and (max-width: 767px) {\n  .ui.segment.number-bar {')[1]
    assert phone.startswith('\n    grid-template-columns: repeat(2, minmax(0, 1fr));')
    assert '.number-bar > .failed { --status: var(--color-failed); }' in css
    # a status stripe on top; a zero count steps back
    assert 'background: var(--status);' in _rule(css, '.number-bar > a.number::before')
    assert 'color: var(--color-text-muted);' in _rule(css, '.number-bar > a.number.zero b')


def test_corners_are_square_ish():
    # "wieder eckiger": one small radius everywhere, no pills, no rounded chart bars
    css = _css()
    assert '  --radius: 4px;' in _rule(css, ':root')
    radii = re.findall(r'border-(?:\w+-)*radius: ([^;]+);', css)
    assert set(radii) <= {'var(--radius)', 'var(--radius) !important', '0 0 var(--radius) var(--radius) !important',
                          'var(--radius) var(--radius) 0 0',
                          '0 !important', '50%', '3px'}, radii
    assert 'radius' not in (JS / 'dailychart.js').read_text()


def test_charts_square_bars_and_quiet_grid():
    daily = (JS / 'dailychart.js').read_text()
    assert 'y: {show: true},' in daily
    runtimes = (JS / 'runtimes.js').read_text()
    # three lines per chart on a log axis; each line's colour fills down to the next line, min down to the axis
    assert 'types: {maxFloor: "area-line-range", avgFloor: "area-line-range", maxBand: "area-line-range", avgBand: "area-line-range", max: "line", avg: "line", min: "area"},' in runtimes
    assert 'colors: {maxFloor: colors.max, avgFloor: colors.avg, maxBand: colors.max, avgBand: colors.avg, max: colors.max, avg: colors.avg, min: colors.min},' in runtimes
    # the tooltip lists only Max, Average and Min, not the bands
    assert 'getTooltipContent(d.filter(function (row) { return !/(Band|Floor)$/.test(row.id) }), title, value, color)' in runtimes
    assert 'type: "log",' in runtimes and 'tick: {values: ticks},' in runtimes
    assert 'grid: {y: {show: true}},' in runtimes
    # round grid values under the bars, and bars the grid shows through
    assert 'values: ticks,' in daily and 'format: shortCount,' in daily
    assert 'stroke: none !important;' in _rule(_css(), '#dailyReportsChart .bb-bar')
    assert '$(element).prev(".run-times-latest").text(latestRunTimes(rows, metric));' in runtimes
    assert 'stroke-dasharray: none;' in _rule(_css(), '.bb-grid line')


def test_motion_css_and_reduced_motion():
    css = _css()
    segment = css.split('/* motion:')[1]
    assert 'animation: pb-rise 300ms var(--ease-out) backwards;' in segment
    # the last card is in place after 0.54 s instead of 1.3 s
    assert 'animation-delay: calc(min(var(--i, 0), 6) * 40ms);' in segment
    assert 'from { opacity: 0; transform: translateY(8px); }' in segment
    assert 'animation: pb-pop 250ms var(--ease-out) backwards;' in segment
    assert 'animation-delay: calc(var(--i, 0) * 12ms + 100ms);' in segment
    # grows from half its height, never out of nothing and without a bounce
    assert 'from { opacity: 0; transform: scaleY(0.5); }' in segment
    assert 'cubic-bezier(0.3, 1.4' not in segment
    reduced = css.split('@media (prefers-reduced-motion: reduce) {')[1].split('\n}\n')[0]
    assert 'animation: none !important;' in reduced and 'transition: none !important;' in reduced
    assert 'animation: pb-fade 200ms ease backwards !important;' in reduced.split('.ui.segment {')[1]
    assert css.split('@keyframes pb-fade {')[1].startswith('\n  from { opacity: 0; }\n}')
    for name in ('dailychart.js', 'runtimes.js'):
        assert 'transition: {duration: chartDuration()},' in (JS / name).read_text()
    utils = (JS / 'utils.js').read_text()
    assert '$("[data-count]").countUp()' in utils
    # a monitoring number is readable after half a second
    assert 'const k = (now - start) / 500' in utils
    assert '$(".ui.segment").each(function (i) { this.style.setProperty("--i", i) })' in utils


MOTION = """
const vm = require('vm');
const $ = () => ({ready() {}, on() {}});
$.fn = {};
const run = reduce => {
  const ctx = vm.createContext({$, jQuery: $, document: {}, Date, String, isNaN, Math, Number,
                                matchMedia: q => ({matches: reduce && q === '(prefers-reduced-motion: reduce)'})});
  vm.runInContext(require('fs').readFileSync(process.argv[1], 'utf8'), ctx);
  return ctx;
};
const on = run(false), off = run(true);
console.log(JSON.stringify({
  duration: [on.chartDuration(), off.chartDuration()],
  scroll: [on.scrollBehavior(), off.scrollBehavior()],
  values: [0, 0.25, 0.5, 1, 2, -1].map(k => on.countValue(433, k)),
}));
"""


@pytest.mark.skipif(shutil.which('node') is None, reason='node not installed')
def test_chart_duration_and_count_up_values():
    res = subprocess.run([shutil.which('node'), '-e', MOTION, str(JS / 'utils.js')],  # nosec B603
                         capture_output=True, text=True, check=True)
    assert json.loads(res.stdout) == {
        # billboard draws in 400 ms, at once with reduced motion
        'duration': [400, 0],
        # back to top scrolls smoothly, jumps with reduced motion
        'scroll': ['smooth', 'auto'],
        # ease-out: fast start, ends exactly on the value, never past it
        'values': [0, 250, 379, 433, 433, 0],
    }


def test_scroll_button_animates_only_what_changes():
    css = _css()
    assert '--ease-out: cubic-bezier(0.23, 1, 0.32, 1);' in css.split(':root {')[1].split('\n}\n')[0]
    rule = _rule(css, '#scroll-btn-top')
    assert 'transition: opacity 200ms var(--ease-out), visibility 200ms, background-color 150ms ease, ' \
        'transform 160ms var(--ease-out);' in rule
    assert 'all' not in rule.split('transition:')[1]
    press = css.split('@media (prefers-reduced-motion: no-preference) {\n  #scroll-btn-top:active {')[1]
    assert press.startswith('\n    transform: scale(0.97);')
    js = (JS / 'scroll.top.js').read_text()
    assert 'window.scrollTo({ top: 0, behavior: scrollBehavior() });' in js
    assert '.animate(' not in js


def test_buttons_give_way_when_pressed():
    css = _css()
    assert 'transform 160ms var(--ease-out);' in _rule(css, '.ui.button')
    assert 'transition: opacity 0.2s ease, transform 160ms var(--ease-out);' in _rule(css, '#theme-toggle')
    press = css.split('@media (prefers-reduced-motion: no-preference) {\n  .ui.button:active,\n  #theme-toggle:active {')[1]
    assert press.startswith('\n    transform: scale(0.97);')


def test_phone_node_list_status_label_keeps_its_width():
    css = _css()
    phone = css.split('  .node-list > tbody > tr {\n')[1].split('\n  }\n')[0]
    # the status column is never narrower than its label, so the label cannot cover the dates
    assert 'grid-template-columns: minmax(min-content, 1fr) auto auto;' in phone
    label = css.split('  .node-list .status-row > .ui.label.status {\n')[1].split('\n  }\n')[0]
    assert 'padding-left: 0.4em;' in label and 'padding-right: 0.4em;' in label
    narrow = css.split('@media only screen and (max-width: 380px) {\n')[1].split('\n}\n')[0]
    assert '.node-list > tbody > tr > td:nth-child(n+3) {\n    white-space: normal;' in narrow


def test_daily_chart_short_day_labels_where_full_dates_do_not_fit():
    daily = (JS / 'dailychart.js').read_text()
    # MM-DD on one line on phones, so the dates do not run into the legend
    assert 'return $("#dailyReportsChartContainer").width() < days * 80 ? label.slice(5) : label;' in daily
    assert 'multiline: false,' in daily
    assert 'multiline: range !== "today",' not in daily


def test_page_jump_sits_next_to_the_pager_and_clear_of_the_scroll_button():
    css = _css()
    cell = _rule(css, '.dt-container .dt-layout-end:has(> .dt-page-jump)')
    assert 'display: flex;' in cell and 'flex-wrap: wrap;' in cell
    assert 'display: inline-flex;' in _rule(css, '.dt-page-jump.ui.form')
    phone = css.split('@media only screen and (max-width: 767px) {\n  /* centred; room below')[1].split('\n}\n')[0]
    assert 'justify-content: center;' in phone
    # the scroll-to-top button sits 85 px + 48 px above the bottom
    assert 'padding-bottom: 4rem;' in phone
    # 16 px keeps iOS from zooming into the field
    assert 'font-size: 16px;' in phone


def test_logo_is_sharp_with_an_outline():
    # the pixel fox at its own 37 px, outlined so its white face shows on a light bar
    css = _css()
    logo = _rule(css, '#main-menu > .title.item img')
    assert 'width: 37px;' in logo and 'height: 37px;' in logo
    assert logo.count('drop-shadow(') == 4
    assert '--outline: #8e8e93;' in _rule(css, '[data-theme="dark"] #main-menu > .title.item img')


def test_environment_list_is_a_tidy_card():
    # one thin line between the groups (All, favourites, the rest), none under every row
    css = _css()
    item = _rule(css, '.ui.select-environment.selection.dropdown .menu > .item')
    assert 'border: 0 !important;' in item
    assert 'border-top: 0.5px solid var(--color-border) !important;' in _rule(css, '.ui.select-environment.selection.dropdown .menu > .divider')
    # names start in one column, favourites wear an orange star
    assert 'width: 1.25em;' in _rule(css, '.ui.select-environment.selection.dropdown .menu > .item > i.icon')
    assert 'color: var(--color-noop);' in _rule(css, '.ui.select-environment.selection.dropdown .menu > .item > i.star.icon')


def test_environment_filter_hides_items_and_keeps_the_name_column():
    css = _css()
    # the rows are flex boxes; without this the filter marks items but still shows them
    hidden = '.ui.select-environment.selection.dropdown .menu > .item.filtered,\n' \
             '.ui.select-environment.selection.dropdown .menu > .divider:first-child {\n  display: none !important;'
    assert hidden in css
    # the trigger shows only the dot, which stays while typing, and the typed text sits where the name was
    assert 'display: none;' in _rule(css, '#main-menu .ui.select-environment.selection.dropdown > .text > i.icon')
    assert 'visibility: visible;' in _rule(css, '#main-menu .ui.select-environment.selection.dropdown > .text.filtered::before')
    search = _rule(css, '#main-menu .ui.select-environment.search.selection.dropdown > input.search')
    assert 'padding-left: inherit !important;' in search
    assert 'text-indent: 1em;' in search
    assert 'box-shadow: inset 0 0 0 2px var(--color-link) !important;' in _rule(
        css, '#main-menu .ui.select-environment.selection.dropdown.active')
    # while filtering no group lines are left over
    assert "hideDividers: true," in (STATIC.parent / 'templates' / '_menu.html').read_text()


def test_environment_list_opens_at_the_top():
    layout = (STATIC.parent / 'templates' / '_menu.html').read_text()
    # Fomantic scrolls to the current environment after onShow, so the reset waits a microtask
    assert "onShow() { var menu = $(this).find('.menu'); queueMicrotask(function() { menu.scrollTop(0); }); }," in layout


def test_breadcrumb_cuts_long_names():
    css = _css()
    assert 'content: "›";' in _rule(css, '.breadcrumb li + li::before')
    link = _rule(css, '.breadcrumb a,\n.breadcrumb span')
    assert 'text-overflow: ellipsis;' in link and 'max-width: 40ch;' in link
    # only detail pages: the list pages have the menu
    templates = Path(__file__).parent.parent / 'puppetboard' / 'templates'
    with_crumbs = sorted(p.name for p in templates.glob('*.html') if p.name != 'layout.html' and '{% block breadcrumb %}' in p.read_text())
    assert with_crumbs == ['catalog.html', 'catalog_compare.html', 'class.html', 'fact.html', 'metric.html',
                           'node.html', 'report.html', 'reports.html']


def test_facts_letter_groups_are_cards_in_dark_mode_too():
    # no page-coloured override: the groups keep the card surface like every other segment
    assert '.factlist .ui.segment' not in _css()
    assert 'box-shadow: 0 2px 6px rgba(0, 0, 0, 0.35);' in _rule(_css(), '.ui.ribbon.label')


def test_table_pager_is_a_segmented_control_hidden_with_one_page():
    css = _css()
    menu = _rule(css, '.dt-paging .ui.pagination.menu')
    assert 'background: var(--color-fill);' in menu and 'border: 0;' in menu
    assert 'background: var(--color-segment-active);' in _rule(
        css, '.dt-paging .ui.pagination.menu .dt-paging-button.item.active')
    # one look in both themes: no dark-only pager overrides left
    assert '[data-theme="dark"] .dt-paging' not in css and '[data-theme="dark"] .dt-container .dt-paging' not in css
    # a table with one page shows neither pager nor jump box
    assert '$(table.table().container()).find(".dt-paging").toggle(info.pages > 1)' in (JS / 'utils.js').read_text()


def test_fact_chart_is_a_donut_with_depth_and_readable_labels():
    from puppetboard import default_settings
    assert default_settings.GRAPH_TYPE == 'donut'
    fact = (Path(__file__).parent.parent / 'puppetboard' / 'templates' / 'fact.html').read_text()
    assert "type : '{{config.GRAPH_TYPE|default('donut')}}'," in fact
    assert "title: total.toLocaleString('en') + ' nodes'" in fact
    css = _css()
    assert 'filter: drop-shadow(0 4px 6px rgba(0, 0, 0, 0.25));' in _rule(css, '#factChart .bb-chart-arcs')
    assert 'fill: #fff !important;' in _rule(css, '#factChart .bb-chart-arc text')


def test_logo_link_has_no_hover_effect():
    rule = _rule(_css(), '#main-menu > .title.item:hover,\n#main-menu > .title.item:active')
    assert 'background: transparent !important;' in rule and 'transform: none !important;' in rule


def test_hovered_card_lies_above_its_neighbours():
    # chart tooltips and menus inside a card must never slide under the next card
    rule = _rule(_css(), '.ui.segment:hover,\n.ui.segment:focus-within')
    assert 'position: relative;' in rule and 'z-index: 20;' in rule


def test_charts_share_one_opacity():
    """Daily bars, run time bands and fact slices all take the opacity of the daily bars."""
    css = _css()
    assert '--chart-opacity: 0.85;' in _rule(css, ':root')
    assert css.count('--chart-opacity:') == 1
    assert 'fill-opacity: var(--chart-opacity) !important;' in css.split('\n.bb-bar,\n.bb-arc {\n')[1].split('\n}\n')[0]
    assert 'opacity: var(--chart-opacity) !important;' in _rule(css, '.bb-area')
    # no chart sets its own opacity next to the shared one
    runtimes = (STATIC / 'js' / 'runtimes.js').read_text()
    assert 'opacity' not in runtimes
    assert 'fill-opacity: 0.85' not in css



def test_dark_checkbox_keeps_its_colours_while_focused():
    # Fomantic turns a focused box white, which hid the off-white checkmark right after the click
    css = _css()
    box = '[data-theme="dark"] .ui.checkbox:not(.toggle) input'
    assert 'background-color: var(--color-input-bg);' in _rule(css, f'{box}:focus ~ label:before')
    assert 'background-color: var(--color-darkblue);' in _rule(css, f'{box}:checked:focus ~ label:before')

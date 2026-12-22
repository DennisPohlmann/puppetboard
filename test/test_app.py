from pathlib import Path

from bs4 import BeautifulSoup

from puppetboard import app
from . import MockDbQuery


def test_first_test():
    assert app is not None


def test_no_env(client, mock_puppetdb_environments):
    rv = client.get('/nonexistent/')

    assert rv.status_code == 404


def test_unmatched_url(client, mock_puppetdb_environments):
    rv = client.get('/node/foo/no/such/page')

    assert rv.status_code == 404


def test_offline_mode(client, mocker,
                      mock_puppetdb_environments,
                      mock_puppetdb_default_nodes):
    app.app.config['OFFLINE_MODE'] = True

    query_data = {
        'nodes': [[{'count': 10}]],
        'resources': [[{'count': 40}]],
    }

    dbquery = MockDbQuery(query_data)

    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    rv = client.get('/')
    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == 'Puppetboard'
    for link in soup.find_all('link'):
        assert "//" not in link['href']
        if 'offline' in link['href']:
            rv = client.get(link['href'])
            assert rv.status_code == 200

    for script in soup.find_all('script'):
        if "src" in script.attrs:
            assert "//" not in script['src']

    assert rv.status_code == 200


def test_offline_static(client):
    offline_statics = [
        {
            "content_type": 'css',
            "assets": [
                "static/libs/fomantic-ui/semantic.min.css",
                "static/libs/datatables.net-se/dataTables.semanticui.min.css",
                "static/libs/datatables.net-buttons-se/buttons.semanticui.min.css",
                "static/libs/billboard.js/billboard.min.css",
                "static/css/fonts.css",
            ]
        },
        {
            "content_type": 'javascript',
            "assets": [
                "static/libs/jquery/jquery.min.js",
                "static/libs/fomantic-ui/semantic.min.js",
                "static/libs/datatables.net/dataTables.min.js",
                "static/libs/datatables.net-buttons/dataTables.buttons.min.js",
                "static/libs/datatables.net-buttons-se/buttons.semanticui.min.js",
                "static/libs/datatables.net-se/dataTables.semanticui.min.js",
                "static/libs/billboard.js/billboard.pkgd.min.js",
                "static/libs/jszip/jszip.min.js",
            ]

        }
    ]

    for category_statics in offline_statics:
        content_type = category_statics.get('content_type')

        for asset in category_statics.get('assets'):
            rv = client.get(asset)

            assert 'Content-Type' in rv.headers
            assert content_type in rv.headers['Content-Type']
            assert rv.status_code == 200


def test_health_status(client):
    rv = client.get('/status')

    assert rv.status_code == 200
    assert rv.data.decode('utf-8') == 'OK'


def test_custom_title(client, mocker,
                      mock_puppetdb_environments,
                      mock_puppetdb_default_nodes):

    default_title = app.app.config['PAGE_TITLE']

    custom_title = 'Dev - Puppetboard'
    app.app.config['PAGE_TITLE'] = custom_title

    query_data = {
        'nodes': [[{'count': 10}]],
        'resources': [[{'count': 40}]],
    }

    dbquery = MockDbQuery(query_data)

    mocker.patch.object(app.puppetdb, '_query', side_effect=dbquery.get)
    rv = client.get('/')
    soup = BeautifulSoup(rv.data, 'html.parser')
    assert soup.title.contents[0] == custom_title

    # restore the global state
    app.app.config['PAGE_TITLE'] = default_title


def test_footer_links_to_fork(client, mock_puppetdb_environments, mock_puppetdb_default_nodes):
    page = client.get('/nodes').get_data(as_text=True)
    assert 'href="https://github.com/DennisPohlmann/puppetboard"' in page
    assert 'github.com/voxpupuli/puppetboard"' not in page


def test_app_imports_every_view_module():
    import sys
    views = Path(app.__file__).parent / 'views'
    for module in views.glob('*.py'):
        if module.stem != '__init__':
            assert f'puppetboard.views.{module.stem}' in sys.modules, module.stem


def test_very_compact_css_rule():
    # the class added to DataTables tables must carry the compact padding
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    assert '.ui.very-compact.table>tbody>tr>td' in css


def test_status_column_shrinks_on_desktop_only():
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    media = css.split('@media only screen and (min-width: 768px) {\n  #main-table')[1]
    assert 'white-space: nowrap' in media.split('\n}\n')[0]


LONG_ENV = 'feature_JIRA_12345_rework_the_hiera_hierarchy_for_all_datacenters_and_cloud_regions'


def test_environment_menu_shows_long_names_as_tooltip(client, mocker, mock_puppetdb_default_nodes):
    mocker.patch.object(app.puppetdb, 'environments',
                        return_value=[{'name': 'production'}, {'name': LONG_ENV}])
    soup = BeautifulSoup(client.get(f'/{LONG_ENV}/nodes').data, 'html.parser')
    menu = soup.find('div', class_='select-environment')
    # the box cuts the current name with an ellipsis, the tooltip keeps it whole
    assert menu['title'] == LONG_ENV
    assert [i['title'] for i in menu.find_all('div', class_='item')] == [
        'All Environments', 'production', LONG_ENV]


def test_environment_menu_title_for_all_environments(client, mock_puppetdb_environments,
                                                     mock_puppetdb_default_nodes):
    # '*' is the "All Environments" entry; '/nodes' would use DEFAULT_ENVIRONMENT
    soup = BeautifulSoup(client.get('/*/nodes').data, 'html.parser')
    assert soup.find('div', class_='select-environment')['title'] == 'All Environments'


def test_environment_menu_css_keeps_long_names_in_view():
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    box = css.split('.ui.select-environment.dropdown {')[1].split('}')[0]
    assert 'max-width: 22em' in box
    text = css.split('.ui.select-environment.selection.dropdown > .text {')[1].split('}')[0]
    assert 'text-overflow: ellipsis' in text
    menu = css.split('.ui.select-environment.selection.dropdown .menu {\n  left')[1].split('}')[0]
    assert '100vw' in menu
    item = css.split('.ui.select-environment.selection.dropdown .menu > .item {')[1].split('}')[0]
    assert 'overflow-wrap: anywhere' in item


def test_report_lists_show_status_like_the_overview_on_desktop():
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    media = css.split('@media only screen and (min-width: 768px) {\n  #main-table')[1]
    media = media.split('\n}\n')[0]
    # status label and counts on one line, label as wide as on the overview
    assert '#reports_table.very-compact > tbody > tr > td:nth-child(2) {\n    white-space: nowrap;' in media
    assert '#reports_table.nowrap-date > tbody > tr > td:first-child {\n    white-space: nowrap;' in media
    assert '#reports_table.very-compact .status {' not in css

def test_status_row_fills_the_status_cell():
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    assert '.status-row {\n  display: flex;' in css
    # on desktop the status label has one fixed width in every row; counts or the unreported time fill the rest
    media = css.split('@media only screen and (min-width: 768px) {\n  #main-table')[1]
    media = media.split('\n}\n')[0]
    assert '.status-row > .ui.label.status:first-child {\n    flex: 0 0 13.2em;' in media
    assert '.status-row > .ui.label.status + .ui.label.status {\n    flex: 1 0 13.2em;' in media


def _phone_css():
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    return css.split('@media only screen and (max-width: 767px) {\n  #main-menu')[1].split('\n}\n')[0]


def test_menu_folds_behind_a_button_on_phones(client, mock_puppetdb_environments,
                                              mock_puppetdb_default_nodes):
    soup = BeautifulSoup(client.get('/nodes').data, 'html.parser')
    toggle = soup.find(id='menu-toggle')
    assert toggle['aria-controls'] == 'main-menu' and toggle['aria-expanded'] == 'false'
    assert soup.find(id='main-menu').find('a', class_='item') is not None
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    # desktop never shows the button
    assert '#menu-toggle {\n  display: none;\n}' in css
    phone = _phone_css()
    assert '#main-menu > a.item,\n  #main-menu > .right.menu {\n    display: none;' in phone
    assert '#main-menu.open > a.item {\n    display: flex;' in phone


def test_narrow_desktop_menu_wraps_instead_of_widening_the_page():
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    # the full bar needs about 1530 px; up to there it gets tighter and may wrap
    narrow = css.split('@media only screen and (min-width: 768px) and (max-width: 1599px) {\n')[1].split('\n}\n')[0]
    assert '#main-menu {\n    flex-wrap: wrap;' in narrow
    assert 'min-width: 14em !important;\n    max-width: 14em !important;' in narrow


def test_page_grid_has_no_negative_side_margins():
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    rule = css.split('\n.ui.grid.padding-bottom {\n')[1].split('\n}\n')[0]
    assert 'margin-left: 0;' in rule and 'margin-right: 0;' in rule


def test_phone_layout_never_widens_the_page():
    phone = _phone_css()
    # content uses the full width, wide tables scroll inside their container
    assert '.ui.grid.padding-bottom > .one.wide.column {\n    display: none' in phone
    assert 'div.dt-container div.dt-layout-table {\n    overflow-x: auto;' in phone
    assert 'div.dt-container:not(:has(> .dt-layout-row)) {\n    overflow-x: auto;' in phone
    assert '.ui.fixed.table.dataTable {\n    table-layout: auto;' in phone
    assert '.ui.pagination.menu {\n    flex-wrap: wrap;' in phone


def test_stacked_tables_label_each_cell_on_phones(client, mock_puppetdb_environments,
                                                  mock_puppetdb_default_nodes):
    html = client.get('/nodes').data.decode()
    # the layout copies each column name into its cells for the phone cards
    assert 'table.ui.table:not(.unstackable)' in html
    assert 'this.dataset.label = heads[i]' in html
    phone = _phone_css()
    assert '.ui.table:not(.unstackable) > thead {\n    display: none' in phone
    assert 'content: attr(data-label);' in phone


def test_side_by_side_layouts_stack_on_phones(client, mock_puppetdb_environments,
                                              mock_puppetdb_default_nodes):
    soup = BeautifulSoup(client.get('/nodes').data, 'html.parser')
    # search field and status filter share one wrapping row, one height (see test_filter_height)
    assert soup.find('input', id='main-table-search').find_parent('div', class_='filter-bar')
    node = (Path(__file__).parent.parent / 'puppetboard' / 'templates'
            / 'node.html').read_text()
    assert "<div class='ui two column stackable grid'>" in node


def test_node_lists_become_blocks_on_phones(client, mock_puppetdb_environments,
                                            mock_puppetdb_default_nodes):
    soup = BeautifulSoup(client.get('/nodes').data, 'html.parser')
    assert 'node-list' in soup.find('table', id='main-table')['class']
    index = (Path(__file__).parent.parent / 'puppetboard' / 'templates'
             / 'index.html').read_text()
    assert "very-compact node-list table'" in index
    # the label script also names the date cells of the node lists
    assert 'table.ui.table:not(.unstackable), table.node-list' in str(soup)
    phone = _phone_css()
    # certname on top over the whole width, status below, dates right of it
    assert '.node-list > tbody > tr {\n    display: grid;' in phone
    assert 'td:nth-child(2) {\n    grid-column: 1 / -1;\n    grid-row: 1;' in phone
    assert 'td:nth-child(1) {\n    grid-column: 1;\n    grid-row: 2 / span 3;' in phone


def test_node_list_status_reaches_its_sort_arrow():
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    status_cell = css.split('#main-table.very-compact > tbody > tr > td:first-child {\n')[1].split('}')[0]
    # a wide right padding left room between the counts and the column edge
    assert 'padding-right' not in status_cell
    assert '#main-table.very-compact > tbody > tr > td:nth-child(2) {\n    padding-left: 3em;' in css


def test_status_column_has_one_width_on_every_page():
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    desktop = css.split('@media only screen and (min-width: 768px) {\n')[1].split('\n}\n')[0]
    # a fixed width for label and counts, the cell shrinks to it
    assert 'td > .status-row {\n    width: 21.2em;\n  }' in desktop
    assert 'td:has(> .status-row) {\n    width: 1px;\n  }' in desktop
    # counts share the rest equally instead of growing with their digits
    assert '.status-row > .ui.count.label {\n    flex: 1 1 0;\n  }' in desktop


def test_long_table_values_wrap_instead_of_widening_the_page():
    root = Path(__file__).parent.parent / 'puppetboard'
    css = (root / 'static' / 'css' / 'puppetboard.css').read_text()
    # table cells may break a long value ({sha512} hashes, /Stage[main]/... paths)
    assert '@media print, (min-width: 768px) {\n  .ui.table td {\n    overflow-wrap: anywhere;' in css
    assert '#logs_table td,\n#events_table td {\n  overflow-wrap: anywhere;\n}' in css
    # names and tag lists keep whole words while the table is tight
    assert '  .ui.table td a {\n    overflow-wrap: break-word;\n  }\n}' in css
    assert '#logs_table td.keep-words {\n  overflow-wrap: break-word;\n}' in css
    report = (root / 'templates' / 'report.html').read_text()
    # one-word columns must not be squeezed to "succes s" next to a long hash
    assert "{ data: 'status', render: DataTable.render.text(), className: 'collapsing' }" in report
    assert "name: 'level', render: DataTable.render.text(), className: 'collapsing' }" in report
    assert "visible: false, render: DataTable.render.text(), className: 'keep-words' }" in report
    # the Print button's page has no column classes, the status cells get it back there
    assert "find('tbody td:nth-child(2)').addClass('collapsing')" in report


def test_run_time_charts_stack_on_phones():
    # three side by side on desktop would be too narrow on a phone
    assert '#runTimesChartContainer.row > .column {\n    width: 100% !important;' in _phone_css()


def test_every_detail_page_marks_a_menu_entry():
    menu_parents = app.menu_parents
    # each parent is a list page of the menu, each child a real endpoint
    lists = {'index', 'failures', 'nodes', 'facts', 'reports', 'metrics', 'inventory',
             'catalogs', 'classes', 'radiator', 'query'}
    assert set(menu_parents.values()) <= lists
    assert set(menu_parents) <= set(app.app.view_functions)


def test_dark_mode_counts_keep_their_status_color():
    css = (Path(__file__).parent.parent / 'puppetboard' / 'static' / 'css'
           / 'puppetboard.css').read_text()
    # the grey of the zeros must stay weaker than the status colors that follow it
    grey = ':where([data-theme="dark"]) .ui.label.count {'
    assert grey in css
    assert '\n[data-theme="dark"] .ui.label.count' not in css
    for label in ('.failure', '.success', '.skipped', '.noop', '.resources.total', '.nodes.total'):
        assert f'[data-theme="dark"] .ui.label{label}' in css  # white text
        assert css.index(grey) < css.rindex(f'.ui.label{label}')  # own background


def test_dark_mode_log_rows_are_colored_by_level():
    root = Path(__file__).parent.parent / 'puppetboard'
    css = (root / 'static' / 'css' / 'puppetboard.css').read_text()
    report = (root / 'templates' / 'report.html').read_text()
    for level in ('positive', 'warning', 'error'):
        assert f"$(row).addClass('{level}');" in report
        rule = css.split(f'[data-theme="dark"] .ui.table.dataTable tbody tr.{level} {{\n')[1].split('}')[0]
        # Fomantic's own row colors and the grey dark rows are both stronger without !important
        assert rule.count('!important') == 2
    # a color on the cells would hide the color of the row (logs and events)
    cells = css.split('[data-theme="dark"] table.dataTable tbody td {\n')[1].split('}')[0]
    assert '\n  color:' not in '\n' + cells

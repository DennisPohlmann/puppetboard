"""Numbers inside table values sort by value (static/js/sorting.js), run in Node with the bundled DataTables."""
import json
import shutil
import subprocess  # nosec B404
from pathlib import Path

import pytest

STATIC = Path(__file__).parent.parent / 'puppetboard' / 'static'
NODE = shutil.which('node')

# picks the column type as DataTables does: the first detector that takes every value and wants at least one
SCRIPT = """
const vm = require('vm');
const fs = require('fs');
const window = {};
const ctx = vm.createContext({window, document: {}, navigator: {languages: ['en']}, URL, EventTarget});
vm.runInContext(fs.readFileSync(process.argv[1] + '/libs/datatables.net/dataTables.min.js', 'utf8'), ctx);
ctx.DataTable = window.DataTable;
vm.runInContext(fs.readFileSync(process.argv[1] + '/js/sorting.js', 'utf8'), ctx);
const DataTable = window.DataTable;
const settings = {language: {decimal: ''}};
const out = JSON.parse(process.argv[2]).map(values => {
  const name = DataTable.types().find(name => {
    const detect = DataTable.type(name).detect;
    if (typeof detect === 'function') return detect(values[0], settings);
    return values.some(v => detect.oneOf(v, settings)) && values.every(v => detect.allOf(v, settings));
  });
  const {pre, asc, desc} = DataTable.type(name).order;
  const key = v => pre ? pre(v, settings) : v;
  const up = asc || ((a, b) => a < b ? -1 : a > b ? 1 : 0);
  const down = desc || ((a, b) => up(b, a));
  return {name, asc: [...values].sort((a, b) => up(key(a), key(b))), desc: [...values].sort((a, b) => down(key(a), key(b)))};
});
console.log(JSON.stringify(out));
"""

# column type and its values in ascending order
COLUMNS = {
    'kernels': ('natural', [
        '6.4.0-150700.51-default', '6.4.0-150700.53.40-default', '6.4.0-150700.53.52-default',
        '6.4.0-150700.53.97-default', '6.12.0-264.29.1.el10_3.x86_64', '6.12.116+deb13-amd64',
        '7.0.14-24-pve', '7.0.14-29-pve', '7.0.14-35-pve']),
    'versions that look like decimals': ('natural', ['', '7', '8.9', '8.10', '10.0']),
    'names': ('natural', ['node1.example.com', 'node2.example.com', 'node10.example.com']),
    'links': ('natural', ['<a href="/node/z">node2</a>', '<a href="/node/a">node10</a>']),
    'mixed numbers and text': ('natural', [2, 10, 'unknown']),
    'lists of addresses': ('natural', ['10.0.0.9, 10.0.0.1', '10.0.0.10']),
    'networks': ('natural', ['10.2.0.0/16', '10.10.0.0/16']),
    'IPv4': ('natural-ip', ['', '9.255.0.1', '10.2.9.1', '10.2.11.99', '192.168.0.1']),
    'IPv6': ('natural-ip', ['10.0.0.1', '::1', '2001:db8::9', '2001:db8::a', '2001:db8::10', '2001:db8:0:1::',
                            'fe80::2%eth0', 'fe80::1f/64']),
    'sizes': ('natural-size', ['', '0 bytes', '900 KiB', '512 MiB', '7.63 GiB', '15.5 GiB', '1.00 TiB']),
    'uptimes': ('natural-time-delta', ['', '0 days', '0:05 hours', '8:03 hours', '23:10 hours', '1 day', '9 days', '10 days',
                                       '2 weeks 3 days']),
    'whole numbers': ('num', [-10, -2, 3, 20, 100]),
    'whole numbers as text': ('num', ['', '9', '10', '100']),
    'counts in a label': ('html-num', ['<span class="label">9</span>', '<span class="label">10</span>']),
    'decimal numbers': ('num', [0.25, 0.5, 1.75, 10.1]),
    'percentages': ('num-fmt', ['5.1%', '45.23%', '45.5%', '100%']),
}


@pytest.fixture(scope='module')
def out():
    if NODE is None:
        pytest.skip('node not installed')
    # shuffled the same way every time: the descending order would hide a comparator that does nothing
    values = [column[1::2] + column[::2] for _, column in COLUMNS.values()]
    res = subprocess.run([NODE, '-e', SCRIPT, str(STATIC), json.dumps(values)],  # nosec B603
                         capture_output=True, text=True, check=True)
    return dict(zip(COLUMNS, json.loads(res.stdout)))


@pytest.mark.parametrize('column', COLUMNS)
def test_column_sorts_by_value(out, column):
    name, ascending = COLUMNS[column]
    assert out[column] == {'name': name, 'asc': ascending, 'desc': ascending[::-1]}


def test_every_page_loads_the_types_after_datatables():
    layout = (STATIC.parent / 'templates' / 'layout.html').read_text()
    assert layout.index('_static_offline.html') < layout.index('js/sorting.js') < layout.index('block onload_script')


def test_report_logs_sort_by_date_not_by_the_shown_time():
    # the cell shows only the time, so 00:01 would come before 23:59 of the day before
    assert "if (type === 'sort') return parsed_date.getTime();" in (STATIC.parent / 'templates' / 'report.html').read_text()

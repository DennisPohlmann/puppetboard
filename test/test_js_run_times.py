"""Run time chart data for a log axis (static/js/utils.js), run in Node."""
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
const ctx = vm.createContext({$, jQuery: $, document: {}, Date, String, Number, Math, isNaN});
vm.runInContext(require('fs').readFileSync(process.argv[1], 'utf8'), ctx);
const rows = [
  {day: '12-07', fact_generation: {max: 700, avg: 14, min: 3.5}},
  {day: '12-08', fact_generation: {max: null, avg: null, min: null}},
  {day: '12-09', fact_generation: {max: 0.4, avg: 0, min: 0}},
  {day: '12-10'},
];
console.log(JSON.stringify({
  legend: ['max', 'avg', 'min'].map(ctx.runTimeLegendTargets),
  cols: ctx.runTimeColumns(rows, 'fact_generation'),
  floors: ctx.runTimeFloors(ctx.runTimeColumns(rows, 'fact_generation'), 1),
  nice: [ctx.niceTicks(47050), ctx.niceTicks(3), ctx.niceTicks(0), ctx.niceTicks(880)],
  short: [ctx.shortCount(40000), ctx.shortCount(1200), ctx.shortCount(999)],
  ticks: [ctx.logTicks([3.5, 14, 700]), ctx.logTicks([0.4, 2]), ctx.logTicks([5, 5]), ctx.logTicks([null, 0])],
}));
"""


@pytest.fixture(scope='module')
def out():
    if NODE is None:
        pytest.skip('node not installed')
    res = subprocess.run([NODE, '-e', SCRIPT, str(UTILS)],  # nosec B603
                         capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_three_lines_and_a_band_under_each(out):
    assert out['cols'] == [
        ['day', '12-07', '12-08', '12-09', '12-10'],
        # max down to average, average down to min; a day without one of them has no band there
        ['maxBand', [700, 14, 14], None, None, None],
        ['avgBand', [14, 3.5, 3.5], None, None, None],
        ['max', 700, None, 0.4, None],
        # zero has no place on a log axis: a gap, not a line down to the floor
        ['avg', 14, None, None, None],
        ['min', 3.5, None, None, None],
    ]


def test_legend_entry_toggles_its_band_too(out):
    assert out['legend'] == [['max', 'maxBand', 'maxFloor'], ['avg', 'avgBand', 'avgFloor'], ['min']]


def test_max_and_average_fill_down_to_the_floor(out):
    # shown on legend hover, so Max and Average light up down to the axis like Min
    assert out['floors'] == [
        ['maxFloor', [700, 1, 1], None, [0.4, 1, 1], None],
        ['avgFloor', [14, 1, 1], None, None, None],
    ]


def test_log_ticks_are_powers_of_ten_around_the_data(out):
    assert out['ticks'] == [[1, 10, 100, 1000], [0.1, 1, 10], [1, 10], [1, 10, 100]]


def test_round_grid_values_for_the_bars(out):
    # few round lines instead of one every 10000
    assert out['nice'] == [[0, 20000, 40000, 60000], [0, 1, 2, 3], [0, 1], [0, 500, 1000]]
    assert out['short'] == ['40k', '1.2k', 999]

"""Date helpers in static/js/utils.js (they replace Moment.js), run in Node."""
import json
import os
import shutil
import subprocess  # nosec B404
from pathlib import Path

import pytest

UTILS = Path(__file__).parent.parent / 'puppetboard' / 'static' / 'js' / 'utils.js'
NODE = shutil.which('node')

SCRIPT = """
const vm = require('vm');
const fn = {};
const $ = () => ({on() {}, ready() {}});
$.fn = fn;
const ctx = vm.createContext({$, jQuery: $, document: {}, Date, String, isNaN});
vm.runInContext(require('fs').readFileSync(process.argv[1], 'utf8'), ctx);
const p = t => ctx.parseDate(t);
const out = {
  invalid: [p('yesterday'), p('Nov 29 2026'), p(''), p('2026-13-45T00:00:00Z')],
  local: ctx.formatDatetime(p('2026-11-29T12:34:56.789Z')),
  utc: ctx.formatDatetime(p('2026-11-29T12:34:56.789Z'), true),
  summer: ctx.formatDatetime(p('2026-07-01T23:30:00+00:00')),
  offset: ctx.formatDatetime(p(' 2026-03-29T03:00:00+0200 '), true),
  nanos: ctx.formatTime(p('2026-11-29T12:00:01.123456789+01:00')),
  noZone: ctx.formatTime(p('2026-11-29T08:15:00')),
  hour: ctx.formatTime(p('2026-11-29T12:00:00Z'), 1),
  hourMin: ctx.formatTime(p('2026-11-29T12:00:00Z'), 2),
  day: ctx.formatDay(p('2026-11-29')),
  dayLate: ctx.formatDay(p('2026-11-29T23:30:00Z')),
  latest: ctx.latestRunTimes([
    {fact_generation: {min: 0.4, avg: 1.6, max: 3.4}},
    {fact_generation: {min: 0.49, avg: 1.65, max: 3.63}},
    {fact_generation: {min: null, avg: null, max: null}},
  ], 'fact_generation'),
  latestNone: ctx.latestRunTimes([{fact_generation: {min: null, avg: null, max: null}}], 'fact_generation'),
  latestEmpty: ctx.latestRunTimes([], 'fact_generation'),
  filter: [ctx.filterTime('2026-12-15T08:30'), ctx.filterTime('2026-12-15T08:30', true),
           ctx.filterTime('2026-07-01T23:59', false, true), ctx.filterTime(''), ctx.filterTime('x')],
};
console.log(JSON.stringify(out));
"""


@pytest.mark.skipif(NODE is None, reason='node not installed')
def test_date_helpers_in_berlin_time():
    env = dict(os.environ, TZ='Europe/Berlin')
    res = subprocess.run([NODE, '-e', SCRIPT, str(UTILS)],  # nosec B603
                         capture_output=True, text=True, env=env, check=True)
    out = json.loads(res.stdout)
    assert out == {
        'invalid': [None, None, None, None],
        'local': 'Nov 29 2026 - 13:34:56',
        'utc': 'Nov 29 2026 - 12:34:56',
        'summer': 'Jul 02 2026 - 01:30:00',
        'offset': 'Mar 29 2026 - 01:00:00',
        'nanos': '12:00:01',
        'noZone': '08:15:00',
        'hour': '13',
        'hourMin': '13:00',
        'day': '2026-11-29',
        'dayLate': '2026-11-30',
        # run time charts: the newest row with values, gaps skipped
        'latest': 'latest: max 3.63 s, average 1.65 s, min 0.49 s',
        'latestNone': '',
        'latestEmpty': '',
        # report filter fields: local or UTC time to UTC, the upper end takes its whole minute
        'filter': ['2026-12-15T07:30:00.000Z', '2026-12-15T08:30:00.000Z',
                   '2026-07-01T21:59:59.999Z', None, None],
    }

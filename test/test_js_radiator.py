"""Clock and reload countdown of static/js/radiator.js, run in Node."""
import json
import shutil
import subprocess  # nosec B404
from pathlib import Path

import pytest

RADIATOR = Path(__file__).parent.parent / 'puppetboard' / 'static' / 'js' / 'radiator.js'
NODE = shutil.which('node')

SCRIPT = """
const vm = require('vm');
const $ = () => ({ready() {}, on() { return {trigger() {}}; }});
const ctx = vm.createContext({$, document: {}, Date, Math, String});
vm.runInContext(require('fs').readFileSync(process.argv[1], 'utf8'), ctx);
const loaded = new Date(2026, 11, 11, 9, 5, 0);
const at = s => ctx.radiatorTick(new Date(loaded.getTime() + s * 1000), loaded, 30);
console.log(JSON.stringify({start: at(0), later: at(12.7), over: at(45),
                            off: ctx.radiatorTick(loaded, loaded, 0)}));
"""


@pytest.mark.skipif(NODE is None, reason='node not installed')
def test_radiator_clock_and_countdown():
    res = subprocess.run([NODE, '-e', SCRIPT, str(RADIATOR)],  # nosec B603
                         capture_output=True, text=True, check=True)
    assert json.loads(res.stdout) == {
        'start': {'clock': '09:05', 'left': 30},
        'later': {'clock': '09:05', 'left': 18},
        # a late reload never shows negative seconds
        'over': {'clock': '09:05', 'left': 0},
        'off': {'clock': '09:05', 'left': 0},
    }

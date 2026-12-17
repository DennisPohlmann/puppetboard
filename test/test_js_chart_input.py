"""Chart tooltips follow the mouse also on devices with a touchscreen (static/js/utils.js), run in Node."""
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
let defaults = null;
const bb = {defaults(o) { defaults = o; }};
const ctx = vm.createContext({$, jQuery: $, document: {}, bb, Date, String, Number, Math, isNaN});
vm.runInContext(require('fs').readFileSync(process.argv[1], 'utf8'), ctx);
console.log(JSON.stringify(defaults));
"""


def test_charts_take_mouse_input_on_touchscreens():
    if NODE is None:
        pytest.skip('node not installed')
    res = subprocess.run([NODE, '-e', SCRIPT, str(UTILS)],  # nosec B603
                         capture_output=True, text=True, check=True)
    # billboard.js would pick touch only on a touchscreen laptop and ignore the mouse
    assert json.loads(res.stdout) == {'interaction': {'inputType': {'mouse': True, 'touch': False}}}

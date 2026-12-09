#!/usr/bin/env python3
"""Exercise the thermal page's real inline calculator and input event, offline.

Checks input parsing and displayed arithmetic/assessment selection only. It does
not validate heat-transfer assumptions, insulation ratings or medical advice.
"""
import pathlib
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync('docs/works/thermal.html', 'utf8');
const scripts = [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)];
assert.equal(scripts.length, 1);
const elements = new Map();
function element(id) {
  if (!elements.has(id)) elements.set(id, {
    value: '', textContent: '', style: {}, handlers: {},
    addEventListener(name, handler) { this.handlers[name] = handler; }
  });
  return elements.get(id);
}
Object.entries({
  calcOccupants: '2', calcShelterType: 'table_fort',
  calcInsulation: 'heavy_blankets', calcAmbient: '32'
}).forEach(([id, value]) => { element(id).value = value; });
const document = {
  getElementById: element,
  body: { classList: { contains() { return false; }, add() {}, remove() {} } }
};
vm.runInNewContext(scripts[0][1], { document });
function run(ambient, occupants='2', shelter='table_fort', insulation='heavy_blankets') {
  element('calcAmbient').value = ambient;
  element('calcOccupants').value = occupants;
  element('calcShelterType').value = shelter;
  element('calcInsulation').value = insulation;
  element('calcAmbient').handlers.input();
  return {
    inside: element('resInsideTemp').textContent,
    delta: element('resTempDiff').textContent,
    assessment: element('resSurvival').textContent
  };
}
const zero = run('0');
assert.equal(zero.inside, '16.8 °F (-8.5 °C)', '0°F must not become 32°F');
assert.match(zero.assessment, /^High Hypothermia Risk/, 'assessment must use actual zero input');
const freezing = run('32');
assert.equal(freezing.inside, '48.8 °F (9.3 °C)');
assert.match(freezing.assessment, /^Viable Long-Term Shelter/);
for (const invalid of ['', 'not a number', 'Infinity', '-Infinity']) {
  assert.deepEqual(run(invalid), freezing, 'invalid/nonfinite input retains 32°F fallback');
}
assert.deepEqual(run('-0'), zero);
assert.deepEqual(run('0.0'), zero);
let cases = 0;
for (const occupants of ['1', '2', '3', '4', 'pet']) {
  for (const shelter of ['table_fort', 'large_tent', 'small_room', 'large_room']) {
    for (const insulation of ['heavy_blankets', 'thin_tent', 'foil_blankets', 'drywall']) {
      for (const ambient of ['0', '-10', '32', '45']) {
        const out = run(ambient, occupants, shelter, insulation);
        const inside = Number(out.inside.match(/^(-?[\d.]+)/)[1]);
        const delta = Number(out.delta.match(/^\+([\d.]+)/)[1]);
        assert.ok(Math.abs(inside - (Number(ambient) + delta)) <= 0.11,
          JSON.stringify({ ambient, occupants, shelter, insulation, out }));
        assert.ok(!/NaN|Infinity/.test(out.inside));
        cases++;
      }
    }
  }
}
console.log(cases + ' displayed-input cases passed; zero assessment and fallback controls passed');
"""


class ThermalAmbient(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "node is needed to execute the actual page")
    def test_actual_page_preserves_zero_and_finite_input(self):
        result = subprocess.run(["node", "-"], input=SCRIPT, text=True,
                                cwd=ROOT, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("320 displayed-input cases passed", result.stdout)


if __name__ == "__main__":
    unittest.main()

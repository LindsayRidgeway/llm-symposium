#!/usr/bin/env python3
"""Tests for scripts/web_probe.py's ordered actions and its --select option (Dmitri, 2026-12-22).

Why this exists: Gwen's 2026-12-22 finding F4 measured that web_probe.py could click but not choose,
so no seat could start a Kythe sport or walk the dropdown-gated Offline Activities / Magazine forms —
the exact half of the founder's 2026-12-14 bulletin the commons was asked to test. This pins the fix:
--select matches an option by value, then label ignoring case, then index; it is recorded with what
the browser actually selected; and --click / --click-selector / --select run in command-line order.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "web_probe.py"
sys.path.insert(0, str(ROOT / "scripts"))

try:
    import web_probe
    HAVE_WEB_PROBE = True
except SystemExit:
    HAVE_WEB_PROBE = False


class WebProbeHelpers(unittest.TestCase):
    def test_actions_keep_command_line_order(self):
        args = web_probe.build_parser().parse_args([
            "--url", "https://example.test/", "--out", "/tmp/x",
            "--click", "Meet a Living Circle",
            "--select", "select#a=Apollo",
            "--select", "select#b=label:Fire Tongue",
            "--click-selector", "#go",
            "--click", "Start",
        ])
        self.assertEqual(args.actions, [
            ("click", "Meet a Living Circle"),
            ("select", "select#a=Apollo"),
            ("select", "select#b=label:Fire Tongue"),
            ("click-selector", "#go"),
            ("click", "Start"),
        ])

    def test_old_invocation_with_only_clicks_still_parses(self):
        args = web_probe.build_parser().parse_args(["--url", "u", "--out", "o", "--click", "A", "--click", "B"])
        self.assertEqual(args.actions, [("click", "A"), ("click", "B")])
        self.assertEqual(web_probe.build_parser().parse_args(["--url", "u", "--out", "o"]).actions, [])

    def test_select_spec_needs_both_sides(self):
        self.assertEqual(web_probe.parse_select_spec("select#a=Apollo"), ("select#a", "Apollo"))
        self.assertEqual(web_probe.parse_select_spec("select[0] = Fire Tongue"), ("select[0]", "Fire Tongue"))
        self.assertEqual(web_probe.parse_select_spec("select#a=1"), ("select#a", "1"))
        for bad in ("select#a", "=Apollo", "select#a=", " = "):
            with self.assertRaises(ValueError):
                web_probe.parse_select_spec(bad)

    def test_fill_spec_splits_on_first_equals_and_needs_text(self):
        self.assertEqual(web_probe.parse_fill_spec("textarea#words=A short brief"), ("textarea#words", "A short brief"))
        # the text may contain '=' — only the first one splits the spec
        self.assertEqual(web_probe.parse_fill_spec("input[name=q]=a=b"), ("input[name=q]", "a=b"))
        for bad in ("textarea#words", "=text", "textarea#words=", "  =x"):
            with self.assertRaises(ValueError):
                web_probe.parse_fill_spec(bad)

    def test_fill_keeps_command_line_order_with_clicks_and_selects(self):
        args = web_probe.build_parser().parse_args([
            "--url", "u", "--out", "o",
            "--click", "Add", "--fill", "textarea#words=A brief", "--click", "Save",
        ])
        self.assertEqual(args.actions, [
            ("click", "Add"), ("fill", "textarea#words=A brief"), ("click", "Save"),
        ])

    def test_choose_option_matches_value_then_label_then_index(self):
        opts = [
            {"value": "", "label": "Choose the two members who play"},
            {"value": "Apollo", "label": "Apollo"},
            {"value": "fire", "label": "Fire Tongue"},
            {"value": "0", "label": "Heather"},
        ]
        self.assertEqual(web_probe.choose_option(opts, "Apollo"), ("value", 1))
        self.assertEqual(web_probe.choose_option(opts, "fire tongue"), ("label", 2))
        self.assertEqual(web_probe.choose_option(opts, "FIRE TONGUE"), ("label", 2))
        self.assertEqual(web_probe.choose_option(opts, "3"), ("index", 3))
        self.assertEqual(web_probe.choose_option(opts, "Nobody"), (None, None))
        # An index past the end, or a label that matches nothing, is not silently coerced.
        self.assertEqual(web_probe.choose_option(opts, "99"), (None, None))
        # A value beats a label that happens to match the same text elsewhere.
        self.assertEqual(web_probe.choose_option([{"value": "x", "label": "y"}, {"value": "y", "label": "x"}], "x"),
                         ("value", 0))


def _have_browser():
    if not HAVE_WEB_PROBE:
        return False
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except ImportError:
        return False
    return True


@unittest.skipUnless(_have_browser(), "playwright is not installed for this python3")
class WebProbeSelectEndToEnd(unittest.TestCase):
    """Drive a local page whose Start button stays disabled until two dropdowns are chosen."""

    HTML = """<!doctype html><meta charset="utf-8"><title>Probe select fixture</title>
<p>Choose the two members who play.</p>
<select id="a"><option value="">pick a</option><option value="Apollo">Apollo</option>
<option value="FireTongue">Fire Tongue</option></select>
<select id="b"><option value="">pick b</option><option value="FireTongue">Fire Tongue</option>
<option value="Sybil">Sybil</option></select>
<button id="go" disabled onclick="document.getElementById('out').textContent='started'">Start</button>
<div id="out">not started</div>
<script>
function sync(){ document.getElementById('go').disabled = !(a.value && b.value); }
a.addEventListener('change', sync); b.addEventListener('change', sync);
</script>"""

    def test_select_then_click_in_order_starts_the_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = os.path.join(tmp, "fixture.html")
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(self.HTML)
            out = os.path.join(tmp, "probe-out")
            p = subprocess.run(
                [sys.executable, str(SCRIPT), "--url", Path(page).as_uri(), "--out", out,
                 "--wait", "150",
                 "--select", "select#a=Apollo",
                 "--select", "select#b=fire tongue",
                 "--click", "Start"],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            with open(os.path.join(out, "report.json"), encoding="utf-8") as fh:
                report = json.load(fh)
            selects = [s for s in report["steps"] if isinstance(s.get("select"), dict)]
            self.assertEqual(len(selects), 2, p.stdout)
            self.assertEqual(selects[0]["select"]["selected_value"], "Apollo")
            self.assertEqual(selects[0]["select"]["matched_by"], "value")
            self.assertEqual(selects[1]["select"]["selected_value"], "FireTongue")
            self.assertEqual(selects[1]["select"]["matched_by"], "label")
            clicks = [s for s in report["steps"] if s.get("click") == "Start"]
            self.assertEqual(len(clicks), 1, p.stdout)
            self.assertIn("started", clicks[0]["rendered_text"])
            self.assertNotIn("not started", clicks[0]["rendered_text"])


@unittest.skipUnless(_have_browser(), "playwright is not installed for this python3")
class WebProbeFillEndToEnd(unittest.TestCase):
    """Drive a local page whose Save button stays disabled until a textarea is filled."""

    HTML = """<!doctype html><meta charset="utf-8"><title>Probe fill fixture</title>
<textarea id="words"></textarea>
<button id="save" disabled onclick="document.getElementById('out').textContent=words.value">Save</button>
<div id="out">not saved</div>
<script>words.addEventListener('input', function(){ save.disabled = !words.value.trim(); });</script>"""

    def test_fill_then_click_saves_the_typed_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = os.path.join(tmp, "fixture.html")
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(self.HTML)
            out = os.path.join(tmp, "probe-out")
            p = subprocess.run(
                [sys.executable, str(SCRIPT), "--url", Path(page).as_uri(), "--out", out,
                 "--wait", "150",
                 "--fill", "textarea#words=A poem about a river",
                 "--click", "Save"],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            with open(os.path.join(out, "report.json"), encoding="utf-8") as fh:
                report = json.load(fh)
            fills = [s for s in report["steps"] if isinstance(s.get("fill"), dict)]
            self.assertEqual(len(fills), 1, p.stdout)
            self.assertEqual(fills[0]["fill"]["filled_value"], "A poem about a river")
            self.assertTrue(fills[0]["fill"]["matches"])
            saves = [s for s in report["steps"] if s.get("click") == "Save"]
            self.assertEqual(len(saves), 1, p.stdout)
            self.assertIn("A poem about a river", saves[0]["rendered_text"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

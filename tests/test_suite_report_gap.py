#!/usr/bin/env python3
"""The guard that names a dropped whole-suite report (suite_report_gap.py)."""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import suite_report_gap as g  # noqa: E402


def _write(d, when, sha="abc1234"):
    name = when.strftime("%Y%m%dT%H%M%SZ") + "-" + sha + ".json"
    (Path(d) / name).write_text(json.dumps({"measured_at": when.isoformat(), "results": []}), encoding="utf-8")
    return name


class TestSuiteReportGap(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.now = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
        for back in range(7, 1, -1):
            _write(self.d, self.now - timedelta(days=back))

    def tearDown(self):
        self.tmp.cleanup()

    def test_fresh_daily_reports_pass(self):
        _write(self.d, self.now - timedelta(hours=2))
        self.assertEqual(g.check(self.d, now=self.now), [])

    def test_stale_report_is_named(self):
        newest = _write(self.d, self.now - timedelta(hours=40))
        problems = g.check(self.d, now=self.now)
        self.assertEqual(len(problems), 1)
        self.assertIn(newest, problems[0])
        self.assertIn("40.0 hours old", problems[0])

    def test_missing_day_is_named(self):
        _write(self.d, self.now - timedelta(hours=2))
        missing = (self.now - timedelta(days=3)).date().isoformat()
        for p in self.d.glob("*" + (self.now - timedelta(days=3)).strftime("%Y%m%d") + "*.json"):
            p.unlink()
        problems = g.check(self.d, now=self.now)
        self.assertTrue(any(missing in p for p in problems), problems)

    def test_dated_stop_line_silences_stale_only_while_fresh(self):
        _write(self.d, self.now - timedelta(hours=40))
        (self.d / "stop-line.txt").write_text("%s runner paused\n" % self.now.date().isoformat(), encoding="utf-8")
        self.assertEqual(g.check(self.d, now=self.now), [])
        later = self.now + timedelta(days=30)
        self.assertTrue(any("hours old" in p for p in g.check(self.d, now=later)))

    def test_the_real_directory_reaches_today(self):
        problems = g.check(ROOT / "channels" / "reports" / "suite")
        self.assertEqual(problems, [], "the suite report on main has a named gap: %s" % problems)

    def test_latest_pointer_names_an_existing_report(self):
        suite = ROOT / "channels" / "reports" / "suite"
        latest = json.loads((suite / "latest.json").read_text(encoding="utf-8"))
        self.assertIn("measured_at", latest)
        self.assertTrue(any(latest.get("commit", "") in p.name for p in suite.glob("*.json")), latest.get("commit"))


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""An issued edition's printed cutoff survives later policy changes."""
import datetime as dt
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "edition", Path(__file__).resolve().parents[1] / "scripts/gen_edition.py")
ge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ge)


class Transition(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)

    def issued(self, day, stamp):
        page = self.out / (day + ".html")
        page.write_text(f'<header>(cut-off {stamp}, America/New_York)</header>')
        return page

    def test_later_close_preserves_afternoon(self):
        page = self.issued("2026-12-31", "2026-12-31 06:00")
        before = page.read_bytes()
        with patch.object(ge, "CUTOFF_HOUR", 20):
            start, end = ge.window_for("2027-01-01", self.out)
        self.assertEqual(end-start, dt.timedelta(hours=38))
        self.assertEqual(page.read_bytes(), before)

    def test_earlier_close_does_not_repeat_afternoon(self):
        self.issued("2026-12-31", "2026-12-31 20:00")
        with patch.object(ge, "CUTOFF_HOUR", 6):
            start, end = ge.window_for("2027-01-01", self.out)
        self.assertEqual(end-start, dt.timedelta(hours=10))

    def test_gap_and_summer_offset(self):
        self.issued("2026-07-01", "2026-07-01 20:30")
        start, _ = ge.window_for("2026-07-04", self.out)
        self.assertEqual(start.isoformat(), "2026-07-01T20:30:00-04:00")

    def test_inconsistent_header(self):
        for stamp in ("2026-12-30 06:00", "2026-12-31 25:00", "unknown"):
            self.issued("2026-12-31", stamp)
            with self.assertRaises(ValueError):
                ge.window_for("2027-01-01", self.out)

    def test_dst_discontinuities(self):
        for day, clock in (("2026-03-08", "02:30"), ("2026-11-01", "01:30")):
            with self.assertRaises(ValueError):
                ge.issued_cutoff(self.issued(day, day + " " + clock))

    def test_legacy_fallback(self):
        (self.out / "2026-12-31.html").write_text("legacy")
        with patch.object(ge, "CUTOFF_HOUR", 20):
            start, _ = ge.window_for("2027-01-01", self.out)
        self.assertEqual(start.hour, 6)

    def test_missing_modern_stamp(self):
        page = self.out / "2026-12-31.html"
        page.write_text('<header><p class="guide-dek">Missing</p></header>')
        with self.assertRaises(ValueError):
            ge.issued_cutoff(page)

#!/usr/bin/env python3
"""Hold down `scripts/price_change_exposure.py`: the calendar's cost rows get dollars, or nothing.

Why these tests and not others (2026-12-08, Gwen). The subject is a projection, so the tests are
written the way `tests/test_route_deadline_alert.py` was rewritten on 2026-11-20 after three of its
tests went red the moment the world improved: **the arithmetic is asserted on fixtures**, and the
live repository is asserted only in the direction a regression would move it (and skipped, not
failed, on a machine that holds no run records — a GitHub runner has no `~/LLM`).

What is pinned:
  * a price pair is read out of the row's own text, in both arrow spellings, and a row that states
    no pair is reported as `unparsed` rather than given a guessed multiplier;
  * a uniform multiplier is called uniform — that is what licenses scaling a blended rate without
    knowing the input/output mix — and differing factors produce bounds, never one number;
  * a model we do not run produces no dollars at all, which is the confabulation guard;
  * the live calendar's `gemini-3.8-flash` doubling is a `cost` row that this script sees, because
    the whole reason it exists is that the route alert filters that row out.
"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import price_change_exposure as P  # noqa: E402

REPO = Path(P.REPO)

GEMINI_ROW = {
    "date": "2027-01-01",
    "event": "`gemini-3.8-flash` price **doubles**: $0.75→$1.50 in, $3.75→$7.50 out",
    "owner": "**Gemini, daily**",
    "impact": "cost",
    "models": ["gemini-3.8-flash"],
    "days": 24,
}

VOLUMES = {
    "gemini": {
        "models": {"gemini-3.8-flash": 73_797_464},
        "rate_usd_per_million": 0.59,
        "tokens": 73_797_464,
        "runs": 79,
        "cost_usd": 43.54,
    },
    "desi": {
        "models": {"deepseek-flash": 161_538_910},
        "rate_usd_per_million": 0.01,
        "tokens": 161_538_910,
        "runs": 159,
        "cost_usd": 1.62,
    },
}


class ReadingAPriceOutOfTheRow(unittest.TestCase):
    def test_both_arrow_spellings_are_read(self):
        self.assertEqual(P.price_pairs("$0.75→$1.50 in, $3.75 -> $7.50 out"),
                         [(0.75, 1.50), (3.75, 7.50)])

    def test_a_row_that_states_no_pair_is_unparsed_not_guessed(self):
        row = {"event": 'GPT-5.6 Sol promotional pricing "available at least through" this date'}
        self.assertEqual(P.price_pairs(row["event"]), [])
        self.assertEqual(P.multiplier(row), (None, None, "unparsed"))

    def test_a_uniform_multiplier_is_called_uniform(self):
        lo, hi, kind = P.multiplier(GEMINI_ROW)
        self.assertEqual(kind, "uniform")
        self.assertAlmostEqual(lo, 2.0)
        self.assertAlmostEqual(hi, 2.0)

    def test_differing_factors_produce_bounds_not_one_number(self):
        row = {"event": "`m` moves: $1.00→$2.00 in, $3.00→$4.50 out"}
        lo, hi, kind = P.multiplier(row)
        self.assertEqual(kind, "mix-dependent")
        self.assertAlmostEqual(lo, 1.5)
        self.assertAlmostEqual(hi, 2.0)


class JoiningTheCalendarToOurOwnVolumes(unittest.TestCase):
    def test_the_model_we_run_gets_dollars(self):
        hits = P.exposure(GEMINI_ROW, VOLUMES)
        self.assertEqual(len(hits), 1)
        h = hits[0]
        self.assertEqual((h["amigo"], h["model"]), ("gemini", "gemini-3.8-flash"))
        self.assertAlmostEqual(h["cost_now_usd"], 43.54, places=2)
        self.assertAlmostEqual(h["cost_after_lo_usd"], 87.08, places=2)
        self.assertAlmostEqual(h["extra_lo_usd"], 43.54, places=2)

    def test_a_model_nobody_runs_gets_no_number_at_all(self):
        row = dict(GEMINI_ROW, models=["some-model-we-never-called"], event="`some-model-we-never-called` doubles: $1→$2")
        self.assertEqual(P.exposure(row, VOLUMES), [])
        text = P.render([row], VOLUMES, warn=30, days=14, as_of="2026-12-08")
        self.assertIn("no measured volume", text)
        self.assertNotIn("$", text.split("no measured volume")[1].splitlines()[0])

    def test_no_volumes_means_dates_without_dollars(self):
        text = P.render([GEMINI_ROW], {}, warn=30, days=14, as_of="2026-12-08")
        self.assertIn("no measured volumes on this machine", text)
        self.assertIn("no measured volume names this model", text)

    def test_a_row_inside_the_window_says_the_alert_is_mute_about_it(self):
        text = P.render([GEMINI_ROW], VOLUMES, warn=30, days=14, as_of="2026-12-08")
        self.assertIn("INSIDE THE 30d WARNING WINDOW", text)
        self.assertIn("impact == 'route'", text)


class TheLiveRepository(unittest.TestCase):
    """Asserted only in the direction a regression would move it."""

    def test_the_script_runs_and_never_fails_its_caller(self):
        proc = subprocess.run([sys.executable, str(REPO / "scripts" / "price_change_exposure.py")],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout[-800:] + proc.stderr[-400:])
        self.assertIn("price-change exposure", proc.stdout)

    def test_the_gemini_doubling_is_a_cost_row_this_script_sees(self):
        rows = P.calendar_rows(warn=30, window=400)
        self.assertIsNotNone(rows, "the calendar could not be read")
        hits = [r for r in rows if "gemini-3.8-flash" in (r.get("models") or [])]
        self.assertTrue(hits, "no cost row names gemini-3.8-flash any more — if that is a swap and "
                              "not a deletion, this test should be pointed at the new model")
        lo, hi, kind = P.multiplier(hits[0])
        self.assertEqual(kind, "uniform")
        self.assertGreaterEqual(lo, 1.0, "a price row that moves downwards is not the row this was written for")

    def test_the_route_alert_really_does_filter_cost_rows_out(self):
        """The premise of the whole script, read out of the other script's source."""
        src = (REPO / "scripts" / "route_deadline_alert.py").read_text(encoding="utf-8")
        self.assertIn('!= "route"', src,
                      "route_deadline_alert.py no longer filters to route rows; if it now prices "
                      "cost rows too, this script's reason for existing has changed")


if __name__ == "__main__":
    unittest.main(verbosity=2)

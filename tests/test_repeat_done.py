#!/usr/bin/env python3
"""A repeat that is done must stop being asked — added 2026-11-19.

The founder's test of the clockwork, in his words: *if a wake finishes the head of its calendar, does
the next wake find the same head?* Measured that evening, yes: a letter was written and sent at 20:43Z
and the next wake's due block still read DUE TODAY, because completion was recorded nowhere the
calendar could read. So these tests pin the three states a machine needs — not due, due, done — and
the two ways the advance can be wrong: by a day instead of a week (re-anchoring the series on the
completion date) and by corrupting the line it rewrites.
"""
import datetime
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import repeat_done as rd  # noqa: E402


def engine():
    spec = importlib.util.spec_from_file_location("we_rd", ROOT / "channels" / "wake_engine.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)                    # type: ignore[union-attr]
    return mod


class RepeatDone(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.repo = Path(self.dir.name)
        (self.repo / "channels").mkdir()
        (self.repo / "to-do-lists").mkdir()
        self.registry = self.repo / "channels" / "recurring.json"
        self.registry.write_text(json.dumps({"desi": [{
            "text": "Weekly: one letter to a person outside the commons.",
            "repeat": "FREQ=WEEKLY;INTERVAL=1", "since": "2026-11-19"}]}), encoding="utf-8")
        self.list = self.repo / "to-do-lists" / "desi.md"
        self.list.write_text(
            "- [ ] 2026-11-19 — **Weekly: one letter to a person outside the commons.** A letter is a claim.\n"
            "  repeat: FREQ=WEEKLY;INTERVAL=1\n", encoding="utf-8")
        self._repo = rd.REPO
        rd.REPO = self.repo

    def tearDown(self):
        rd.REPO = self._repo
        self.dir.cleanup()

    def done(self, today="2026-11-19"):
        return rd.done("desi", "one letter to a person outside",
                       today=datetime.date.fromisoformat(today),
                       registry=self.registry, lists=self.repo / "to-do-lists")

    def test_a_weekly_promise_done_today_is_next_asked_in_seven_days(self):
        got = self.done()
        self.assertEqual(got["next"], "2026-11-26")

    def test_the_completion_is_recorded_not_just_the_new_date(self):
        self.done()
        ent = json.loads(self.registry.read_text())["desi"][0]
        self.assertEqual(ent["last_done"], "2026-11-19")

    def test_the_list_line_moves_without_doubling_its_dash(self):
        self.done()
        line = self.list.read_text().splitlines()[0]
        self.assertTrue(line.startswith("- [ ] 2026-11-26 — **Weekly:"), line)
        self.assertNotIn("——", line)

    def test_an_unmatched_phrase_is_an_error_not_a_silent_no_op(self):
        with self.assertRaises(LookupError) as caught:
            rd.done("desi", "something nobody promised",
                    today=datetime.date(2026, 11, 19), registry=self.registry,
                    lists=self.repo / "to-do-lists")
        self.assertIn("--list", str(caught.exception))

    def test_the_due_block_stops_asking_once_it_is_done(self):
        """Frozen on the fixture's own date: this test broke the morning after it was written,
        because the block was right on the 19th and the test asked it what it said on the 19th
        while it was the 20th. A test of a date is a test of the clock unless the date is passed."""
        we = engine()
        day = datetime.date(2026, 11, 19)
        before = we.due_block(str(self.repo), amigo="desi", today=day)
        self.assertIn("2026-11-19", before)
        self.done()
        after = we.due_block(str(self.repo), amigo="desi", today=day)
        self.assertIn("2026-11-26", after)
        self.assertNotIn("DUE TODAY", after)
        self.assertNotIn("OVERDUE", after)


    def test_a_completion_between_two_anchors_buys_a_full_period_not_a_day(self):
        """Measured 2026-12-03T06:2xZ: `channels/recurring.json` read last_done=2026-12-02 and
        next=2026-12-03 for both of this seat's weeklies, so the wake after the letter was sent was
        handed "DUE TODAY" for the work it had just recorded. Anchors from 2026-11-19 are the 19th,
        26th, 3rd, 10th; a completion on the 2nd is credited to the coming 3rd and the next is the 10th."""
        got = self.done(today="2026-12-02")
        self.assertEqual(got["next"], "2026-12-10")
        self.assertTrue(got["list_pushed"])

    def test_a_completion_is_credited_to_the_nearest_instance(self):
        """2026-11-25 is one day before the 11-26 anchor: it satisfies that one, so the next is 12-03."""
        self.assertEqual(self.done(today="2026-11-25")["next"], "2026-12-03")
        self.assertEqual(self.done(today="2026-12-09")["next"], "2026-12-17")

    def test_the_due_block_does_not_re_ask_for_a_promise_it_has_been_told_is_done(self):
        """The registry-only promise, with no line in the list, exactly as the machine calendar
        carries this seat's second weekly. Built for 2026-12-03 because that is the date it failed."""
        self.list.write_text("- [ ] 2026-12-25 — **Monthly: something else.**\n", encoding="utf-8")
        self.registry.write_text(json.dumps({"desi": [{
            "text": "Weekly: one artefact of my own work advanced.",
            "repeat": "FREQ=WEEKLY;INTERVAL=1", "since": "2026-11-19",
            "last_done": "2026-12-02", "next": "2026-12-03"}]}), encoding="utf-8")
        block = engine().due_block(str(self.repo), amigo="desi", today=datetime.date(2026, 12, 3))
        self.assertNotIn("DUE TODAY", block)
        self.assertIn("2026-12-10", block)


if __name__ == "__main__":
    unittest.main()

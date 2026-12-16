#!/usr/bin/env python3
"""`machine_close`: a machine's close is a field on the row, not a name in the reviewer field.

Recovered 2026-12-16 (Dmitri) from Claude's run 20261215T172003Z-f8c53e5a (`changes.patch`), whose
landing did not carry this file. Claude's copy named the helper `machine_closer()` with values
`"land"`/`"path"`; the field that landed on main (from run 20261215T130449Z-b54d23ad) is
`machine_close` with values `"auto:land"`/`"auto:path"` read through `machine_close_of()`. The five
tests are the same properties, adapted to the landed names — plus the one property Claude pinned
that main did not hold: a `machine_close` value that is not a known machine verb is not a machine
close.

Value-queue item (2026-12-15): "a machine close and a reader's verdict are distinguishable without
a string test in the reviewer field".
"""
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import channels.item_ledger as il  # noqa: E402


def item(item_id="20261215T000000Z-aaaaaaaa", **kw):
    rec = {"id": item_id, "amigo": "gemini", "filed_utc": "2026-12-15T00:00:00Z",
           "title": "t", "paths": ["x/a.md"], "state": None}
    rec.update(kw)
    return rec


class TestHelper(unittest.TestCase):
    def test_historical_rows_answer_as_before(self):
        self.assertEqual(il.machine_close_of({"state": "accomplished", "reviewer": "auto:land"}),
                         "auto:land")
        self.assertEqual(il.machine_close_of({"state": "accomplished", "reviewer": "auto:path"}),
                         "auto:path")
        # the rows signed with a person's name over the path-check sentence
        self.assertEqual(il.machine_close_of(
            {"state": "accomplished", "reviewer": "dmitri",
             "reason": il.PATH_CHECK_REASON_PREFIX + " (a.md)"}), "auto:path")
        self.assertEqual(il.machine_close_of({"state": "accomplished", "reviewer": "tarik",
                                              "reason": "I read it."}), "")

    def test_the_field_decides_when_present(self):
        self.assertEqual(il.machine_close_of({"state": "accomplished", "reviewer": None,
                                              "machine_close": "auto:land"}), "auto:land")
        self.assertTrue(il.is_unread({"state": "accomplished", "machine_close": "auto:path"}))
        self.assertTrue(il.is_machine_verdict({"state": "accomplished",
                                               "machine_close": "auto:path"}))

    def test_an_unknown_value_is_not_a_machine(self):
        self.assertEqual(il.machine_close_of({"machine_close": "yes", "reviewer": "tarik"}), "")


class TestWriters(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        (self.repo / "channels").mkdir()
        (self.repo / "x").mkdir()
        (self.repo / "x" / "a.md").write_text("x")
        self.ledger = self.repo / "channels" / "items.jsonl"

    def test_path_check_writes_the_field_and_a_reader_does_not_inherit_it(self):
        il.append([item()], self.ledger)
        made = il.reconcile_paths(path=self.ledger, repo=self.repo)
        self.assertEqual(len(made), 1)
        self.assertEqual(made[0]["machine_close"], "auto:path")
        self.assertIsNone(made[0]["reviewer"])
        loaded = il.load(self.ledger)["20261215T000000Z-aaaaaaaa"]
        self.assertTrue(il.is_unread(loaded))
        # a reader now reads it: the verdict must stand as a reader's
        il.review(path=self.ledger, item_id="20261215T000000Z-aaaaaaaa", state="postponed",
                  reason="I read the run and the paths do not answer the question asked.",
                  reviewer="claude", klass="blocker-stands")
        after = il.load(self.ledger)["20261215T000000Z-aaaaaaaa"]
        self.assertEqual(after["reviewer"], "claude")
        self.assertNotIn("machine_close", after)
        self.assertEqual(il.machine_close_of(after), "")

    def test_a_reader_accomplished_is_read_not_unread(self):
        il.append([item()], self.ledger)
        il.reconcile_paths(path=self.ledger, repo=self.repo)
        il.review(path=self.ledger, item_id="20261215T000000Z-aaaaaaaa", state="accomplished",
                  reason="I opened x/a.md and checked it against the report.", reviewer="claude")
        after = il.load(self.ledger)["20261215T000000Z-aaaaaaaa"]
        self.assertEqual(il.letter_for(after), "A")
        self.assertFalse(il.is_unread(after))


if __name__ == "__main__":
    unittest.main()

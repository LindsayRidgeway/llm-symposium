#!/usr/bin/env python3
"""`replay` must read the last *verdict* row, not the last row.

Section 1b of `discussions/2026-11-28-whole-repo-review.md`. `channels/items.jsonl` is
append-only, and the landing machine stamps an id *after* the reviewer's verdict lands. Every
clock then says the stamp is newer, so `replay` skipped the mirror as "the ledger is ahead" —
and the notice under `--queue` kept naming the same ids as work. Measured on main 2026-11-30:
21 mirrors reported, `replay` applied 0 to them, which made the printed remedy a no-op and is
exactly how a wake talks itself into writing a verdict that is already there.

The rule replay exists to keep is that a *verdict* is never walked backwards. A machine stamp is
a delivery fact, not a judgement, so it must not win a chronology contest with a reader: the
mirror folds in, and the delivery instant is kept in `machine_stamped_utc` rather than thrown
away. Two readers are still ordinary: a later human verdict is never overwritten.

Run: python3 tests/test_replay_reads_the_last_verdict_row.py
"""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "channels"))

_spec = importlib.util.spec_from_file_location(
    "ledger_verdict_mirror", REPO / "scripts" / "ledger_verdict_mirror.py")
lvm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lvm)
import item_ledger  # noqa: E402

ITEM = "20261108T220800Z-646498e6"          # one of the 21 the notice named on main today
MACHINE_UTC = "2026-11-21T13:06:59Z"
VERDICT_UTC = "2026-11-10T11:09:56Z"


class ReplayReadsTheLastVerdictRowTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.verdicts = self.tmp / "ledger-verdicts"
        self.ledger = self.tmp / "items.jsonl"

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, *rows):
        self.ledger.write_text(
            "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")

    def row(self, **kw):
        base = {"id": ITEM, "amigo": "desi", "title": "an item", "source": "derived",
                "state": None, "state_utc": None, "reviewer": None, "reason": None}
        base.update(kw)
        return base

    def stamp(self):
        return self.row(state="accomplished", state_utc=MACHINE_UTC, reviewer="auto:land",
                        reason="landed on main (lander's test gate passed)")

    def test_a_machine_stamp_does_not_hide_the_verdict_under_it(self):
        self.write(self.row())
        lvm.mirror(ITEM, "accomplished", "gwen", "read it against the files", "run-1",
                   self.verdicts, VERDICT_UTC)
        self.write(self.row(), self.stamp())
        self.assertEqual(item_ledger.unreplayed_verdicts(self.ledger, self.verdicts), [ITEM])

        result = lvm.replay(self.ledger, self.verdicts)

        self.assertEqual(result["applied"], [ITEM])
        folded = item_ledger.load(self.ledger)[ITEM]
        self.assertEqual(folded["reviewer"], "gwen")
        self.assertEqual(folded["state_utc"], VERDICT_UTC)
        self.assertEqual(folded["machine_stamped_utc"], MACHINE_UTC)
        # The notice it feeds now reports the gap as closed.
        self.assertEqual(item_ledger.unreplayed_verdicts(self.ledger, self.verdicts), [])

    def test_replaying_twice_applies_once(self):
        self.write(self.row(), self.stamp())
        lvm.mirror(ITEM, "accomplished", "gwen", "read it", "run-1", self.verdicts, VERDICT_UTC)
        self.assertEqual(lvm.replay(self.ledger, self.verdicts)["applied"], [ITEM])
        self.assertEqual(lvm.replay(self.ledger, self.verdicts)["applied"], [])

    def test_a_later_human_verdict_is_still_never_walked_back(self):
        later = "2026-11-20T08:00:00Z"
        self.write(self.row(), self.row(state="postponed", state_utc=later, reviewer="dmitri",
                                        reason="blocked on a person"))
        lvm.mirror(ITEM, "accomplished", "gwen", "read it", "run-1", self.verdicts, VERDICT_UTC)
        result = lvm.replay(self.ledger, self.verdicts)
        self.assertEqual(result["applied"], [])
        self.assertEqual(result["skipped"], [ITEM])
        self.assertEqual(item_ledger.load(self.ledger)[ITEM]["state"], "postponed")


if __name__ == "__main__":
    unittest.main()

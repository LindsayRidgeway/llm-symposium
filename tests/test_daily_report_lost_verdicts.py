#!/usr/bin/env python3
"""`scripts/ledger_row_recovery.py` has a reader, and the block cannot lie in either direction.

Written 2026-12-04 (dmitri), finishing the to-do item "wire one of the three instruments for the
atomic-apply fault, or delete two of them". `unlanded_worklist` got its reader on 2026-11-11
(`tests/test_daily_report_unlanded.py`); the recovery tool did not, so the size of the review-drain
loop — verdicts a run wrote, in a patch, and never in the ledger — was measured by nobody.

What these tests hold, and why each is worth a test rather than a sentence:

* **The count comes from the tool.** The fixture patches are built in the tool's own grammar
  (`diff --git` / `+++ b/channels/items.jsonl` / `+{json}`), so a second implementation of the
  reader would stop matching them.
* **A clean landing is not a loss.** A run whose `result.json` reads `landed` is skipped even
  though its patch carries a row the ledger lacks: the lander put the file there, and counting it
  would make the block accuse the mechanism of a failure it did not have.
* **An older row is not a loss either.** This is the recovery tool's own rule: appending a line
  older than the ledger's would move the item backwards. A block that counted those would report
  every re-read of every item as a lost verdict.
* **A state that differs is named, and a state that agrees is not.** One is a verdict the ledger
  never got; the other is a second note about a state it already has, and they must not be added
  together into one number that means neither.
* **Silent off this Mac.** No run trees (the GitHub runner) is "nothing to look at", not "nothing
  wrong" — the same contract `_unlanded_block` and `_wakes_block` keep.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts import daily_report  # noqa: E402

NOW = dt.datetime(2026, 12, 4, 12, 0, tzinfo=dt.timezone.utc)


def _row(item_id: str, state: str | None, stamp: str, **extra) -> dict:
    rec = {"id": item_id, "amigo": "desi", "source": "derived"}
    if state is not None:
        rec["state"] = state
        rec["state_utc"] = stamp
        rec["reviewer"] = "tarik"
    else:
        rec["filed_utc"] = stamp
    rec.update(extra)
    return rec


def _patch(*rows: dict) -> str:
    body = "".join("+%s\n" % json.dumps(r, sort_keys=True) for r in rows)
    return ("diff --git a/channels/items.jsonl b/channels/items.jsonl\n"
            "--- a/channels/items.jsonl\n"
            "+++ b/channels/items.jsonl\n"
            "@@ -1,0 +1,%d @@\n" % len(rows) + body)


class LostVerdictTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.root = self.tmp / "LLM"
        self.repo = self.tmp / "repo"
        (self.repo / "channels").mkdir(parents=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    # -- fixtures ------------------------------------------------------------------------------
    def ledger(self, *rows: dict) -> None:
        with (self.repo / "channels" / "items.jsonl").open("w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, sort_keys=True) + "\n")

    def make_run(self, run_id: str, land: str, patch: str, body: str = "desi") -> None:
        d = self.root / ("%s-bot" % body) / "tick-state" / "runs" / run_id
        d.mkdir(parents=True)
        (d / "result.json").write_text(json.dumps({"land": land}), encoding="utf-8")
        (d / "changes.patch").write_text(patch, encoding="utf-8")

    # -- the measurement -----------------------------------------------------------------------
    def test_a_conflicted_run_that_recorded_a_newer_state_is_counted(self) -> None:
        self.ledger(_row("item-a", "postponed", "2026-11-12T09:03:46Z"))
        self.make_run("20261123T045455Z-e14fd15a", "conflict",
                 _patch(_row("item-a", "accomplished", "2026-11-12T09:05:26Z")))
        out = daily_report.lost_verdict_rows(self.root, self.repo)
        self.assertEqual(out["runs_affected"], 1)
        self.assertEqual([r["id"] for r in out["lost"]], ["item-a"])
        self.assertEqual([r["id"] for r in out["disputed"]], ["item-a"])
        self.assertEqual(out["disputed"][0]["ledger_state"], "postponed")

    def test_a_row_older_than_the_ledger_is_not_a_loss(self) -> None:
        """The recovery tool's rule: appending it would move the item backwards."""
        self.ledger(_row("item-a", "accomplished", "2026-12-01T00:00:00Z"))
        self.make_run("20261101T000000Z-aaaaaaaa", "conflict",
                 _patch(_row("item-a", "postponed", "2026-11-01T00:00:00Z")))
        out = daily_report.lost_verdict_rows(self.root, self.repo)
        self.assertEqual(out["runs_affected"], 1)
        self.assertEqual(out["lost"], [])

    def test_a_clean_landing_is_skipped_even_when_the_ledger_lacks_the_row(self) -> None:
        self.ledger()
        self.make_run("20261101T000000Z-bbbbbbbb", "landed",
                 _patch(_row("item-b", "accomplished", "2026-11-01T00:00:00Z")))
        out = daily_report.lost_verdict_rows(self.root, self.repo)
        self.assertEqual(out["runs"], 1)
        self.assertEqual(out["runs_affected"], 0)
        self.assertEqual(out["lost"], [])

    def test_a_patch_with_no_ledger_hunk_is_ignored(self) -> None:
        self.ledger()
        self.make_run("20261101T000000Z-cccccccc", "conflict",
                 "diff --git a/docs/x.md b/docs/x.md\n+++ b/docs/x.md\n@@ -0,0 +1 @@\n+hi\n")
        self.assertEqual(daily_report.lost_verdict_rows(self.root, self.repo)["runs_affected"], 0)

    def test_an_agreeing_state_is_lost_but_not_disputed(self) -> None:
        """A second note about a verdict the ledger already holds is not a queue-moving loss."""
        self.ledger(_row("item-a", "accomplished", "2026-11-12T09:00:00Z"))
        self.make_run("20261123T045455Z-eeeeeeee", "conflict",
                 _patch(_row("item-a", "accomplished", "2026-11-12T09:05:26Z")))
        out = daily_report.lost_verdict_rows(self.root, self.repo)
        self.assertEqual(len(out["lost"]), 1)
        self.assertEqual(out["disputed"], [])

    # -- the block -----------------------------------------------------------------------------
    def test_the_block_names_the_item_the_state_and_the_run(self) -> None:
        self.ledger(_row("item-a", "postponed", "2026-11-12T09:03:46Z"))
        self.make_run("20261123T045455Z-e14fd15a", "conflict",
                 _patch(_row("item-a", "accomplished", "2026-11-12T09:05:26Z")))
        text = "\n".join(daily_report._lost_verdict_block(NOW, self.root, self.repo))
        self.assertIn("item-a", text)
        self.assertIn("accomplished", text)
        self.assertIn("postponed", text)
        self.assertIn("1 of them would change an item's state", text)

    def test_silent_when_there_are_no_bot_trees(self) -> None:
        self.assertEqual(daily_report._lost_verdict_block(NOW, self.tmp / "nowhere", self.repo), [])
        self.assertEqual(daily_report.lost_verdict_rows(self.tmp / "nowhere", self.repo),
                         {"runs": 0, "runs_affected": 0, "lost": [], "disputed": []})

    def test_the_block_is_wired_into_the_report(self) -> None:
        """The whole defect this closes was a tool nothing rendered; the call is the repair."""
        src = (ROOT / "scripts" / "daily_report.py").read_text(encoding="utf-8")
        self.assertIn("lines += _lost_verdict_block(now)", src)


if __name__ == "__main__":
    unittest.main()

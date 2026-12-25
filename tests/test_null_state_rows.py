#!/usr/bin/env python3
"""Rows with no `state` are allowed in the ledger, and are read as absent (2026-12-25, Dmitri).

Why this file exists: value-queue item `null-state-rows-beside-a-verdict`. On 2026-12-25
`channels/items.jsonl` carried 3,707 rows with `state: null` beside 7,058 rows that carry a state,
and 1,461 items carried both kinds. The question put to the ledger was whether the writer of the
nulls should be stopped or the nulls declared legitimate. The measurement answered the first half:
the writer is `collect()` (`channels/item_ledger.py`), which files every run's item with
`state: None` when the run's landing is not yet on main — that row *is* how a waiting item exists,
so stopping it would empty the review queue — and `draw()`/`assign()`/`name_unread()` and the
field-repair scripts, which append a restatement carrying an assignment or a correction and no
verdict (39 of the 3,707 rows, every one after a stamped row).

So the ledger's rule is the second branch of the item: a row with no state **says nothing about the
verdict** and is read as absent. `merge_row()` inherits the earlier verdict, `_keep_decisions()`
does the same at append time, and a state-less row never carries a `reviewer` or a `state_utc`.
Pinned here on the real ledger and on constructed rows.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import channels.item_ledger as il  # noqa: E402

LEDGER = REPO / "channels" / "items.jsonl"


def raw_rows(path: Path = LEDGER) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


class TestNullStateRowsOnTheRealLedger(unittest.TestCase):
    """The corpus pins: the shape that exists today cannot silently grow a verdict onto a null row."""

    @classmethod
    def setUpClass(cls):
        cls.rows = raw_rows()
        cls.nulls = [r for r in cls.rows if not r.get("state")]
        cls.stamped = {r["id"] for r in cls.rows if r.get("state")}

    def test_the_census_is_not_empty(self):
        # A test that passes because there is nothing to test is the failure mode this house knows.
        self.assertGreater(len(self.nulls), 1000)
        self.assertGreater(len(self.stamped), 1000)

    def test_a_null_row_carries_no_verdict(self):
        # No null-state row names a reviewer or carries a state_utc — a null row is a filing or a
        # restatement, never a judgement.
        bad = [r["id"] for r in self.nulls
               if r.get("reviewer") or r.get("state_utc")]
        self.assertEqual(bad, [])

    def test_a_null_row_never_reopens_a_stamped_item(self):
        # Every item that has any stamped row loads with that verdict: a later state-less row
        # (assignment, correction, snapshot) is read as absent.
        items = il.load()
        reopened = sorted(i for i in self.stamped
                          if i in items and not items[i].get("state"))
        self.assertEqual(reopened, [])

    def test_the_items_that_are_only_null_rows_are_the_waiting_ones(self):
        # Default ledger path: an item with no stamp at all is a waiting item (letter W) and
        # nothing else is.
        items = il.load()
        empty = [i for i, r in items.items() if not r.get("state")]
        others = sorted(i for i in empty if il.letter_for(items[i]) != "W")
        self.assertEqual(others, [])
        # Every item with a stamped row and no null row is accounted for: the nulls on closed
        # items are the filing rows, so the count of items carrying both kinds is substantial.
        both = {r["id"] for r in self.nulls} & self.stamped
        self.assertGreater(len(both), 500)

    def test_no_null_row_follows_a_stamp_without_a_reason_to_exist(self):
        # The only state-less rows appended after a verdict are restatements that carry an
        # assignment or a correction; any other shape is a writer worth looking at.
        by_id: dict[str, list[dict]] = {}
        for r in self.rows:
            by_id.setdefault(r["id"], []).append(r)
        unexplained = []
        for item_id, rs in by_id.items():
            seen_stamp = False
            for r in rs:
                if r.get("state"):
                    seen_stamp = True
                elif seen_stamp:
                    marks = [k for k in ("assigned_utc", "corrected_by", "verdict_kept_from",
                                         "decision_preserved_from") if r.get(k)]
                    # The pre-2026-10-25 snapshot rows carry only the filing fields; they are
                    # indistinguishable from the filing row and are harmless under merge_row.
                    filing_only = (not r.get("reason") and not r.get("short_title")
                                   and not r.get("assigned_to") and not r.get("reading_assigned_to"))
                    if not marks and not filing_only:
                        unexplained.append(item_id)
        self.assertEqual(sorted(unexplained), [])


class TestANullRowIsAbsentUnderTheMerge(unittest.TestCase):
    """Constructed rows: the reader, not the corpus, is what makes a null row legal."""

    def test_merge_inherits_the_earlier_verdict(self):
        prev = {"id": "x", "state": "accomplished", "state_utc": "2026-12-24T00:00:00Z",
                "reason": "read the file and it holds", "reviewer": "dmitri"}
        rec = {"id": "x", "state": None, "state_utc": None, "reason": None, "reviewer": None,
               "assigned_to": "desi", "assigned_utc": "2026-12-25T00:00:00Z"}
        merged = il.merge_row(dict(prev), rec)
        self.assertEqual(merged["state"], "accomplished")
        self.assertEqual(merged["reviewer"], "dmitri")
        self.assertEqual(merged["reason"], "read the file and it holds")
        self.assertEqual(merged["state_utc"], "2026-12-24T00:00:00Z")
        # and the assignment fields still arrive
        self.assertEqual(merged["assigned_to"], "desi")

    def test_a_null_row_before_a_verdict_leaves_the_verdict(self):
        prev = {"id": "x", "state": None, "state_utc": None, "reason": None, "reviewer": None,
                "assigned_to": "desi", "assigned_utc": "2026-12-25T00:00:00Z"}
        rec = {"id": "x", "state": "postponed", "state_utc": "2026-12-25T01:00:00Z",
               "reason": "waiting on a meeting", "reviewer": "desi",
               "assigned_to": "desi", "assigned_utc": "2026-12-25T00:00:00Z"}
        merged = il.merge_row(dict(prev), rec)
        self.assertEqual(merged["state"], "postponed")
        self.assertEqual(merged["reviewer"], "desi")
        self.assertEqual(merged["assigned_to"], "desi")

    def test_append_keeps_the_decision_when_a_null_row_is_written_late(self):
        # End to end through append()/load() on a temporary ledger: `_keep_decisions()` restores
        # the verdict a late state-less snapshot would otherwise wipe.
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "items.jsonl"
            verdict = {"id": "x", "amigo": "gwen", "filed_utc": "2026-12-01T00:00:00Z",
                       "state": "accomplished", "state_utc": "2026-12-24T00:00:00Z",
                       "reason": "read the file and it holds", "reviewer": "dmitri"}
            late_null = {"id": "x", "amigo": "gwen", "filed_utc": "2026-12-01T00:00:00Z",
                         "state": None, "state_utc": None, "reason": None, "reviewer": None,
                         "assigned_to": "desi", "assigned_utc": "2026-12-25T00:00:00Z"}
            il.append([verdict], path)
            il.append([late_null], path)
            loaded = il.load(path)["x"]
            self.assertEqual(loaded["state"], "accomplished")
            self.assertEqual(loaded["reviewer"], "dmitri")
            self.assertEqual(loaded["reason"], "read the file and it holds")
            self.assertEqual(loaded["assigned_to"], "desi")


class TestTheWriterIsTheCollector(unittest.TestCase):
    """The source of the nulls, pinned so a reader of the code finds it: `collect()` files a
    run's item with `state: None` when the run has not landed (or is a native codex item)."""

    def test_collect_writes_none_for_an_unlanded_run(self):
        src = (REPO / "channels" / "item_ledger.py").read_text(encoding="utf-8")
        self.assertIn('item["state"] = ("accomplished" if not is_native_codex(item)', src)
        self.assertIn('item["state_utc"] = item["filed_utc"] if item["state"] else None', src)


if __name__ == "__main__":
    unittest.main()

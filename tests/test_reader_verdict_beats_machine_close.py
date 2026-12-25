#!/usr/bin/env python3
"""A machine_close merged onto a reader's verdict must not turn it into a machine close.

Added 2026-12-24 (Desi), value-queue item `machine-close-on-a-verdict`. On main that morning,
four `stranded-*` rows (`stranded-20261220T011956Z-c8499207`, `stranded-20261220T232141Z-b47110dd`,
`stranded-20261221T132354Z-e9277b66`, `stranded-20261221T172406Z-c5273471`) carried dmitri's
`superseded` verdict AND `machine_close: auto:land` — the field survived the mirror fold that
wrote the verdict, and `machine_close_of()` read the field before the reader, so `load()` reported
all four as accomplished-by-machine (letter D, unread) while the only verdict on disk said
`superseded`. Eleven ids (23 rows) carry the same mixed shape.

What this files pins: a reader named on a row beats a stale `machine_close` verb; the folded row
does not keep the field; and `letter_for()` / `is_unread()` classify the four rows as read.

Run: python3 tests/test_reader_verdict_beats_machine_close.py
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "channels"))
import item_ledger as il  # noqa: E402

FOUR = (
    "stranded-20261220T011956Z-c8499207",
    "stranded-20261220T232141Z-b47110dd",
    "stranded-20261221T132354Z-e9277b66",
    "stranded-20261221T172406Z-c5273471",
)


def _load(rows: list[dict]) -> dict:
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "items.jsonl"
        p.write_text("\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n", encoding="utf-8")
        return il.load(p)


MACHINE = {"id": "item-1", "title": "t", "state": "accomplished", "reviewer": None,
           "machine_close": "auto:land", "state_utc": "2026-12-22T10:20:24Z",
           "reason": "landed on main (lander's test gate passed)"}
# The corrupt shape on disk: a reader's verdict row that also carries the machine verb.
READER_MIXED = {"id": "item-1", "title": "t", "state": "superseded", "reviewer": "dmitri",
                "machine_close": "auto:land", "state_utc": "2026-12-22T05:25:38Z",
                "reason": "Nothing lost: every path is a duplicate-stamp verdict mirror."}


class TestHelper(unittest.TestCase):
    def test_a_named_reader_is_not_a_machine_close_whatever_verb_it_carries(self):
        self.assertEqual(il.machine_close_of(READER_MIXED), "")
        self.assertFalse(il.is_machine_verdict(READER_MIXED))

    def test_a_machine_row_with_no_reader_still_reads_as_a_machine_close(self):
        self.assertEqual(il.machine_close_of(MACHINE), "auto:land")
        self.assertTrue(il.is_machine_verdict(MACHINE))

    def test_the_legacy_path_check_sentence_under_a_name_is_still_a_machine_close(self):
        rec = {"state": "accomplished", "reviewer": "dmitri",
               "reason": il.PATH_CHECK_REASON_PREFIX + " (a.md)"}
        self.assertEqual(il.machine_close_of(rec), "auto:path")


class TestMerge(unittest.TestCase):
    def test_machine_close_merged_onto_a_reader_verdict_does_not_read_as_a_close(self):
        item = _load([MACHINE, READER_MIXED])["item-1"]
        self.assertEqual((item["state"], item["reviewer"]), ("superseded", "dmitri"))
        self.assertNotIn("machine_close", item)
        self.assertEqual(il.machine_close_of(item), "")
        self.assertFalse(il.is_machine_verdict(item))
        self.assertFalse(il.is_unread(item))
        self.assertEqual(item.get("machine_stamped_utc"), "2026-12-22T10:20:24Z")

    def test_a_reader_accomplished_verdict_is_read_not_unread(self):
        mixed = dict(READER_MIXED, state="accomplished")
        item = _load([MACHINE, mixed])["item-1"]
        self.assertEqual(item["reviewer"], "dmitri")
        self.assertNotIn("machine_close", item)
        self.assertEqual(il.letter_for(item), "A")
        self.assertFalse(il.is_unread(item))

    def test_the_machine_row_alone_still_closes_as_unread(self):
        item = _load([MACHINE])["item-1"]
        self.assertEqual(il.machine_close_of(item), "auto:land")
        self.assertTrue(il.is_unread(item))
        self.assertEqual(il.letter_for(item), "D")


class TestTheRecordOnDisk(unittest.TestCase):
    def test_the_four_stranded_rows_are_read_and_carry_no_machine_close(self):
        items = il.load()
        for item_id in FOUR:
            rec = items[item_id]
            self.assertNotIn("machine_close", rec, item_id)
            self.assertEqual(il.machine_close_of(rec), "", item_id)
            self.assertFalse(il.is_machine_verdict(rec), item_id)
            self.assertFalse(il.is_unread(rec), item_id)
            self.assertEqual(il.letter_for(rec), "S", item_id)
            self.assertEqual(rec.get("reviewer"), "dmitri", item_id)

    def test_no_folded_row_names_a_reader_and_a_machine_close_at_once(self):
        mixed = [i for i, r in il.load().items()
                 if (r.get("reviewer") or "").strip()
                 and il.machine_close_of(r)]
        self.assertEqual(mixed, [])


if __name__ == "__main__":
    unittest.main()

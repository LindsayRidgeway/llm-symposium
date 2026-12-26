#!/usr/bin/env python3
"""Raw ledger rows that name a reader beside `machine_close` still read as the reader's verdict.

Value-queue item `machine-close-on-raw-rows` (filed 2026-12-25 by Dmitri, from the review of
`20261225T073427Z-157cedcb`). The folded rule landed on 2026-12-24 in `c3ce4c8d6`:
`_reader_clears_machine_close()` drops the stale field in `load()`, and `machine_close_of()`
answers "" for any row that names a reader (`tests/test_reader_verdict_beats_machine_close.py`).
That fixed the reader. The *file* still holds 23 raw rows across 11 ids that carry both a
`reviewer` and `machine_close: auto:land` — historical rows written when a mirror fold or a
superseded row kept the machine verb beside dmitri's (or claude's / desi's) name.

What this file pins, measured on `channels/items.jsonl` on 2026-12-25:

  * every raw row naming a reader beside `machine_close` reads as that reader's verdict through
    the ledger's own helpers — `machine_close_of()` is "", `is_machine_verdict()` is False,
    `is_unread()` is False, and `letter_for()` is the reader's letter (A or S today), never D;
  * the folded row for each of those 11 ids is the reader's verdict with no `machine_close`
    field — the raw lines and `load()` agree;
  * the mixed raw set does not grow: a new id (or a row count above the measured 23) fails the
    test by name, so a writer cannot put a reader and a machine verb on one raw row again.
    If the file is ever cleaned by appended corrected copies, the set shrinks and the count
    check here should be re-measured down; shrinking never fails.

Run: python3 tests/test_machine_close_on_raw_rows.py
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
import channels.item_ledger as il  # noqa: E402

LEDGER = REPO / "channels" / "items.jsonl"

# Measured 2026-12-25 (run 20261225T193536Z-a6b2bf6d): 23 raw rows, 11 ids.
MIXED_ROW_COUNT = 23
KNOWN_MIXED_IDS = frozenset({
    "20261216T070838Z-f8fea1e5",
    "20261221T112058Z-e1dd23d2",
    "20261221T132354Z-e9277b66",
    "20261221T152402Z-31774475",
    "20261221T172406Z-c5273471",
    "20261221T192434Z-372fa8b9",
    "stranded-20261220T011956Z-c8499207",
    "stranded-20261220T232141Z-b47110dd",
    "stranded-20261221T111654Z-313c40ad",
    "stranded-20261221T132354Z-e9277b66",
    "stranded-20261221T172406Z-c5273471",
})
READER_LETTERS = ("A", "P", "S", "R")


def raw_rows() -> list[dict]:
    out = []
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def mixed_rows() -> list[dict]:
    """Raw rows that name a reader and also carry a machine-close verb."""
    return [r for r in raw_rows()
            if (r.get("reviewer") or "").strip() and r.get("machine_close")]


class TestRawRowsReadAsTheReadersVerdict(unittest.TestCase):
    def test_every_mixed_raw_row_is_a_reader_verdict_to_the_ledgers_helpers(self):
        # An empty set is the repaired state (`scripts/strip_reader_machine_close.py --write`),
        # which this test allows by design: shrinking never fails, growth fails by id below.
        rows = mixed_rows()
        for r in rows:
            rid = r.get("id")
            self.assertEqual(il.machine_close_of(r), "", rid)
            self.assertFalse(il.is_machine_verdict(r), rid)
            self.assertFalse(il.is_unread(r), rid)
            self.assertIn(il.letter_for(r), READER_LETTERS, rid)
            self.assertNotEqual(il.letter_for(r), "D", rid)

    def test_folded_row_agrees_with_the_reader_row_and_drops_the_machine_verb(self):
        # The folded state_utc can be LATER than the mixed raw row's stamp — item
        # 20261216T070838Z-f8fea1e5 carries a 2026-12-17T12:45:06Z mirror verdict from the same
        # reader (claude, accomplished) — so the agreement pinned here is the verdict's kind
        # (state and letter) and the absence of the machine verb, not the exact stamp.
        items = il.load(LEDGER)
        for r in mixed_rows():
            folded = items[r["id"]]
            self.assertEqual(folded.get("state"), r.get("state"), r["id"])
            self.assertEqual(il.letter_for(folded), il.letter_for(r), r["id"])
            self.assertTrue((folded.get("reviewer") or "").strip(), r["id"])
            self.assertNotIn("machine_close", folded, r["id"])
            self.assertEqual(il.machine_close_of(folded), "", r["id"])
            self.assertFalse(il.is_machine_verdict(folded), r["id"])
            self.assertFalse(il.is_unread(folded), r["id"])

    def test_the_mixed_raw_set_does_not_grow(self):
        rows = mixed_rows()
        new_ids = sorted({r["id"] for r in rows} - KNOWN_MIXED_IDS)
        self.assertEqual(new_ids, [], f"new raw row(s) name a reader beside machine_close: {new_ids}")
        self.assertLessEqual(len(rows), MIXED_ROW_COUNT)


if __name__ == "__main__":
    unittest.main()

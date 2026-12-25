#!/usr/bin/env python3
"""No raw ledger row names a reader beside `machine_close` (2026-12-25, Dmitri).

Value-queue item `machine-close-on-raw-rows`. The folded rule landed in c3ce4c8d6
(`tests/test_reader_verdict_beats_machine_close.py`): a reader named on a row beats a stale
`machine_close` verb, and the merged copy drops the field. That pinned the *reader*; this file
pins the *file*. On 2026-12-25 `channels/items.jsonl` carried 23 raw rows across 11 ids with
both a named `reviewer` and `machine_close: auto:land` — so a raw-line consumer (a grep or a
script that reads jsonl lines without folding) still saw a machine close over a person's
verdict. `scripts/strip_reader_machine_close.py` removed the stale field from those 23 lines
in place, leaving reviewer, state, state_utc and machine_stamped_utc untouched.

Pinned here: the 11 ids carry a reader's verdict on every raw row that has a state, and no
raw row anywhere in the file names a reader beside machine_close.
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
RAW = [json.loads(line) for line in LEDGER.read_text(encoding="utf-8").splitlines()
       if line.strip()]

# The eleven ids measured on 2026-12-25 before the repair (23 raw rows).
ELEVEN = (
    "20261216T070838Z-f8fea1e5",
    "20261221T132354Z-e9277b66",
    "20261221T152402Z-31774475",
    "20261221T172406Z-c5273471",
    "20261221T192434Z-372fa8b9",
    "stranded-20261220T011956Z-c8499207",
    "stranded-20261220T232141Z-b47110dd",
    "stranded-20261221T132354Z-e9277b66",
    "stranded-20261221T172406Z-c5273471",
    "20261221T112058Z-e1dd23d2",
    "stranded-20261221T111654Z-313c40ad",
)


class TestTheRawFile(unittest.TestCase):
    def test_no_raw_row_names_a_reader_beside_machine_close(self):
        mixed = [r["id"] for r in RAW
                 if (r.get("reviewer") or "").strip()
                 and r["reviewer"] not in il.MACHINE_REVIEWERS
                 and not il.is_path_check(r)
                 and r.get(il.MACHINE_CLOSE_FIELD)]
        self.assertEqual(sorted(set(mixed)), [])

    def test_the_eleven_ids_read_as_a_readers_verdict_on_their_raw_rows(self):
        # Every one of the eleven still has raw rows naming a reader, and every reader-named row
        # is read as that reader's verdict: no machine_close field, no machine verb, not a
        # machine verdict. Rows that name no reader (the lander's own stamped rows) are untouched
        # and still read as machine closes, which is what they are.
        for item_id in ELEVEN:
            rows = [r for r in RAW if r["id"] == item_id and r.get("state")]
            readers = [r for r in rows if (r.get("reviewer") or "").strip()]
            self.assertTrue(readers, item_id)
            for r in readers:
                self.assertNotIn(il.MACHINE_CLOSE_FIELD, r, item_id)
                self.assertEqual(il.machine_close_of(r), "", item_id)
                self.assertFalse(il.is_machine_verdict(r), item_id)
            machines = [r for r in rows if not (r.get("reviewer") or "").strip()]
            for r in machines:
                self.assertEqual(il.machine_close_of(r), "auto:land", item_id)

    def test_the_repair_moved_no_decision(self):
        # The folded verdict of every one of the eleven is still a reader's verdict: load() names
        # a reader, `machine_close_of()` is empty and `is_machine_verdict()` is false, and the
        # folded state_utc is one a reader-named raw row actually carries. The machine's delivery
        # instant is still recorded on the raw rows that carried it.
        items = il.load()
        for item_id in ELEVEN:
            item = items[item_id]
            self.assertTrue((item.get("reviewer") or "").strip(), item_id)
            self.assertEqual(il.machine_close_of(item), "", item_id)
            self.assertFalse(il.is_machine_verdict(item), item_id)
            self.assertIn(item["state"], ("accomplished", "superseded"), item_id)
            readers = [r for r in RAW if r["id"] == item_id and r.get("state")
                       and (r.get("reviewer") or "").strip()]
            self.assertTrue(any(r["state_utc"] == item["state_utc"]
                                and r["reviewer"] == item["reviewer"] for r in readers), item_id)
            self.assertTrue(any(r.get("machine_stamped_utc") for r in readers), item_id)

    def test_the_repair_tool_finds_nothing_left_to_do(self):
        sys.path.insert(0, str(REPO / "scripts"))
        import strip_reader_machine_close as srm  # noqa: E402
        self.assertEqual(srm.scan(LEDGER), [])
        self.assertTrue(srm.__doc__ and "machine_close" in srm.__doc__)


if __name__ == "__main__":
    unittest.main()

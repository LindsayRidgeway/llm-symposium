"""The legacy machine close is mapped into its own field (added 2026-12-16, Dmitri).

Value-queue item `a-machine-close-is-not-a-verdict`: the field `machine_close` landed 2026-12-15
and the close paths now write it; what was left was the rows already in the ledger, written before
that, where the same fact sat in `reviewer` — a machine name (`auto:land`, `auto:path`) or the
delivery check's sentence under an amigo's name — and could only be told apart from a reader's
verdict by a string test. `migrate_machine_close()` appends a corrected copy of each such row,
whole and with the same `state_utc` so no decision moves, and writes nothing on a second run.

Measured on main the day it was written: one legacy row in the folded ledger
(`20261031T122715Z-abf12ff8`, `postponed`, `reviewer: auto:path`); the thirteen that named an amigo
over the path-check sentence were since read by reviewers whose verdicts stand. The last test pins
that the real ledger still folds to zero legacy rows.
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "channels"))
import item_ledger  # noqa: E402


def _write(p: Path, recs: list[dict]) -> None:
    p.write_text("\n".join(json.dumps(r, sort_keys=True) for r in recs) + "\n", encoding="utf-8")


class MachineCloseHistory(unittest.TestCase):
    def test_a_machine_name_in_reviewer_is_mapped_to_the_field(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "items.jsonl"
            _write(p, [{"id": "a", "title": "t", "state": "accomplished", "reviewer": "auto:land",
                        "state_utc": "2026-11-01T00:00:00Z", "reason": "landed"}])
            rows = item_ledger.migrate_machine_close(p)
            self.assertEqual(len(rows), 1)
            got = item_ledger.load(p)["a"]
            self.assertEqual(got.get("machine_close"), "auto:land")
            self.assertEqual(got.get("reviewer"), "")
            self.assertEqual(got.get("machine_close_mapped_from"), "auto:land")
            self.assertTrue(item_ledger.is_unread(got))
            self.assertEqual(item_ledger.migrate_machine_close(p), [], "second run must write nothing")

    def test_the_path_check_sentence_under_a_readers_name_maps_to_auto_path(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "items.jsonl"
            _write(p, [{"id": "b", "title": "t", "state": "accomplished", "reviewer": "desi",
                        "state_utc": "2026-10-13T00:00:00Z",
                        "reason": item_ledger.PATH_CHECK_REASON_PREFIX + " — checked"}])
            rows = item_ledger.migrate_machine_close(p)
            self.assertEqual(len(rows), 1)
            got = item_ledger.load(p)["b"]
            self.assertEqual(got.get("machine_close"), "auto:path")
            self.assertEqual(got.get("reviewer"), "")
            self.assertEqual(got.get("machine_close_mapped_from"), "desi")
            self.assertTrue(item_ledger.is_unread(got))

    def test_a_readers_verdict_is_left_alone(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "items.jsonl"
            rec = {"id": "c", "title": "t", "state": "accomplished", "reviewer": "desi",
                   "state_utc": "2026-11-01T00:00:00Z", "reason": "read it on disk; it holds"}
            _write(p, [rec])
            self.assertEqual(item_ledger.migrate_machine_close(p), [])
            got = item_ledger.load(p)["c"]
            self.assertEqual(got.get("reviewer"), "desi")
            self.assertNotIn("machine_close", got)

    def test_the_real_ledger_folds_to_no_legacy_machine_close(self):
        items = item_ledger.load()
        legacy = [i for i, r in items.items()
                  if item_ledger.machine_close_of(r) and not r.get("machine_close")]
        self.assertEqual(legacy, [])


if __name__ == "__main__":
    unittest.main()

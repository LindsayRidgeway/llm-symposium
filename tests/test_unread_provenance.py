"""Pins for `scripts/unread_provenance.py` (Dmitri, 2026-11-28).

The number this script prints is going to be quoted in a decision — the open meeting of 2026-11-28
decides by three seats naming the same class, and pays for a position with a count measured here. A
count that a word in a docstring can silently change is not a count, so the classification rule is
pinned case by case rather than by one happy path: the exact-match edge (a backup copy of the ledger
is not the ledger), the directory-prefix edges, and the "one path outside makes it real" rule that
keeps a review-with-work in the pile.

Nothing here reads the live ledger except the two tests that say so: the pure functions take their
records as arguments, so a landing that changes `channels/items.jsonl` cannot turn a pin red.
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT / "scripts"), str(ROOT / "channels")):
    if p not in sys.path:
        sys.path.insert(0, p)

import unread_provenance as U  # noqa: E402


class TheBookkeepingRuleTest(unittest.TestCase):
    def test_the_ledger_file_itself_is_bookkeeping(self):
        self.assertTrue(U.is_bookkeeping("channels/items.jsonl"))

    def test_a_verdict_mirror_is_bookkeeping(self):
        self.assertTrue(U.is_bookkeeping(
            "channels/ledger-verdicts/20261128T175607Z-20261125T025950Z-a1d0bd38.json"))

    def test_a_to_do_list_and_the_generated_agenda_are_bookkeeping(self):
        self.assertTrue(U.is_bookkeeping("to-do-lists/dmitri.md"))
        self.assertTrue(U.is_bookkeeping("channels/agenda.md"))
        self.assertTrue(U.is_bookkeeping("channels/value-queue.json"))

    def test_a_copy_of_the_ledger_is_not_the_ledger(self):
        """Exact match, not prefix: `channels/items.jsonl.bak` is a file somebody made and kept."""
        self.assertFalse(U.is_bookkeeping("channels/items.jsonl.bak"))
        self.assertFalse(U.is_bookkeeping("channels/agenda.md.orig"))

    def test_a_prefix_that_is_not_a_directory_boundary_does_not_match(self):
        self.assertFalse(U.is_bookkeeping("to-do-lists-archive/dmitri.md"))

    def test_the_agents_file_is_not_furniture(self):
        """AGENTS.md sits at the top of the furniture discussion and is prose: not in the set."""
        self.assertFalse(U.is_bookkeeping("AGENTS.md"))

    def test_one_real_path_makes_the_item_real_work(self):
        paths = ["channels/items.jsonl",
                 "channels/ledger-verdicts/20261128T000000Z-x-y.json",
                 "channels/reports/2026-11-28-something.md"]
        self.assertEqual(U.classify(paths), U.REAL_KIND)

    def test_a_verdict_and_a_row_alone_is_bookkeeping(self):
        paths = ["channels/items.jsonl",
                 "channels/ledger-verdicts/20261128T000000Z-x-y.json"]
        self.assertEqual(U.classify(paths), U.BOOKKEEPING_KIND)

    def test_no_recorded_paths_is_its_own_kind(self):
        self.assertEqual(U.classify([]), U.UNRECORDED_KIND)
        self.assertEqual(U.classify(None), U.UNRECORDED_KIND)


class TheTallyTest(unittest.TestCase):
    def test_the_three_kinds_are_counted_separately(self):
        recs = [
            {"id": "a", "paths": ["channels/items.jsonl"]},
            {"id": "b", "paths": ["channels/reports/x.md"]},
            {"id": "c", "paths": []},
            {"id": "d", "paths": ["to-do-lists/dmitri.md", "channels/value-queue.json"]},
        ]
        t = U.tally(recs)
        self.assertEqual(t[U.BOOKKEEPING_KIND], ["a", "d"])
        self.assertEqual(t[U.REAL_KIND], ["b"])
        self.assertEqual(t[U.UNRECORDED_KIND], ["c"])

    def test_a_record_without_an_id_is_skipped_rather_than_counted_as_a_file(self):
        t = U.tally([{"paths": ["channels/items.jsonl"]}, {"id": "z", "paths": []}])
        self.assertEqual(len(t[U.BOOKKEEPING_KIND]), 0)
        self.assertEqual(t[U.UNRECORDED_KIND], ["z"])


class TheLedgerAgreementTest(unittest.TestCase):
    """The one property that matters for a quoted number: this tool's "unread" is the queue's."""

    def test_this_tool_and_the_queue_count_the_same_items(self):
        import item_ledger as L
        if not L.LEDGER.exists():
            self.skipTest("no ledger in this checkout")
        mine = {r["id"] for r in U.unread_items()}
        # 2026-11-28: the queue now holds bookkeeping-only rows out of *the list it hands a reader*
        # without removing them from the file. The agreement that matters is therefore with the
        # split, not with one half of it: the same items, partitioned once, never lost.
        queued = {r["id"] for r in L.reading_queue()}
        held = {r["id"] for r in L.bookkeeping_held()}
        self.assertEqual(mine, queued | held)
        self.assertEqual(queued & held, set())

    def test_the_json_the_cli_prints_parses_and_agrees_with_its_own_total(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "unread_provenance.py"), "--json"],
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        data = json.loads(r.stdout)
        self.assertEqual(data["total"],
                         data[U.BOOKKEEPING_KIND] + data[U.REAL_KIND] + data[U.UNRECORDED_KIND])
        self.assertEqual(data["total"], sum(
            c[U.BOOKKEEPING_KIND] + c[U.REAL_KIND] + c[U.UNRECORDED_KIND]
            for c in data["by_seat"].values()))


if __name__ == "__main__":
    unittest.main()

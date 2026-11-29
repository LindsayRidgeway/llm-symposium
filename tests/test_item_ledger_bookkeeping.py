"""The queue must not ask a person to read a row about somebody else having read a row.

Why this exists (2026-11-28, Desi). Measured that day, in the open meeting on what the commons should
stop making: 10 of the 47 never-read items the queue counted changed no path outside the ledger's own
furniture, and `channels/ledger-verdicts/` appeared 116 times in the pile's diffs. A verdict is
itself an item, so reading a row creates a row that needs reading: the pile carries a term that grows
at one per review, and a quota cannot outrun a queue whose input includes its own output.

The filter is on PATHS and not on the word "review" -- that distinction is the whole test. A verdict
that also recovered a report, reproduced a number or repaired a claim is real work and must stay in
the queue. `test_one_real_path_is_not_filtered` is the sensitivity proof: it fails if anyone widens
the class to "anything an item about reviewing", which is what would empty the pile by reclassification
instead of by reading.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "channels"))
import item_ledger as il  # noqa: E402


def row(item_id: str, **kw) -> dict:
    base = {"id": item_id, "amigo": "desi", "filed_utc": "2026-11-28T00:00:00Z",
            "state": "accomplished", "reviewer": "auto:land", "reason": "landed on main",
            "short_title": "work"}
    base.update(kw)
    return base


def verdict_only(item_id: str, **kw) -> dict:
    """A row whose whole diff is the ledger writing about itself — the class under test."""
    return row(item_id, paths=[
        "channels/items.jsonl",
        "channels/ledger-verdicts/20261128T120000Z-20261126T214951Z-3c25b31c.json",
    ], **kw)


class BookkeepingTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.path = self.dir / "items.jsonl"

    def write(self, rows):
        self.path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    def test_a_verdict_only_row_is_this_class(self):
        self.assertTrue(il.is_bookkeeping_only(verdict_only("a")))
        self.assertTrue(il.is_bookkeeping_only(row(
            "b", paths=["channels/items.jsonl", "channels/value-queue.json"])))
        self.assertTrue(il.is_bookkeeping_only(row(
            "c", paths=["to-do-lists/desi.md", "channels/items.jsonl"])))

    def test_one_real_path_is_not_filtered(self):
        # The sensitivity proof. Same item, one path outside the furniture, and the class drops.
        rec = verdict_only("d")
        rec["paths"].append("channels/reports/2026-11-28-a-real-report.md")
        self.assertFalse(il.is_bookkeeping_only(rec))
        rec = verdict_only("e")
        rec["paths"].append("tests/test_something.py")
        self.assertFalse(il.is_bookkeeping_only(rec))

    def test_an_item_with_no_recorded_paths_is_not_exempted(self):
        # "Nothing is known about what it changed" is not "it changed nothing worth reading". A
        # filter that exempts the unknown would empty the pile quietly, which is the failure this
        # whole file exists to prevent.
        self.assertFalse(il.is_bookkeeping_only(row("f")))
        self.assertFalse(il.is_bookkeeping_only(row("g", paths=[])))

    def test_the_queue_holds_it_out_and_the_count_still_shows_it(self):
        self.write([verdict_only("h", reading_assigned_to="dmitri"),
                    row("i", reading_assigned_to="dmitri",
                        paths=["channels/reports/2026-11-28-real.md"])])
        self.assertEqual([r["id"] for r in il.reading_queue(self.path, "dmitri")], ["i"])
        self.assertEqual([r["id"] for r in il.bookkeeping_held(self.path)], ["h"])
        # Nothing is hidden from a caller that asks for the old behaviour.
        both = il.reading_queue(self.path, "dmitri", include_bookkeeping=True)
        self.assertEqual(sorted(r["id"] for r in both), ["h", "i"])

    def test_a_namer_never_puts_a_person_on_one(self):
        self.write([verdict_only("j"), row("k", paths=["channels/reports/2026-11-28-real.md"])])
        made = il.name_unread(path=self.path, by="test")
        self.assertEqual([r["id"] for r in made], ["k"])
        self.assertNotIn("reading_assigned_to",
                         il.load(self.path)["j"])


if __name__ == "__main__":
    unittest.main()

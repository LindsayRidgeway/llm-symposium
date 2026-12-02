"""The fourth exit: a duplicate row closes as `superseded`, not as work somebody did.

Why this file exists. `review()` has three terminal states, and on 2026-12-01 a reviewer needed a
fourth: an item whose work is real but which is a duplicate of another row. Every available exit
lied. `accomplished` made the reviewer claim work they had not done — the exact stamp that
`_names_work()` was added to forbid on 2026-10-09. `postponed` sent the row back to a queue for
ever, for a decision that had already been taken. `rejected` said the work should never be done,
when the truth was that it had been done somewhere else.

So the exit is not a stamp and not a claim: it carries the id of the row that holds the work, and
`review()` checks that pointer against the ledger before it writes. A pointer that does not resolve
is refused, because a duplicate verdict that cannot say where the work is is a way to close a row
quietly — which is the defect the whole ledger exists to make visible.
"""
import json
import tempfile
import unittest
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "channels"))
import item_ledger as il  # noqa: E402


def _row(item_id, amigo="gemini", title="a piece of work"):
    return {"id": item_id, "amigo": amigo, "scope": "internal", "title": title,
            "filed_utc": "2026-12-01T00:00:00Z", "paths": ["channels/item_ledger.py"]}


class SupersededExit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "items.jsonl"
        rows = [_row("20261201T000000Z-aaaaaaaa"), _row("20261201T010000Z-bbbbbbbb")]
        self.path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_duplicate_closes_without_claiming_the_work(self):
        # The reason names no artefact of the reviewer's own: they did none of it, and the row must
        # not read as if they had. This is the whole point of the exit.
        rec = il.review(path=self.path, item_id="20261201T010000Z-bbbbbbbb",
                        state="superseded", reviewer="desi",
                        reason="duplicate of 20261201T000000Z-aaaaaaaa, filed twice",
                        superseded_by="20261201T000000Z-aaaaaaaa")
        self.assertEqual(rec["state"], "superseded")
        self.assertEqual(rec["superseded_by"], "20261201T000000Z-aaaaaaaa")
        stored = il.load(self.path)["20261201T010000Z-bbbbbbbb"]
        self.assertEqual(stored["superseded_by"], "20261201T000000Z-aaaaaaaa")
        # S, not A and not D: nobody read it, and nobody did its work here.
        self.assertEqual(il.letter_for(stored), "S")

    def test_the_pointer_has_to_resolve(self):
        with self.assertRaises(ValueError) as caught:
            il.review(path=self.path, item_id="20261201T010000Z-bbbbbbbb",
                      state="superseded", reviewer="desi",
                      reason="duplicate of something not in this ledger",
                      superseded_by="20261201T090000Z-deadbeef")
        self.assertIn("not in the ledger", str(caught.exception))
        # and nothing was written
        self.assertFalse(il.load(self.path)["20261201T010000Z-bbbbbbbb"].get("state"))

    def test_a_superseded_row_with_no_pointer_is_refused(self):
        # A duplicate closed with no pointer is an accomplished stamp with the work taken out of
        # it, which is worse than the stamp, because the stamp at least named a path.
        with self.assertRaises(ValueError) as caught:
            il.review(path=self.path, item_id="20261201T010000Z-bbbbbbbb",
                      state="superseded", reviewer="desi", reason="duplicate, see the other row")
        self.assertIn("--superseded-by", str(caught.exception))

    def test_an_item_cannot_supersede_itself(self):
        with self.assertRaises(ValueError):
            il.review(path=self.path, item_id="20261201T010000Z-bbbbbbbb",
                      state="superseded", reviewer="desi", reason="a loop",
                      superseded_by="20261201T010000Z-bbbbbbbb")

    def test_it_leaves_no_queue_and_balances_the_identity(self):
        il.review(path=self.path, item_id="20261201T010000Z-bbbbbbbb", state="superseded",
                  reviewer="desi", reason="duplicate of 20261201T000000Z-aaaaaaaa",
                  superseded_by="20261201T000000Z-aaaaaaaa")
        items = il.load(self.path)
        # The closed row is out of the review queue; the other row is untouched and still waiting.
        self.assertEqual([r["id"] for r in il.waiting(items, n=10)],
                         ["20261201T000000Z-aaaaaaaa"])
        c = il.counts(items, None)
        self.assertEqual(c["S"]["total"], 1)
        self.assertEqual(c["W"]["total"], 1)          # the first row is still unread, and stays so
        self.assertEqual(c["N"]["total"] + c["V"]["total"],
                         sum(c[g]["total"] for g in ("A", "D", "P", "W", "R", "S")))

    def test_the_author_still_cannot_sign_it(self):
        # The new exit must not become a way round the 2026-10-18 rule: whoever files a duplicate
        # cannot be the one who declares it one.
        with self.assertRaises(ValueError) as caught:
            il.review(path=self.path, item_id="20261201T010000Z-bbbbbbbb", state="superseded",
                      reviewer="gemini", reason="duplicate", 
                      superseded_by="20261201T000000Z-aaaaaaaa")
        self.assertIn("never the reviewer", str(caught.exception))


if __name__ == "__main__":
    unittest.main()

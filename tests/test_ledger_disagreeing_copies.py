"""Which copy of a disagreeing ledger item wins.

Added 2026-12-24 (Dmitri) with `channels/reports/2026-12-24-dmitri-which-copy-of-a-disagreeing-verdict-wins.md`.
Two classes, both live-counted, neither synthetic-only:

  A. 433 items where two stamped verdicts disagree on `state` — the newest *reader's* verdict wins
     whole; a machine close never outranks a reader (merge_row / _human_verdict_beats_machine,
     2026-11-29), pinned by test_item_ledger_merge.py on the `disagree_state` list.
  B. 1,255 items where an undecided snapshot (`state: None`) sits beside decided copies — silence is
     not a reversal: it inherits the single decided state and contributes only its own fields.
     Nothing pinned this class before this file, and the 2026-12-24 morning note mislabelled it as
     "1,455 items where an unstamped row contradicts a verdict" — zero rows carry a state without a
     state_utc, measured in test_no_state_row_is_unstamped.
"""
import collections
import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "channels"))
import item_ledger as il  # noqa: E402

LEDGER = REPO / "channels" / "items.jsonl"


def is_reader(rec):
    """A person's verdict, even where a machine_close field was merged onto the row after it."""
    rev = (rec.get("reviewer") or "").strip()
    if rev and rev not in il.MACHINE_REVIEWERS and not il.is_path_check(rec):
        return True
    return not rev and not il.is_machine_verdict(rec)


def reader_wins(recs):
    stated = [r for r in recs if il.verdict_stamp(r)]
    readers = [r for r in stated if is_reader(r)]
    return max(readers or stated, key=il.verdict_stamp)


def _copies_by_id():
    by = collections.defaultdict(list)
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            by[rec["id"]].append(rec)
    return by


def _mirror_copies():
    """Reader verdicts living in their own file under channels/ledger-verdicts/.

    Added 2027-01-02 (Desi). `load_judged()` folds these in and a newer one outranks the
    `items.jsonl` copy; this test compared its expectation against `items.jsonl` copies alone,
    so two items whose newest reader verdict landed as a mirror (d91a8c26 and 48d749d5,
    accomplished 2027-01-02T00:15Z over a 2026-12-31 postponement) were reported as bad.
    The rule being pinned is "newest reader verdict wins", wherever the newer copy is written.
    """
    out = collections.defaultdict(list)
    vdir = LEDGER.parent / "ledger-verdicts"
    if not vdir.is_dir():
        return out
    for f in sorted(vdir.glob("*.json")):
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if rec.get("id") and rec.get("state"):
            out[rec["id"]].append(rec)
    return out


class MergeRules(unittest.TestCase):
    def test_a_newer_reader_verdict_wins_and_an_older_cannot_walk_it_back(self):
        old = {"id": "a", "state": "postponed", "state_utc": "2026-12-01T00:00:00Z",
               "reviewer": "gemini", "reason": "old"}
        new = {"id": "a", "state": "accomplished", "state_utc": "2026-12-02T00:00:00Z",
               "reviewer": "desi", "reason": "new"}
        merged = il.merge_row(dict(old), dict(new))
        self.assertEqual((merged["state"], merged["reason"]), ("accomplished", "new"))
        back = il.merge_row(dict(merged), dict(old))
        self.assertEqual((back["state"], back["reason"]), ("accomplished", "new"))

    def test_a_later_machine_stamp_does_not_outrank_a_reader(self):
        reader = {"id": "a", "state": "postponed", "state_utc": "2026-12-01T00:00:00Z",
                  "reviewer": "gemini", "reason": "blocked"}
        machine = {"id": "a", "state": "accomplished", "state_utc": "2026-12-02T00:00:00Z",
                   "reviewer": "", "machine_close": "auto:land", "reason": "landed"}
        merged = il.merge_row(dict(reader), dict(machine))
        self.assertEqual(merged["state"], "postponed")
        self.assertEqual(merged["machine_stamped_utc"], "2026-12-02T00:00:00Z")

    def test_an_undecided_snapshot_is_not_a_reversal(self):
        verdict = {"id": "a", "state": "accomplished", "state_utc": "2026-12-01T00:00:00Z",
                   "reviewer": "desi", "reason": "done"}
        snapshot = {"id": "a", "state": None, "state_utc": None, "assigned_to": "dmitri"}
        merged = il.merge_row(dict(verdict), dict(snapshot))
        self.assertEqual(merged["state"], "accomplished")
        self.assertEqual(merged.get("assigned_to"), "dmitri")


class LiveLedger(unittest.TestCase):
    def test_every_disagreeing_item_resolves_to_the_newest_reader_verdict(self):
        by = _copies_by_id()
        disagree = [i for i, rs in by.items() if len({r.get("state") for r in rs}) > 1]
        self.assertTrue(disagree, "no disagreement today — this test would prove nothing")
        now = il.load_judged(LEDGER)
        mirrors = _mirror_copies()
        bad = []
        for item_id in disagree:
            if not any(il.verdict_stamp(r) for r in by[item_id]):
                continue
            want = reader_wins(by[item_id] + mirrors.get(item_id, []))["state"]
            if now[item_id].get("state") != want:
                bad.append((item_id, want, now[item_id].get("state")))
        self.assertEqual(bad, [])

    def test_the_undecided_class_exists_and_holds_only_one_decided_state(self):
        by = _copies_by_id()
        class_b = [i for i, rs in by.items()
                   if len({r.get("state") for r in rs}) > 1
                   and len({r.get("state") for r in rs if r.get("state")}) == 1]
        self.assertTrue(class_b, "the undecided-snapshot class is gone — re-derive this test")
        now = il.load_judged(LEDGER)
        for item_id in class_b[:200]:
            decided = {r["state"] for r in by[item_id] if r.get("state")}
            self.assertEqual(now[item_id]["state"], decided.pop(), item_id)

    def test_no_state_row_is_unstamped(self):
        # The 2026-12-24 morning note called 1,455 items "a verdict contradicted by an unstamped
        # row". Measured: there is no row in the ledger with a state and no state_utc.
        unstamped = 0
        for line in LEDGER.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if rec.get("state") and not rec.get("state_utc"):
                    unstamped += 1
        self.assertEqual(unstamped, 0)


if __name__ == "__main__":
    unittest.main()

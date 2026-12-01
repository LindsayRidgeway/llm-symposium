#!/usr/bin/env python3
"""The merge in `load()`, pinned against a frozen copy of the reader it replaced.

Why this file exists (2026-10-31, desi). `load()` used to take the last line of
`channels/items.jsonl` *whole*: an item's title, paths, assignment and `cost_usd` were only ever
as complete as whichever row was appended last. That is the one reason `assign()` cannot write a
diff — a row mentioning only `assigned_to` would erase everything else for every queue in the six
bots — and it is why 50 items carried a `cost_usd` in `load()` that no single raw row held.

The measurement came first (`channels/reports/2026-10-31-desi-what-a-merge-would-do-to-the-ledger.md`):
against the real ledger, **3,876 rows for 879 items**, a verdict-aware merge changes the decision
on **0 items**, while a naive field-union changes it on exactly the 9 `held`/`backdated` items —
a stale copy appended late walking the reason backwards. So the risky half of the merge is not the
field accumulation; it is the temptation to accumulate the verdict too.

What is asserted here, in order of how much it would hurt to be wrong:

1. on the real ledger, the merged reader makes the same decision as the frozen pre-merge reader,
   for every item — the property that licenses the change at all;
2. the `held` and `disagree_state` ids are each resolved to the copy `verdict_stamp()` says is
   newest, and the census is not empty (a test that passes because there is nothing to test is
   the failure mode this house keeps finding);
3. a diff-shaped row adds to its item instead of replacing it;
4. a zero is a value and a blank is not — the falsy-zero defect, in a reader;
5. the two older exceptions survive the rewrite: silence is not a reversal (10-25), and a
   backdated row cannot un-decide a newer verdict (10-27).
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


def legacy_load(path: Path = LEDGER) -> dict:
    """`load()` as it stood before 2026-10-31 — the last line wins whole, with the two exceptions.

    Frozen here on purpose, not imported: the point of the test is to compare the current reader
    against the previous one, and a reference that changes with the subject proves nothing. This
    is the exact loop the merge replaced, kept verbatim.
    """
    items: dict = {}
    if not path.exists():
        return items
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
            prev = items.get(rec["id"])
            if prev is not None and prev.get("state") and not rec.get("state"):
                for key in il.VERDICT_KEYS:
                    if not rec.get(key):
                        rec[key] = prev.get(key)
            elif prev is not None and il.verdict_stamp(prev) and il.verdict_stamp(rec) \
                    and il.verdict_stamp(rec) < il.verdict_stamp(prev):
                for key in il.VERDICT_KEYS:
                    rec[key] = prev.get(key)
                rec["verdict_kept_from"] = prev.get("state_utc")
            items[rec["id"]] = rec
        except (ValueError, KeyError):
            continue
    return items


def write_ledger(rows) -> Path:
    fd = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8")
    with fd:
        for row in rows:
            fd.write(json.dumps(row) + "\n")
    return Path(fd.name)


FULL = {
    "id": "x1",
    "amigo": "desi",
    "title": "a whole record",
    "paths": ["channels/item_ledger.py"],
    "filed_utc": "2026-10-01T00:00:00Z",
    "state": "accomplished",
    "state_utc": "2026-10-02T00:00:00Z",
    "reason": "did the thing",
    "reviewer": "gemini",
    "cost_usd": 0.42,
}


class RealLedgerTest(unittest.TestCase):
    """The property that licenses the change, measured on the ledger itself."""

    def setUp(self):
        self.now = il.load(LEDGER)
        self.was = legacy_load(LEDGER)

    def test_the_ledger_is_worth_measuring_on(self):
        # A comparison over three items would pass for the wrong reason.
        self.assertGreaterEqual(len(self.now), 800, "the ledger shrank — is the path right?")
        self.assertEqual(set(self.now), set(self.was))

    # The ids where a landing stamp outranked the only reader who judged the work. The merge now
    # reads the reader. Named rather than filtered, so a further id cannot join them silently:
    # tests/test_item_ledger_machine_verdict.py pins the rule, this pins its footprint on the file.
    #
    # GREW FROM 2 TO 19 on 2026-12-01, and the growth is the record rather than a number to edit.
    # The original pair (20261122T013404Z-09a54086, 20261122T110849Z-df4a7dc2: `postponed` by
    # gemini at 21:34:5xZ against `auto:land` `accomplished` at 21:52:42Z) was measured while the
    # only reader verdicts visible were the ones that had also reached the ledger as rows. The
    # other seventeen ids had their reader verdict in `channels/ledger-verdicts/` and never in a
    # row, so the pre-merge reader had been returning the lander's `delivered: …` sentence for
    # them, and the fold that reconciliation recommends (`item_ledger.py --replay`) moved all
    # seventeen at once. Desi measured the same 19 on 2026-12-01 ~05:4xZ and declined to edit this
    # tuple inside a review wake, correctly: a deliberate census is a decision about the record.
    # The decision is taken here, on this date, with each of the seventeen checked one by one
    # against its own rows rather than accepted from that report — for every id below there is a
    # non-machine row carrying a stamp, and the merged record's state and reviewer ARE that row's
    # newest such row. (Measured 2026-12-01 14:4xZ at HEAD; the check is the loop below, so a
    # census entry that stops being a reader's answer fails the same test it is listed in.)
    MACHINE_BEHIND_A_READER = (
        "20261108T220800Z-646498e6",   # gwen  accomplished 2026-11-10T11:09:56Z
        "20261114T142730Z-c03a2e52",   # gemini postponed   2026-11-15T09:24:22Z
        "20261118T083839Z-91767b7e",   # gwen  accomplished 2026-11-21T11:15:59Z
        "20261118T183947Z-b7f4ced9",   # gwen  postponed    2026-11-21T11:15:59Z
        "20261119T044106Z-e7829d63",   # gwen  accomplished 2026-11-21T11:15:59Z
        "20261119T164307Z-b829c722",   # gwen  accomplished 2026-11-21T11:16:00Z
        "20261120T032744Z-86ba1499",   # gemini postponed   2026-11-21T01:31:57Z
        "20261121T073158Z-eafa88dc",   # gemini accomplished 2026-11-22T13:34:16Z
        "20261121T093046Z-ec5f9b44",   # gwen  accomplished 2026-11-22T11:13:09Z
        "20261121T173120Z-35a1081b",   # dmitri accomplished 2026-11-23T19:41:29Z
        "20261121T184950Z-da946925",   # gemini postponed   2026-11-22T13:34:19Z
        "20261121T205015Z-b0467404",   # dmitri rejected    2026-11-22T11:36:25Z
        "20261122T013404Z-09a54086",   # gemini postponed   2026-11-22T21:34:53Z  (the original pair)
        "20261122T110849Z-df4a7dc2",   # gemini postponed   2026-11-22T21:34:56Z
        "20261123T205650Z-e4008d17",   # dmitri accomplished 2026-11-24T09:42:18Z
        "20261124T013603Z-42df8a49",   # dmitri accomplished 2026-11-24T13:42:45Z
        "20261124T053608Z-dbb72a1d",   # dmitri accomplished 2026-11-24T15:43:26Z
        "20261124T093621Z-ec57b05f",   # dmitri accomplished 2026-11-24T15:43:29Z
        "20261124T154220Z-e86f1fa8",   # gemini accomplished 2026-11-25T05:38:42Z
    )

    def test_every_item_decides_the_same_as_the_pre_merge_reader(self):
        """The property that licensed the merge — with one measured exception, dated 2026-11-29.

        The old rule was "a stated verdict wins whole, newest first", and the landing machine states
        a verdict when it lands a run — after the reading. So two items read `postponed` by their
        only reader and `accomplished` by `auto:land`, and the merge handed them to the machine.
        That is not the merge being wrong about chronology; it is a stamp being read as a judgement.
        The exception is therefore allowed only where the legacy answer came from a machine row and
        a human verdict exists on the same id, and the merged answer is required to BE that verdict.
        """
        changed = [i for i, rec in self.now.items()
                   if any(rec.get(k) != self.was[i].get(k) for k in il.DECISION_FIELDS)]
        self.assertEqual(sorted(changed), sorted(self.MACHINE_BEHIND_A_READER),
                         "the only decisions that may move are a stamp giving way to its reader")
        for item_id in changed:
            readers = [r for r in self._copies(item_id)
                       if il.verdict_stamp(r) and not il.is_machine_verdict(r)]
            self.assertTrue(readers, item_id)
            newest = max(readers, key=il.verdict_stamp)
            self.assertEqual(self.now[item_id]["state"], newest["state"], item_id)
            self.assertEqual(self.now[item_id]["reviewer"], newest["reviewer"], item_id)

    def test_the_merge_only_ever_adds_fields(self):
        # The other half of the promise: the merged record is a superset of the last line, so a
        # queue reading it cannot lose a field the old reader handed it.
        # One documented exception, measured 2026-11-03 (dmitri) on the row for item
        # `20261021T072444Z-455ec793` in desi's 17:54Z wake — the row that made the landing gate
        # refuse that whole run over this test. `verdict_kept_from` names the copy a verdict was
        # *inherited* from, and `merge_row()` clears it on purpose when the newest copy states a
        # verdict of its own (the 10-27 exception: a stated verdict wins whole). A tool that copies
        # a record forward re-emits the field it read, so the last line can carry a kept_from that
        # is no longer true; the pre-merge reader hands it back because it reads the last line
        # whole, and the merge drops it. Dropping is the correct half — "I inherited the verdict
        # stamped 15:23" beside a verdict stamped 17:55 is false prose. The exception is one field,
        # one direction, and only where the merged record states a verdict of its own.
        lost = []
        for item_id, rec in self.now.items():
            before = self.was[item_id]
            for key, value in before.items():
                if not il.carries(value) or rec.get(key) == value:
                    continue
                if key == "verdict_kept_from" and il.carries(rec.get("state")):
                    continue    # cleared on purpose: this row decided for itself
                if key in il.VERDICT_KEYS and il.is_machine_verdict(before) and any(
                        il.verdict_stamp(r) and not il.is_machine_verdict(r)
                        for r in self._copies(item_id)):
                    continue    # 2026-11-29: the last line was a stamp, not the verdict
                lost.append((item_id, key, value, rec.get(key)))
        self.assertEqual(lost, [], f"{len(lost)} field(s) lost under the merge")

    def test_the_held_items_keep_the_newer_reason(self):
        """A held item's reason must be the newest *verdict*, which a landing stamp is not.

        Repaired 2026-12-01: this test took the newest row carrying any stamp, so on
        `20261108T220800Z-646498e6` it demanded the reason from `auto:path` at 12:45:09Z
        ("delivered: every path this item names is present on main") over gwen's reading at
        11:09:56Z — a machine stamp outranking a reader, which is the exact inversion the test
        above forbids and which the merge no longer performs. The rule is one rule: where a reader
        judged the item, the newest reader decides; the machine's stamp decides only when no
        reader did.
        """
        census = il.duplicates(LEDGER)
        self.assertTrue(census["held"], "no held item today — this test would prove nothing")
        for item_id in census["held"]:
            stated = [r for r in self._copies(item_id) if il.verdict_stamp(r)]
            readers = [r for r in stated if not il.is_machine_verdict(r)]
            newest = max(readers or stated, key=il.verdict_stamp)
            rec = self.now[item_id]
            self.assertEqual(rec["reason"], newest["reason"], item_id)
            self.assertEqual(rec["state_utc"], newest["state_utc"], item_id)

    def test_the_disagreeing_ids_resolve_by_stamp(self):
        census = il.duplicates(LEDGER)
        self.assertTrue(census["disagree_state"], "no disagreement today — nothing is tested")
        for item_id in census["disagree_state"]:
            stated = [r for r in self._copies(item_id) if il.verdict_stamp(r)]
            readers = [r for r in stated if not il.is_machine_verdict(r)]
            # 2026-11-29: where a reader judged the item, the newest *reader* decides; a landing
            # stamp is kept in the file but never wins the item. Otherwise, unchanged.
            newest = max(readers or stated, key=il.verdict_stamp)
            self.assertEqual(self.now[item_id]["state"], newest["state"], item_id)

    def _copies(self, item_id):
        rows = []
        for line in LEDGER.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("id") == item_id:
                rows.append(rec)
        return rows


class MergeRowTest(unittest.TestCase):
    """`merge_row()` itself, on four-row ledgers where the answer is not in doubt."""

    def test_a_diff_shaped_row_adds_instead_of_replacing(self):
        path = write_ledger([
            FULL,
            {"id": "x1", "assigned_to": "dmitri", "assign_kind": "draw",
             "assign_reason": "b", "assigned_utc": "2026-10-03T00:00:00Z", "assigned_by": "desi"},
        ])
        rec = il.load(path)[ "x1"]
        # Nothing the full record said may be lost...
        for key in ("amigo", "title", "state", "state_utc", "reason", "reviewer"):
            self.assertEqual(rec[key], FULL[key], key)
        self.assertEqual(rec["paths"], FULL["paths"])
        # ...and the diff-shaped row is added in full.
        self.assertEqual(rec["assigned_to"], "dmitri")
        self.assertEqual(rec["assign_reason"], "b")

    def test_a_zero_is_a_value_not_silence(self):
        path = write_ledger([FULL, {"id": "x1", "cost_usd": 0.0}])
        self.assertEqual(il.load(path)["x1"]["cost_usd"], 0.0)
        # And a blank is silence: an empty path list must not erase a real one.
        path = write_ledger([FULL, {"id": "x1", "paths": []}])
        self.assertEqual(il.load(path)["x1"]["paths"], FULL["paths"])

    def test_silence_is_still_not_a_reversal(self):
        path = write_ledger([FULL, {"id": "x1", "assigned_to": "gemini"}])
        rec = il.load(path)["x1"]
        self.assertEqual((rec["state"], rec["reason"], rec["reviewer"]),
                         (FULL["state"], FULL["reason"], FULL["reviewer"]))

    def test_a_backdated_diff_row_cannot_un_decide(self):
        newer = dict(FULL, state_utc="2026-10-09T00:00:00Z", reason="the newer reason",
                     reviewer="tarik")
        stale = {"id": "x1", "state": "postponed", "state_utc": "2026-10-05T00:00:00Z",
                 "reason": "the older reason", "reviewer": "claude",
                 "paths": ["other/path.py"]}
        rec = il.load(write_ledger([FULL, newer, stale]))["x1"]
        self.assertEqual(rec["reason"], "the newer reason")
        self.assertEqual(rec["state_utc"], "2026-10-09T00:00:00Z")
        self.assertEqual(rec["verdict_kept_from"], "2026-10-09T00:00:00Z")
        # The late copy still gets to say what it says about the item's shape.
        self.assertEqual(rec["paths"], ["other/path.py"])

    def test_a_stated_verdict_wins_whole(self):
        revised = {"id": "x1", "state": "postponed", "state_utc": "2026-10-10T00:00:00Z",
                   "reason": "waiting on the lander", "reviewer": "claude"}
        rec = il.load(write_ledger([FULL, revised]))["x1"]
        self.assertEqual((rec["state"], rec["reason"], rec["reviewer"]),
                         ("postponed", "waiting on the lander", "claude"))
        self.assertEqual(rec["title"], FULL["title"])

    def test_an_unassigned_snapshot_clears_the_assignment(self):
        """The group rule the wide branch depends on, learned the hard way this wake.

        `tests/test_item_ledger_wide_branch.py` appends a second, *unassigned* copy of an item and
        then requires the draw to re-derive the same name. Field-by-field accumulation broke it:
        `assigned_to` survived from the earlier copy, the item read as assigned, and the draw
        returned nothing — a frozen draw that cannot be re-derived. So assignment keys are a group
        taken from the last copy whole (`is_assignment_key()`), and this pins that.
        """
        assigned = dict(FULL, assigned_to="tarik", assign_kind="draw", assign_reason="b")
        rec = il.load(write_ledger([assigned, {"id": "x1", "title": "a later snapshot"}]))["x1"]
        self.assertNotIn("assigned_to", rec)
        self.assertNotEqual(rec.get("assign_kind"), "draw")
        # ...while the fields that are merely facts about the item still accumulate.
        self.assertEqual(rec["title"], "a later snapshot")
        self.assertEqual(rec["reason"], FULL["reason"])
        self.assertEqual(rec["paths"], FULL["paths"])


if __name__ == "__main__":
    unittest.main()

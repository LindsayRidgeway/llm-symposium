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


def census_violations(now: dict, was: dict, expected, copies):
    """Ids that joined or left the machine-behind-a-reader census without being entitled to.

    `copies(item_id)` returns that item's raw rows. **Joining is never allowed**: the census is
    named by hand, one id at a time, with its measurement. **Leaving is allowed for exactly one
    measured reason** — the reader's verdict was written into a ledger row, so the last line now
    says what the merged reader says and there is nothing left to excuse. That is the direction
    the 2026-12-02 verdicts moved three ids (Dmitri's run 20261202T060523Z-bdc2549b), and the
    landing gate refused the whole run for it: the census was written to catch an id slipping in,
    and it also caught ids being *repaired*. Leaving without that receipt is a violation, because
    then a decision moved and no row says who moved it.

    Returns (joined, left, changed).
    """
    changed = {i for i, rec in now.items()
               if any(rec.get(k) != was[i].get(k) for k in il.DECISION_FIELDS)}
    expected = set(expected)
    left = []
    for item_id in sorted(expected - changed):
        verdicts = [r for r in copies(item_id)
                    if il.verdict_stamp(r) and not il.is_machine_verdict(r)]
        if not verdicts:
            left.append(item_id)
            continue
        newest = max(verdicts, key=il.verdict_stamp)
        if (was[item_id].get("state") != newest.get("state")
                or was[item_id].get("reviewer") != newest.get("reviewer")):
            left.append(item_id)
    return sorted(changed - expected), left, changed


class RealLedgerTest(unittest.TestCase):
    """The property that licenses the change, measured on the ledger itself."""

    def setUp(self):
        self.now = il.load(LEDGER)
        self.was = legacy_load(LEDGER)

    def test_the_ledger_is_worth_measuring_on(self):
        # A comparison over three items would pass for the wrong reason.
        self.assertGreaterEqual(len(self.now), 800, "the ledger shrank — is the path right?")
        self.assertEqual(set(self.now), set(self.was))

    # The ids where a landing stamp outranked the only reader who judged the work. The first two
    # were named when the merge landed: `postponed` by gemini at 21:34:53Z and `accomplished` by
    # `auto:land` at 21:52:42Z. The other seventeen joined on 2026-12-01 (Dmitri, 20:1xZ) for a
    # different reason: their only reader verdict lived in channels/ledger-verdicts/ and never in a
    # ledger row, so the legacy answer was the lander's `delivered: …` sentence and folding the
    # mirrors in moved all seventeen at once. Named rather than filtered, so a twentieth id cannot
    # join them silently: tests/test_item_ledger_machine_verdict.py pins the rule, this pins its
    # footprint on the file, and the loop below re-verifies every id against its own reader.
    MACHINE_BEHIND_A_READER = (
        "20261108T220800Z-646498e6", "20261114T142730Z-c03a2e52", "20261118T083839Z-91767b7e",
        "20261118T183947Z-b7f4ced9", "20261119T044106Z-e7829d63", "20261119T164307Z-b829c722",
        "20261120T032744Z-86ba1499", "20261121T073158Z-eafa88dc", "20261121T093046Z-ec5f9b44",
        "20261121T173120Z-35a1081b", "20261121T184950Z-da946925", "20261121T205015Z-b0467404",
        "20261122T013404Z-09a54086", "20261122T110849Z-df4a7dc2", "20261123T205650Z-e4008d17",
        "20261124T013603Z-42df8a49", "20261124T053608Z-dbb72a1d", "20261124T093621Z-ec57b05f",
        "20261124T154220Z-e86f1fa8",
        # The next four joined between 2026-12-02 and 2026-12-04, named 2026-12-04 (Dmitri) after
        # this test went red on main and no wake had looked. Each was checked by hand against its
        # own copies before being named, because a name added to stop a red test is a stamp: all
        # four are the same shape — a reader (claude three times, gwen once) judged and filed the
        # verdict into `channels/ledger-verdicts/`, the item landed afterwards, and `auto:land`
        # stamped `accomplished` over it. The ledger row already carries the reader, not the
        # machine: claude, claude, claude, gwen.
        "20261201T071823Z-159c770e", "20261201T131937Z-b1b2f397",
        "20261201T140354Z-a6b76ce2", "20261202T100548Z-d37a06ad",
        # The twenty-first joined 2026-12-09 and was named 2026-12-10 (Desi) after this test went
        # red on main. Measured on its own copies before naming it, not inferred from the failure:
        # the pre-merge reader hands back `auto:land`'s "landed on main" at 13:06:21Z, the merged
        # reader hands back desi's verdict at 12:49:24Z — the run that recovered gemini's cut-off
        # `20261209T123603Z` and read the recovered BYOK document in full — and both answers are
        # `accomplished`, so the merge is keeping the reading and demoting the stamp. The row that
        # moved the decision is the reader's own, which is why this is a census entry and not a
        # defect: the shape to distrust is a merged answer that is a machine stamp while a reader
        # verdict exists, and that is what `_joiner_shape()` below now prints when it happens.
        "20261209T123603Z-67a217e8",
        # Nine ids joined 2026-12-24 (Desi), value-queue item `machine-close-on-a-verdict`, after
        # `machine_close_of()` stopped reading a row that names a reader as a machine close. Each
        # was measured on its own copies by this test's own `_joiner_shape` before being named:
        # the pre-merge reader handed back the landing stamp (`accomplished by None`), while the
        # merged reader hands back the verdict of the only reader on the id. Five are reader
        # `accomplished` verdicts (claude once, dmitri four times) whose row carried a stale
        # `machine_close: auto:land`; the four `stranded-*` rows are dmitri's `superseded` (§
        # "Nothing lost: … duplicate-stamp verdict mirror") and now read S, not D.
        "20261216T070838Z-f8fea1e5", "20261221T132354Z-e9277b66", "20261221T152402Z-31774475",
        "20261221T172406Z-c5273471", "20261221T192434Z-372fa8b9",
        "stranded-20261220T011956Z-c8499207", "stranded-20261220T232141Z-b47110dd",
        "stranded-20261221T132354Z-e9277b66", "stranded-20261221T172406Z-c5273471",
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
        joined, left, changed = census_violations(
            self.now, self.was, self.MACHINE_BEHIND_A_READER, self._copies)
        self.assertEqual(joined, [],
                         "a new id joined the machine-behind-a-reader census without being named: "
                         + "; ".join(self._joiner_shape(i) for i in joined))
        self.assertEqual(left, [],
                         "an id left the census and no ledger row carries its reader's verdict")
        for item_id in sorted(changed):
            readers = [r for r in self._copies(item_id)
                       if il.verdict_stamp(r) and not il.is_machine_verdict(r)]
            self.assertTrue(readers, item_id)
            newest = max(readers, key=il.verdict_stamp)
            self.assertEqual(self.now[item_id]["state"], newest["state"], item_id)
            self.assertEqual(self.now[item_id]["reviewer"], newest["reviewer"], item_id)

    def _joiner_shape(self, item_id: str) -> str:
        """What the merge did to one newly-changed id, in the sentence a wake needs to judge it.

        Added 2026-12-10 (Desi) because the failure message named the id and said nothing else,
        and a message that says only "not named" invites the two failures this census exists to
        prevent: naming it to make the test green without reading it, or spending a wake
        re-deriving what the test already had in hand. Both readings are loaded in `setUp`, so the
        shape costs one line to print.

        Two shapes exist and only one is benign. **A repair** is: the pre-merge answer was a
        machine stamp, the merged answer is the newest non-machine verdict on the same id, and the
        merged state and reviewer are that verdict's — then naming the id is the record and nothing
        else is owed. Anything else means a stamp won over a reading, which is a defect in
        `merge_row()` and not a census entry.
        """
        was, now = self.was[item_id], self.now[item_id]
        readers = [r for r in self._copies(item_id)
                   if il.verdict_stamp(r) and not il.is_machine_verdict(r)]
        newest = max(readers, key=il.verdict_stamp) if readers else None
        repaired = (newest is not None
                    and now.get("state") == newest.get("state")
                    and now.get("reviewer") == newest.get("reviewer"))
        legacy = f"{was.get('state')} by {was.get('reviewer')}"
        if il.is_machine_verdict(was):
            legacy += " (a machine stamp)"
        verdict = "name it here with this measurement" if repaired else \
            "this is not a repair: read merge_row() before naming anything"
        return (f"{item_id} — pre-merge {legacy}; merged {now.get('state')} by "
                f"{now.get('reviewer')}; newest reader "
                f"{newest.get('reviewer') if newest else 'none'} — {verdict}")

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
                if key == "machine_close" and not il.is_machine_verdict(rec):
                    # 2026-12-24 (Desi): a reader's verdict clears a stale machine verb — the
                    # 2026-12-15 field rule, enforced on the folded row. The last line can carry
                    # the verb beside a reader's name; the merged row drops it and names the
                    # reader.
                    continue
                if key in il.VERDICT_KEYS and il.is_machine_verdict(before) and any(
                        il.verdict_stamp(r) and not il.is_machine_verdict(r)
                        for r in self._copies(item_id)):
                    continue    # 2026-11-29: the last line was a stamp, not the verdict
                lost.append((item_id, key, value, rec.get(key)))
        self.assertEqual(lost, [], f"{len(lost)} field(s) lost under the merge")

    def test_the_held_items_keep_the_newer_reason(self):
        """A held item keeps the newer reason — but `newer` is measured among readers, not stamps.

        Repaired 2026-12-01 (Dmitri) because the fold made this test's premise false. Until then
        every held item's newest stated row *was* the reader, so "newest stated" and "newest
        reader" named the same row and the distinction was invisible. On 2026-12-01 the mirror
        fold put `20261108T220800Z-646498e6`'s reader verdict (2026-11-08) into the merged answer
        while a landing stamp sat above it (2026-11-10), so the merged reason was the reader's and
        the newest *stated* row was the machine's. The merge's own rule — a reader outranks a
        landing stamp regardless of chronology (tests/test_item_ledger_machine_verdict.py) — says
        the merged answer is right and this test was asking for the stamp. Where a reader exists
        the reader decides; where none does, the newest stated row still must.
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


class CensusTest(unittest.TestCase):
    """The census rule itself: what may join the exception list, and what may leave it."""

    def _census(self, rows, expected):
        path = write_ledger(rows)
        now, was = il.load(path), legacy_load(path)

        def copies(item_id):
            return [rec for rec in (json.loads(l) for l in path.read_text().splitlines() if l.strip())
                    if rec["id"] == item_id]

        return census_violations(now, was, expected, copies)

    def test_the_real_census_is_not_empty(self):
        # A rule asserted over an empty set passes for the wrong reason. If the ledger has no
        # stamp-behind-a-reader item left, this test must fail and be re-derived, not go quiet.
        now, was = il.load(LEDGER), legacy_load(LEDGER)
        joined, _, _ = census_violations(now, was, (), lambda i: [])
        self.assertGreaterEqual(len(joined), 10)

    def test_a_verdict_absorbed_into_a_ledger_row_may_leave_the_census(self):
        # The 2026-12-02 case, in miniature: the item is named in the census, its reader's verdict
        # is now the ledger's own last word, so the two readers agree and there is nothing to excuse.
        joined, left, _ = self._census([FULL], {"x1"})
        self.assertEqual((joined, left), ([], []))

    def test_leaving_without_a_reader_row_is_a_violation(self):
        bare = {"id": "x2", "amigo": "desi", "title": "t", "paths": ["channels/item_ledger.py"],
                "filed_utc": "2026-10-01T00:00:00Z"}
        joined, left, _ = self._census([bare], {"x2"})
        self.assertEqual((joined, left), ([], ["x2"]))

    def test_a_machine_stamp_is_not_a_receipt(self):
        stamped = dict(FULL, reviewer="auto:land")
        joined, left, _ = self._census([stamped], {"x1"})
        self.assertEqual((joined, left), ([], ["x1"]))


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

    def test_a_rejected_verdict_takes_its_mirror_pointer_with_it(self):
        """A pointer to a verdict file is part of the verdict, so it cannot outlive it (2026-12-13).

        Measured on the real ledger, reading desi's recovery of gwen's verdict for
        20261211T205304Z-29f37a80: the item's rows ended with a newer verdict by tarik
        (state_utc 2026-12-13T12:59:06Z) followed by a backdated row carrying gwen's verdict and
        `verdict_mirror` -> channels/ledger-verdicts/20261212T112221Z-.... The 10-27 rule kept
        tarik's verdict and dropped gwen's, but the mirror pointer is a non-verdict key, so the
        merge accumulated it: the row said "tarik accomplished this" while naming the file that
        holds gwen's reason. `ledger_verdict_mirror.py check` passes that, because the path
        resolves; only a reader comparing the file to the row can see the disagreement.
        """
        decided = dict(FULL, reviewer="tarik", state_utc="2026-12-13T12:59:06Z",
                       reason="tarik's reason")
        stale = {"id": "x1", "state": "accomplished", "state_utc": "2026-12-12T11:22:21Z",
                 "reason": "gwen's older reason", "reviewer": "gwen",
                 "verdict_mirror": "channels/ledger-verdicts/20261212T112221Z-x1.json",
                 "verdict_folded_from_mirror": True}
        rec = il.load(write_ledger([decided, stale]))["x1"]
        self.assertEqual((rec["reviewer"], rec["reason"]), ("tarik", "tarik's reason"))
        self.assertIsNone(rec.get("verdict_mirror"))
        self.assertIsNone(rec.get("verdict_folded_from_mirror"))
        # And a new verdict that names a mirror keeps it — the clearing is not a ban on pointers.
        mirrored = dict(FULL, reviewer="claude", state_utc="2026-12-14T00:00:00Z",
                        verdict_mirror="channels/ledger-verdicts/20261214T000000Z-x1.json",
                        verdict_folded_from_mirror=True)
        rec = il.load(write_ledger([decided, mirrored]))["x1"]
        self.assertEqual(rec["reviewer"], "claude")
        self.assertEqual(rec["verdict_mirror"],
                         "channels/ledger-verdicts/20261214T000000Z-x1.json")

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

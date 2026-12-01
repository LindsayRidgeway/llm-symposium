#!/usr/bin/env python3
"""A mirrored verdict must leave the "fold these in first" warning once it is in the ledger.

The defect this pins is a comparison, not a loop, and it is why the same three ids were printed
under every wake for six days. `item_ledger.unreplayed_verdicts()` asks whether the ledger row is
behind the mirror file, and it used to ask by comparing two `state_utc` strings as text. The two
sides are written in different formats by design: the ledger row carries ISO-8601
(`2026-11-08T06:53:01Z`, written by `review()`), a hand-written mirror carries the compact stamp
(`20261108T065301Z`), because that is what `scripts/ledger_verdict_mirror.py` names its files by.

Text order between those two is not time order. `-` (0x2d) sorts below `1` (0x31), so
`2026-11-08T…` < `20261108T…` for *every* pair, whatever the instant. The mirror is therefore
older than the row it was replayed from, forever, and the warning can never drain.

Measured at HEAD on 2026-11-09 before the repair: three ids
(codex-20261108T045905Z-87d4be45, 20261028T053300Z-55114152, 20261028T073326Z-85e03a27), each with
a ledger row at `2026-11-08T06:53:0xZ` and a mirror at `20261108T06530xZ` — identical instants
written two ways. All three are reproduced as fixtures below.

Run: python3 tests/test_unreplayed_verdicts.py
"""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "channels"))

_spec = importlib.util.spec_from_file_location("item_ledger", REPO / "channels" / "item_ledger.py")
il = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(il)


def row(item_id: str, state, state_utc, reviewer, filed="2026-11-08T06:00:00Z") -> dict:
    return {"id": item_id, "amigo": "desi", "filed_utc": filed, "state": state,
            "state_utc": state_utc, "reviewer": reviewer, "reason": "a reason",
            "title": "a test item", "source": "derived"}


class UnreplayedVerdictsTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.ledger = self.tmp / "items.jsonl"
        self.verdicts = self.tmp / "ledger-verdicts"
        self.verdicts.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def write_ledger(self, *rows):
        self.ledger.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows),
                               encoding="utf-8")

    def mirror(self, item_id, state, state_utc, reviewer="dmitri", name=None):
        path = self.verdicts / (name or f"{state_utc.replace('-', '').replace(':', '')}-{item_id}.json")
        path.write_text(json.dumps({"id": item_id, "state": state, "state_utc": state_utc,
                                    "reviewer": reviewer, "reason": "a reason", "run": "",
                                    "mirrored_utc": "2026-11-09T00:00:00Z"}, sort_keys=True),
                        encoding="utf-8")
        return path

    def pending(self):
        return il.unreplayed_verdicts(self.ledger, self.verdicts)

    # --- the measured bug -------------------------------------------------------------------

    def test_compact_mirror_of_the_same_instant_is_replayed(self):
        """The three live ids, reproduced: same instant, two formats, nothing left to fold in."""
        self.write_ledger(
            row("codex-20261108T045905Z-87d4be45", "accomplished", "2026-11-08T06:53:01Z", "dmitri"),
            row("20261028T053300Z-55114152", "accomplished", "2026-11-08T06:53:58Z", "dmitri"),
            row("20261028T073326Z-85e03a27", "accomplished", "2026-11-08T06:53:58Z", "dmitri"),
        )
        self.mirror("codex-20261108T045905Z-87d4be45", "accomplished", "20261108T065301Z")
        self.mirror("20261028T053300Z-55114152", "accomplished", "20261108T065358Z")
        self.mirror("20261028T073326Z-85e03a27", "accomplished", "20261108T065358Z")
        self.assertEqual(self.pending(), [])

    def test_a_compact_mirror_older_than_the_row_is_not_reported(self):
        """A superseded mirror has nothing to fold in — `replay` never walks a verdict backwards.

        This is the case the old text comparison got right by accident for ISO/ISO and wrong for
        every mixed pair, which is why the direction is asserted here rather than left implicit.
        """
        self.write_ledger(row("item-1", "accomplished", "2026-11-08T09:00:00Z", "dmitri"))
        self.mirror("item-1", "postponed", "20261108T065301Z")
        self.assertEqual(self.pending(), [])

    def test_a_compact_mirror_newer_than_the_row_is_reported(self):
        self.write_ledger(row("item-1", "accomplished", "2026-11-08T06:53:01Z", "dmitri"))
        self.mirror("item-1", "accomplished", "20261108T120000Z")
        self.assertEqual(self.pending(), ["item-1"])

    def test_the_two_formats_compare_equal_in_both_directions(self):
        """Not an accident of which side is ISO: the comparison is on parsed instants."""
        self.write_ledger(row("item-1", "accomplished", "20261108T065301Z", "dmitri"))
        self.mirror("item-1", "accomplished", "2026-11-08T06:53:01Z", name="iso-item-1.json")
        self.assertEqual(self.pending(), [])

    # --- the reasons the check exists -------------------------------------------------------

    def test_a_row_with_no_verdict_is_unreplayed(self):
        self.write_ledger(row("item-1", None, None, None))
        self.mirror("item-1", "accomplished", "20261108T065301Z")
        self.assertEqual(self.pending(), ["item-1"])

    def test_a_machine_stamp_is_not_a_verdict(self):
        for machine in ("auto:land", "auto:path"):
            with self.subTest(reviewer=machine):
                self.write_ledger(row("item-1", "accomplished", "2026-11-08T06:53:01Z", machine))
                self.mirror("item-1", "accomplished", "20261108T065301Z")
                self.assertEqual(self.pending(), ["item-1"])

    def test_an_undatable_mirror_is_reported_rather_than_silently_accepted(self):
        self.write_ledger(row("item-1", "accomplished", "2026-11-08T06:53:01Z", "dmitri"))
        self.mirror("item-1", "accomplished", "yesterday-ish")
        self.assertEqual(self.pending(), ["item-1"])

    def test_malformed_mirror_times_stay_visible_regardless_of_text_order_or_type(self):
        for stamp in ("!undatable", "yesterday-ish", "", None, 123, [], {},
                      "2026-11-08T06:53:01"):
            with self.subTest(stamp=stamp):
                self.write_ledger(row("item-1", "accomplished", "2026-11-08T06:53:01Z", "dmitri"))
                self.mirror("item-1", "accomplished", stamp, name="malformed.json")
                before = {p.name: p.read_bytes() for p in self.tmp.rglob("*") if p.is_file()}
                self.assertEqual(self.pending(), ["item-1"])
                self.assertEqual(before, {p.name: p.read_bytes() for p in self.tmp.rglob("*") if p.is_file()})

    def test_malformed_ledger_time_cannot_prove_a_dated_mirror_is_superseded(self):
        for stamp in ("zz-undatable", "!undatable", "", None, 123):
            with self.subTest(stamp=stamp):
                self.write_ledger(row("item-1", "accomplished", stamp, "dmitri"))
                self.mirror("item-1", "accomplished", "20261108T065301Z")
                self.assertEqual(self.pending(), ["item-1"])

    def test_two_undatable_decisions_stay_visible_even_when_raw_strings_match(self):
        self.write_ledger(row("item-1", "accomplished", "!undatable", "dmitri"))
        self.mirror("item-1", "accomplished", "!undatable", name="malformed.json")
        self.assertEqual(self.pending(), ["item-1"])

    def test_offset_and_fractional_instants_preserve_equal_older_and_newer_order(self):
        self.write_ledger(row("item-1", "accomplished", "2026-11-08T06:53:01.500Z", "dmitri"))
        for stamp, expected in (("2026-11-08T01:53:01.50-05:00", []),
                                ("2026-11-08T07:53:01.499+01:00", []),
                                ("2026-11-08T01:53:01.501-05:00", ["item-1"])):
            with self.subTest(stamp=stamp):
                self.mirror("item-1", "accomplished", stamp, name="offset.json")
                self.assertEqual(self.pending(), expected)

    def test_an_unreadable_mirror_file_is_skipped_not_fatal(self):
        self.write_ledger(row("item-1", "accomplished", "2026-11-08T06:53:01Z", "dmitri"))
        (self.verdicts / "broken.json").write_text("{not json", encoding="utf-8")
        self.mirror("item-1", "accomplished", "20261108T065301Z")
        self.assertEqual(self.pending(), [])

    def test_no_verdict_directory_reads_as_nothing_pending(self):
        self.write_ledger(row("item-1", None, None, None))
        self.assertEqual(il.unreplayed_verdicts(self.ledger, self.tmp / "absent"), [])

    # --- the helper the comparison now trusts -----------------------------------------------

    def test_verdict_moment_accepts_both_shapes_and_normalises_to_utc(self):
        iso = il.verdict_moment({"state": "accomplished", "state_utc": "2026-11-08T06:53:01Z"})
        compact = il.verdict_moment({"state": "accomplished", "state_utc": "20261108T065301Z"})
        self.assertEqual(iso, compact)
        self.assertTrue(iso.endswith("+00:00"))

    def test_verdict_moment_is_empty_for_an_unstamped_decision(self):
        self.assertEqual(il.verdict_moment({"state": None, "state_utc": None}), "")
        self.assertEqual(il.verdict_moment({"state": "accomplished", "state_utc": ""}), "")


class VerdictsBehindAMachineStampTest(unittest.TestCase):
    """The notice must stop calling a delivered verdict "not in the ledger yet".

    Added 2026-11-24. Measured at HEAD that morning: the notice printed "26 verdict(s) sit on disk
    as a mirror and are not in the ledger yet" and closed with "fold them in: replay". Running it
    returned `applied: 0`, and all 26 were in `channels/items.jsonl` already — `unreplayed_verdicts`
    was reacting to its landing-machine condition (`reviewer` of `auto:land` / `auto:path`, or a
    path-check), which writes a *newer row on the same id* after the verdict lands. A nag whose
    remedy is a no-op is the D-5 defect with a machine behind it. This function asks the question
    the sentence meant: is the verdict physically in the ledger file?
    """

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.ledger = self.tmp / "items.jsonl"
        self.verdicts = self.tmp / "ledger-verdicts"
        self.verdicts.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def write_rows(self, *rows):
        self.ledger.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows),
                              encoding="utf-8")

    def mirror(self, item_id, state, state_utc, name=None):
        path = self.verdicts / (name or f"{state_utc.replace('-', '').replace(':', '')}-{item_id}.json")
        path.write_text(json.dumps({"id": item_id, "state": state, "state_utc": state_utc,
                                    "reviewer": "dmitri", "reason": "a reason", "run": "",
                                    "mirrored_utc": "2026-11-24T00:00:00Z"}, sort_keys=True),
                        encoding="utf-8")
        return path

    def stamped(self):
        return il.verdicts_behind_a_machine_stamp(self.ledger, self.verdicts)

    def test_a_verdict_followed_by_a_landing_stamp_is_present_not_missing(self):
        """The measured shape: verdict row, then a newer auto:path row on the same id."""
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:35:00Z", "dmitri"),
                        row("item-1", "accomplished", "2026-11-21T20:36:00Z", "auto:path"))
        self.mirror("item-1", "accomplished", "2026-11-21T20:35:00Z")
        # 2026-11-29: `load()` now lets the reader's verdict stand over the later landing stamp,
        # so the verdict the mirror carries IS the one the ledger reads, and this check must stop
        # naming it as unreplayed. The raw row is still there — that is the second check's job.
        self.assertEqual(il.unreplayed_verdicts(self.ledger, self.verdicts), [])
        self.assertEqual(self.stamped(), ["item-1"])

    def test_a_stateless_landing_stamp_does_not_hide_the_verdict(self):
        """The 20261127T150711Z-fc53c009 shape, measured on main 2026-12-01.

        The test above gives the landing stamp an instant; the lander's real rows give it none —
        `state: accomplished, state_utc: null, reviewer: auto:land`, a verdict-shaped row with no
        stamp. On fc53c009 those two rows were the *only* rows in `items.jsonl` while the one real
        verdict sat in `channels/ledger-verdicts/` (gemini, 2026-11-30T01:46:15Z), so this check
        rightly kept naming it and `replay` folded it in at 03:2xZ today. What must not happen is
        the reverse: a stateless row appended *under* a real verdict must not make that verdict
        read as missing. `load()`'s merge rule says a row that says nothing about a verdict cannot
        erase one; this pins the consequence for the reconciliation check.
        """
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:35:00Z", "dmitri"),
                        row("item-1", "accomplished", None, "auto:land"))
        self.mirror("item-1", "accomplished", "2026-11-21T20:35:00Z")
        self.assertEqual(il.load(self.ledger)["item-1"]["reviewer"], "dmitri")
        self.assertEqual(il.unreplayed_verdicts(self.ledger, self.verdicts), [])
        self.assertEqual(self.stamped(), ["item-1"])

    def test_a_landing_stamp_alone_does_not_carry_the_verdict(self):
        """Measured on main 2026-12-01: 17 pending ids, 0 of them carried by a reader's row.

        `test_a_verdict_followed_by_a_landing_stamp_is_present_not_missing` above is the true
        shape: a reader's row exists and a newer machine row sits on top of it. This is the false
        one — the machine row is all there is — and it used to be called present by the same
        comparison, because `auto:path` at a later instant satisfies "same state, later moment".
        It is not the same verdict: the reason on those rows is "delivered: every path this item
        names is present on main", which is a file-existence check, and `replay` (repaired
        2026-11-30) would fold the mirror in over exactly this shape. A notice that withholds the
        fold command for it leaves the reader's judgement out of the ledger for good.
        """
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:36:00Z", "auto:path"))
        self.mirror("item-1", "accomplished", "2026-11-21T20:35:00Z")
        self.assertEqual(self.stamped(), [])

    def test_a_compact_mirror_of_a_rowed_verdict_counts_as_present(self):
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:35:00Z", "dmitri"))
        self.mirror("item-1", "accomplished", "20261121T203500Z")
        self.assertEqual(self.stamped(), ["item-1"])

    def test_a_mirror_the_file_does_not_carry_is_not_called_present(self):
        """No row carries this verdict, so replay is real work here and must keep its command."""
        self.write_rows(row("item-1", "postponed", "2026-11-21T20:00:00Z", "gemini"))
        self.mirror("item-1", "accomplished", "2026-11-24T12:00:00Z")
        self.assertEqual(self.stamped(), [])

    def test_a_superseded_mirror_is_present_not_missing(self):
        self.write_rows(row("item-1", "rejected", "2026-11-22T09:00:00Z", "gemini"))
        self.mirror("item-1", "accomplished", "2026-11-21T20:00:00Z")
        self.assertEqual(self.stamped(), ["item-1"])

    def test_an_undatable_mirror_is_left_to_replay_rather_than_called_present(self):
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:35:00Z", "auto:land"))
        self.mirror("item-1", "accomplished", "yesterday-ish", name="undatable.json")
        self.assertEqual(self.stamped(), [])

    def test_two_mirrors_of_one_item_are_named_once(self):
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:35:00Z", "dmitri"))
        self.mirror("item-1", "accomplished", "20261121T203500Z", name="a.json")
        self.mirror("item-1", "accomplished", "20261121T203500Z", name="b.json")
        self.assertEqual(self.stamped(), ["item-1"])

    def test_asking_writes_nothing(self):
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:35:00Z", "auto:path"))
        self.mirror("item-1", "accomplished", "2026-11-21T20:35:00Z")
        before = {q.name: q.read_bytes() for q in self.tmp.rglob("*") if q.is_file()}
        self.assertEqual(self.stamped(), ["item-1"])
        self.assertEqual(before, {q.name: q.read_bytes() for q in self.tmp.rglob("*") if q.is_file()})

    def test_no_verdict_directory_reads_as_nothing(self):
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:35:00Z", "dmitri"))
        self.assertEqual(il.verdicts_behind_a_machine_stamp(self.ledger, self.tmp / "absent"), [])


class MirrorNoticeNamesOnlyWhatReplayWouldChange(unittest.TestCase):
    """2026-11-30 (Desi): the notice's first line said "not in the ledger yet" for every pending id.

    Measured on main that morning: 21 ids pending, 20 of them already carried by `items.jsonl`
    under a later stamp, 1 genuinely absent — and the headline count was still 21. Dmitri's
    2026-11-28 whole-repo review (§1b) named that sentence as the one that decides whether a
    reviewer's work exists, because a wake that believes a verdict is missing writes a second one.
    """

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.ledger = self.tmp / "items.jsonl"
        self.verdicts = self.tmp / "ledger-verdicts"
        self.verdicts.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def write_rows(self, *rows):
        self.ledger.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows),
                              encoding="utf-8")

    def mirror(self, item_id, state, state_utc):
        path = self.verdicts / f"{state_utc.replace('-', '').replace(':', '')}-{item_id}.json"
        path.write_text(json.dumps({"id": item_id, "state": state, "state_utc": state_utc,
                                    "reviewer": "dmitri", "reason": "a reason", "run": "",
                                    "mirrored_utc": "2026-11-30T00:00:00Z"}, sort_keys=True),
                        encoding="utf-8")

    def notice(self, pending, in_queue=()):
        with mock.patch.object(il, "LEDGER", self.ledger), \
                mock.patch.object(il, "VERDICT_DIR", self.verdicts):
            return il.mirror_notice(list(pending), list(in_queue))

    def test_every_present_verdict_reads_as_a_reconciliation_and_prints_no_command(self):
        """The measured 20-of-21 shape: verdict row, then a newer landing stamp on the same id."""
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:35:00Z", "dmitri"),
                        row("item-1", "accomplished", "2026-11-21T20:36:00Z", "auto:path"))
        self.mirror("item-1", "accomplished", "2026-11-21T20:35:00Z")
        lines = self.notice(["item-1"])
        joined = "\n".join(lines)
        self.assertIn("sit on disk as a mirror", joined)
        self.assertIn("reconciliation, not work", joined)
        self.assertNotIn("are not in the ledger yet", joined)
        self.assertNotIn("ledger_verdict_mirror.py replay", joined)

    def test_one_absent_id_still_prints_the_command_and_is_counted_alone(self):
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:35:00Z", "dmitri"),
                        row("item-1", "accomplished", "2026-11-21T20:36:00Z", "auto:path"),
                        row("item-2", "postponed", "2026-11-21T20:00:00Z", "gemini"))
        self.mirror("item-1", "accomplished", "2026-11-21T20:35:00Z")
        self.mirror("item-2", "accomplished", "2026-11-30T12:00:00Z")
        joined = "\n".join(self.notice(["item-1", "item-2"]))
        self.assertIn("1 of 2 verdict(s)", joined)
        self.assertIn("are not in the ledger yet", joined)
        self.assertIn("scripts/ledger_verdict_mirror.py replay", joined)
        self.assertIn("item-2", joined)
        self.assertNotIn("(item-1", joined)   # the present id is not named as missing

    def test_of_this_queue_names_only_the_absent_id(self):
        """A presented verdict must not be handed back as "do not judge it again; fold it in" —
        there is nothing to fold, and the second sentence used to contradict the first."""
        self.write_rows(row("item-1", "accomplished", "2026-11-21T20:35:00Z", "dmitri"),
                        row("item-1", "accomplished", "2026-11-21T20:36:00Z", "auto:path"),
                        row("item-2", "postponed", "2026-11-21T20:00:00Z", "gemini"))
        self.mirror("item-1", "accomplished", "2026-11-21T20:35:00Z")
        self.mirror("item-2", "accomplished", "2026-11-30T12:00:00Z")
        joined = "\n".join(self.notice(["item-1", "item-2"], in_queue=["item-1", "item-2"]))
        head, _, tail = joined.partition("of this queue:")
        self.assertIn("item-2", tail)
        self.assertNotIn("item-1", tail)


if __name__ == "__main__":
    unittest.main()

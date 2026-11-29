"""A landing stamp is not a verdict (added 2026-11-29, Dmitri).

Measured on main before this rule existed: two items — `20261122T013404Z-09a54086` and
`20261122T110849Z-df4a7dc2` — read `accomplished` by `auto:land` in `load()`, while the only reader
who ever judged them had said `postponed`: "evidence not in this checkout". The machine row is
stamped when the run lands, which is *after* the reading, so `verdict_stamp()` called it newer and
merge_row's "a stated verdict wins whole" handed it the item; and `load_judged()` only looked right
because a mirror file happened to rescue the other answer. A ledger whose `load()` says the opposite
of its own reviewers is the failure this file pins.

What these tests protect, in order: the two real shapes (machine newer by stamp; machine later in
the file but older by stamp), the fact that the delivery stamp survives the repair instead of being
deleted, the ordinary cases that must not move (machine-only items, and two readers disagreeing),
and the delivery-check sentence, which is a machine statement written with a person's name on it
and is the shape most likely to slip past a reviewer-name test alone.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "channels"))
import item_ledger  # noqa: E402


def _row(item_id: str, state=None, reviewer=None, state_utc=None, reason="", **extra) -> str:
    rec = {"id": item_id, "title": "a piece of work", "state": state,
           "reviewer": reviewer, "state_utc": state_utc, "reason": reason}
    rec.update(extra)
    return json.dumps(rec, sort_keys=True)


def _load(tmp_path: Path, lines: list[str]) -> dict:
    ledger = tmp_path / "items.jsonl"
    ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return item_ledger.load(ledger)


MACHINE = _row("item-1", "accomplished", "auto:land", "2026-11-22T21:52:42Z",
               "landed on main (lander's test gate passed)")
READER = _row("item-1", "postponed", "gemini", "2026-11-22T21:34:53Z",
              "evidence not in this checkout: channels/ledger-verdicts/2026...json")


class TestMachineStampIsNotAVerdict:
    def test_machine_newer_by_stamp_cannot_overwrite_the_reader(self, tmp_path):
        # The landed-before-it-was-read shape: the machine stamp is newer, so "the newest stated
        # verdict wins" used to hand it the item even though it says nothing about the work.
        item = _load(tmp_path, [MACHINE, READER])["item-1"]
        assert item["state"] == "postponed"
        assert item["reviewer"] == "gemini"
        assert item["state_utc"] == "2026-11-22T21:34:53Z"

    def test_machine_later_in_the_file_cannot_outrank_an_older_reader(self, tmp_path):
        # The 10-27 rule refuses an older row; it must not refuse a reader in favour of a machine,
        # which is the identical sentence reached through the other branch.
        item = _load(tmp_path, [READER, MACHINE])["item-1"]
        assert item["state"] == "postponed"
        assert item["reviewer"] == "gemini"

    def test_the_delivery_stamp_survives_the_repair(self, tmp_path):
        # The fact "landed on main at 21:52Z" is true and worth keeping; it is simply not a verdict.
        item = _load(tmp_path, [MACHINE, READER])["item-1"]
        assert item["machine_stamped_utc"] == "2026-11-22T21:52:42Z"
        assert item["verdict_kept_from"] == "2026-11-22T21:34:53Z"

    def test_a_machine_stamp_alone_still_closes_the_item(self, tmp_path):
        # No reader, no change: the delivery record is what most rows in this ledger have.
        item = _load(tmp_path, [MACHINE])["item-1"]
        assert item["state"] == "accomplished"
        assert item["reviewer"] == "auto:land"

    def test_two_readers_are_left_to_the_old_rules(self, tmp_path):
        # The authority rule must not touch reader-vs-reader: newer still wins, no new fields.
        newer = _row("item-2", "accomplished", "desi", "2026-11-23T14:57:13Z", "read the three mirrors")
        older = _row("item-2", "postponed", "gemini", "2026-11-22T21:34:53Z", "evidence not in this checkout")
        item = _load(tmp_path, [older, newer])["item-2"]
        assert (item["state"], item["reviewer"]) == ("accomplished", "desi")
        assert "machine_stamped_utc" not in item

    def test_the_delivery_sentence_is_a_machine_row_whatever_it_is_signed(self, tmp_path):
        # pre-2026-10-30 the path check wrote `reviewer: dmitri`; `is_path_check()` reads the
        # sentence, and the merge rule has to read it the same way or the repair misses the rows
        # that most need it.
        mis_signed = _row(
            "item-3", "accomplished", "dmitri", "2026-11-15T12:45:10Z",
            item_ledger.PATH_CHECK_REASON_PREFIX + " (channels/item_ledger.py)",
        )
        reader = _row("item-3", "postponed", "desi", "2026-11-15T09:24:22Z",
                      "delivery state: unlanded dispatch channels/sent/2026-11-14-...md")
        item = _load(tmp_path, [mis_signed, reader])["item-3"]
        assert (item["state"], item["reviewer"]) == ("postponed", "desi")

    def test_no_repair_means_no_extra_fields(self, tmp_path):
        # A reader's row after a machine's, already the right way round: nothing is annotated, so
        # the ledger does not grow a field on every item that was ever landed after a reading.
        reader = _row("item-4", "accomplished", "gemini", "2026-11-27T01:41:48Z", "read run 20261119...")
        machine = _row("item-4", "accomplished", "auto:land", "2026-11-19T06:41:31Z", "landed on main")
        item = _load(tmp_path, [machine, reader])["item-4"]
        assert (item["state"], item["reviewer"]) == ("accomplished", "gemini")
        assert "machine_stamped_utc" not in item

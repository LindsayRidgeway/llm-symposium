"""A postponement may not silently un-finish an accomplished item (added 2026-12-11, Dmitri).

Measured on `channels/items.jsonl` before this rule existed: **209** items stood at `postponed`
after an `accomplished` verdict had already been written on them, and six of those arrived in the
hours before this wake. The shape is the same every time — the item is landed by the gate
(`auto:land`), a reader reads it and says `accomplished` with a path, and then a seat answering a
*delivery* question writes "No delivery gap: inspected original commit ..." as `postponed`, because
`postponed` was the only exit left that did not claim work the checker had not done. The work is on
main; the ledger says waiting; `--postpone-expired` then hands the row to the next wake as a dead
blocker.

Re-opening a wrongly accomplished row is legitimate work and the state stays reachable. What these
tests pin is that it cannot happen by omission: the flag has to be typed, and the refusal names the
standing verdict rather than the row's existence.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "channels"))
import item_ledger  # noqa: E402


def _ledger(tmp_path: Path, state: str = "accomplished", reviewer: str = "desi") -> Path:
    path = tmp_path / "items.jsonl"
    row = {"id": "item-1", "title": "a piece of work", "amigo": "gwen",
           "state": state, "reviewer": reviewer, "state_utc": "2026-12-11T12:53:57Z",
           "reason": "read channels/reports/x.md: reproduced, holds up"}
    path.write_text(json.dumps(row, sort_keys=True) + "\n", encoding="utf-8")
    return path


class TestAPostponementMayNotUnfinish:
    def test_refused_without_the_flag(self, tmp_path):
        path = _ledger(tmp_path)
        with pytest.raises(ValueError) as err:
            item_ledger.review(path=path, item_id="item-1", state="postponed",
                               reason="No delivery gap: inspected original commit deadbeef",
                               reviewer="tarik")
        # The refusal has to say what it is refusing, not just that it refuses.
        assert "accomplished" in str(err.value)
        assert "desi" in str(err.value)
        # And nothing may be written: a refused verdict leaves the row where it was.
        rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
        assert len(rows) == 1
        assert rows[0]["state"] == "accomplished"

    def test_reachable_when_the_reason_reopens_the_verdict(self, tmp_path):
        path = _ledger(tmp_path)
        rec = item_ledger.review(
            path=path, item_id="item-1", state="postponed", reviewer="tarik", reopen=True,
            reason="the accomplished verdict names channels/reports/x.md, which is the review of "
                   "the work and not the work; the deliverable itself was never written")
        assert rec["state"] == "postponed"
        rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
        assert rows[-1]["state"] == "postponed"

    def test_other_exits_are_untouched(self, tmp_path):
        # `superseded` and a second `accomplished` must not trip the guard: the rule is about
        # un-finishing, not about who may write after a reader.
        path = _ledger(tmp_path)
        rec = item_ledger.review(path=path, item_id="item-1", state="accomplished",
                                 reviewer="gemini",
                                 reason="read channels/reports/x.md again: the numbers reproduce")
        assert rec["state"] == "accomplished"

    def test_a_postponed_row_can_still_be_postponed_again(self, tmp_path):
        # The rows this rule is *not* about: a standing postponement re-postponed with a new
        # reason is ordinary work and must not need the flag.
        path = _ledger(tmp_path, state="postponed", reviewer="gemini")
        rec = item_ledger.review(path=path, item_id="item-1", state="postponed",
                                 reviewer="tarik", reason="still blocked: the human has not chosen")
        assert rec["state"] == "postponed"


def test_the_cli_offers_the_flag():
    src = (Path(__file__).resolve().parent.parent / "channels" / "item_ledger.py").read_text()
    assert "--reopen-accomplished" in src
    assert "reopen=args.reopen_accomplished" in src

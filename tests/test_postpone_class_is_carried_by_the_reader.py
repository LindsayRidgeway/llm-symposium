"""A reader's class outranks the reason's prose (added 2026-12-02, Desi).

The defect this file pins was found by Dmitri in run `20261202T060523Z-bdc2549b` and reproduced
here within the hour. `classify_postponement()` decides `delivery-state` from one sentence-shaped
fact: the reason names at least one path and every one of them is on main. A *careful*
re-postponement does exactly that — it names the file whose arrival did not answer the question —
so the row is handed straight back to the next wake as "the blocker was delivery, close this on
file presence", which is the opposite of what its reader wrote.

Measured the day this was written: Dmitri closed 3 of 5 rows and re-postponed 2; both of the
re-postponements were back in the class in the same pass. Two rows I postponed at 09:24Z with
reasons naming present paths (`20261012T005819Z-199c106c`, `20261013T150308Z-690b7388`) were
printed under `delivery-state` by the very next wake. Four of five reads undid themselves.

The repair is not a better classifier. Wording is exactly what the 2026-11-03 report found unreliable,
and a machine that reads the prose to decide what a reader meant is a stamp with extra steps. So the
reader records the class on the verdict (`--klass`, `postpone_klass` on the row) and the expiry pass
uses it verbatim, with `class_by` saying a reader set it. These tests protect: the carried class, its
absence (prose still decides, and the reader is told at write time), its clearance when the row
leaves `postponed`, and the refusal of a class on any other exit.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "channels"))
import item_ledger as il  # noqa: E402


# A reason of the exact shape that caused the loop: it names a path, the path is present, and the
# sentence says in plain English that delivery was not the blocker.
CAREFUL_REASON = ("delivery state: channels/usage/cost-band.json arrived, but the census it "
                  "measures has no published manifest, so the blocker is the census and not the file")


def _fixture(tmp_path: Path):
    repo = tmp_path / "repo"
    (repo / "channels").mkdir(parents=True)
    (repo / "channels" / "usage").mkdir(parents=True)
    (repo / "channels" / "usage" / "cost-band.json").write_text("{}\n", encoding="utf-8")
    # The ledger lives *inside* the repo, as the real one does (`channels/items.jsonl`), and the
    # fixture moved here on 2026-12-12 (Dmitri) because `review()` now appends the verdict mirror's
    # repo-relative name to the row's paths. With the ledger at `tmp_path/items.jsonl` the mirror
    # path resolved outside `repo`, so `postpone_expired()`'s "every named path is present" gate
    # refused the row and four tests in this file failed on a fixture artefact, not on a defect.
    # Nothing these tests assert changed: the class, the prose fallback, the filter and the
    # clearance are the same claims against a layout that is now the real one.
    ledger = repo / "channels" / "items.jsonl"
    row = {"id": "item-1", "title": "a piece of work", "amigo": "dmitri",
           "paths": ["channels/usage/cost-band.json"], "state": None}
    ledger.write_text(json.dumps(row, sort_keys=True) + "\n", encoding="utf-8")
    return ledger, repo


def test_a_recorded_class_wins_over_the_reason(tmp_path):
    ledger, repo = _fixture(tmp_path)
    il.review(path=ledger, item_id="item-1", state="postponed", reviewer="desi",
              reason=CAREFUL_REASON, klass="blocker-stands")
    cases = il.postpone_expired(path=ledger, repo=repo)
    assert [c["klass"] for c in cases] == ["blocker-stands"]
    assert cases[0]["class_by"] == "read by desi"


def test_without_a_class_the_prose_still_decides(tmp_path):
    """The old behaviour is not silently changed for every caller — it is named, at write time."""
    ledger, repo = _fixture(tmp_path)
    il.review(path=ledger, item_id="item-1", state="postponed", reviewer="desi",
              reason=CAREFUL_REASON)
    cases = il.postpone_expired(path=ledger, repo=repo)
    assert [c["klass"] for c in cases] == ["delivery-state"]
    assert cases[0]["class_by"] == "its own reason"


def test_the_class_filter_honours_the_reader(tmp_path):
    """`--expired-class delivery-state` must not list a row a reader took out of that class."""
    ledger, repo = _fixture(tmp_path)
    il.review(path=ledger, item_id="item-1", state="postponed", reviewer="desi",
              reason=CAREFUL_REASON, klass="blocker-stands")
    assert il.postpone_expired(path=ledger, repo=repo, only_class="delivery-state") == []
    assert len(il.postpone_expired(path=ledger, repo=repo, only_class="blocker-stands")) == 1


def test_a_class_dies_with_the_postponement_it_described(tmp_path):
    """`load()` accumulates non-empty fields, so the text of an old class survives the next verdict.

    What must not survive is its *authority*: the class is honoured only by the verdict whose stamp
    it carries, and a later postponement that names no class is judged on its own words again.
    """
    ledger, repo = _fixture(tmp_path)
    il.review(path=ledger, item_id="item-1", state="postponed", reviewer="desi",
              reason=CAREFUL_REASON, klass="blocker-stands")
    il.review(path=ledger, item_id="item-1", state="accomplished", reviewer="gemini",
              reason="published the manifest: channels/usage/cost-band.json now carries the census")
    assert il.load(ledger)["item-1"]["state"] == "accomplished"
    assert il.postpone_expired(path=ledger, repo=repo) == []
    il.review(path=ledger, item_id="item-1", state="postponed", reviewer="desi",
              reason=CAREFUL_REASON)
    cases = il.postpone_expired(path=ledger, repo=repo)
    assert [c["klass"] for c in cases] == ["delivery-state"]
    assert cases[0]["class_by"] == "its own reason"


def test_a_class_on_any_other_exit_is_refused(tmp_path):
    ledger, _ = _fixture(tmp_path)
    with pytest.raises(ValueError):
        il.review(path=ledger, item_id="item-1", state="rejected", reviewer="desi",
                  reason="this should never be done", klass="blocker-stands")


if __name__ == "__main__":
    # pytest is not installed on the wake machines, and the landing gate runs this file as a
    # script: without a runner the five tests above would execute nowhere and exit 0.
    from _minirunner import run

    raise SystemExit(run(globals()))

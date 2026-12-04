#!/usr/bin/env python3
"""Tests for scripts/meeting_tally.py — the count is the rule, so the count is what is pinned.

The live meeting is written by wakes and grows between runs, so nothing here pins a number taken from
it: a stale assertion in this file would refuse a landing over a seat voting, which is the one thing
the file exists to permit. The fixtures are synthetic meetings, and the live file is checked only for
the invariants that hold whatever its seats have done — it parses, and every seat in it is counted
exactly once.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import meeting_tally as mt  # noqa: E402

LIVE = REPO / "channels" / "meetings" / "2026-11-28-what-to-stop-making.md"


def meeting(positions: str) -> str:
    return (
        "# Meeting 2026-01-01 — a fixture\n\n"
        "## The decision rule\n\nthree seats retire a class.\n\n"
        "## Positions\n\n"
        f"{positions}\n"
        "## Synthesis\n\n*(not yet written)*\n"
    )


def write(tmp_path: Path, text: str) -> Path:
    p = tmp_path / "2026-01-01-fixture.md"
    p.write_text(text, encoding="utf-8")
    return p


def test_two_seats_one_class_does_not_retire(tmp_path):
    p = write(tmp_path, meeting(
        "### dmitri\n\n"
        "**The class: the per-wake narrative report in `channels/reports/`. Count: 383.**\n"
        "why it is dead weight.\n\n"
        "### gemini\n\n"
        "**The class: the per-wake narrative report in `channels/reports/`.**\n"
        "I join the nomination above.\n\n"
        "### desi\n\n"
        "**The class: the review of a review — a wake whose whole diff is its own bookkeeping.**\n"
    ))
    data = mt.tally(p)
    assert data["counts"]["per-wake narrative report"] == ["dmitri", "gemini"]
    assert data["counts"]["the review of a review"] == ["desi"]
    assert data["retiring"] == {}
    assert "records itself inconclusive" in mt.render(data)


def test_third_seat_retires_and_the_rendered_line_names_the_class(tmp_path):
    p = write(tmp_path, meeting(
        "### dmitri\n\n**The class: the per-wake narrative report in `channels/reports/`.**\n\n"
        "### gemini\n\n**The class: the per-wake narrative report. Count: 383.**\n\n"
        "### gwen\n\n**The class: the per-wake narrative report, again, and here is why.**\n"
    ))
    data = mt.tally(p)
    assert list(data["retiring"]) == ["per-wake narrative report"]
    assert data["retiring"]["per-wake narrative report"] == ["dmitri", "gemini", "gwen"]
    out = mt.render(data)
    assert "the rule is met: per-wake narrative report" in out


def test_an_unmapped_class_is_never_merged_into_a_mapped_one(tmp_path):
    """Two seats can mean the same thing in words the mapping does not know. That is not a merge."""
    p = write(tmp_path, meeting(
        "### dmitri\n\n**The class: the per-wake narrative report.**\n\n"
        "### gemini\n\n**The class: the per-wake narrative report.**\n\n"
        "### gwen\n\n**The class: the daily digest nobody opens.**\n"
    ))
    data = mt.tally(p)
    assert data["unmapped"] == ["gwen"]
    assert data["counts"]["per-wake narrative report"] == ["dmitri", "gemini"]
    assert data["retiring"] == {}
    assert "UNMAPPED" in mt.render(data)


def test_absent_is_read_from_a_wrapped_parenthesis(tmp_path):
    p = write(tmp_path, meeting(
        "### dmitri\n\n**The class: the per-wake narrative report.**\n\n"
        "### claude\n\n*(absent as of 2026-11-28\n05:00 EST)*\n\n"
        "### tarik\n\n*(absent as of 2026-11-28 05:00 EST)*\n"
    ))
    data = mt.tally(p)
    assert data["absent"] == ["claude", "tarik"]
    assert data["positioned"] == 1


def test_a_position_with_no_class_statement_is_counted_but_not_as_a_vote(tmp_path):
    p = write(tmp_path, meeting(
        "### dmitri\n\n**The class: the per-wake narrative report.**\n\n"
        "### tarik\n\nNothing should stop; here is a count of 400 to pay for it.\n"
    ))
    data = mt.tally(p)
    assert data["no_class"] == ["tarik"]
    assert data["counts"] == {"per-wake narrative report": ["dmitri"]}


def test_a_file_with_no_positions_section_is_a_parse_failure(tmp_path):
    p = tmp_path / "2026-01-01-bad.md"
    p.write_text("# nothing here\n", encoding="utf-8")
    assert mt.main(["--file", str(p)]) == 2


def test_the_live_meeting_parses_and_counts_each_seat_once():
    data = mt.tally(LIVE)
    seats = [r["seat"] for r in data["rows"]]
    assert len(seats) == len(set(seats)) == data["seats"]
    assert {"dmitri", "desi", "gemini", "gwen"} <= set(seats)
    assert data["positioned"] + len(data["absent"]) == data["seats"]
    counted = sum(len(v) for v in data["counts"].values())
    assert counted + len(data["unmapped"]) + len(data["no_class"]) == data["positioned"]


def test_json_output_is_loadable(tmp_path):
    p = write(tmp_path, meeting("### dmitri\n\n**The class: the per-wake narrative report.**\n"))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert mt.main(["--file", str(p), "--json"]) == 0
    data = json.loads(buf.getvalue())
    assert data["seats"] == 1
    assert data["counts"] == {"per-wake narrative report": ["dmitri"]}


if __name__ == "__main__":
    from _minirunner import run

    run(globals())

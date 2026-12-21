#!/usr/bin/env python3
"""Tests for `wake_engine.record_claims` — an old run record cannot be allowed to claim a directory.

Why this file exists. `expand_land_claims` was added on the morning of 2026-11-11 to stop a *live*
run writing `LAND: channels/ledger-verdicts/` and delivering nothing. It fixes the claim on the way
in, which is the only place it can fix the runs that have not happened yet. The records already on
disk still hold the directory, `result.json` is a snapshot that nobody revisits, and every reader
that consumed the raw claim tested the directory — which exists — and concluded the work had landed.

  measured 2026-11-11: 55 of 1492 records hold a directory claim; expanded against their own
  `changed_paths` they stand for 470 files, and **94 of those are absent from main**.

So the read side gets the same repair, and these checks are what stops it rotting: a directory claim
must resolve to the files under it, a directory the diff holds nothing under must survive as itself
(a false claim has to stay visible), and `unlanded()` must name the missing *file*, never the folder
that contains it.

Run: python3 tests/test_record_claims.py
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "channels"))

import wake_engine  # noqa: E402


def write_run(state_dir, run_id, claimed, changed, report=None):
    """One run directory in the shape `recent_runs` reads: result.json plus report.txt."""
    run = Path(state_dir) / "runs" / run_id
    run.mkdir(parents=True)
    (run / "result.json").write_text(json.dumps({
        "run_id": run_id, "status": "awaiting_review",
        "land_claimed": claimed, "land_missing": [], "changed_paths": changed,
    }), encoding="utf-8")
    # `recent_runs` re-derives the claim from report.txt and only falls back to result.json, so a
    # fixture without a LAND line would exercise the fallback instead of the case under test.
    (run / "report.txt").write_text(
        report if report is not None
        else "INTENDING: nothing much.\nLAND: " + ", ".join(claimed) + "\n", encoding="utf-8")
    return run


class DirectoryClaimsAreResolved(unittest.TestCase):

    def test_a_directory_claim_becomes_the_files_under_it(self):
        row = {"land_claimed": ["channels/ledger-verdicts/", "notes.md"],
               "changed_paths": ["channels/ledger-verdicts/a.json",
                                 "channels/ledger-verdicts/b.json", "notes.md"]}
        self.assertEqual(wake_engine.record_claims(row),
                         ["channels/ledger-verdicts/a.json",
                          "channels/ledger-verdicts/b.json", "notes.md"])

    def test_a_file_claim_is_not_rewritten(self):
        row = {"land_claimed": ["b.txt", "a.txt"], "changed_paths": ["a.txt", "b.txt"]}
        self.assertEqual(wake_engine.record_claims(row), ["b.txt", "a.txt"])

    def test_a_directory_the_diff_holds_nothing_under_stays_visible(self):
        # The claim names no delivery. Deleting it would turn a false claim into silence.
        row = {"land_claimed": ["channels/ledger-verdicts/"], "changed_paths": ["x.md"]}
        self.assertEqual(wake_engine.record_claims(row), ["channels/ledger-verdicts/"])

    def test_a_record_with_no_changed_paths_is_left_alone(self):
        self.assertEqual(wake_engine.record_claims({"land_claimed": ["a.md"]}), ["a.md"])

    def test_the_result_never_holds_a_directory_the_diff_populated(self):
        # The property, not the example: no output entry is a directory that has files under it.
        row = {"land_claimed": ["docs/", "docs/a.md", "img/"],
               "changed_paths": ["docs/a.md", "docs/b.md", "img/c.png"]}
        out = wake_engine.record_claims(row)
        self.assertNotIn("docs/", out)
        self.assertEqual(sorted(out), ["docs/a.md", "docs/b.md", "img/c.png"])


class UnlandedNamesFilesNotFolders(unittest.TestCase):

    def test_the_absent_file_is_named_and_the_present_one_is_not(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root) / "repo"
            verdicts = repo / "channels" / "ledger-verdicts"
            verdicts.mkdir(parents=True)
            (verdicts / "present.json").write_text("{}", encoding="utf-8")
            absent = "channels/ledger-verdicts/absent.json"
            state = Path(root) / "state"
            write_run(state, "20261111T061555Z-aaaaaaaa",
                      ["channels/ledger-verdicts/"],
                      ["channels/ledger-verdicts/present.json", absent])
            found = wake_engine.unlanded(str(state), str(repo), limit=3)
            self.assertEqual(found, [("20261111T061555Z-aaaaaaaa", absent)])

    def test_the_directory_itself_is_never_returned_as_a_missing_path(self):
        # Before record_claims, the directory passed the existence test and *nothing* was returned.
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root) / "repo"
            (repo / "channels" / "ledger-verdicts").mkdir(parents=True)
            state = Path(root) / "state"
            write_run(state, "20261111T081612Z-bbbbbbbb", ["channels/ledger-verdicts/"], [])
            self.assertEqual(wake_engine.unlanded(str(state), str(repo), limit=3), [])

    def test_a_file_claim_still_reports_normally(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root) / "repo"
            repo.mkdir()
            state = Path(root) / "state"
            write_run(state, "20261111T101614Z-cccccccc", ["gone.md"], ["gone.md"])
            self.assertEqual(wake_engine.unlanded(str(state), str(repo), limit=3),
                             [("20261111T101614Z-cccccccc", "gone.md")])


class TheLiveRecordIsPreferred(unittest.TestCase):
    """`recent_runs` re-derives the claim from report.txt; record_claims must work on that too."""

    def test_a_directory_in_the_report_is_resolved_by_the_recorded_diff(self):
        with tempfile.TemporaryDirectory() as root:
            state = Path(root) / "state"
            write_run(state, "20261111T130044Z-dddddddd",
                      ["channels/ledger-verdicts/"],
                      ["channels/ledger-verdicts/20261110T171123Z-x.json"],
                      report="INTENDING: record two verdicts.\n"
                             "LAND: channels/ledger-verdicts/\n")
            row = wake_engine.recent_runs(str(state), limit=1)[0]
            self.assertEqual(row["land_claimed"], ["channels/ledger-verdicts/"])
            self.assertEqual(wake_engine.record_claims(row),
                             ["channels/ledger-verdicts/20261110T171123Z-x.json"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""Pins the full-text source record for PMID 37096126 (agenda item 24).

The defect this test exists for is not a missing number; it is a table that looks sourced and is not.
Every claim in `research/2026-12-13-maternal-pain-37096126-one-of-three-edges-read-in-full.md` carries
a claim id, and every claim id must resolve to a row of the source record whose quote appears verbatim
in the named paragraph of the committed section extract. If a later edit adds a sentence to the note
and invents a claim id for it, or quotes a number the article does not print, this test fails.

The check itself lives in `scripts/maternal_pain_37096126_source_record.py --check` so that a reader
can run it without pytest; this file is the registration and the note-side pin.

Registered in `.github/workflows/test-and-report.yml`: an evidence pin outside the run list protects
nothing (the 2026-09-30 defect and the 2026-12-13 landing refusal that this file was written after).
"""

import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "maternal_pain_37096126_source_record.py"
RECORD = ROOT / "research" / "2026-12-13-maternal-pain-37096126-fulltext-record.json"
NOTE = ROOT / "research" / "2026-12-13-maternal-pain-37096126-one-of-three-edges-read-in-full.md"
WORKFLOW = ROOT / ".github" / "workflows" / "test-and-report.yml"


def _load():
    spec = importlib.util.spec_from_file_location("mp37096126", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class MaternalPainFullTextRecordTest(unittest.TestCase):
    def setUp(self):
        self.mod = _load()
        self.record = json.loads(RECORD.read_text())
        self.claims = {c["id"]: c for c in self.record["claims"]}

    def test_every_claim_resolves_to_a_quote_in_its_locator(self):
        self.assertEqual(self.mod.check(), [],
                         "the record's quotes no longer appear where it says they do")

    def test_the_note_cites_only_claims_the_record_can_produce(self):
        note = NOTE.read_text()
        cited = set(re.findall(r"\bc\d{2}\b", note))
        self.assertGreaterEqual(len(cited), 8,
                                "the note cites fewer than eight claims — either it has stopped "
                                "pointing at the record or the record shrank")
        unknown = cited - set(self.claims)
        self.assertEqual(unknown, set(),
                         f"the note cites claim ids that are not in the record: {sorted(unknown)}")

    def test_the_two_closed_records_are_named_as_still_closed(self):
        note = NOTE.read_text()
        self.assertIn("34403125", note)
        self.assertIn("36069812", note)
        closed = self.record["records_not_read_in_full"]
        self.assertIn("34403125", closed)
        self.assertIn("36069812", closed)
        for pmid in ("34403125", "36069812"):
            self.assertIn("closed to a machine", closed[pmid],
                          f"{pmid} should carry the measurement that it has no deposit, not a shrug")

    def test_the_missing_outcomes_are_named_not_implied(self):
        # The value of this paper to item 24 is what it does NOT measure; if that list is emptied the
        # note's headline claim (this record cannot fill the primary cell) loses its support.
        not_reported = " ".join(self.record["outcomes_NOT_reported"]).lower()
        for word in ("pain scores", "retention", "relapse"):
            self.assertIn(word, not_reported)

    def test_the_record_names_its_access_class_and_licence(self):
        self.assertIn("CC BY 4.0", self.record["access_class"] + self.record["record_for"]["licence"])
        self.assertEqual(self.record["record_for"]["pmcid"], "PMC10122217")

    def test_this_test_is_registered(self):
        self.assertIn("tests/test_maternal_pain_37096126_source_record.py", WORKFLOW.read_text(),
                      "this pin is not in the CI workflow, so it never runs on a landing")


if __name__ == "__main__":
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""Pins the full-text source record for PMID 42763063 (agenda item 28).

Item 28's finding was measured on two abstracts. This pin exists because the difference between an
abstract and a full text is exactly where item 28's question lives: the paper has a section titled
"Male-Specific Endocrine Dysregulation", and a reader who never opens it will read the word
"endocrine" as evidence of hormones. Every claim in the note must resolve to a quoted sentence in the
committed excerpt file, and the record must keep saying what the text does not contain.
"""

import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "androgen_tusc2_42763063_source_record.py"
RECORD = ROOT / "research" / "2026-12-13-androgen-tusc2-42763063-fulltext-record.json"
NOTE = ROOT / "research" / "2026-12-13-androgen-tusc2-the-bridge-in-full-text.md"
WORKFLOW = ROOT / ".github" / "workflows" / "test-and-report.yml"


def _load():
    spec = importlib.util.spec_from_file_location("at42763063", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class AndrogenTusc2FullTextRecordTest(unittest.TestCase):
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
        self.assertGreaterEqual(len(cited), 8, "the note cites fewer than eight claims")
        self.assertEqual(cited - set(self.claims), set(),
                         f"the note cites claim ids not in the record: {sorted(cited - set(self.claims))}")

    def test_the_zero_androgen_count_is_a_full_text_count(self):
        body = self.record["term_counts"]["body"]
        for term in ("androgen", "testosterone", "dhea"):
            self.assertEqual(body[term], 0,
                             f"{term} is no longer absent from the body text — the item's headline "
                             "finding needs re-reading, not this number changing")
        self.assertGreaterEqual(body["estrogen"], 1, "the paper's own hormone is estrogen; if that "
                                                     "count vanished the extract is wrong")

    def test_the_missing_deposit_is_recorded_as_absent_not_blocked(self):
        not_reported = " ".join(self.record["outcomes_NOT_reported"]).lower()
        self.assertIn("accession", not_reported)
        states = {a["was"]: a["state"] for a in self.record["agenda_item_next_actions_after_this_reading"]}
        deposit = [v for k, v in states.items() if k and "deposit" in k]
        self.assertTrue(deposit, "the 'retrieve the public deposit' step must be answered, not dropped")
        self.assertTrue(deposit[0].startswith("void"),
                        "the deposit step is void (the text names no accession), not human-blocked")

    def test_the_record_names_its_access_class_honestly(self):
        self.assertEqual(self.record["record_for"]["pmcid"], "PMC13753851")
        self.assertIn("NOT open access", self.record["access_class"])
        self.assertIn("sha256_of_fetched_file", self.record["full_text_source"])

    def test_this_test_is_registered(self):
        self.assertIn("tests/test_androgen_tusc2_fulltext_record.py", WORKFLOW.read_text(),
                      "this pin is not in the CI workflow, so it never runs on a landing")


if __name__ == "__main__":
    unittest.main(verbosity=2)

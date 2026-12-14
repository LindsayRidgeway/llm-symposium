#!/usr/bin/env python3
"""Pins the full-text source record for PMID 42196526 (agenda item 31).

Item 31's question is built from six transferability parameters, and its first reading could not state
any of them because the seed paper is closed. This record is the first row taken from a full text: a
claim in `research/2026-12-13-photodynamic-42196526-reread-in-full.md` exists only if the committed
section extract prints the sentence, in the paragraph the record names. If a later edit adds a number the
paper does not print — or the paper stops being silent about distance, fluence, or mW — this fails.

The check itself is `scripts/photodynamic_42196526_source_record.py --check`, runnable without pytest.
Registered in `.github/workflows/test-and-report.yml`: an evidence pin outside the run list protects
nothing (the 2026-09-30 dead table and the 2026-12-13 landing refusal are both instances).
"""

import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "photodynamic_42196526_source_record.py"
RECORD = ROOT / "research" / "2026-12-13-photodynamic-42196526-fulltext-record.json"
NOTE = ROOT / "research" / "2026-12-13-photodynamic-42196526-reread-in-full.md"
EXTRACT = ROOT / "research" / "2026-12-13-photodynamic-42196526-sections.txt"
WORKFLOW = ROOT / ".github" / "workflows" / "test-and-report.yml"


def _load():
    spec = importlib.util.spec_from_file_location("pdt42196526", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PhotodynamicFullTextRecordTest(unittest.TestCase):
    def setUp(self):
        self.mod = _load()
        self.record = json.loads(RECORD.read_text())
        self.claims = {c["id"]: c for c in self.record["claims"]}

    def test_every_claim_resolves_to_one_paragraph_of_the_extract(self):
        self.assertEqual(self.mod.check(), [],
                         "a claim's quote no longer appears once, in the paragraph it names")

    def test_the_note_cites_only_claims_the_record_can_produce(self):
        note = NOTE.read_text()
        cited = set(re.findall(r"\b(?:c|t)\d{2}\b", note))
        self.assertGreaterEqual(len(cited), 15,
                                "the note cites fewer than fifteen claims — it has stopped pointing "
                                "at the record or the record shrank")
        unknown = cited - set(self.claims)
        self.assertEqual(unknown, set(),
                         f"the note cites claim ids the record cannot produce: {sorted(unknown)}")

    def test_the_derived_irradiances_are_the_arithmetic_the_paper_prints(self):
        d = self.record["derived_arithmetic"]
        self.assertEqual(d["red_seconds_per_joule_per_cm2"], 77)
        self.assertEqual(d["blue_seconds_per_joule_per_cm2"], 13)
        self.assertAlmostEqual(d["red_irradiance_mw_per_cm2"], 1000 / 77, places=1)
        self.assertAlmostEqual(d["blue_irradiance_mw_per_cm2"], 1000 / 13, places=1)
        self.assertAlmostEqual(d["red_staph_step_minutes"], 30 * 77 / 60, places=1)

    def test_the_two_empty_parameters_are_still_recorded_as_empty(self):
        self.assertFalse(self.record["distance_stated"])
        self.assertFalse(self.record["temperature_measured"])
        self.assertIn("distance", NOTE.read_text().lower())
        self.assertIn("temperature", NOTE.read_text().lower())

    def test_the_record_names_an_open_access_licence_and_its_deposit(self):
        self.assertEqual(self.record["pmcid"], "PMC13207039")
        self.assertEqual(self.record["licence"], "CC BY 4.0")
        self.assertIn("PMC13207039", EXTRACT.read_text())

    def test_the_test_is_registered_in_ci(self):
        self.assertIn("tests/test_photodynamic_42196526_source_record.py", WORKFLOW.read_text(),
                      "the pin is not in the test run list, so a landing would not run it")


if __name__ == "__main__":
    unittest.main(verbosity=2)

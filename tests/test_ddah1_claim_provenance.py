#!/usr/bin/env python3
"""Every claim in the DDAH1 evidence table has to be producible from the source.

Written 2026-12-13 (Dmitri, clock wake) to finish the job the value-queue item
`one-adopted-evidence-map-gets-a-reader` asks for on agenda item 19: a source record
built from FULL TEXT, every claim in the table traceable to a named section / table /
figure of that text, and a test that FAILS IF THE TABLE CITES A CLAIM THE SOURCE
RECORD CANNOT PRODUCE.

The mechanism is deliberately dull. `research/ddah1-ukbiobank-source-record.json` holds
`full_text_locations` — short verbatim excerpts of PMC13564308 (CC-BY 4.0), each keyed
and titled — and `claim_provenance`, which maps each row of the evidence table to the
location that produces it plus the literal strings the row prints. This test fails if
a named location is missing or empty, if any row of the table has no provenance, if a
row cites a location the record does not hold, or if the location's verbatim text does
not contain the numbers the row claims. It runs offline against the stored excerpts; it
cannot re-fetch the paper, so the excerpts are the source of record.
"""

import json
import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "research" / "ddah1-ukbiobank-source-record.json"
TABLE = ROOT / "research" / "ddah1-arginine-ukbiobank-evidence-table.md"

BEGIN = "<!-- PROVENANCE-TABLE:BEGIN -->"
END = "<!-- PROVENANCE-TABLE:END -->"


class Ddah1ClaimProvenanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rec = json.loads(RECORD.read_text())
        cls.md = TABLE.read_text()
        cls.locs = cls.rec["full_text_locations"]
        cls.prov = cls.rec["claim_provenance"]

    # --- the record can produce its own claims -------------------------------

    def test_every_location_is_named_and_has_verbatim_text(self):
        self.assertTrue(self.locs, "no full-text locations recorded")
        for key, loc in self.locs.items():
            self.assertRegex(key, r"^[a-z0-9-]+$")
            self.assertGreater(len(loc.get("title", "")), 8, f"{key}: no readable title")
            self.assertGreater(len(loc.get("excerpt", "")), 80, f"{key}: excerpt too short to be a source")

    def test_every_evidence_row_has_at_least_one_location(self):
        rows = {e["row"] for e in self.prov["evidence_table_rows"]}
        self.assertEqual(rows, set(range(1, 20)), "the table has 19 rows; provenance must cover all of them")

    def test_no_claim_cites_a_location_the_record_lacks(self):
        for e in self.prov["evidence_table_rows"] + self.prov["design_and_cohort"]:
            self.assertIn(e["location"], self.locs,
                          f"row {e.get('row', e.get('cell'))} cites unknown location {e['location']}")

    def test_the_source_produces_every_number_the_row_prints(self):
        """The point of the whole file: a claim the record cannot produce is a failure."""
        for e in self.prov["evidence_table_rows"] + self.prov["design_and_cohort"]:
            text = self.locs[e["location"]]["excerpt"]
            for token in e["must_produce"]:
                self.assertIn(token, text,
                              f"row {e.get('row', e.get('cell'))} claims {token!r} but "
                              f"{e['location']} does not contain it")

    # --- the markdown table and the record agree -----------------------------

    def _md_provenance(self):
        block = self.md.split(BEGIN, 1)[1].split(END, 1)[0]
        out = {}
        for line in block.splitlines():
            m = re.match(r"^\|\s*(\d+)\s*\|\s*[^|]+\|\s*([a-z0-9, \-]+?)\s*\|\s*$", line)
            if m:
                out.setdefault(int(m.group(1)), set()).update(
                    p.strip() for p in m.group(2).split(",") if p.strip())
        return out

    def test_the_markdown_table_names_the_same_locations_as_the_record(self):
        md = self._md_provenance()
        rec = {}
        for e in self.prov["evidence_table_rows"]:
            rec.setdefault(e["row"], set()).add(e["location"])
        self.assertEqual(set(md), set(rec), "the markdown provenance table and the record cover different rows")
        for row in sorted(rec):
            self.assertEqual(md[row], rec[row], f"row {row}: markdown and record disagree on where it comes from")

    # --- two findings the provenance work turned up --------------------------

    def test_the_platform_version_is_abstract_only(self):
        """The table prints 'Olink Explore 3072'. Methods name the platform with no version."""
        self.assertNotIn("Olink Explore 3072", self.locs["methods-proteomics"]["excerpt"])
        entry = [e for e in self.prov["design_and_cohort"] if e["cell"] == "Proteomics platform version"]
        self.assertEqual(len(entry), 1)
        self.assertEqual(entry[0]["location"], "abstract")
        self.assertIn("only in the abstract", entry[0]["note"])

    def test_the_arginine_main_effect_is_reported_with_two_p_values(self):
        """Same coefficient, two p values: the body's 0.0033 and the Figure 3 caption's 0.006.
        The caption's pair is arithmetically coherent; the body's is not that chi-square."""
        two = self.rec["full_text_extraction"]["arginine_main_reported_two_ways"]
        self.assertEqual(len(two), 2)
        body = [t for t in two if t["p"] == 0.0033][0]
        cap = [t for t in two if t["wald_chi2"] == 7.62][0]
        self.assertEqual(body["OR"], 0.604)
        self.assertEqual(cap["p"], 0.006)
        self.assertIn("0.0033", self.locs["results-multivariable"]["excerpt"])
        self.assertIn("P = 0.006", self.locs["fig-3-caption"]["excerpt"])
        p_from_chi2 = math.erfc(math.sqrt(7.62 / 2.0))
        self.assertAlmostEqual(p_from_chi2, 0.006, delta=0.0005,
                               msg="chi-square 7.62 should give the caption's 0.006")
        implied_chi2 = (2.935) ** 2
        self.assertGreater(abs(implied_chi2 - 7.62), 0.5,
                           "p = 0.0033 does not belong to chi-square 7.62; the two reports differ")


if __name__ == "__main__":
    unittest.main(verbosity=2)

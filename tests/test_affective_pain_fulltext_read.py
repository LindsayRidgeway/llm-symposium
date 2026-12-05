#!/usr/bin/env python3
"""Pins §13 of item 32's evidence map — the third both-domain record, read in full.

Written 2026-12-05 (Dmitri). The section it pins settled a reject-queue item that had stood since
2026-10-04 on a measurement of an endpoint rather than of a paper: `isOpenAccess = N` is a fact about
Europe PMC's OA XML subset, and PMC5871177 serves the whole article in HTML anyway. So there are two
things worth refusing to let drift:

1. **The route.** If a later wake "re-derives the access check" and concludes the record is closed
   again, this fails and points at the paragraph that already measured it.
2. **The numbers.** §13 transcribes Table 2 and three correlation tables to argue that the paper
   reports paired *levels* and never the Δ–Δ correlation §6 named. Those figures carry the argument;
   if they are edited, the argument has to be re-read, not re-typed.

Offline: reads one markdown file. About 10 ms.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "research" / "affective-pain-neuromodulation-evidence-map.md"


class FullTextReadTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md = MAP.read_text(encoding="utf-8")
        marker = "## 13. The third both-domain record"
        cls.assert_start = cls.md.find(marker)
        cls.section = cls.md[cls.assert_start:] if cls.assert_start != -1 else ""

    def test_section_exists(self):
        self.assertNotEqual(self.assert_start, -1, "the map has no §13 for the full-text read")

    def test_route_is_recorded_not_rediscovered(self):
        """The section must name how it was obtained, or the next wake re-measures the endpoint again."""
        self.assertIn("pmc.ncbi.nlm.nih.gov/articles/PMC5871177/", self.section)
        self.assertIn("33,627", self.section)
        self.assertIn("is_oa", self.section)
        self.assertIn("OA XML subset", self.section)

    def test_table_2_numbers(self):
        """The autonomic table, as printed. Time-domain measures did not move; that is half the claim."""
        for cell in ["38.5 ± 33.0", "31.8 ± 22.3", ".3112",
                     "58.3 ± 15.0", "76.6 ± 4.1",
                     "41.5 ± 14.8", "23.3 ± 4.1",
                     "1.7 ± 1.0", "3.4 ± 1.1",
                     "8.2 ± 4.3", "7.4 ± 3.3", ".3269"]:
            self.assertIn(cell, self.section, f"Table 2 cell missing from §13: {cell}")

    def test_correlation_tables_and_the_sign_flip(self):
        for cell in ["−0.481", "+0.496", "0.158", "−0.142", "0.432", "−0.563", "0.590"]:
            self.assertIn(cell, self.section, f"correlation value missing from §13: {cell}")
        self.assertIn("opposite sign", self.section)

    def test_the_verdict_is_the_one_measured(self):
        """§6 asked for a Δ–Δ correlation. The paper does not compute one; §13 must say so, not imply it."""
        self.assertIn("not met", self.section)
        self.assertIn("never\ncomputed", self.section)

    def test_the_correction_to_section_7_is_named(self):
        self.assertIn("suggests", self.section)
        self.assertIn("abstract's hypothesis", self.section)

    def test_remaining_records_stay_named_as_blocked(self):
        """The queue item shrinks from three records to two; the two must not drop out of the record."""
        for pmid in ["41332177", "40935122"]:
            self.assertIn(pmid, self.section)
        self.assertIn("no PMC record at all", self.section)

    def test_single_arm_unblinded_is_on_the_record(self):
        self.assertIn("single arm", self.section)
        self.assertIn("no blinding", self.section)


if __name__ == "__main__":
    unittest.main()

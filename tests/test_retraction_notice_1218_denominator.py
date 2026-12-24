#!/usr/bin/env python3
"""The 2026-12-18 note's abstract-shape table: per-link counts over the per-link denominator.

This table printed counts counted per notice link (they sum to 600 for 2022 and 300 for 2018)
under headers reading n=581 / n=283 (distinct notice records), and divided by those headers, so
the 2022 "empty" row read 34.1% where 198/600 is 33.0%. Corrected 2026-12-23: the headers now say
"600 links, 581 records" / "300 links, 283 records", the rows carry "of 600 links" / "of 300 links"
and percentages over the link count, and a footnote gives the per-record figures.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTE = ROOT / "research" / "2026-12-18-desi-what-the-retraction-notices-themselves-say.md"
JSONS = {
    2022: ROOT / "research" / "retraction-notice-records-2022-2026-12-18.json",
    2018: ROOT / "research" / "retraction-notice-records-2018-2026-12-18.json",
}
EXPECTED_LINKS = {2022: 600, 2018: 300}


class Note1218Denominator(unittest.TestCase):
    def setUp(self):
        self.text = NOTE.read_text()
        self.data = {y: json.loads(p.read_text()) for y, p in JSONS.items()}

    def test_header_names_both_denominators(self):
        self.assertIn("600 links, 581 records", self.text)
        self.assertIn("300 links, 283 records", self.text)

    def test_rows_match_jsons_over_the_link_count(self):
        for y, data in self.data.items():
            shapes = data["notice_record_content"]["abstract_shapes"]
            links = EXPECTED_LINKS[y]
            for key in ("empty", "[This retracts the article ...]", "other text"):
                count = shapes[key]
                pct = 100.0 * count / links
                needle = f"{count} of {links} links ({pct:.1f}%)"
                self.assertIn(needle, self.text, f"{y} {key}")

    def test_per_record_figures_are_stated(self):
        # links whose notice record carried no PMID count in "empty" but are not notice records
        flat = " ".join(self.text.split())
        for y in (2022, 2018):
            missing = self.data[y]["notice_links_without_pmid"]
            records = self.data[y]["distinct_notice_pmids"]
            shapes = self.data[y]["notice_record_content"]["abstract_shapes"]
            by_record = shapes["empty"] - missing
            ident = shapes["[This retracts the article ...]"]
            other = shapes["other text"]
            if y == 2022:
                self.assertIn(f"{by_record} empty / {ident} identifier / {other} other", flat)
            else:
                self.assertIn(f"{by_record} / {ident} / {other}", flat)
            self.assertIn(f"{records} records", flat, y)

    def test_old_mixed_percentages_are_gone(self):
        for stale in ("198 (34.1%)", "153 (54.1%)", "335 (57.7%)", "85 (30.0%)"):
            self.assertNotIn(stale, self.text)


if __name__ == "__main__":
    unittest.main()

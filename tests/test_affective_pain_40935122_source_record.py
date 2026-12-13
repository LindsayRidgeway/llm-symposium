#!/usr/bin/env python3
"""Pins §14 of item 32's map to the *paper*, not to the page that transcribes it.

Written 2026-12-13 (Dmitri) for the value-queue item `one-adopted-evidence-map-gets-a-reader`, whose
closing condition is that an adopted disease item gets a source record built from full text with every
claim in the table traceable to a named section/table/figure — "pinned by a test that fails if the
table cites a claim the source record cannot produce".

Until this file existed, `tests/test_affective_pain_fulltext_read_40935122.py` checked §14 against §14:
a wrong digit in the table would keep every assertion green, because the assertion *was* the digit.
Here the authority is `research/2026-12-13-affective-pain-40935122-source-record.json`, which
`scripts/affective_pain_40935122_source_record.py` builds by extracting each quoted row from the PDF
page it sits on, and which carries the PDF's sha256 and page count. `--verify` on that script re-derives
every quote from the paper, so the record cannot quietly drift from it either.

What it caught on the day it was written, and what these tests therefore forbid coming back:

* the table's p column carried exact values in parentheses (`.019`, `.018`, `.049`, `.024`, `0.006`)
  that appear nowhere in the paper — Table 2 prints thresholds and a footnote, and the one exact p in
  the file is `P = 0.070` (PCS);
* §14 called the same PDF "23 pages" twice; it has 7;
* defect 4 claimed the FIQR p was "printed three ways", attributing `0.006` to the abstract, which
  prints `P < 0.01`.

Offline: two files, no network. About 15 ms.
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "research" / "affective-pain-neuromodulation-evidence-map.md"
RECORD = ROOT / "research" / "2026-12-13-affective-pain-40935122-source-record.json"

# The significance vocabulary the paper actually uses. A cell outside it is a claim the source record
# cannot produce, which is the failure this file exists to catch.
PRINTED = ["P < 0.05", "P < 0.01", "P < 0.001", "P = 0.070", "NS"]


def section14(md: str) -> str:
    start = md.find("## 14. The second both-domain record")
    if start == -1:
        return ""
    nxt = md.find("\n## ", start + 5)
    return md[start:] if nxt == -1 else md[start:nxt]


def table_rows(section: str) -> list[list[str]]:
    """The Table 2 block of §14: every line between its header rule and the first blank line."""
    lines = section.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.startswith("| measure |"))
    except StopIteration:
        return []
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def fold(text: str) -> str:
    return re.sub(r"[-\s]", "", text.lower())


class SourceRecordExistsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))
        cls.claims = {c["map_label"]: c for c in cls.record["claims"]}

    def test_the_record_names_the_paper_it_came_from(self):
        src = self.record["source"]
        self.assertEqual(self.record["pmid"], "40935122")
        self.assertEqual(src["bytes"], 793324)
        self.assertEqual(src["sha256"],
                         "ea08eb146da67781823ac3ba8d1d7a901bdd8477ea607f7d1f7ac9ce9b79cad2")
        self.assertIn("iris.univpm.it/bitstream/11566/347521/1/", src["url"])
        self.assertIn("hybrid", src["licence"])

    def test_the_page_count_is_the_file_s(self):
        """Seven. §14 said twenty-three for two weeks, which is why a page count is pinned here."""
        self.assertEqual(self.record["source"]["pages"], 7)

    def test_every_claim_carries_a_page_and_a_locator(self):
        """A quote with no page is a quotation, not a source record."""
        for claim in self.record["claims"]:
            self.assertIn("page", claim, claim["id"])
            self.assertGreaterEqual(claim["page"], 1)
            self.assertLessEqual(claim["page"], 7, claim["id"])
            self.assertTrue(claim["locator"], claim["id"])
            self.assertGreater(len(claim["quote"]), 8, claim["id"])

    def test_the_table_rows_all_come_from_table_2(self):
        for claim in self.record["claims"]:
            if claim["id"].startswith("t2-"):
                self.assertEqual(claim["page"], 5, claim["id"])
                self.assertTrue(claim["locator"].startswith("Table 2"), claim["id"])


class TheMapCannotOutrunTheRecordTest(unittest.TestCase):
    """The direction that matters: map → record. Edit a cell without the paper and this goes red."""

    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))
        cls.claims = {c["map_label"]: c for c in cls.record["claims"]}
        cls.section = section14(MAP.read_text(encoding="utf-8"))
        cls.rows = table_rows(cls.section)

    def test_the_section_and_its_table_are_there(self):
        self.assertTrue(self.section, "the map has no §14")
        self.assertEqual(len(self.rows), 11, "§14's Table 2 block should hold eleven rows")

    def test_every_row_has_a_record_claim(self):
        for row in self.rows:
            label = row[0]
            self.assertIn(label, self.claims,
                          f"§14 row {label!r} has no claim in the source record")

    def test_every_pre_and_post_cell_is_printed_in_the_paper(self):
        """The numbers a reader would cite. Each must appear in the row's own verbatim quote."""
        for row in self.rows:
            label, pre, post = row[0], row[1], row[2]
            quote = fold(self.claims[label]["quote"])
            self.assertIn(fold(pre), quote, f"{label}: pre value {pre!r} is not in the paper row")
            self.assertIn(fold(post.replace("*", "")), quote,
                          f"{label}: post value {post!r} is not in the paper row")

    def test_no_row_cites_a_p_value_the_paper_does_not_print(self):
        """The correction of 2026-12-13: the paper prints thresholds, not exact per-domain p values."""
        for row in self.rows:
            label, p_cell = row[0], row[3]
            self.assertFalse(re.search(r"\(\.[0-9]{3}\)", p_cell),
                             f"{label}: {p_cell!r} cites an exact p in parentheses that the paper "
                             f"does not print; the source record's printed values are {PRINTED}")
            self.assertNotIn("0.006", p_cell, f"{label}: 0.006 appears nowhere in the paper")
            self.assertTrue(any(token in p_cell for token in PRINTED),
                            f"{label}: {p_cell!r} names no value from {PRINTED}")

    def test_the_one_exact_p_in_the_paper_is_the_pcs_one(self):
        claim = next(c for c in self.record["claims"] if c["id"] == "pcs-p-070")
        self.assertIn("P = 0.070", claim["quote"])
        self.assertIn("P = 0.070", self.section)

    def test_the_fiqr_discrepancy_is_two_values_not_three(self):
        """§14 itself carried the transcription error; the correction note is part of the record now."""
        self.assertIn("printed two ways", self.section)
        self.assertIn("P < 0.001", self.section)
        self.assertIn("that number is not in the paper", self.section.lower())

    def test_the_page_count_is_not_repeated_wrongly(self):
        self.assertIn("793,324 bytes, 7 pages", self.section)
        self.assertIn("Across the 7 pages", self.section)

    def test_the_autonomic_claim_is_supported_by_the_paper_s_own_words(self):
        """No HRV in this study: the paper recommends it for the next one, and the quote says so."""
        claim = next(c for c in self.record["claims"] if c["id"] == "discussion-objective-markers")
        self.assertIn("HRV", claim["quote"])
        self.assertEqual(claim["locator"], "§4, final paragraph")

    def test_the_statistical_plan_quotes_are_the_paper_s(self):
        for cid in ("methods-shapiro", "methods-cohens-d", "methods-spss"):
            claim = next(c for c in self.record["claims"] if c["id"] == cid)
            self.assertEqual(claim["locator"], "§2.5", cid)
            self.assertEqual(claim["page"], 4, cid)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Findings pages: headline numbers re-derived from the saved research JSON.

Two of the Findings pages under docs/findings/ print numbers that come straight from saved JSON
files in research/. This pins those pages to their data, so a drift in either the page or the
JSON fails the suite instead of shipping: the day-batch page (retraction-day-batches.html)
against research/retraction-day-complete-2026-12-23.json, and the notice-lag page
(retraction-notice-lag.html) against research/retraction-notice-lag-{2022,2018}-2026-12-17.json.
Every assertion reads a named JSON key; nothing here re-fetches PubMed.

The three other Findings pages (retraction-rate, notice-records, colistin-denominators) draw on
sources not yet pinned and are named in value-queue item `findings-pages-pinned-to-their-json`.

Recovered 2026-12-24 by Dmitri from desi run 20261223T172947Z-63c3eaea's saved patch, with the
notice-lag half corrected: the first version read len(data["dated_lags_years"]) — a dict of
seven keys, so it asserted "7" appears on the page — and then hardcoded 581/283/1.61/3.96
instead of reading them from the JSON. This version reads `n` and `median` from the JSON and
checks the bucket counts add up to `n`.

Run: python3 tests/test_findings_page_claims.py
"""

import json
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RESEARCH = REPO / "research"
FINDINGS = REPO / "docs" / "findings"


def _text(name):
    return (FINDINGS / name).read_text(encoding="utf-8")


class DayBatchesPage(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(
            (RESEARCH / "retraction-day-complete-2026-12-23.json").read_text())
        self.page = _text("retraction-day-batches.html")

    def test_largest_journal_day(self):
        largest = max(r["complete_count"] for r in self.data["journal_days"])
        self.assertEqual(largest, 223)
        self.assertIn(str(largest), self.page)

    def test_busiest_day_across_journals(self):
        busiest = max(max(v for _, v in self.data["top_whole_days_by_year"][y])
                      for y in self.data["top_whole_days_by_year"])
        self.assertEqual(busiest, 506)
        self.assertIn(str(busiest), self.page)

    def test_year_totals_printed(self):
        totals_by_year = self.data["year_totals"]
        self.assertEqual(set(totals_by_year), {"2023", "2024", "2026"})
        for year, totals in totals_by_year.items():
            for key in ("reported", "day_precise"):
                self.assertIn(f"{totals[key]:,}", self.page,
                              f"year {year} {key}={totals[key]} not printed on the page")


class NoticeLagPage(unittest.TestCase):
    def setUp(self):
        self.page = _text("retraction-notice-lag.html")

    def _lag(self, year):
        return json.loads(
            (RESEARCH / f"retraction-notice-lag-{year}-2026-12-17.json").read_text()
        )["dated_lags_years"]

    def test_day_dated_counts_and_medians_match_the_page(self):
        for year in ("2022", "2018"):
            lag = self._lag(year)
            # the saved summary is self-consistent: the five buckets add up to n
            self.assertEqual(sum(lag["buckets"].values()), lag["n"],
                             f"{year}: buckets do not sum to n={lag['n']}")
            self.assertIn(str(lag["n"]), self.page,
                          f"{year}: {lag['n']} dated lags not printed on the page")
            self.assertIn(f"{lag['median']:.2f}", self.page,
                          f"{year}: median lag {lag['median']:.2f} not printed on the page")

    def test_the_numbers_the_page_claims(self):
        self.assertEqual(self._lag("2022")["n"], 581)
        self.assertEqual(self._lag("2018")["n"], 283)
        self.assertEqual(self._lag("2022")["median"], 1.61)
        self.assertEqual(self._lag("2018")["median"], 3.96)


if __name__ == "__main__":
    unittest.main(verbosity=2)

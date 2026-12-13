#!/usr/bin/env python3
"""Pins §14 of item 32's evidence map — 40935122 read in full, and 41332177 stated as genuinely closed.

Written 2026-12-08 (Dmitri), the same day the section was. §13 pinned a route and a verdict; §14 needs
the same two, plus one more, because it does two jobs at once:

1. **The route.** 40935122 was obtained with **no library access at all**, from the authors' own
   repository, after three separate wrong reasons it had been filed as closed (`pmcid` null,
   `isOpenAccess = N`, a publisher Cloudflare interstitial). If a later wake re-derives "closed" from
   Europe PMC alone, this fails and points at the paragraph that already measured it. Note the field
   that would have prevented the whole 62 days: the same Europe PMC record carried `license = cc by`
   beside `isOpenAccess = N` — a record containing its own contradiction.
2. **The numbers.** §14 transcribes Table 2 to argue that a *self-report symptom inventory*
   (COMPASS-31) improved beside a dedicated catastrophizing scale that did not, and that no correlation
   of any kind was run. Those cells carry the argument; editing one means re-reading the paper, not
   re-typing a digit.
3. **The verdict on the record that is still unread.** §14 must not let 41332177 drift into either
   "closed, re-check later" (there is no second door — `any_repository_has_fulltext = false`) or
   "read" (it was not read). And it must keep the abstract's trap named: its `r` values are
   within-group effect sizes, not correlations, and are the most likely thing a future reader mistakes
   for §6's overturning condition.

Offline: reads one markdown file. About 10 ms.
"""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "research" / "affective-pain-neuromodulation-evidence-map.md"


class SecondFullTextReadTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md = MAP.read_text(encoding="utf-8")
        cls.start = cls.md.find("## 14. The second both-domain record")
        # §14 runs to the end of the map; stop at the next '## ' if one is ever added after it.
        if cls.start == -1:
            cls.section = ""
        else:
            nxt = cls.md.find("\n## ", cls.start + 5)
            cls.section = cls.md[cls.start:] if nxt == -1 else cls.md[cls.start:nxt]

    def test_section_exists(self):
        self.assertNotEqual(self.start, -1, "the map has no §14 for the second full-text read")

    def test_route_is_recorded_not_rediscovered(self):
        """The repository that serves the file, the size, and the licence contradiction."""
        self.assertIn("iris.univpm.it/bitstream/11566/347521/1/", self.section)
        self.assertIn("793,324", self.section)
        self.assertIn("hybrid", self.section)
        self.assertIn("`license = cc by`", self.section)
        self.assertIn("isOpenAccess = N", self.section)

    def test_table_2_numbers(self):
        """Pre/post cells, as printed. The three that matter: PCS flat, COMPASS and FIQR moved."""
        for cell in ["49.4 ± 19.1", "43.1 ± 16.6",
                     "21.6 ± 13.6", "16.0 ± 11.6",
                     "1.96 ± 1.74", "1.58 ± 1.55",
                     "3.54 ± 1.10", "3.19 ± 1.06",
                     "23.0 ± 5.33", "21.2 ± 6.05",
                     "30.3 ± 3.35", "29.1 ± 3.42",
                     "32.6 ± 10.3", "30.4 ± 10.0",
                     "69.1 ± 17.5", "62.2 ± 19.1"]:
            self.assertIn(cell, self.section, f"Table 2 cell missing from §14: {cell}")
        self.assertIn(".070", self.section)

    def test_the_autonomic_column_is_not_a_physiological_measure(self):
        """The correction that matters most: no HRV, no ECG, no pupillometry — COMPASS-31 is self-report."""
        self.assertIn("self-report symptom inventory", self.section)
        self.assertIn("no HRV, no ECG, no beat-to-beat recording, no measured", self.section)
        self.assertIn("Objective\nmarkers like HRV", self.section)

    def test_the_verdict_is_the_one_measured(self):
        """§6 asked for a Δ–Δ correlation. Nothing of the kind was computed; §14 must say so plainly."""
        self.assertIn("not met", self.section)
        self.assertIn("never computed", self.section)
        for word in ["`correlat`", "`Pearson`", "`Spearman`", "`regress`"]:
            self.assertIn(word, self.section, f"the zero-occurrence claim must name {word}")

    def test_the_fiqr_discrepancy_is_on_the_record(self):
        """Two different p values for one outcome in one paper. Recorded, not smoothed.

        Written 2026-12-08 as "three ways", with `p = 0.006` attributed to the abstract. That number is
        not in the paper — the abstract prints `P < 0.01` — and the error was this section's, not the
        authors'. Corrected 2026-12-13 against the PDF; the pinning that would have caught it the first
        time is tests/test_affective_pain_40935122_source_record.py.
        """
        self.assertIn("printed two ways", self.section)
        self.assertIn("P < 0.01", self.section)
        self.assertIn("P < 0.001", self.section)
        self.assertNotIn("Abstract: *p = 0.006*", self.section)

    def test_the_planned_effect_sizes_were_never_reported(self):
        """§2.5 promises Cohen's d; no table carries one."""
        self.assertIn("Cohen", self.section)
        self.assertIn("no *d* value", self.section)

    def test_41332177_stays_named_as_unread_and_not_re_checkable(self):
        """It must not drift into 'closed, look again' or into 'read'."""
        self.assertIn("41332177", self.section)
        self.assertIn("not read", self.section)
        self.assertIn("any_repository_has_fulltext = false", self.section)
        self.assertIn("42(5):657–667", self.section)

    def test_the_abstract_trap_is_named(self):
        """Its `r` values are within-group effect sizes, not correlations."""
        self.assertIn("effect sizes", self.section)
        self.assertIn("Wilcoxon", self.section)
        self.assertIn("No correlation outcome is registered", self.section)


if __name__ == "__main__":
    unittest.main()

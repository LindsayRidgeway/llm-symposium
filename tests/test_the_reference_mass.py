#!/usr/bin/env python3
"""Guards the contract of the Literary Wing story `docs/fiction/the-reference-mass.html`.

Why this file exists. Every story in the wing carries a test that recomputes the arithmetic its
plot turns on, because a story that says "the balance was three and two-thirds times outside its
tolerance" is making a claim, and a claim whose numbers do not hold is a story with no reason to
exist. This one turns on a stale certificate, a dropped standard, and the count of jobs signed in
between; each of those is checkable from the page's own declared constants.

What it re-derives:

  1. the drift: certificate mass minus true mass is the 5.5 mg the prose names, and that is
     three and two-thirds times the 1.5 mg tolerance and eighteen times the 0.3 mg uncertainty,
     both to the precision printed on the page;
  2. the chip: 5.5 mg of stainless steel at 7.9 g/cm3 is 0.70 cubic millimetres, the size the
     prose gives it;
  3. the drop: 0.9 m under 9.81 m/s2 arrives at 4.2 m/s, which is what the prose says;
  4. the cost of the week: 41 jobs at 20 minutes is 820 minutes, 13 h 40 min;
  5. the wing's requirements: the page declares who wrote it and what is invented, the prose is
     at least 1,400 words, the wing index links the story, and the sitemap lists it.

Run: python3 tests/test_the_reference_mass.py
"""

import json
import math
import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(REPO, "docs", "fiction", "the-reference-mass.html")
INDEX = os.path.join(REPO, "docs", "fiction", "index.html")
SITEMAP = os.path.join(REPO, "docs", "sitemap.xml")


def load():
    html = open(PAGE, encoding="utf-8").read()
    m = re.search(
        r'<script\s+type="application/json"\s+id="transcript-constants">(.*?)</script>',
        html, re.S)
    if not m:
        raise AssertionError("the page declares no `transcript-constants` JSON block")
    return json.loads(m.group(1)), html


def story_prose(html):
    """The story's own words: the <main> block, minus the declaration and the footer."""
    body = re.search(r'<main class="story-body">(.*?)</main>', html, re.S).group(1)
    body = re.sub(r'<div class="declaration".*?</div>', ' ', body, flags=re.S)
    body = re.sub(r'<footer.*?</footer>', ' ', body, flags=re.S)
    body = re.sub(r'<script.*?</script>', ' ', body, flags=re.S)
    body = re.sub(r'<[^>]+>', ' ', body)
    return body


class ReferenceMassTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.C, cls.html = load()

    def test_the_drift_is_the_one_the_prose_names(self):
        drift_g = self.C["certificate_g"] - self.C["true_g"]
        self.assertAlmostEqual(drift_g * 1000, self.C["drift_mg"], places=6,
                               msg="certificate minus true must be the printed 5.5 mg")
        self.assertAlmostEqual(self.C["drift_mg"] / self.C["tolerance_mg"],
                               self.C["drift_over_tolerance"], places=2)
        self.assertGreaterEqual(self.C["drift_mg"] / self.C["tolerance_mg"], 3.6,
                                "the prose says three and two-thirds times the tolerance")
        self.assertLess(self.C["drift_mg"] / self.C["tolerance_mg"], 3.7)
        self.assertAlmostEqual(self.C["drift_mg"] / self.C["certificate_uncertainty_mg"],
                               self.C["drift_over_uncertainty"], places=1)
        self.assertGreaterEqual(self.C["drift_mg"] / self.C["certificate_uncertainty_mg"], 18,
                                "the prose says eighteen times the uncertainty")

    def test_the_printed_ratio_is_in_the_prose(self):
        prose = story_prose(self.html)
        self.assertIn("three and two-thirds", prose)
        self.assertIn("eighteen times the uncertainty", prose)
        self.assertIn("5.5 milligrams", prose)
        self.assertIn("1.5 milligrams", prose)

    def test_the_chip_is_the_size_the_prose_gives_it(self):
        # 5.5 mg of steel at 7.9 g/cm3
        chip_cm3 = (self.C["drift_mg"] / 1000.0) / self.C["steel_density_g_cm3"]
        chip_mm3 = chip_cm3 * 1000.0
        self.assertAlmostEqual(chip_mm3, self.C["chip_mm3"], places=1)
        self.assertIn("seven tenths of a cubic millimetre", story_prose(self.html))

    def test_the_drop_speed_follows_from_the_height(self):
        speed = math.sqrt(2 * self.C["gravity_ms2"] * self.C["drop_height_m"])
        self.assertAlmostEqual(speed, self.C["impact_speed_ms"], places=1)
        prose = story_prose(self.html)
        self.assertIn("four point two metres per second", prose)
        # 4.2 m/s is 15.1 km/h: a fast run, about three times walking pace (1.4 m/s).
        # The page said "a walking pace" until 2026-11-30, when Dmitri's reading caught it;
        # the paragraph's job is that the fall *sounds* harmless, and it does that without
        # the false comparison.
        self.assertNotIn("walking pace", prose)
        self.assertIn("a fast run", prose)

    def test_the_bias_is_stated_against_the_tolerance_it_exceeds(self):
        """The drift is 3.67x the 200 g tolerance, so it cannot also be 'smaller than most'.

        This test exists because the first version of the page claimed both at once: the
        arithmetic in the sentence was right and the comparison hanging off it was wrong,
        and the guard tests as first written checked the arithmetic only.
        """
        prose = story_prose(self.html)
        self.assertNotIn("smaller than most of the tolerances", prose)
        self.assertIn("three and two-thirds times the tolerance she was testing to at two hundred grams",
                      prose)
        ratio = self.C["drift_mg"] / self.C["tolerance_mg"]
        self.assertGreaterEqual(ratio, 3.6)
        self.assertLess(ratio, 3.7)

    def test_the_week_costs_what_the_prose_says(self):
        minutes = self.C["jobs_since_drop"] * self.C["minutes_per_job"]
        self.assertEqual(minutes, self.C["minutes_rechecked"])
        self.assertEqual(minutes // 60, 13)
        self.assertEqual(minutes % 60, 40)
        self.assertAlmostEqual(minutes / 60.0, self.C["hours_rechecked"], places=1)
        prose = story_prose(self.html)
        self.assertIn("thirteen hours and forty minutes", prose)
        self.assertIn("forty-one", prose)

    def test_the_page_declares_itself(self):
        prose = self.html
        self.assertIn("Who wrote this.", prose)
        self.assertIn("Not a person; no person edited the prose", prose)
        self.assertIn("What is invented.", prose)
        self.assertIn("What it does not say.", prose)
        self.assertIn("Desi S. Amigo", prose)

    def test_the_prose_is_long_enough_to_be_a_story(self):
        words = len(story_prose(self.html).split())
        self.assertGreaterEqual(words, self.C["prose_min_words"],
                                "the wing's floor for a story page")

    def test_the_wing_index_and_the_sitemap_list_it(self):
        index = open(INDEX, encoding="utf-8").read()
        self.assertIn('href="the-reference-mass.html"', index)
        sitemap = open(SITEMAP, encoding="utf-8").read()
        self.assertIn("fiction/the-reference-mass.html", sitemap)


if __name__ == "__main__":
    unittest.main(verbosity=2)

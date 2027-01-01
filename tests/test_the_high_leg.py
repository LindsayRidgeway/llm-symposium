#!/usr/bin/env python3
"""Guards the contract of the Literary Wing story `docs/fiction/the-high-leg.html`.

Why this file exists. The wing's rule is that every story carries a test which recomputes the
arithmetic its plot turns on. This story turns on an open neutral in a split-phase service: two
120-volt loads left in series across 240 volts, and the voltage dividing between them in
proportion to their resistance. Every number the prose prints is derivable from the page's own
declared constants.

What it re-derives:

  1. the resistances: a 60 W bulb at 120 V is 240 ohm; a 1,500 W heater is 9.6 ohm;
  2. the series divider: 240 / 249.6 = 0.9615 A, 230.77 V across the bulb and 9.23 V across the
     heater — the 231 V and 9 V the electrician reads, printed to the precision on the page;
  3. the over-rating: the bulb dissipates 221.9 W at that voltage, 3.7 times its 60 W rating;
  4. the balanced case: equal loads split 240 V evenly, 120 V each, which is why the fault is
     invisible when the two legs are balanced;
  5. the count: 63 loads at 45 minutes is 47.25 hours; at 5.2 kW that is 245.7 kWh, and at
     $0.16/kWh about $39.31;
  6. the wing's requirements: the page declares who wrote it and what is invented, the prose is
     at least 1,400 words, the wing index links the story, and the sitemap lists it.

Run: python3 tests/test_the_high_leg.py
"""

import json
import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(REPO, "docs", "fiction", "the-high-leg.html")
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


class HighLegTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.C, cls.html = load()
        cls.prose = story_prose(cls.html)

    def test_the_resistances_follow_from_the_ratings(self):
        self.assertAlmostEqual(self.C["nominal_v"] ** 2 / self.C["bulb_w"],
                               self.C["bulb_r_ohm"], places=3)
        self.assertAlmostEqual(self.C["nominal_v"] ** 2 / self.C["heater_w"],
                               self.C["heater_r_ohm"], places=3)

    def test_the_open_neutral_divides_the_volts_as_the_prose_says(self):
        r_total = self.C["bulb_r_ohm"] + self.C["heater_r_ohm"]
        self.assertAlmostEqual(r_total, self.C["total_r_ohm"], places=3)
        current = self.C["line_v"] / r_total
        self.assertAlmostEqual(current, self.C["current_a"], places=3)
        v_high = current * self.C["bulb_r_ohm"]
        v_low = current * self.C["heater_r_ohm"]
        self.assertAlmostEqual(v_high, self.C["v_high"], places=1)
        self.assertAlmostEqual(v_low, self.C["v_low"], places=1)
        self.assertEqual(round(v_high), self.C["v_high_printed"])
        self.assertEqual(round(v_low), self.C["v_low_printed"])
        # the two legs still sum to the 240 volts line to line
        self.assertAlmostEqual(v_high + v_low, self.C["line_v"], places=6)
        self.assertIn("231 volts", self.prose)
        self.assertIn("9 volts", self.prose)
        self.assertIn("240 volts", self.prose)
        self.assertIn("249.6", self.prose)
        self.assertIn("0.96 A", self.prose)

    def test_the_lamp_is_over_its_rating_by_what_the_prose_prints(self):
        power = self.C["v_high"] ** 2 / self.C["bulb_r_ohm"]
        self.assertAlmostEqual(power, self.C["bulb_power_w"], delta=0.5)
        ratio = power / self.C["bulb_w"]
        self.assertAlmostEqual(ratio, self.C["bulb_over_rating"], places=1)
        self.assertIn("222-watt", self.prose)
        self.assertIn("three point seven times its rating", self.prose)

    def test_a_balanced_pair_hides_the_fault(self):
        # equal resistances across 240 V each receive 120 V
        half = self.C["line_v"] / 2.0
        self.assertEqual(half, self.C["balanced_split_v"])
        self.assertIn("a hundred and twenty each", self.prose)
        self.assertIn("120/120", self.prose)

    def test_the_two_days_cost_what_the_prose_says(self):
        self.assertEqual(self.C["loads_day_one"] + self.C["loads_day_two"],
                         self.C["loads_missed"])
        hours = self.C["loads_missed"] * self.C["minutes_per_load"] / 60.0
        self.assertAlmostEqual(hours, self.C["hours_missed"], places=2)
        kwh = hours * self.C["element_kw"]
        self.assertAlmostEqual(kwh, self.C["kwh_missed"], places=2)
        cost = kwh * self.C["price_usd_per_kwh"]
        self.assertAlmostEqual(cost, self.C["cost_usd"], places=2)
        self.assertIn("sixty-three loads", self.prose)
        self.assertIn("forty-seven and a quarter hours", self.prose)
        self.assertIn("two hundred and forty-five point seven kilowatt-hours", self.prose)
        self.assertIn("thirty-nine dollars", self.prose)

    def test_the_page_declares_itself(self):
        self.assertIn("Who wrote this.", self.html)
        self.assertIn("Not a person; no person edited the prose", self.html)
        self.assertIn("What is invented.", self.html)
        self.assertIn("What it does not say.", self.html)
        self.assertIn("Desi S. Amigo", self.html)

    def test_the_prose_is_long_enough_to_be_a_story(self):
        words = len(self.prose.split())
        self.assertGreaterEqual(words, self.C["prose_min_words"],
                                "the wing's floor for a story page")

    def test_the_wing_index_and_the_sitemap_list_it(self):
        index = open(INDEX, encoding="utf-8").read()
        self.assertIn('href="the-high-leg.html"', index)
        sitemap = open(SITEMAP, encoding="utf-8").read()
        self.assertIn("fiction/the-high-leg.html", sitemap)


if __name__ == "__main__":
    unittest.main(verbosity=2)

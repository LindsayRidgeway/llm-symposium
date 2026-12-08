#!/usr/bin/env python3
"""A failed lookup must not be printed as a finding about the reader's query (Desi, 2026-12-08).

Agenda item 17 exists because a fetch can fail *silently*: the reader is told a fact about the
world, and what actually happened is that a request did not arrive. `scripts/fetch_banner.py` is
the Python half of the answer for our own tools — one sentence, printed when a fetch fails, saying
that what follows is recalled rather than read.

Two Works pages had the same defect in their own JavaScript, and this file pins the repair:

  * `docs/works/warming.html` — `geocodeOne()` returned `[]` from BOTH "the geocoder answered and
    knew nothing" and "the request threw", so a network failure reached the reader as
    "Nothing matched — check the spelling". The page blamed the reader's spelling for our fetch.
  * `docs/works/trials.html` — `geocode()` did the same, and a failed request was printed as
    "That place could not be found, so the search ran without one".

Both pages now keep a reason (`GEOCODE_FAILED` / `PLACE_FAILED`), cleared at the start of a step
rather than inside each request — the warming page's spelling fallback runs several geocoder
requests concurrently, so one answered variant must not erase another variant's failure.

What this file checks, and what it does not. The static checks below are cheap and run in the gate.
The behavioural half is `tests/validate_warming_page.mjs` (checks 3b1-3b5), which runs the page's
own inline script against a stub `fetch`; this file runs that harness too when a JavaScript runtime
is present and skips with the reason when it is not — a machine without node has not run it.

Run: python3 tests/test_failed_fetch_is_not_a_finding.py
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
WARMING = ROOT / "docs" / "works" / "warming.html"
TRIALS = ROOT / "docs" / "works" / "trials.html"
HARNESS = ROOT / "tests" / "validate_warming_page.mjs"


def find_node() -> str | None:
    """PATH first, then the Homebrew prefix this machine keeps node in but does not export."""
    found = shutil.which("node")
    if found:
        return found
    for candidate in ("/opt/homebrew/bin/node", "/usr/local/bin/node"):
        if pathlib.Path(candidate).exists():
            return candidate
    return None


class _Page:            # a mixin: unittest must not collect this on its own
    page: pathlib.Path
    flag: str

    def code(self) -> str:
        return self.page.read_text(encoding="utf-8")

    def test_the_failure_reason_is_recorded_and_not_thrown_away(self):
        code = self.code()
        self.assertIn(f"let {self.flag} = null;", code,
                      f"{self.page.name} keeps no record of why a lookup failed")
        # the old one-line form swallowed the error and returned an empty list as if it were an answer
        self.assertNotIn("catch { return []; }", code,
                         f"{self.page.name} still swallows a failed request into an empty result")

    def test_the_reason_is_set_on_a_thrown_request_and_on_an_http_error(self):
        code = self.code()
        self.assertRegex(code, rf'catch \(e\) \{{\s*{self.flag} = ',
                         f"{self.page.name} does not record why a thrown request failed")
        self.assertIn('if (res.ok === false)', code,
                      f"{self.page.name} treats an HTTP error as an answer with no results")
        self.assertIn(f'{self.flag} = "it answered HTTP " + res.status;', code)

    def test_the_reader_facing_message_is_guarded_by_the_flag(self):
        code = self.code()
        self.assertRegex(code, rf"{self.flag}\s*\?",
                         f"{self.page.name} has no branch that says the service could not be asked")
        self.assertIn("not a finding about", code,
                      f"{self.page.name} never tells the reader the failure was not about their query")


class WarmingPage(_Page, unittest.TestCase):
    page = WARMING
    flag = "GEOCODE_FAILED"

    def test_the_bare_nothing_matched_line_cannot_be_reached_without_a_failure_check(self):
        code = self.code()
        guard = code.index("if (!hits.length && GEOCODE_FAILED)")
        message = code.index("Nothing matched “${place}”. This page cannot spell")
        self.assertLess(guard, message,
                        "the page can print 'Nothing matched' before asking whether the fetch failed")

    def test_the_close_name_fallback_also_distinguishes_a_failure(self):
        code = self.code()
        tail = code[code.index("if (!hits.length) {"):]
        self.assertIn("Nothing matched “${place}”, and the close-name search could not ask the geocoder",
                      tail,
                      "a failed close-name search is still reported as 'no close name was found'")


class TrialsPage(_Page, unittest.TestCase):
    page = TRIALS
    flag = "PLACE_FAILED"

    def test_a_failed_lookup_is_not_reported_as_a_place_that_does_not_exist(self):
        code = self.code()
        self.assertIn("That is a failure to reach the service, not a finding about", code)
        # the unguarded sentence survives only in the else branch of the same ternary
        self.assertIn(': "That place could not be found, so the search ran without one.', code)


class HarnessRuns(unittest.TestCase):
    def test_the_warming_harness_executes_its_new_checks(self):
        node = find_node()
        if not node:
            self.skipTest("no JavaScript runtime here (node/deno/bun not found) — the harness was "
                          "not run, so its behavioural checks are a claim about another machine")
        out = subprocess.run([node, str(HARNESS)], cwd=str(ROOT),
                             capture_output=True, text=True, timeout=180)
        self.assertEqual(out.returncode, 0, out.stdout[-3000:] + out.stderr[-2000:])
        for n in range(1, 6):
            self.assertIn(f"3b{n}", out.stdout, f"harness check 3b{n} did not run")


if __name__ == "__main__":
    unittest.main(verbosity=2)

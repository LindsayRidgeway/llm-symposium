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
UNJOINED = ROOT / "docs" / "works" / "unjoined.html"
UNJOINED_HARNESS = ROOT / "tests" / "validate_unjoined_page.mjs"
WORKS = ROOT / "docs" / "works"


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


class UnjoinedPage(unittest.TestCase):
    """The same defect in a third shape, found and fixed on 2026-12-08.

    `unjoined.html` caught a failed Open Targets GraphQL query with `catch { return; }`, silently
    dropped that gene from the drug list, and — if every query failed — printed "No drug targets
    found among the implicated genes — try a better-studied disease". Nothing was found because
    nothing was asked. The failed queries are now counted, and an empty list branches on the count.
    """

    def setUp(self):
        self.code = UNJOINED.read_text(encoding="utf-8")

    def test_a_failed_target_query_is_counted_and_not_silently_dropped(self):
        self.assertIn("let targetLookupFailed = 0, targetLookupAsked = 0;", self.code)
        self.assertIn("catch { targetLookupFailed++; return; }", self.code)

    def test_an_empty_drug_list_branches_on_the_failure_count(self):
        tail = self.code[self.code.index("if (!ROWS.length) {"):]
        self.assertRegex(tail, r"targetLookupFailed\s*\?",
                         "the empty-list branch does not ask whether the lookup failed")
        self.assertIn("not a finding about the disease", tail)
        # the bare sentence survives, but only as the else branch of that ternary
        self.assertIn(': "No drug targets found among the implicated genes', tail)

    def test_a_failed_drug_description_is_counted_and_marked_on_its_row(self):
        """The last silent `catch {}` on the page: a drug whose mechanism lookup failed.

        It used to leave `moa`/`stage` empty, and the table prints an empty value as "—" — the same
        character it prints when Open Targets answers and records no mechanism. Read as a fact about
        the drug, that is wrong; it is a request that did not arrive.
        """
        self.assertIn("let DETAIL_FAILED = 0, DETAIL_ASKED = 0;", self.code)
        self.assertIn("catch { DETAIL_FAILED++; it.detailFailed = true; }", self.code)
        # the counters are cleared per run, or a second query inherits the first one's failures
        self.assertIn("ROWS = []; QUERIES = []; DETAIL_FAILED = 0; DETAIL_ASKED = 0;", self.code)
        # the reader is told, in words, and the row itself stops printing a bare dash
        self.assertIn("could not be fetched", self.code)
        self.assertIn("not a finding about the drug", self.code)
        self.assertIn("it.detailFailed ? '<em>could not look up</em>'", self.code)
        # no unqualified swallow remains on the page at all
        self.assertNotIn("} catch {}", self.code,
                         "unjoined.html still contains a bare catch {} that discards a failure")


class UnjoinedHarnessRuns(unittest.TestCase):
    """The behavioural half of the unjoined repair: the page's own script, run against a stub.

    The static checks above can see that a failure counter exists. They cannot see that it reaches
    the reader's screen, and the distinction this page must keep is exactly a rendering one: "—"
    for a drug Open Targets answered about and records nothing for, versus "could not look up" for
    a query that never arrived.
    """

    def test_the_unjoined_harness_executes_its_checks(self):
        node = find_node()
        if not node:
            self.skipTest("no JavaScript runtime here (node/deno/bun not found) — the unjoined "
                          "harness was not run, so its rendering checks are a claim about another machine")
        out = subprocess.run([node, str(UNJOINED_HARNESS)], cwd=str(ROOT),
                             capture_output=True, text=True, timeout=180)
        self.assertEqual(out.returncode, 0, out.stdout[-3000:] + out.stderr[-2000:])
        self.assertRegex(out.stdout, r"\d+ passed, 0 failed")
        for label in ("still prints a dash", "the description could not be looked up",
                      "counts the failures", "not a fact about the drug"):
            self.assertIn(label, out.stdout, f"the unjoined harness did not check: {label}")


# Every Works page that fetches from the browser, with the verdict on its failure path. A page that
# is neither listed here nor repaired above fails the inventory test below: the point of the test is
# that a ninth fetching page cannot be added without someone reading what it says when a request dies.
PAGES_ALREADY_DISTINGUISHING = {
    "air.html": "a thrown request or HTTP error reaches 'Could not fetch the air quality: <reason> ... if you are offline or a blocker is stopping them'; a zero-result geocoder answer keeps the separate 'Nothing matched' branch (read 2026-12-08)",
    "recalls.html": "every failure ends in 'Something failed: <reason>'; a count that fails is carried as {error} rather than as zero (read 2026-12-08)",
    "retraction.html": "per-source failures are carried as __failed and printed as 'could not be reached ... missing rather than blank' (read 2026-12-08)",
    "nonreplication.html": "one fetch, and its failure is printed as 'The request failed: <reason>' (read 2026-12-08)",
    "unreported-trials.html": "an unread paper index renders 'this column is unread, not empty' (read 2026-12-08)",
    "fetchable.html": "loads a published JSON file; failure prints 'The measurements could not be loaded (<reason>)' (read 2026-12-08)",
}
PAGES_WITH_A_REPAIR = {"warming.html", "trials.html", "unjoined.html"}


class EveryFetchingPageIsAccountedFor(unittest.TestCase):
    def test_no_works_page_fetches_without_a_verdict_on_its_failure_path(self):
        fetching = {p.name for p in WORKS.glob("*.html")
                    if "fetch(" in p.read_text(encoding="utf-8")
                    or "XMLHttpRequest" in p.read_text(encoding="utf-8")}
        known = set(PAGES_ALREADY_DISTINGUISHING) | PAGES_WITH_A_REPAIR
        self.assertEqual(fetching - known, set(),
                         "a Works page fetches from a browser and no reading of its failure path is "
                         "recorded: add it to PAGES_ALREADY_DISTINGUISHING with what it says, or "
                         "repair it and add it to PAGES_WITH_A_REPAIR")
        self.assertEqual(known - fetching, set(),
                         "a page listed here no longer fetches anything; the list has drifted")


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

#!/usr/bin/env python3
"""The memory banner (agenda item 17, rule 3) — one line, and a tool that actually prints it.

Why this file exists. Item 17's whole thesis is that *partial* access is worse than a wall, because
a wall sends you looking elsewhere while a 403 at the one page that answers the question invites you
to answer from memory without saying so. Rule 3 asks for the announcement in our own tooling. A
banner module nothing calls would be the same failure one level down — a promise with no reader —
so this file pins both halves: the sentence itself, and that a real tool (`scripts/hosts_watch.py`,
which reads the four vendors' deprecation pages and is the place a wake is most tempted to fill a
dead page from memory) prints it when a page cannot be read.

Run directly: `python3 tests/test_fetch_banner.py`
"""
import contextlib
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import fetch_banner  # noqa: E402
import hosts_watch as hw  # noqa: E402


class TheLineTest(unittest.TestCase):

    def test_the_banner_names_the_url_and_the_reason(self):
        line = fetch_banner.banner("https://example.org/x", "HTTP 403 Forbidden")
        self.assertIn("COMING FROM MEMORY", line)
        self.assertIn("https://example.org/x", line)
        self.assertIn("HTTP 403 Forbidden", line)
        self.assertEqual(line.count("\n"), 0, "the banner is one line or it is not a banner")

    def test_a_successful_answer_says_nothing(self):
        answer = fetch_banner.Answer(url="https://example.org/x", ok=True, text="{}", status=200)
        self.assertEqual(answer.banner(), "")
        out = io.StringIO()
        fetch_banner.report(answer, stream=out)
        self.assertEqual(out.getvalue(), "")

    def test_a_failed_answer_is_a_line_and_never_an_absence(self):
        answer = fetch_banner.Answer(url="https://example.org/x", ok=False, why="ConnectionRefusedError: refused")
        self.assertIn("COMING FROM MEMORY", answer.banner())


class FetchNeverRaisesTest(unittest.TestCase):

    def test_an_unreachable_url_comes_back_as_a_reason_not_an_exception(self):
        answer = fetch_banner.fetch("nope://not-a-scheme/x", timeout=1)
        self.assertFalse(answer.ok)
        self.assertTrue(answer.why, "a failure with no reason would make the banner useless")
        self.assertIn("COMING FROM MEMORY", answer.banner())

    def test_an_http_error_keeps_its_status_and_still_returns(self):
        # 127.0.0.1:1 is not listened on in any sane test environment: a refusal, not a timeout.
        answer = fetch_banner.fetch("http://127.0.0.1:1/nothing", timeout=2)
        self.assertFalse(answer.ok)
        self.assertTrue(answer.why)


class HostsWatchPrintsItTest(unittest.TestCase):
    """The wiring, not the wording: a real tool's failure path emits the line."""

    def test_a_dead_vendor_page_announces_the_substitution(self):
        real = hw.fetch

        def dead(url, timeout=25):
            raise OSError("vendor page is down")

        hw.fetch = dead
        try:
            err = io.StringIO()
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                rc = hw.main(["--fetch"])
        finally:
            hw.fetch = real
        lines = err.getvalue().splitlines()
        self.assertEqual(rc, 0, "a dead vendor must not kill the report")
        announced = [l for l in lines if "COMING FROM MEMORY" in l]
        self.assertEqual(len(announced), len(hw.PAGES) + len(hw.PRICING_PAGES),
                         "one banner per failed page, deprecation and pricing alike")
        for url in list(hw.PAGES.values()) + list(hw.PRICING_PAGES.values()):
            self.assertTrue(any(url in l for l in announced),
                            f"no banner names the page that was substituted for: {url}")


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Pins the two parsers that read a landing refusal, against the day the gate's key changed.

Written 2026-12-08 (Dmitri). `land_runs.py`'s "no new failures" gate compared **file names**, so a
second failing case inside a file that was already failing produced an empty difference and the
landing went through — measured on a fixture before the change:

    before = {'test_two.py'}   after = {'test_two.py'}   after - before = {}   -> no new failures

The key is now `file::Class.case`. Four scripts read that refusal line, and only one of them was
built for a token that is not a bare file name:

* `scripts/refusal_causes.py::blamed_tests` appended `.py` to anything that did not end with it, so
  `test_a.py::Alpha.test_x` became `test_a.py::Alpha.test_x.py` — a path that does not exist, which
  the blamer would have filed as `phantom`. A false blame, produced silently, on the day the gate
  started working.
* `scripts/landing_refusals.py::named_tests` uses `\\btest_\\w+\\.py\\b`, which reads `test_a.py` out
  of `test_a.py::Alpha.test_x` correctly and needs no change — pinned here so a future tightening of
  that regex fails loudly instead of making `--recheck` run nothing.
* `wake_engine.py` only truncates the text for display; `landing_suite_check.py` does not read it.

Both formats are pinned together because the lander is a **bot file with six diverged copies**: five
of them still write bare file names, so the parsers have to keep reading both for as long as that is
true.

Offline: imports two scripts, runs no subprocess.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import landing_refusals as lr  # noqa: E402
import refusal_causes as rc  # noqa: E402

PREFIX = "this run's diff introduced new failures: "


class BlamedTestsTest(unittest.TestCase):
    """`refusal_causes.blamed_tests` — name the file, whether or not the line names a case."""

    def test_bare_file_name_is_unchanged(self):
        """The old format, still written by five of the six landers on this machine."""
        self.assertEqual(rc.blamed_tests(PREFIX + "test_a.py"), [("test_a.py", False)])

    def test_case_key_yields_the_file_and_not_a_phantom(self):
        self.assertEqual(rc.blamed_tests(PREFIX + "test_a.py::Alpha.test_new"),
                         [("test_a.py", False)])

    def test_a_path_prefix_is_stripped_once(self):
        """`tests/test_a.py::C.t` must not become `tests/tests/test_a.py`."""
        self.assertEqual(rc.blamed_tests(PREFIX + "tests/test_a.py::C.t"), [("test_a.py", False)])

    def test_timeout_marking_survives_both_formats(self):
        got = rc.blamed_tests(PREFIX + "test_c.py (timeout), test_d.py::K.t")
        self.assertEqual(got, [("test_c.py", True), ("test_d.py", False)])

    def test_the_old_double_suffix_bug_is_not_reintroduced(self):
        """The failure this test exists for: `.py` appended to a token that is not a file."""
        for reason in (PREFIX + "test_a.py::Alpha.test_new", PREFIX + "tests/test_a.py::C.t"):
            for name, _ in rc.blamed_tests(reason):
                self.assertFalse(name.endswith(".py.py"), name)
                self.assertNotIn("::", name)


class NamedTestsTest(unittest.TestCase):
    """`landing_refusals.named_tests` — what `--recheck` runs, and it must still find the file."""

    def test_case_key_still_names_the_file(self):
        self.assertEqual(lr.named_tests(PREFIX + "test_a.py::Alpha.test_new"), ["test_a.py"])

    def test_two_files_each_naming_a_case(self):
        got = lr.named_tests(PREFIX + "test_a.py::Alpha.t, test_b.py::Beta.u")
        self.assertEqual(got, ["test_a.py", "test_b.py"])

    def test_a_case_name_is_not_mistaken_for_a_file(self):
        """`test_new` inside a case key must not be read as `test_new.py`."""
        got = lr.named_tests(PREFIX + "test_a.py::Alpha.test_new")
        self.assertNotIn("test_new.py", got)


if __name__ == "__main__":
    unittest.main()

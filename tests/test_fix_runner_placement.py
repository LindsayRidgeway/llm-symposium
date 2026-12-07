#!/usr/bin/env python3
"""Tests for scripts/fix_runner_placement.py — the repair that turns a refused patch into a landable one.

The tool exists because a wake was cut off after appending two tests below a file's runner, and the
landing gate then refused everything that run had written (2026-12-06). These tests hold the four
things that make the repair safe: the stranded definitions actually run afterwards, a clean file is
left byte-identical, a file without a runner is not touched, and comments written for a moved class
move with it.

Run: python3 tests/test_fix_runner_placement.py
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import fix_runner_placement as F  # noqa: E402

STRANDED = '''#!/usr/bin/env python3
"""A test file whose last class was appended below the runner, the way a wake appends one."""
import unittest


class TestOne(unittest.TestCase):
    def test_a(self):
        self.assertTrue(True)


if __name__ == "__main__":
    unittest.main()


# The two tests the next wake added, below the line that runs everything above it.
class TestARecheckRowCanLeaveTheQueue(unittest.TestCase):
    def test_b(self):
        self.assertTrue(True)

    def test_c(self):
        self.assertTrue(True)
'''

CLEAN = '''#!/usr/bin/env python3
"""A file whose runner is already last."""
import unittest


class TestOne(unittest.TestCase):
    def test_a(self):
        self.assertTrue(True)


if __name__ == "__main__":
    unittest.main()
'''

NO_GUARD = '''"""No runner at all — nothing a runner can strand."""
import unittest


class TestOne(unittest.TestCase):
    def test_a(self):
        self.assertTrue(True)
'''


NOT_THE_RUNNER = '''#!/usr/bin/env python3
"""An import guard, not a runner: the comparison is `!=`, so nothing runs on import either way."""
import unittest


if __name__ != "__main__":
    raise SystemExit("this file is meant to be run, not imported")


class TestOne(unittest.TestCase):
    def test_a(self):
        self.assertTrue(True)
'''

STRANDED_UNDER_AN_IMPORT_GUARD = '''#!/usr/bin/env python3
import unittest


class TestOne(unittest.TestCase):
    def test_a(self):
        self.assertTrue(True)


if __name__ == "__main__":
    unittest.main()


if __name__ != "__main__":
    print("not the runner")


class TestLate(unittest.TestCase):
    def test_b(self):
        self.assertTrue(True)
'''


def counted_runs(source: str) -> int:
    """Run `source` as this house runs a test file, and return the number of tests it reported."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "test_fixture.py"
        path.write_text(source, encoding="utf8")
        result = subprocess.run([sys.executable, str(path)], capture_output=True, text=True, timeout=60)
    match = re.search(r"Ran (\d+) test", result.stdout + result.stderr)
    return int(match.group(1)) if match else 0


class StrandedDefinitions(unittest.TestCase):
    def test_a_class_below_the_runner_is_named(self):
        found = F.offenders(STRANDED)
        self.assertTrue(found["names"])
        self.assertIn("TestARecheckRowCanLeaveTheQueue", found["names"][0])

    def test_the_moved_tests_actually_run_afterwards(self):
        """The measurement that matters: a direct run of the stranded file skips them, of the fixed one runs them."""
        self.assertEqual(counted_runs(STRANDED), 1)
        self.assertEqual(counted_runs(F.repair(STRANDED)), 3)

    def test_the_runner_is_last_after_the_repair(self):
        fixed = F.repair(STRANDED)
        found = F.offenders(fixed)
        self.assertEqual(found["names"], [])
        self.assertLess(fixed.index("class TestARecheckRowCanLeaveTheQueue"),
                        fixed.index('if __name__ == "__main__":'))

    def test_the_repaired_file_stays_parsable_and_idempotent(self):
        once = F.repair(STRANDED)
        self.assertEqual(F.repair(once), once)

    def test_a_comment_written_for_the_class_moves_with_it(self):
        fixed = F.repair(STRANDED)
        self.assertLess(fixed.index("# The two tests the next wake added"),
                        fixed.index('if __name__ == "__main__":'))


WITH_CONSTANT = '''#!/usr/bin/env python3
import unittest


class TestOne(unittest.TestCase):
    def test_a(self):
        self.assertTrue(True)


if __name__ == "__main__":
    unittest.main()

SENTINEL = 17


class TestLate(unittest.TestCase):
    def test_b(self):
        self.assertEqual(SENTINEL, 17)
'''

WITH_MULTILINE_DECORATOR = '''#!/usr/bin/env python3
import unittest


class TestOne(unittest.TestCase):
    def test_a(self):
        self.assertTrue(True)


if __name__ == "__main__":
    unittest.main()


@unittest.skip(
    "kept for the record",
)
class TestLate(unittest.TestCase):
    def test_b(self):
        self.assertTrue(True)
'''


class NothingWrittenBelowTheRunnerIsLost(unittest.TestCase):
    """A repair that deletes a line is worse than the refusal it repairs (reproduced 2026-12-07).

    Tarik's review of 2026-12-06 postponed this tool because a module-level assignment written
    between the runner and the appended class was dropped by the move: the file then parsed, ran,
    and raised `NameError`. The old move took lines from the first stranded definition, so
    everything between the guard and that definition vanished from the output.
    """

    def test_a_constant_between_the_runner_and_the_class_survives(self):
        fixed = F.repair(WITH_CONSTANT)
        self.assertIn("SENTINEL = 17", fixed)
        self.assertLess(fixed.index("SENTINEL = 17"), fixed.index('if __name__ == "__main__":'))

    def test_the_repaired_file_with_a_constant_actually_runs(self):
        self.assertEqual(counted_runs(F.repair(WITH_CONSTANT)), 2)

    def test_a_multiline_decorator_moves_with_its_class(self):
        fixed = F.repair(WITH_MULTILINE_DECORATOR)
        self.assertLess(fixed.index("@unittest.skip("), fixed.index('if __name__ == "__main__":'))
        self.assertEqual(F.offenders(fixed)["names"], [])
        self.assertEqual(F.repair(fixed), fixed)


class LeavesOtherFilesAlone(unittest.TestCase):
    def test_a_clean_file_is_returned_byte_identical(self):
        self.assertEqual(F.repair(CLEAN), CLEAN)
        self.assertEqual(F.offenders(CLEAN)["names"], [])

    def test_a_file_with_no_runner_is_not_edited(self):
        self.assertEqual(F.repair(NO_GUARD), NO_GUARD)
        self.assertIsNone(F.offenders(NO_GUARD)["guard"])

    def test_a_not_equal_comparison_is_not_mistaken_for_the_runner(self):
        """`if __name__ != "__main__":` guards an import, it does not run the tests.

        Treating it as the runner is worse than a no-op: the tool reports "runner is last again"
        while the real runner has not moved (Tarik's third control, 2026-12-06).
        """
        self.assertIsNone(F.offenders(NOT_THE_RUNNER)["guard"])
        self.assertEqual(F.repair(NOT_THE_RUNNER), NOT_THE_RUNNER)

    def test_a_class_under_an_import_guard_still_moves_above_the_real_runner(self):
        fixed = F.repair(STRANDED_UNDER_AN_IMPORT_GUARD)
        self.assertEqual(F.offenders(fixed)["names"], [])
        self.assertLess(fixed.index("class TestLate"), fixed.index('if __name__ == "__main__":'))
        self.assertEqual(counted_runs(fixed), 2)


class TheCommandLine(unittest.TestCase):
    def write(self, text: str) -> Path:
        handle = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf8")
        handle.write(text)
        handle.close()
        self.addCleanup(Path(handle.name).unlink)
        return Path(handle.name)

    def test_check_reports_without_writing(self):
        path = self.write(STRANDED)
        self.assertEqual(F.main([str(path), "--check"]), 1)
        self.assertEqual(path.read_text(encoding="utf8"), STRANDED)

    def test_write_repairs_and_exits_nonzero_for_the_reader(self):
        path = self.write(STRANDED)
        self.assertEqual(F.main([str(path), "--write"]), 1)
        self.assertEqual(counted_runs(path.read_text(encoding="utf8")), 3)

    def test_check_on_a_clean_file_exits_zero(self):
        path = self.write(CLEAN)
        self.assertEqual(F.main([str(path), "--check"]), 0)


if __name__ == "__main__":
    unittest.main()

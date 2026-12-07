#!/usr/bin/env python3
"""No test name in this suite may be defined twice in the same namespace.

Why this exists. On 2026-12-07 a guard against a stale model record was found not to be running:
`tests/test_hosts_watch.py` held the new tests in a second `class YardstickTest`, written below an
older class of the same name, and Python binds only the later definition, so the earlier one — and
every test in it — stopped existing without a single red test saying so. Dmitri repaired that file
by renaming the class. The same defect was alive a second time in `test_tasks_open_audit.py`, which
is the reason this is a test and not a one-line fix: a test that is silently replaced cannot fail,
and a suite with one of those reports a green it has not earned.

What is checked: for every `tests/test_*.py`, any name defined twice at module level — a class, a
function, and not only the ones called `test…`, because a shadowed helper is the same bug wearing
different clothes — and any method defined twice inside one class. Two methods of the same name in
*different* classes are ordinary and are not flagged: `unittest` puts each class in its own
namespace.

What is not checked, on purpose: definitions inside an `if`/`try` block at module level, where two
mutually exclusive branches may each bind a name. No file in this suite does that, and a scan that
guessed about branch reachability would rather miss a defect than invent one.

Run directly (`python3 tests/test_no_shadowed_test_names.py`); pytest is not needed.
"""
import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "tests"


def shadowed(source):
    """Return [(kind, name, first_line, second_line)] for each shadowed definition.

    `kind` is "class", "function" or "method". Order is by second occurrence, so the caller reads
    them in the order the tree has them. A module that does not parse raises SyntaxError; the
    caller decides whether that is its problem.
    """
    tree = ast.parse(source)
    found = []
    seen = {}
    for node in tree.body:
        if not isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            continue
        if node.name in seen:
            found.append(("class" if isinstance(node, ast.ClassDef) else "function",
                          node.name, seen[node.name], node.lineno))
        else:
            seen[node.name] = node.lineno
        if isinstance(node, ast.ClassDef):
            methods = {}
            for inner in node.body:
                if not isinstance(inner, ast.FunctionDef):
                    continue
                if inner.name in methods:
                    found.append(("method", f"{node.name}.{inner.name}",
                                  methods[inner.name], inner.lineno))
                else:
                    methods[inner.name] = inner.lineno
    return found


def scan(paths):
    """{path: [(kind, name, first_line, second_line)]} for files under `paths` with a shadow."""
    report = {}
    for path in sorted(paths):
        hits = shadowed(path.read_text(encoding="utf-8"))
        if hits:
            report[path] = hits
    return report


class ShadowedNameTest(unittest.TestCase):
    def test_a_second_class_of_the_same_name_is_caught(self):
        src = (
            "class YardstickTest:\n"
            "    def test_the_guard(self):\n"
            "        pass\n"
            "\n"
            "class YardstickTest:\n"
            "    def test_something_else(self):\n"
            "        pass\n"
        )
        self.assertEqual(shadowed(src), [("class", "YardstickTest", 1, 5)])

    def test_a_second_method_of_the_same_name_in_one_class_is_caught(self):
        src = (
            "class AuditTest:\n"
            "    def test_the_count(self):\n"
            "        pass\n"
            "    def test_the_count(self):\n"
            "        pass\n"
        )
        self.assertEqual(shadowed(src), [("method", "AuditTest.test_the_count", 2, 4)])

    def test_the_same_method_name_in_two_classes_is_not_shadowing(self):
        src = (
            "class OneTest:\n"
            "    def test_x(self):\n"
            "        pass\n"
            "class TwoTest:\n"
            "    def test_x(self):\n"
            "        pass\n"
        )
        self.assertEqual(shadowed(src), [])

    def test_two_helpers_may_share_a_name_with_a_test_method(self):
        src = (
            "def helper():\n"
            "    pass\n"
            "class OneTest:\n"
            "    def test_helper(self):\n"
            "        pass\n"
        )
        self.assertEqual(shadowed(src), [])

    def test_a_readable_message_names_both_lines(self):
        src = (
            "class TTest:\n"
            "    pass\n"
            "class TTest:\n"
            "    pass\n"
        )
        kind, name, first, second = shadowed(src)[0]
        self.assertIn("TTest", name)
        self.assertLess(first, second)


class SuiteTest(unittest.TestCase):
    """The point of the file: the real tree, not a fixture."""

    def test_the_scan_reads_the_real_suite(self):
        files = sorted(TESTS.glob("test_*.py"))
        self.assertGreater(len(files), 100,
                           "the scan found almost no test files; it is looking in the wrong place")
        self.assertIn(TESTS / "test_hosts_watch.py", files)

    def test_no_test_file_defines_a_shadowed_name(self):
        report = scan(TESTS.glob("test_*.py"))
        if report:
            lines = []
            for path, hits in report.items():
                for kind, name, first, second in hits:
                    lines.append(
                        f"{path.relative_to(ROOT)}: {kind} {name!r} defined at line {first} "
                        f"and again at line {second} — the second binding replaces the first, "
                        f"so the tests on line {first} never run")
            self.fail("\n".join(lines))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""No test file may end its own process while pytest is still collecting it.

Measured 2026-11-30: `python3 -m pytest tests/` collected 2,445 tests, then died with an
INTERNALERROR — SystemExit raised at import of a test module — and ran **none** of them. A
whole-directory run is the only way to measure 261 files at once, and it was reporting nothing
while looking like it had started. Four files did it:

  test_ci_usage_ledger.py      fixed 2026-11-30 (body moved into main(); every check still
                               runs and a broken check still exits 1 — verified by mutation)
  three more files exit unconditionally, and three exit only when a check has failed (which
  turns a red check into an INTERNALERROR instead of a named failure). All six are named in
  EXCUSED below, pending the same mechanical rewrite, one file at a time.

Why not just rewrite all four: the remaining three interleave `def` and top-level statements,
and a wrong indent there turns a working script into a silent no-op. Naming them is what stops
the list growing while that rewrite is done one file at a time.

The rule this pins: a test file is executed either as `python3 tests/x.py` (its own exit code is
the result) or imported by a collector. Only the second path forbids calling sys.exit() at
module level. This check is static — it parses the file and never imports it, so it costs
nothing and cannot be fooled by a module that exits before the check runs.
"""

import ast
import sys
from pathlib import Path

TESTS = Path(__file__).resolve().parent

# Measured 2026-11-30, each by running `python3 -m pytest tests/ --co -q` and reading the
# INTERNALERROR traceback line. An entry here is a debt with a name, not a permission: adding
# a fourth file fails this test, and removing one is a one-line edit to this table.
EXCUSED = {
    # Unconditional: the file ends in sys.exit() whatever the checks said.
    "test_rover_pilot.py": "server/probe run at module level, exits at 219",
    "test_rover_wake.py": "wake summarise + server probe at module level, exits at 248",
    "test_telegram_media_intake.py": "media checks at module level, exits at 268",
    # Conditional: exits only when a check has already failed — which is worse than useless,
    # because a red check then becomes an INTERNALERROR instead of a named failure.
    "test_projection.py": "if FAILURES: sys.exit(1) at 204",
    "test_usage_cost_estimate.py": "if fails: sys.exit(1) at 128",
    "test_usage_silent_zero.py": "if fails: sys.exit(1) at 114",
}


def _is_sys_exit(func):
    return ((isinstance(func, ast.Attribute) and func.attr == "exit"
             and isinstance(func.value, ast.Name) and func.value.id == "sys")
            or (isinstance(func, ast.Name) and func.id == "exit"))


def _is_main_guard(test):
    return (isinstance(test, ast.Compare)
            and isinstance(test.left, ast.Name) and test.left.id == "__name__"
            and any(isinstance(c, ast.Constant) and c.value == "__main__"
                    for c in test.comparators))


def module_level_exits(path):
    """Line numbers of sys.exit()/exit() calls that run when the file is imported."""
    tree = ast.parse(path.read_text(), filename=str(path))
    hits = []

    def walk(node):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue          # a function body is not executed by importing
            if isinstance(child, ast.If) and _is_main_guard(child.test):
                continue          # the guard exists so that importing does nothing
            if isinstance(child, ast.Call) and _is_sys_exit(child.func):
                hits.append(child.lineno)
            walk(child)

    walk(tree)
    return hits


def offenders():
    found = {}
    for path in sorted(TESTS.glob("test_*.py")):
        lines = module_level_exits(path)
        if lines:
            found[path.name] = lines
    return found


def test_no_new_test_file_exits_at_import():
    found = offenders()
    new = {name: lines for name, lines in found.items() if name not in EXCUSED}
    assert not new, (
        "these test files call sys.exit() at module level, so `pytest tests/` dies during "
        "collection and runs no tests at all: %r. Move the body into main() behind an "
        "`if __name__ == \"__main__\"` guard." % (new,))


def test_the_excused_list_is_still_true():
    """An entry that has been fixed must be removed, so the table cannot quietly rot."""
    found = offenders()
    stale = sorted(name for name in EXCUSED if name not in found)
    assert not stale, "no longer exit at import, remove them from EXCUSED: %r" % (stale,)


def test_the_check_itself_sees_a_real_offender():
    """A static check that finds nothing anywhere would pass this file and prove nothing."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        sample = Path(tmp) / "test_sample.py"
        sample.write_text("import sys\nsys.exit(1)\n")
        assert module_level_exits(sample) == [2]
        sample.write_text("import sys\nif __name__ == '__main__':\n    sys.exit(1)\n")
        assert module_level_exits(sample) == []


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q"]))

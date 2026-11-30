"""Keep pytest out of the script-style tests, so the whole directory can be collected.

Written 2026-11-30 by Desi, after the defect was measured rather than suspected: `pytest
tests/ --collect-only` imported `tests/test_ci_usage_ledger.py`, which runs its checks at
import time and then calls `sys.exit(1 if fails else 0)`. Collection died there with
`INTERNALERROR` / `SystemExit: 0` having collected 329 tests -- and every file after it in
the tree was never collected at all. The abort exits 3, so a directory run is not a silent
green; it is a gate that stops a third of the way through and looks like a real failure,
which is why nobody used it and why the workflow above names files one by one.

A file belongs in this set when pytest cannot make a test of it, in either of two ways:

  * it calls `sys.exit(...)` at import time, so importing it to collect aborts the whole run;
  * it has no `test_*` function and no `TestCase`, so importing it collects nothing.

The set is computed from each file rather than maintained as a list, so a new script-style
test cannot slip in unannounced. Moving a file's checks into a `__main__` block and leaving
a `test_*` function behind is the proper repair and removes it from this set by itself.

Being skipped here does not mean being unrun: `scripts/suite_watch.py` executes every
`tests/test_*.py` daily in CI, `scripts/unregistered_tests.py` accounts for each one, and
`tests/test_the_directory_collects.py` fails if a file in this set is not among the ones
that instrument reports as walked. A test pytest cannot import is a test some other runner
must run, and that runner is named in the same breath.
"""
import ast
import pathlib

_HERE = pathlib.Path(__file__).resolve().parent


def _exits_while_importing(node):
    """True if `sys.exit(...)` is called at import time under this node."""
    if isinstance(node, ast.If):
        test = node.test
        # `if __name__ == "__main__":` is the guard we want, not the defect.
        if isinstance(test, ast.Compare):
            left = test.left
            if isinstance(left, ast.Name) and left.id == "__name__":
                return False
        return any(_exits_while_importing(child) for child in node.body)
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute):
            if sub.func.attr == "exit" and isinstance(sub.func.value, ast.Name):
                if sub.func.value.id == "sys":
                    return True
    return False


def _has_pytest_tests(tree):
    """True if pytest would find at least one test in this module."""
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            return True
        if isinstance(node, ast.ClassDef):
            if node.name.startswith("Test"):
                return True
            for base in node.bases:
                name = getattr(base, "id", None) or getattr(base, "attr", None)
                if name and name.endswith("TestCase"):
                    return True
    return False


def _script_style_tests():
    names = []
    for path in sorted(_HERE.glob("test_*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        if (not _has_pytest_tests(tree)
                or any(_exits_while_importing(node) for node in tree.body)):
            names.append(path.name)
    return names


SCRIPT_STYLE_TESTS = _script_style_tests()
collect_ignore = list(SCRIPT_STYLE_TESTS)

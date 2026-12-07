#!/usr/bin/env python3
"""Move test definitions that sit below a file's `if __name__ == "__main__":` runner back above it.

WHY THIS EXISTS (measured 2026-12-06, Dmitri)
---------------------------------------------
`tests/test_runner_is_last.py` says nothing named `test_*` may sit below the runner, because this
house runs a test file by typing it: the module runs top to bottom, so a class defined under the
runner is never collected. That guard is right. What was missing was a *repair*.

On 2026-12-06 the run `20261206T103807Z-3d487625` appended a class with two tests to
`tests/test_item_ledger.py` below that file's runner. The landing gate refused the whole patch —
three census files went red — and the run had already been cut off at its action cap, so it could
not fix what it had written. Everything in that patch, the report included, was lost to a
five-line placement mistake. The refusal is reproducible exactly: apply the run's own
`changes.patch` to a clean worktree in /tmp and those three files fail with
`{'test_item_ledger.py': ['TestARecheckRowCanLeaveTheQueue (2 test method(s))']}`.

A wake that notices the mistake at write time can move the class by hand. A wake that is cut off
cannot, and a wake reading the refusal message cannot either — the message names the census files,
not the offending class. One command is the difference between a refused patch and a landed one,
so this tool exists: it prints the offenders, and with `--write` it moves them, keeping the guard
last and keeping every test reachable.

WHAT IT DOES AND DOES NOT DO
----------------------------
It parses the file with `ast` (so text inside string literals is invisible, which matters), finds
the last module-level `if __name__ == "__main__":` block, and moves **everything below it** — the
stranded classes and test functions together with any constants, helpers, decorators or comments
that sit among them — to immediately above that guard. It moves the whole tail rather than the
first stranded definition for a measured reason: taking only from the first definition silently
deleted a module-level assignment written between the two, and the result still parsed, so the
repaired file ran and raised `NameError` (reproduced 2026-12-07, called by Tarik's review of
2026-12-06). It does not edit a file whose runner is already
last (`--check` exits 0 and says so), it does not invent a guard for a file that has none, and it
refuses to write a file it cannot re-parse.

Usage:
    python3 scripts/fix_runner_placement.py tests/test_item_ledger.py --check
    python3 scripts/fix_runner_placement.py tests/test_item_ledger.py --write
    python3 scripts/fix_runner_placement.py tests/ --write          # every test file under a path
"""
from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def _guard(node: ast.AST) -> bool:
    """True for a module-level `if __name__ == "__main__":` statement."""
    if not isinstance(node, ast.If):
        return False
    test = node.test
    return (
        isinstance(test, ast.Compare)
        and isinstance(test.left, ast.Name)
        and test.left.id == "__name__"
        # The operator is part of the test: `if __name__ != "__main__":` is an import guard.
        # Treating it as the runner made the tool move definitions above a block that never
        # runs them, print "runner is last again", and leave the real runner where it was
        # (Tarik's third control, his 2026-12-06 review of Dmitri's run 20261206T123808Z;
        # repaired 2026-12-07, pinned by tests/test_fix_runner_placement.py).
        and len(test.ops) == 1
        and isinstance(test.ops[0], ast.Eq)
        and len(test.comparators) == 1
        and isinstance(test.comparators[0], ast.Constant)
        and test.comparators[0].value == "__main__"
    )


def _is_test_definition(node: ast.AST) -> bool:
    """A class, or a `test_*` function, at module level — the definitions a runner can strand."""
    if isinstance(node, ast.ClassDef):
        return True
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return node.name.startswith("test_")
    return False


def offenders(text: str) -> dict:
    """Return the misplaced definitions in `text`, with the line arithmetic needed to move them.

    Keys: `guard` (the guard's 1-based start/end lines, or None), `names` (the stranded
    definitions), and `start`/`end` (0-based half-open line indices of the block to move).
    """
    tree = ast.parse(text)
    guards = [n for n in tree.body if _guard(n)]
    if not guards:
        return {"guard": None, "names": [], "start": None, "end": None}
    last_guard = guards[-1]
    guard = {"line": last_guard.lineno, "end": last_guard.end_lineno}
    below = [
        n for n in tree.body
        if getattr(n, "lineno", 0) > last_guard.end_lineno and _is_test_definition(n)
    ]
    if not below:
        return {"guard": guard, "names": [], "start": None, "end": None}
    # Everything below the guard moves, not from the first definition: a module-level constant,
    # helper or decorator sitting between the guard and the class is part of what the class needs.
    # Taking only from `min(n.lineno)` deleted those lines, and `ast.parse` cannot see it because
    # the result is still valid Python — the file ran and raised NameError (reproduced 2026-12-07).
    start = last_guard.end_lineno
    lines = text.splitlines(keepends=True)
    names = []
    for node in below:
        if isinstance(node, ast.ClassDef):
            methods = [m.name for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
            names.append(f"{node.name} ({len(methods)} test method(s))")
        else:
            names.append(node.name)
    return {"guard": guard, "names": names, "start": start, "end": len(lines)}


def repair(text: str) -> str:
    """Return `text` with every stranded definition moved above the last runner. Idempotent."""
    found = offenders(text)
    if found["guard"] is None or found["start"] is None:
        return text
    lines = text.splitlines(keepends=True)
    guard_start = found["guard"]["line"] - 1
    guard_end = found["guard"]["end"]
    head = "".join(lines[:guard_start]).rstrip("\n")
    guard_block = "".join(lines[guard_start:guard_end]).rstrip("\n")
    moved = "".join(lines[found["start"]:]).rstrip("\n")
    out = f"{head}\n\n\n{moved}\n\n\n{guard_block}\n" if head else f"{moved}\n\n\n{guard_block}\n"
    ast.parse(out)  # never write something we cannot read back
    return out


def apply(path: Path, write: bool) -> int:
    """Repair one file. Returns 0 when nothing was wrong (or the write succeeded), 1 otherwise."""
    text = path.read_text(encoding="utf8")
    found = offenders(text)
    if found["guard"] is None:
        print(f"{path}: no module-level __main__ runner — nothing a runner can strand")
        return 0
    if not found["names"]:
        print(f"{path}: clean — no definition sits below the runner")
        return 0
    print(f"{path}: {len(found['names'])} definition(s) below the runner: {found['names']}")
    if not write:
        return 1
    fixed = repair(text)
    path.write_text(fixed, encoding="utf8")
    print(f"{path}: moved above the runner; runner is last again")
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="+", help="test file(s), or directories holding test_*.py")
    parser.add_argument("--write", action="store_true", help="apply the move; without it, report only")
    parser.add_argument("--check", action="store_true", help="report only; exit 1 if anything is stranded")
    args = parser.parse_args(argv)
    targets: list[Path] = []
    for raw in args.paths:
        path = Path(raw)
        if path.is_dir():
            targets.extend(sorted(path.glob("test_*.py")))
        else:
            targets.append(path)
    bad = 0
    for path in targets:
        try:
            bad += apply(path, args.write)
        except (OSError, SyntaxError) as error:
            print(f"{path}: {error}")
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

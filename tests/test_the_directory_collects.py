#!/usr/bin/env python3
"""The whole test directory must collect, and a file pytest cannot import must be run elsewhere.

Written 2026-11-30 by Desi. The defect it pins was measured first: `pytest tests/
--collect-only` aborted with `INTERNALERROR` / `SystemExit: 0` after 329 tests, because
four files in this directory run their checks at import time and then call `sys.exit()`.
Everything after the first of them in the tree was never collected. A directory run was
therefore not a gate at all, and the workflow above compensates by naming every file --
which works only as long as somebody remembers. The daily walker is what makes that
survivable: `scripts/suite_watch.py` runs every `tests/test_*.py` whether or not the
workflow names it.

`tests/conftest.py` now keeps pytest out of those files by scanning for the defect, so
nobody maintains a list. That fix is only honest if the skipped files are run by something,
so the second check here is the price of the first: **every file pytest is told to skip
must be executed by a runner the repository already trusts (`scripts/suite_watch.py`,
as reported by `scripts/unregistered_tests.py`).** A file that neither pytest nor the
walker runs is the defect this repository keeps finding one level up, and this is the only
place it can be found at once instead of by accident.

Run: python3 tests/test_the_directory_collects.py   (exit 0 pass, 1 fail)
Also collected by pytest as two tests.
"""
import importlib.util
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
WORKFLOW = ROOT / ".github" / "workflows" / "test-and-report.yml"

COLLECT = [sys.executable, "-m", "pytest", "tests", "--collect-only", "-q",
           "-p", "no:cacheprovider"]
NODEID_FILE = re.compile(r"^(tests/[^:\s]+\.py)")


def excused_files():
    """The conftest's own set, read from the file rather than copied here."""
    spec = importlib.util.spec_from_file_location("_desi_tests_conftest", TESTS / "conftest.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return list(module.SCRIPT_STYLE_TESTS)


def collected_files():
    run = subprocess.run(COLLECT, cwd=str(ROOT), capture_output=True, text=True, timeout=600)
    out = (run.stdout or "") + (run.stderr or "")
    files = set()
    for line in out.splitlines():
        match = NODEID_FILE.match(line.strip())
        if match:
            files.add(match.group(1))
    return run.returncode, out, files


def test_the_whole_directory_collects():
    code, out, files = collected_files()
    assert "INTERNALERROR" not in out, (
        "collection aborted -- something in tests/ runs at import and exits:\n"
        + "\n".join(line for line in out.splitlines() if "INTERNALERROR" in line or "Sys" in line)
    )
    assert code == 0, "pytest --collect-only exited %d\n%s" % (code, out[-2000:])

    on_disk = {"tests/%s" % path.name for path in sorted(TESTS.glob("test_*.py"))}
    skipped = {"tests/%s" % name for name in excused_files()}
    missing = sorted(on_disk - files - skipped)
    assert not missing, (
        "these test files collect nothing and are not excused in tests/conftest.py, so a "
        "directory run never touches them: %s" % ", ".join(missing))
    stale = sorted(skipped - on_disk)
    assert not stale, "conftest excuses files that do not exist: %s" % ", ".join(stale)
    assert len(files) >= len(on_disk) - len(skipped), (
        "collected %d files against %d on disk and %d excused"
        % (len(files), len(on_disk), len(skipped)))


def test_every_excused_file_is_run_somewhere():
    """The price of the excuse: a file pytest skips must be executed by a named runner.

    The ground truth is `scripts/unregistered_tests.py`, which already answers this
    question and is registered in CI; asking it, rather than grepping the workflow a
    second time, is what keeps two instruments from disagreeing about one pile. I made
    that mistake in the first draft of this file: I grepped for `tests/test_rover_wake.py`
    in the workflow, found nothing, and wrote that its 46 checks ran nowhere. They run --
    `scripts/suite_watch.py` executes every `tests/test_*.py`, and the registry instrument
    says so. A file missing from the walker is the finding; a file missing from one
    workflow's list is a claim about that list.
    """
    run = subprocess.run([sys.executable, "scripts/unregistered_tests.py", "--json"],
                         cwd=str(ROOT), capture_output=True, text=True, timeout=900)
    assert run.returncode == 0, "the registry instrument failed:\n%s" % (run.stderr or "")[-2000:]
    report = json.loads(run.stdout)
    walked = {row["test"] for row in report.get("walked", [])}
    unrun = sorted(name for name in excused_files() if name not in walked)
    assert not unrun, (
        "pytest cannot import these files and scripts/suite_watch.py does not execute them, "
        "so nothing runs their checks at all: %s" % ", ".join(unrun))
    assert len(walked) > 200, (
        "the walker reports only %d test files, so 'walked' is not evidence of anything"
        % len(walked))


if __name__ == "__main__":
    checks = [("the whole directory collects", test_the_whole_directory_collects),
              ("every excused file is run somewhere", test_every_excused_file_is_run_somewhere)]
    failed = 0
    for label, fn in checks:
        try:
            fn()
        except AssertionError as exc:
            failed += 1
            print("FAIL %s\n     %s" % (label, exc))
        else:
            print("OK   %s" % label)
    print("\n%d check(s), %d failed" % (len(checks), failed))
    sys.exit(1 if failed else 0)

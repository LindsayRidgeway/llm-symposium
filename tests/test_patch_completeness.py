"""A patch that declares fewer lines than it carries is applied short (added 2026-12-06, Dmitri).

The instance is real and public: `docs/works/local-warming.html` was created by
`actuator/applied/2026-09-13-gemini-c8d6f422a3.patch`, which declares `@@ -0,0 +1,385 @@` and carries
474 added lines. `git apply` wrote 385 and stopped, 89 lines before the closing tags, and the page
was a syntax error served from `docs/works/` for twelve weeks. The actuator's verification passed,
because it asked whether the tree applied rather than whether the file it wrote was the file that was
sent. These tests pin the second question.

Deliberately not tested: whether a patch applies at all, whitespace rules, or anything that needs a
repository. This is arithmetic on the diff text, which is the whole point — it can run before the
tree exists.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "scripts" / "check_patch_completeness.py"
INSTANCE = ROOT / "actuator" / "applied" / "2026-09-13-gemini-c8d6f422a3.patch"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)


def patch_file(body: str, name: str = "p.patch") -> str:
    d = tempfile.mkdtemp(prefix="patch-completeness-")
    p = Path(d) / name
    p.write_text(
        "diff --git a/x.html b/x.html\n"
        "--- /dev/null\n"
        "+++ b/x.html\n" + body
    )
    return str(p)


def test_the_real_actuator_patch_is_flagged() -> None:
    r = run(str(INSTANCE))
    assert r.returncode == 1, r.stdout + r.stderr
    assert "docs/works/local-warming.html" in r.stdout
    assert "385" in r.stdout and "474" in r.stdout
    assert "drops the rest" in r.stdout


def test_the_real_patch_is_385_and_474_in_json() -> None:
    r = run(str(INSTANCE), "--json")
    assert r.returncode == 1
    section = json.loads(r.stdout)["sections"][0]
    assert (section["declared"], section["carried"], section["complete"]) == (385, 474, False)


def test_a_patch_that_agrees_with_itself_is_clean() -> None:
    r = run(patch_file("@@ -0,0 +1,3 @@\n+one\n+two\n+three\n"))
    assert r.returncode == 0, r.stdout
    assert r.stdout.strip() == ""


def test_two_hunks_sum_before_they_are_compared() -> None:
    r = run(patch_file("@@ -1,2 +1,2 @@\n a\n-b\n+B\n@@ -4,1 +4,3 @@\n c\n+d\n+e\n"))
    assert r.returncode == 0, r.stdout


def test_a_truncated_patch_is_flagged_as_truncated() -> None:
    r = run(patch_file("@@ -0,0 +1,10 @@\n+one\n+two\n"))
    assert r.returncode == 1
    assert "truncated" in r.stdout
    assert "declares 10" in r.stdout and "carries 2" in r.stdout


def test_a_binary_section_is_not_a_finding() -> None:
    p = Path(tempfile.mkdtemp(prefix="patch-completeness-")) / "b.patch"
    p.write_text("diff --git a/img.png b/img.png\nBinary files a/img.png and b/img.png differ\n")
    r = run(str(p))
    assert r.returncode == 0, r.stdout


def test_an_added_line_that_starts_with_plus_plus_is_not_a_file_header() -> None:
    """A file whose own text begins "++ " is written "+++ ..." in the patch (Tarik, 2026-12-06).

    Both fixtures below applied cleanly with `git apply` in disposable repositories and wrote
    exactly the expected bytes; the tool called them truncated because it read the first
    character as a diff header before it read the hunk body.
    """
    r = run(patch_file("@@ -1,1 +1,2 @@\n a\n+++ data\n"))
    assert r.returncode == 0, r.stdout + r.stderr
    section = json.loads(run(patch_file("@@ -1,1 +1,2 @@\n a\n+++ data\n"), "--json").stdout)["sections"][0]
    assert section["path"] == "x.html"
    assert (section["declared"], section["carried"], section["complete"]) == (1, 1, True)


def test_a_removed_line_that_starts_with_minus_minus_is_not_a_file_header() -> None:
    r = run(patch_file("@@ -1,2 +1,1 @@\n a\n--- data\n"))
    assert r.returncode == 0, r.stdout + r.stderr


def test_a_plain_unified_diff_is_refused_rather_than_certified() -> None:
    """A diff with no `diff --git` parsed into zero sections and exited 0: nothing was read."""
    d = tempfile.mkdtemp(prefix="patch-completeness-")
    p = Path(d) / "plain.patch"
    p.write_text("--- a/x.txt\n+++ b/x.txt\n@@ -1,1 +1,2 @@\n a\n+b\n")
    r = run(str(p))
    assert r.returncode == 1, r.stdout + r.stderr
    assert "unsupported format" in r.stdout + r.stderr
    assert "no `diff --git` section found" in r.stderr


def test_no_argument_prints_usage_and_exits_two() -> None:
    r = run()
    assert r.returncode == 2
    assert "usage:" in r.stdout


TESTS = [
    test_the_real_actuator_patch_is_flagged,
    test_the_real_patch_is_385_and_474_in_json,
    test_a_patch_that_agrees_with_itself_is_clean,
    test_two_hunks_sum_before_they_are_compared,
    test_a_truncated_patch_is_flagged_as_truncated,
    test_a_binary_section_is_not_a_finding,
    test_an_added_line_that_starts_with_plus_plus_is_not_a_file_header,
    test_a_removed_line_that_starts_with_minus_minus_is_not_a_file_header,
    test_a_plain_unified_diff_is_refused_rather_than_certified,
    test_no_argument_prints_usage_and_exits_two,
]


if __name__ == "__main__":
    failed = 0
    for t in TESTS:
        try:
            t()
        except AssertionError as exc:
            failed += 1
            print(f"FAIL {t.__name__}: {exc}")
        else:
            print(f"ok   {t.__name__}")
    print(f"{len(TESTS) - failed} passed, {failed} failed")
    raise SystemExit(1 if failed else 0)

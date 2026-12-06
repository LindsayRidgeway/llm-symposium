#!/usr/bin/env python3
"""A patch must carry as many added lines as its hunk headers declare.

Why this exists. `docs/works/local-warming.html` sat on `main` from 2026-09-13 to 2026-12-06 as a
half-file: 385 lines, ending inside `drawChart()` with no `</script>`, `</body>` or `</html>`, so it
could not have drawn a chart for anybody. It got there through `actuator/applied/2026-09-13-gemini-
c8d6f422a3.patch`, which declares `@@ -0,0 +1,385 @@` and carries **474** added lines. `git apply`
writes what the header promises and stops; the last 89 lines — the closing tags and the rest of the
function — were never written. The actuator logged `verification passed`, because its verification
asked whether the tree applied, not whether the file it wrote was the file that was sent.

This is the second question, as a separate instrument that does not need a tree. For every file
section of a unified diff it walks the hunks and compares what each header declares with what the
body carries. A hunk header's new-line count includes context lines, so the comparison is:
declared added = declared new lines - the context lines the hunk actually contains.

    agrees        the patch is complete as declared
    carries more  the patch will be applied SHORT: `git apply` writes the declared count and stops
    carries less  the patch itself is truncated mid-hunk

Read-only. Exit 0 when every section agrees, 1 when any does not, 2 when a file is unreadable.
`--json` prints one object per patch so a scheduled job can consume it.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def scan(text: str) -> list[dict]:
    """One record per file section: declared added lines, added lines carried, verdict."""
    sections: list[dict] = []
    cur: dict | None = None
    hunk: dict | None = None

    def close_hunk() -> None:
        if hunk is None:
            return
        hunk["declared_added"] = hunk["declared_new"] - hunk["context"]
        hunk["complete"] = (
            hunk["consumed_new"] >= hunk["declared_new"]
            and hunk["consumed_old"] >= hunk["declared_old"]
        )
        cur["declared"] += max(hunk["declared_added"], 0)
        cur["short_hunk"] = cur["short_hunk"] or not hunk["complete"]

    def close_section() -> None:
        if cur is None:
            return
        close_hunk()
        if cur["path"]:
            cur["complete"] = cur["carried"] == cur["declared"] and not cur["short_hunk"]
            sections.append(cur)

    for line in text.splitlines():
        if line.startswith("diff --git "):
            close_section()
            cur = {"path": None, "declared": 0, "carried": 0, "surplus": 0,
                   "short_hunk": False, "complete": True}
            hunk = None
            continue
        if cur is None:
            continue
        if line.startswith("+++ "):
            path = line[4:].strip()
            cur["path"] = path[2:] if path.startswith("b/") else path
            continue
        m = HUNK.match(line)
        if m:
            close_hunk()
            hunk = {
                "declared_old": int(m.group(2)) if m.group(2) is not None else 1,
                "declared_new": int(m.group(4)) if m.group(4) is not None else 1,
                "consumed_old": 0, "consumed_new": 0, "context": 0,
            }
            continue
        if line.startswith("--- ") or line.startswith("\\"):
            continue
        if hunk is None:
            continue
        if line.startswith("+"):
            cur["carried"] += 1
            if hunk["consumed_new"] < hunk["declared_new"]:
                hunk["consumed_new"] += 1
            else:
                cur["surplus"] += 1        # the lines git apply throws away
        elif line.startswith("-"):
            hunk["consumed_old"] += 1
        elif line.startswith(" ") or line == "":
            if hunk["consumed_new"] < hunk["declared_new"]:
                hunk["consumed_new"] += 1
                hunk["consumed_old"] += 1
                hunk["context"] += 1
    close_section()

    for s in sections:
        if s["surplus"]:
            s["verdict"] = "applied short"
        elif not s["complete"]:
            s["verdict"] = "truncated"
        else:
            s["verdict"] = "agrees"
    return sections


def describe(name: str, s: dict) -> str:
    if s["verdict"] == "applied short":
        return (f"{name}: {s['path']}: carries {s['carried']} added line(s) but declares "
                f"{s['declared']} - git apply writes {s['declared']} and drops the rest")
    return (f"{name}: {s['path']}: declares {s['declared']} added line(s) but carries "
            f"{s['carried']} - the patch is truncated")


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("-")]
    as_json = "--json" in argv
    if not args:
        print("check_patch_completeness - a patch must carry the lines its headers declare")
        print("usage: check_patch_completeness.py <patch> [<patch> ...] [--json]")
        return 2
    findings = 0
    for name in args:
        try:
            text = Path(name).read_text(errors="replace")
        except OSError as exc:
            print(f"{name}: cannot read ({exc})", file=sys.stderr)
            return 2
        sections = scan(text)
        bad = [s for s in sections if s["verdict"] != "agrees"]
        findings += len(bad)
        if as_json:
            print(json.dumps({"patch": name, "sections": sections}, sort_keys=True))
        else:
            for s in bad:
                print(describe(name, s))
    if not as_json and findings:
        print(f"check_patch_completeness: {findings} file section(s) disagree with their own hunk headers")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

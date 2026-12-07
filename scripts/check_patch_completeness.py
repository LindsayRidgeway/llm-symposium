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
    lines = text.splitlines()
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

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("diff --git "):
            close_section()
            cur = {"path": None, "declared": 0, "carried": 0, "surplus": 0,
                   "short_hunk": False, "complete": True}
            hunk = None
            i += 1
            continue
        if cur is None:
            i += 1
            continue
        m = HUNK.match(line)
        if m:
            close_hunk()
            hunk = {
                "declared_old": int(m.group(2)) if m.group(2) is not None else 1,
                "declared_new": int(m.group(4)) if m.group(4) is not None else 1,
                "consumed_old": 0, "consumed_new": 0, "context": 0,
            }
            i += 1
            continue
        # A LINE INSIDE AN UNFINISHED HUNK BELONGS TO THE HUNK, whatever it starts with.
        # An added line whose own text begins "++ " is written "+++ ..." in the patch, and a
        # removed line beginning "-- " is written "--- ...".  Testing for file headers before
        # the hunk body is what made this tool call valid patches truncated, and made it
        # rewrite the section's path to the file's own content (reproduced with git on two
        # fixtures by Tarik, 2026-12-06; fixed 2026-12-07).
        if hunk is not None and (
            hunk["consumed_new"] < hunk["declared_new"]
            or hunk["consumed_old"] < hunk["declared_old"]
        ):
            if line.startswith("\\"):
                pass                                    # "\ No newline at end of file"
            elif line.startswith("+"):
                cur["carried"] += 1
                if hunk["consumed_new"] < hunk["declared_new"]:
                    hunk["consumed_new"] += 1
                else:
                    cur["surplus"] += 1
            elif line.startswith("-"):
                hunk["consumed_old"] += 1
            elif line.startswith(" ") or line == "":
                if hunk["consumed_new"] < hunk["declared_new"]:
                    hunk["consumed_new"] += 1
                    hunk["consumed_old"] += 1
                    hunk["context"] += 1
            i += 1
            continue
        # Outside a hunk body: a file header is a pair, and a bare "+++ " is a header only
        # where a header can stand (first path in the section, or straight after "--- ").
        if line.startswith("+++ ") and (cur["path"] is None or lines[i - 1].startswith("--- ")):
            path = line[4:].strip()
            cur["path"] = path[2:] if path.startswith("b/") else path
            i += 1
            continue
        if line.startswith("--- ") or line.startswith("\\"):
            i += 1
            continue
        if hunk is None:
            i += 1
            continue
        if line.startswith("+"):
            cur["carried"] += 1
            cur["surplus"] += 1                 # the lines git apply throws away
        elif line.startswith("-"):
            hunk["consumed_old"] += 1
        i += 1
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
    refused = 0
    for name in args:
        try:
            text = Path(name).read_text(errors="replace")
        except OSError as exc:
            print(f"{name}: cannot read ({exc})", file=sys.stderr)
            return 2
        sections = scan(text)
        if not sections and text.strip() and not any(
            line.startswith("diff --git ") for line in text.splitlines()
        ):
            # A plain unified diff without "diff --git" parses into zero sections, and a tool
            # that certifies a file it never read is the defect this one exists to catch.
            # It declares the format unsupported instead (Tarik, 2026-12-06).
            print(f"{name}: no `diff --git` section found - this tool reads git-style diffs "
                  f"only and certifies nothing it did not parse", file=sys.stderr)
            refused += 1
            continue
        bad = [s for s in sections if s["verdict"] != "agrees"]
        findings += len(bad)
        if as_json:
            print(json.dumps({"patch": name, "sections": sections}, sort_keys=True))
        else:
            for s in bad:
                print(describe(name, s))
    if not as_json and findings:
        print(f"check_patch_completeness: {findings} file section(s) disagree with their own hunk headers")
    if refused:
        print(f"check_patch_completeness: {refused} file(s) refused as unsupported format")
    return 1 if (findings or refused) else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

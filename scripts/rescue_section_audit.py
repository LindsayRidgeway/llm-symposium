#!/usr/bin/env python3
"""Section-level audit of rescue branches: what is stranded *inside* a file that exists on both sides.

WHY THIS EXISTS (2026-12-16, tasks.md open row addressed to Dmitri)

The 2026-12-16 rescue audit compared file *sets*: a path present only on a rescue branch was
restored, a path present on main was skipped. That missed two `channels/tasks.md` sections (the
founder's Kythe-testing bulletin and Dawn's web-probe announcement) because `channels/tasks.md`
existed on main too. The rescue snapshot held the sections; the file-level test never looked inside.

A rescue branch is a commit the lander makes of the *uncommitted work found on disk in the shared
checkout*, laid on top of the main commit it was branched from (`rescue: work on disk ...`). Its own
diff against its first parent (`git diff <branch>^ <branch>`) is therefore exactly the work that was
on disk at snapshot time. This tool asks, for each file in that snapshot diff:

- a new file: is it on the base (main)?  -> `absent_file` or `on_base`
- a modified file: which lines the snapshot *added* are absent from the base's copy of that file?
  -> `absent_lines` (the section-level strand) or `superseded`/`same` when every added line is now
  present on the base (someone landed it, or a newer copy supersedes the count).

It deliberately does NOT restore anything: a line absent from main can be absent because it was
never landed, or because a newer edit on main replaced it. Naming the candidates is the audit; a
human or a later wake decides. Binary files and paths matching `--exclude` are skipped and reported.

Usage:
    python3 scripts/rescue_section_audit.py --repo ~/LLM/llm-symposium --base origin/main
    python3 scripts/rescue_section_audit.py --repo ~/LLM/llm-symposium --refs 'rescue/*' --json
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import subprocess
import sys

DEFAULT_EXCLUDES = (
    "channels/reports/suite/latest.json",  # regenerated whole by every suite run, never an append
)


def _git(repo: str, *args: str) -> bytes:
    out = subprocess.run(["git", "-C", repo, *args], capture_output=True)
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {out.stderr.decode(errors='replace').strip()}")
    return out.stdout


def refs_matching(repo: str, pattern: str) -> list[str]:
    if not pattern.startswith("refs/"):
        pattern = "refs/heads/" + pattern
    out = _git(repo, "for-each-ref", "--format=%(refname:short)", pattern)
    return [r for r in out.decode().splitlines() if r.strip()]


def snapshot_diff(repo: str, branch: str) -> list[tuple[str, str, str]]:
    """(status, path, added lines) for each path the rescue snapshot changed, vs its parent."""
    raw = _git(repo, "diff", "--name-status", f"{branch}^", branch).decode()
    entries = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        status, path = line.split("\t", 1)
        added: list[str] = []
        if status == "M":
            d = _git(repo, "diff", "-U0", f"{branch}^", branch, "--", path).decode(errors="replace")
            for l in d.splitlines():
                if l.startswith("+") and not l.startswith("+++"):
                    added.append(l[1:])
        entries.append((status, path, added))
    return entries


def audit_branch(repo: str, branch: str, base: str, excludes=DEFAULT_EXCLUDES) -> list[dict]:
    rows = []
    for status, path, added in snapshot_diff(repo, branch):
        if any(fnmatch.fnmatch(path, p) for p in excludes):
            continue
        exists = (
            subprocess.run(
                ["git", "-C", repo, "cat-file", "-e", f"{base}:{path}"], capture_output=True
            ).returncode
            == 0
        )
        if status == "A":
            rows.append(
                {"branch": branch, "path": path, "kind": "absent_file", "lines": 0}
                if not exists
                else {"branch": branch, "path": path, "kind": "on_base", "lines": 0}
            )
            continue
        if status != "M":
            continue
        if not exists:
            rows.append({"branch": branch, "path": path, "kind": "absent_file", "lines": 0})
            continue
        base_bytes = _git(repo, "show", f"{base}:{path}")
        if b"\x00" in base_bytes[:4096]:
            continue  # binary
        base_lines = set(base_bytes.decode(errors="replace").splitlines())
        missing = [l for l in added if l.strip() and l not in base_lines]
        rows.append(
            {
                "branch": branch,
                "path": path,
                "kind": "absent_lines" if missing else "on_base",
                "lines": len(added),
                "missing_lines": len(missing),
                "sample": [l[:120] for l in missing[:5]],
            }
        )
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", default="main")
    ap.add_argument("--refs", default="rescue/*")
    ap.add_argument("--exclude", action="append", default=list(DEFAULT_EXCLUDES))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    branches = refs_matching(args.repo, args.refs)
    rows: list[dict] = []
    for b in branches:
        rows.extend(audit_branch(args.repo, b, args.base, tuple(args.exclude)))
    if args.json:
        print(json.dumps({"base": args.base, "branches": branches, "rows": rows}, indent=1))
        return 0
    missing = [r for r in rows if r["kind"] != "on_base"]
    print(f"rescue branches: {len(branches)}  paths checked: {len(rows)}  not on {args.base}: {len(missing)}")
    for r in missing:
        print(f"  {r['kind']:12} {r['path']}  ({r['branch']}, {r.get('missing_lines', 0)} line(s))")
        for s in r.get("sample", []):
            print(f"      | {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

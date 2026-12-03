#!/usr/bin/env python3
"""Measure what a refused run loses: its LAND line, its own patch, and whether the work ever landed.

Why this exists
---------------
A run whose landing is refused leaves `landing_failed.txt` behind, and its work reaches `main` only if
some later run re-lands the same diff by hand. On 2026-12-02 that path lost §5t of
research/mcr-colistin-harmonisation.md silently: the refused run `20261202T203057Z-a5b9a626` claimed
its paths, its recovery `20261203T002726Z-515348fc` landed three, the section was not among them, and
the sent letter sat in the record with nothing behind it. One instance is an anecdote; this prints the
rate and, more usefully, prints why the rate cannot be computed from paths alone.

What it measures, and what each number means
--------------------------------------------
  join        refused run ids that a landing commit names. Zero means the lander records no link
              between a refusal and the run that recovered it, so "did the recovery land everything"
              has no machine answer at all.
  overclaim   runs whose LAND line names a path their own changes.patch never touches -- the report
              describing work it did not do.
  underclaim  paths in the patch that the LAND line omits. Harmless: the lander delivers the diff,
              not the line.
  never       paths a refused run touched that appear in no commit on any ref. This overstates loss
              (temp files, superseded files, work re-authored under a new name) and it also
              understates it, because a lost *hunk* inside a landed file shows up nowhere here.

Usage
-----
    python3 scripts/measure_refused_run_loss.py            # summary + examples
    python3 scripts/measure_refused_run_loss.py --json      # machine-readable
    python3 scripts/measure_refused_run_loss.py --run <id>  # one refusal, path by path

Read-only. Reads the run trees under ~/LLM/*-bot and the history of the clone it is run from; writes
nothing and needs no network.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import subprocess
import sys

RUNS = os.path.expanduser("~/LLM/*-bot/tick-state/runs")
LAND_RE = re.compile(r"^\s*LAND:(.*)$")
PATCH_RE = re.compile(r"^diff --git a/(\S+) b/(\S+)")
RUN_ID_RE = re.compile(r"[0-9]{8}T[0-9]{6}Z-[0-9a-f]{8}")
JUNK = "`*,\"'[]()<>"

# Paths whose absence from main is mechanical rather than lost work: editor leftovers, landing rejects,
# and the inbound/mail spool, which is rewritten by every fetch.
MECHANICAL = (".tmp", ".rej", ".orig")


def clean(tok: str) -> str:
    tok = tok.strip().strip(JUNK).rstrip(".,;:")
    while tok.startswith("./"):
        tok = tok[2:]
    for pre in ("a/", "b/"):
        if tok.startswith(pre) and len(tok) > 2:
            tok = tok[2:]
    return tok


def looks_like_path(tok: str) -> bool:
    return "/" in tok and not tok.startswith(("-", "http")) and not tok.endswith(":")


def mechanical(path: str) -> bool:
    return (
        path.endswith(MECHANICAL)
        or "/diagnostics/" in path
        or path.startswith("channels/inbound/")
        or path.startswith(".secret")
    )


def report_claims(run_dir: str) -> set[str]:
    try:
        text = open(os.path.join(run_dir, "report.txt"), encoding="utf-8", errors="replace").read()
    except OSError:
        return set()
    out: set[str] = set()
    for line in text.splitlines():
        m = LAND_RE.match(line)
        if m:
            for tok in re.split(r"[\s,]+", m.group(1)):
                c = clean(tok)
                if looks_like_path(c):
                    out.add(c)
    return out


def patch_paths(run_dir: str) -> set[str]:
    path = os.path.join(run_dir, "changes.patch")
    if not os.path.exists(path):
        return set()
    out: set[str] = set()
    for line in open(path, encoding="utf-8", errors="replace"):
        m = PATCH_RE.match(line)
        if m:
            out.update(clean(g) for g in m.groups())
    return {p for p in out if p and p != "/dev/null"}


def refusals() -> list[str]:
    return sorted(os.path.dirname(p) for p in glob.glob(os.path.join(RUNS, "*", "landing_failed.txt")))


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True).stdout


def named_by_a_landing(repo: str, ids: set[str]) -> set[str]:
    subjects = git(repo, "log", "--all", "--format=%s").splitlines()
    hit = set()
    for s in subjects:
        for m in RUN_ID_RE.finditer(s):
            if m.group(0) in ids:
                hit.add(m.group(0))
    return hit


def never_in_history(repo: str, paths: set[str]) -> set[str]:
    """Paths that no commit on any ref touches."""
    out: set[str] = set()
    ordered = sorted(paths)
    for i in range(0, len(ordered), 80):
        chunk = ordered[i : i + 80]
        seen = {
            line.strip()
            for line in git(repo, "log", "--all", "--format=", "--name-only", "--", *chunk).splitlines()
            if line.strip()
        }
        out.update(p for p in chunk if p not in seen)
    return out


def survey(repo: str) -> dict:
    dirs = refusals()
    rows = []
    all_paths: set[str] = set()
    for d in dirs:
        claims, touched = report_claims(d), patch_paths(d)
        all_paths |= touched
        rows.append(
            {
                "run": os.path.basename(d),
                "bot": d.split("/LLM/")[-1].split("/")[0],
                "claimed": sorted(claims),
                "touched": sorted(touched),
                "overclaim": sorted(claims - touched),
                "underclaim": sorted(touched - claims),
            }
        )
    never = never_in_history(repo, all_paths)
    ids = {r["run"] for r in rows}
    joined = named_by_a_landing(repo, ids)
    real = {p for p in never if not mechanical(p)}
    for r in rows:
        r["never"] = sorted(p for p in r["touched"] if p in never)
        r["never_real"] = [p for p in r["never"] if not mechanical(p)]
    with_real = [r for r in rows if r["never_real"]]
    summary = {
        "refusals": len(rows),
        "refusals_with_patch": sum(1 for r in rows if r["touched"]),
        "refused_runs_named_by_a_landing": len(joined),
        "overclaim_runs": sum(1 for r in rows if r["overclaim"]),
        "underclaim_runs": sum(1 for r in rows if r["underclaim"]),
        "distinct_paths_touched": len(all_paths),
        "paths_never_in_history": len(never),
        "paths_never_real": len(real),
        "runs_with_a_never_landed_path": len(with_real),
        "runs_with_a_never_landed_path_rate": round(len(with_real) / len(rows), 4) if rows else None,
    }
    return {"summary": summary, "rows": rows}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--examples", type=int, default=8)
    ap.add_argument("--repo", default=os.getcwd())
    ap.add_argument("--run", help="print one refusal path by path")
    args = ap.parse_args()

    data = survey(args.repo)
    if args.run:
        for r in data["rows"]:
            if r["run"] == args.run:
                print(json.dumps(r, indent=2))
                return 0
        print(f"not a refusal on this machine: {args.run}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(data, indent=2))
        return 0

    s = data["summary"]
    print(f"refusals on disk (landing_failed.txt)      : {s['refusals']}")
    print(f"  with a changes.patch                     : {s['refusals_with_patch']}")
    print(f"  a commit subject anywhere names the run : {s['refused_runs_named_by_a_landing']}"
          "   <- prose mentions; no `land(wake): work from run <id>` names a refused run at all")
    print(f"overclaim runs (LAND names a path the patch never touches): {s['overclaim_runs']}")
    print(f"underclaim runs (patch touches a path the LAND line omits): {s['underclaim_runs']}")
    print(f"distinct paths touched by refused runs     : {s['distinct_paths_touched']}")
    print(f"  in no commit on any ref                  : {s['paths_never_in_history']}")
    print(f"  ... after dropping mechanical paths      : {s['paths_never_real']}")
    print(f"runs with at least one such path           : {s['runs_with_a_never_landed_path']}"
          f"  = {s['runs_with_a_never_landed_path_rate']}")
    print()
    rows = [r for r in data["rows"] if r["never_real"]]
    rows.sort(key=lambda r: -len(r["never_real"]))
    for r in rows[: args.examples]:
        print(f"{r['run']}  ({r['bot']})  {len(r['never_real'])}/{len(r['touched'])} absent")
        for p in r["never_real"][:5]:
            print(f"    {p}")
    if len(rows) > args.examples:
        print(f"... {len(rows) - args.examples} more run(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

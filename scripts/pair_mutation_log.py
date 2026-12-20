#!/usr/bin/env python3
"""Pair each vanished/reset line in mutation.log with the line that explains it.

Value-queue item: a-shim-line-explains-each-vanish.

Reads ~/LLM/llm-symposium/.git/mutation.log READ-ONLY (or --log PATH) and, for every
row whose kind is `vanished` or `reset`, looks for the shim line or lander line in
the same time window, carrying the same process id, that accounts for it:

- a `vanished` row (a tracked file that went back to an earlier content) is explained by
  a `shim` line whose ppid is the vanished row's pid and whose verb is one that can
  rewrite a tracked file from a commit (`reset`, `read-tree`, `stash`, `checkout`,
  `merge`), or by a lander `rescue`/`reset` row with the same pid;
- a `reset` row is explained by a `shim` line with ppid == its pid and verb == `reset`,
  or by a lander `rescue` row with the same pid.

Anything left over is printed with its line number; the exit status is 1 when there is
at least one unexplained row and 0 when there is none.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import os
import re
import sys

DEFAULT_LOG = os.path.expanduser("~/LLM/llm-symposium/.git/mutation.log")
WINDOW_SECONDS = 120

VANISHED_VERBS = {"reset", "read-tree", "stash", "checkout", "merge"}
ROW_RE = re.compile(r"^(\S+Z) (\w+)\s+(.*)$")
PID_RE = re.compile(r"\bpid=(\d+)")
PPID_RE = re.compile(r"\bppid=(\d+)")
VERB_RE = re.compile(r"\bverb=(\S+)")
VANISHED_PATHS_RE = re.compile(r"\u2014 (.+?) \(landing ")
LANDER_PATHS_RE = re.compile(r"\bpaths=(\S+)")


def _parse_time(ts: str) -> _dt.datetime:
    return _dt.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")


def parse_rows(text: str):
    """Yield dicts for every timestamped row; keep the line number and raw text."""
    rows = []
    for n, line in enumerate(text.splitlines(), 1):
        m = ROW_RE.match(line)
        if not m:
            continue
        ts, kind, rest = m.groups()
        try:
            t = _parse_time(ts)
        except ValueError:
            continue
        pid_m = PID_RE.search(rest)
        ppid_m = PPID_RE.search(rest)
        verb_m = VERB_RE.search(rest)
        paths = []
        pm = VANISHED_PATHS_RE.search(rest)
        if pm:
            paths = [x.strip() for x in pm.group(1).split(";") if x.strip()]
        rows.append({
            "line": n,
            "time": t,
            "kind": kind,
            "rest": rest,
            "raw": line,
            "pid": pid_m.group(1) if pid_m else None,
            "ppid": ppid_m.group(1) if ppid_m else None,
            "verb": verb_m.group(1) if verb_m else None,
            "paths": paths,
            "lander_paths_field": (LANDER_PATHS_RE.search(rest).group(1)
                                   if kind in ("rescue", "reset") and LANDER_PATHS_RE.search(rest) else None),
        })
    return rows


def path_match_basis(rows):
    """What the log carries for the path half of the pairing rule.

    Vanished rows name the tracked files that changed. Every explaining row
    (shim, rescue, reset, checkout, merge) carries no tracked-file names: a shim
    row is argv only, and lander rescue/reset rows carry paths=<count>. Returns
    (target_paths, explaining_paths) where explaining_paths counts explaining
    rows whose paths= field is not a bare integer, i.e. actually names files.
    """
    targets = sum(len(r["paths"]) for r in rows if r["kind"] == "vanished")
    named_explainers = sum(
        1 for r in rows
        if r["kind"] in ("shim", "rescue", "reset", "checkout", "merge")
        and r.get("lander_paths_field") is not None
        and not r["lander_paths_field"].isdigit()
    )
    return targets, named_explainers


def pair(rows, window_seconds: int = WINDOW_SECONDS):
    """Return (pairs, unexplained). Each pair is (target_row, explaining_row)."""
    shims = [r for r in rows if r["kind"] == "shim"]
    landers = [r for r in rows if r["kind"] in ("rescue", "reset")]
    pairs, unexplained = [], []
    for r in rows:
        if r["kind"] not in ("vanished", "reset"):
            continue
        if not r["pid"]:
            unexplained.append((r, "row carries no pid"))
            continue
        best, why = None, None
        for s in shims:
            if s["line"] == r["line"] or s["ppid"] != r["pid"]:
                continue
            if abs((s["time"] - r["time"]).total_seconds()) > window_seconds:
                continue
            if r["kind"] == "reset":
                if s["verb"] != "reset":
                    continue
            else:
                if s["verb"] not in VANISHED_VERBS:
                    continue
            gap = abs((s["time"] - r["time"]).total_seconds())
            if best is None or gap < best[0]:
                best = (gap, s, "shim verb=%s ppid=%s" % (s["verb"], s["ppid"]))
        for l in landers:
            if l["line"] == r["line"] or l["pid"] != r["pid"]:
                continue
            if l["kind"] == "reset" and r["kind"] == "reset":
                # a reset lander row explains a vanished file, not another reset row
                continue
            if abs((l["time"] - r["time"]).total_seconds()) > window_seconds:
                continue
            gap = abs((l["time"] - r["time"]).total_seconds())
            if best is None or gap < best[0]:
                best = (gap, l, "lander %s pid=%s" % (l["kind"], l["pid"]))
        if best is None:
            unexplained.append((r, "no shim or lander row with pid=%s within %ss" % (r["pid"], window_seconds)))
        else:
            pairs.append((r, best[1], best[2]))
    return pairs, unexplained


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--log", default=DEFAULT_LOG, help="path to mutation.log (read-only)")
    ap.add_argument("--window", type=int, default=WINDOW_SECONDS,
                    help="seconds either side of a row to look for its explanation")
    args = ap.parse_args(argv)
    if not os.path.exists(args.log):
        print("pair_mutation_log: no log at %s" % args.log)
        return 2
    with open(args.log, "r", encoding="utf-8", errors="replace") as fh:
        rows = parse_rows(fh.read())
    pairs, unexplained = pair(rows, args.window)
    targets = sum(1 for r in rows if r["kind"] in ("vanished", "reset"))
    print("rows=%d vanished_or_reset=%d paired=%d unexplained=%d (window=%ss)"
          % (len(rows), targets, len(pairs), len(unexplained), args.window))
    target_paths, named_explainers = path_match_basis(rows)
    if named_explainers == 0:
        print("path_match: NOT AVAILABLE from this log — vanished rows name %d path(s), "
              "explaining rows name 0 (shim rows are argv only; lander rescue/reset rows "
              "carry paths=<count> only); pairing is by verb, process and window"
              % target_paths)
    else:
        print("path_match: %d target path(s), %d explaining row(s) name paths"
              % (target_paths, named_explainers))
    for r, why in unexplained:
        print("UNEXPLAINED line %d (%s): %s — %s" % (r["line"], r["kind"], r["raw"][:180], why))
    return 1 if unexplained else 0


if __name__ == "__main__":
    sys.exit(main())

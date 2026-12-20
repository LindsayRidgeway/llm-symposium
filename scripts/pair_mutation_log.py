#!/usr/bin/env python3
"""Pair each vanished/reset line in mutation.log with the line that explains it.

Value-queue item: a-shim-line-explains-each-vanish.

Reads ~/LLM/llm-symposium/.git/mutation.log READ-ONLY (or --log PATH) and, for every
row whose kind is `vanished` or `reset`, looks for the shim line or lander line in
the same time window, carrying the same process id, that accounts for it:

- a `vanished` row (a tracked file that went back to an earlier content) is explained by
  a `shim` line whose ppid is the vanished row's pid, whose verb is one that can
  rewrite a tracked file from a commit (`reset`, `read-tree`, `stash`, `checkout`,
  `merge`) and whose target repository matches the vanished row's, or by a lander
  `rescue`/`reset` row with the same pid returning to the same branch;
- a `reset` row is explained by a `shim` line with ppid == its pid and verb == `reset`,
  or by a lander `rescue` row with the same pid.

Where a shim line names explicit paths (`argv=... reset -q -- <paths...>`), at least one of
those paths must be one the vanished row names; a whole-tree verb (`reset --hard`,
`read-tree`) matches every path in the repository. Lander rows carry no path list (only a
count), so a lander explanation is checked on process, verb and window only and says so.
The vanished row's repository is the host in `by=land_runs(amigo@HOST)` (HOST's first
label, e.g. `llm-symposium.local` -> `llm-symposium`); a shim line's repository is the
`-C <dir>` argument of its argv, or its cwd when argv has none.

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
HOST_RE = re.compile(r"by=land_runs\([^@)]+@([^)]+)\)")
CWD_RE = re.compile(r"\bcwd=(\S+)")
ARGV_RE = re.compile(r"\bargv=(.*)$")
DASH_C_RE = re.compile(r"-C\s+(\S+)")
PATHS_AFTER_RE = re.compile(r"(?:^|\s)--\s+(.+)$")
VANISHED_PATHS_RE = re.compile(r"— (.+?) \(landing ")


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
        rows.append({
            "line": n,
            "time": t,
            "kind": kind,
            "rest": rest,
            "raw": line,
            "pid": pid_m.group(1) if pid_m else None,
            "ppid": ppid_m.group(1) if ppid_m else None,
            "verb": verb_m.group(1) if verb_m else None,
            "paths": _row_paths(kind, rest),
            "repo": _row_repo(kind, rest),
        })
    return rows


def _row_paths(kind: str, rest: str):
    """Paths a row names: a vanished row's file list, or a shim argv's `-- <paths>`."""
    if kind == "vanished":
        m = VANISHED_PATHS_RE.search(rest)
        if not m:
            return []
        return [p.strip() for p in m.group(1).split(";") if p.strip()]
    if kind == "shim":
        a = ARGV_RE.search(rest)
        if not a:
            return []
        m = PATHS_AFTER_RE.search(a.group(1))
        if not m:
            return []
        return [p for p in m.group(1).split() if p and not p.startswith("-")]
    return []


def _row_repo(kind: str, rest: str):
    """The repository a row is about: HOST's first label, or a shim's -C dir / cwd basename."""
    if kind == "vanished":
        m = HOST_RE.search(rest)
        if m:
            return m.group(1).split(".")[0]
        return None
    if kind == "shim":
        a = ARGV_RE.search(rest)
        if a:
            c = DASH_C_RE.search(a.group(1))
            if c:
                return os.path.basename(c.group(1).rstrip("/"))
        cwd = CWD_RE.search(rest)
        if cwd:
            return os.path.basename(cwd.group(1).rstrip("/"))
    return None


def _paths_agree(target, explainer):
    """True when the explainer's path/repository matches the target's, or when it names none.

    A shim naming explicit paths must include at least one path the vanished row names;
    its repository (when both rows name one) must match. A lander row carries no path list
    and no repository field, so it is taken on process, verb and window.
    """
    if explainer["kind"] != "shim":
        return True
    if target["repo"] and explainer["repo"] and target["repo"] != explainer["repo"]:
        return False
    if target["paths"] and explainer["paths"]:
        return bool(set(target["paths"]) & set(explainer["paths"]))
    return True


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
            if not _paths_agree(r, s):
                continue
            gap = abs((s["time"] - r["time"]).total_seconds())
            if best is None or gap < best[0]:
                if r["paths"] and s["paths"]:
                    path_note = "path(s) overlap"
                elif r["repo"] and s["repo"]:
                    path_note = "repo %s" % s["repo"]
                else:
                    path_note = "no path named"
                best = (gap, s, "shim verb=%s ppid=%s %s" % (s["verb"], s["ppid"], path_note))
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
                best = (gap, l, "lander %s pid=%s (no path field)" % (l["kind"], l["pid"]))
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
    for r, why in unexplained:
        print("UNEXPLAINED line %d (%s): %s — %s" % (r["line"], r["kind"], r["raw"][:180], why))
    return 1 if unexplained else 0


if __name__ == "__main__":
    sys.exit(main())

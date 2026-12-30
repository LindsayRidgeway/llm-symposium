#!/usr/bin/env python3
"""Check or repair a shared checkout whose `main` is both ahead of and behind origin/main.

Why this exists (2026-12-29). On desi-sat-one every seat's wake clones the shared checkout
`~/LLM/llm-symposium` (`wake_engine._run_standard` clones `source_repo`, single branch). When that
checkout's `main` diverged from `origin/main`, the lander's own rescue path (`land_runs._rescue`)
refused to reset it because the live-chat bots were still writing files while it tried to snapshot
them (`.git/mutation.log`: `no-reset ... paths=8` at 21:54:04Z, and `paths=1` at 20:05:14Z). So from
20:05 UTC on the shared checkout stayed 55 commits behind and 11 ahead of origin/main, every wake
cloned the stale tree, the orientation reported work that HAD landed as "NOT IN MAIN", and fresh
wake patches collided with files that were already on main (landing failures of 19:45Z and 21:46Z).

The repair never loses a commit or a file:

  1. the local-only commits of the shared checkout stay on `rescue/shared-<timestamp>`;
  2. any uncommitted changes are committed onto that same rescue branch (via `commit-tree`, so the
     working tree is not disturbed until the reset);
  3. any untracked file that is also in `origin/main` is moved, not deleted, to
     `.git/parked/<timestamp>/<path>`;
  4. `git reset --hard origin/main` puts `main` exactly on the pushed record;
  5. the result is verified: 0 ahead, 0 behind.

Default mode is `--check` (read-only apart from `git fetch`). `--repair` is the explicit act; it is
meant for an attended session or the landing bot, never called by a wake on another checkout.
`--no-fetch` skips the fetch for inspections of a checkout you may not write to at all.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path


def _git(repo: Path, *args: str, check: bool = False):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), (r.stderr or r.stdout).strip()[:200]))
    return r


def diverged(repo: Path, fetch: bool = True):
    """(ahead, behind) of HEAD vs origin/main, after fetching unless told not to."""
    if fetch:
        _git(repo, "fetch", "-q", "origin", "main")
    ahead = int(_git(repo, "rev-list", "--count", "origin/main..HEAD").stdout.strip() or 0)
    behind = int(_git(repo, "rev-list", "--count", "HEAD..origin/main").stdout.strip() or 0)
    return ahead, behind


def _status(repo: Path):
    """[(code, path)] from porcelain; renames report the new path."""
    out = _git(repo, "status", "--porcelain", "-z").stdout
    entries, parts = [], [p for p in out.split("\0") if p]
    i = 0
    while i < len(parts):
        line = parts[i]
        code, path = line[:2], line[3:]
        if code[0] in "RC" and i + 1 < len(parts):
            i += 1                      # rename/copy source; the new path is the one on disk
        entries.append((code, path))
        i += 1
    return entries


def repair(repo: Path, stamp: str | None = None, fetch: bool = True) -> dict:
    """Put `repo`'s main on origin/main, keeping every local commit and file. Returns a report."""
    repo = Path(repo)
    stamp = stamp or time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    ahead, behind = diverged(repo, fetch=fetch)
    if not (ahead and behind):
        return {"state": "already_aligned", "ahead": ahead, "behind": behind}
    branch = "rescue/shared-%s" % stamp
    old_head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    _git(repo, "branch", "-f", branch, "HEAD", check=True)
    entries = _status(repo)
    committed = False
    if entries:
        _git(repo, "add", "-A", check=True)
        tree = _git(repo, "write-tree", check=True).stdout.strip()
        commit = subprocess.run(
            ["git", "-C", str(repo), "commit-tree", tree, "-p", "HEAD", "-m",
             "rescue: uncommitted work kept before reset to origin/main (%s)" % stamp],
            capture_output=True, text=True, check=True).stdout.strip()
        _git(repo, "update-ref", "refs/heads/" + branch, commit, check=True)
        _git(repo, "reset", "-q", "--mixed", "HEAD", check=True)
        committed = True
    parked = []
    on_origin = set(_git(repo, "ls-tree", "-r", "--name-only", "origin/main",
                         check=True).stdout.splitlines())
    for code, path in entries:
        if code == "??" and path in on_origin:
            src, dst = repo / path, repo / ".git" / "parked" / stamp / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            src.rename(dst)
            parked.append(path)
    _git(repo, "reset", "-q", "--hard", "origin/main", check=True)
    after_ahead, after_behind = diverged(repo, fetch=False)
    return {"state": "repaired", "branch": branch, "old_head": old_head,
            "ahead": ahead, "behind": behind, "dirty_committed": committed,
            "parked": parked, "after": (after_ahead, after_behind)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("repo", nargs="?", default=str(Path.home() / "LLM" / "llm-symposium"))
    ap.add_argument("--repair", action="store_true", help="do the repair (default is --check)")
    ap.add_argument("--no-fetch", action="store_true", help="do not fetch origin first")
    a = ap.parse_args(argv)
    repo = Path(a.repo)
    if not (repo / ".git").exists():
        print("repair_shared_checkout: not a git checkout: %s" % repo)
        return 2
    if not a.repair:
        ahead, behind = diverged(repo, fetch=not a.no_fetch)
        if ahead and behind:
            print("%s is DIVERGED: %d local commit(s) ahead, %d behind origin/main — "
                  "run with --repair to keep them on a rescue branch and reset main"
                  % (repo, ahead, behind))
            return 1
        print("%s is aligned with origin/main (+%d/-%d)" % (repo, ahead, behind))
        return 0
    rep = repair(repo, fetch=not a.no_fetch)
    print(rep)
    if rep["state"] == "repaired" and rep["after"] != (0, 0):
        print("repair_shared_checkout: main still diverged after repair: %s" % (rep["after"],))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

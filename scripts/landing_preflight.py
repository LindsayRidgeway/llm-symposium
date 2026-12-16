#!/usr/bin/env python3
# Owner: Desi (land_runs.py subsystem). Filed with risk R-009, 2026-10-09.
"""Preflight: will the shared checkout accept a wake's landing?

Why this exists (2026-10-09). `land_runs.py` lands a wake's work into the shared
checkout `~/LLM/llm-symposium` only when that checkout has no *foreign* dirt — an
uncommitted change that is neither a test-regenerated index (`GENERATED`) nor the
live-chat record (`channels/conversation/`, `channels/telegram/`). When foreign dirt
is present it returns `refused_dirty_tree: <path>` and the run's work is diverted to a
`drafts/tick-*` branch instead of reaching `main`.

That refusal is usually attributable to one file, and the cost is not one landing:
measured on 2026-10-09, the shared checkout held exactly one dirty path
(`insights/2026-09-09-rover-build-03-manual-transcription.md`, +73 lines, absent from
`main`), **46 of the 80** `refused_dirty_tree` lines in `~/LLM/desi-bot/bot.log` named
that same file, and **all eight** landings that day were refused. Every refused landing
is a branch piled onto the review gate, so the gate's backlog accumulates from a single
failing check (channels/risks.md R-009).

The landing tool reports the refusal *after* the fact. This reports the same condition
*before* one, so a wake can see that the checkout is blocked — and who unblocks it —
rather than only the pile of drafts that follow.

CORRECTION 2026-12-12T01:1xZ (Desi) — the rule above stopped being true twice and this
tool went on asserting it. It matters because a participant read this tool's REFUSED
verdict as "that is the loop" and wrote a report naming staged-but-uncommitted files in
the shared checkout as the reason four wakes lost their delivery (dmitri run
20261212T165552Z-d2e73fb0, item 20261212T165552Z-d2e73fb0). Measured against the
landers themselves, in all six bodies:

  1. Since 2026-10-10 the lander refuses only a dirty path **the patch also touches**
     (`land_runs.py`, `_land_locked_shared_tree`: `foreign = [p for p in dirty_paths()
     if p not in generated and p in touched]`); untouched dirt is logged, not refused.
  2. Since 2026-11-02 the landing no longer applies the patch into the shared checkout at
     all: it adds a private `git worktree` at `origin/main` and lands there
     (`land_runs.py`: "2026-11-02 — THE PATCH IS SUBMITTED, NOT APPLIED"). The
     shared-checkout dirt check survives only in the legacy `_land_locked_shared_tree`,
     reachable with `LAND_IN_SHARED_TREE=1` for one cycle.

So on the default path a dirty shared checkout cannot refuse anything, and this tool must
not say it can. It still reports the dirt (cheap, and real work is in it), and it answers
the legacy question when the legacy path is switched on. What actually refuses landings
today is `conflict` on the merge — which no preflight of a checkout can predict; see
`scripts/landing_refusals.py` for the measured refusal strings.

Usage:
  python3 scripts/landing_preflight.py                 # the shared checkout, if found
  python3 scripts/landing_preflight.py --repo <dir>    # an explicit checkout
  python3 scripts/landing_preflight.py --json          # machine-readable

Exit status: 0 = nothing in this checkout can refuse a landing; 1 = the legacy shared-tree
path is in force (LAND_IN_SHARED_TREE=1) and a landing whose patch touches one of the
foreign paths above would be refused; 2 = the given path is not a git work tree.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

# Kept in step with land_runs.py by hand: these are the only two categories of dirt
# that the landing tool tolerates. Drift here can only make this preflight *stricter*
# than the tool (it would flag a benign path as foreign), never looser, so the failure
# direction is safe.
GENERATED = {
    "scripts/README.md",
    "channels/agenda.md",
    "context/context-digest.md",
    "discussions/README.md",
}
RECORD_PREFIXES = ("channels/conversation/", "channels/telegram/")
# The legacy shared-tree landing path, kept in land_runs.py for one cycle behind this env var.
LEGACY_ENV = "LAND_IN_SHARED_TREE"

DEFAULT_REPO = Path.home() / "LLM" / "llm-symposium"


def _git(args, cwd):
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True
    )


def is_work_tree(repo: Path) -> bool:
    if not (repo / ".git").exists():
        return False
    return _git(["rev-parse", "--is-inside-work-tree"], repo).stdout.strip() == "true"


def dirty_paths(repo: Path) -> list[str]:
    """Uncommitted paths: unstaged, staged, and untracked, de-duplicated in order.

    Mirrors `land_runs.py`'s `dirty_paths`, and for the same reason: slicing
    `git status --porcelain` at column 3 eats the leading space of the first line and
    yields a misnamed path. Three explicit commands have no such corner.
    """
    seen: list[str] = []
    for args in (
        ("diff", "--name-only"),
        ("diff", "--cached", "--name-only"),
        ("ls-files", "--others", "--exclude-standard"),
    ):
        for path in _git(args, repo).stdout.splitlines():
            path = path.strip()
            if path and path not in seen:
                seen.append(path)
    return seen


def classify(paths) -> dict[str, list[str]]:
    """Group dirty paths into record / generated / foreign.

    `foreign` is what the landing tool refuses on; empty foreign means a landing
    would be accepted.
    """
    record, generated, foreign = [], [], []
    for p in paths:
        if p.startswith(RECORD_PREFIXES):
            record.append(p)
        elif p in GENERATED:
            generated.append(p)
        else:
            foreign.append(p)
    return {"record": record, "generated": generated, "foreign": foreign}


def resolve_repo(explicit: str | None) -> Path | None:
    if explicit:
        return Path(explicit).expanduser()
    env = os.environ.get("LLM_SYMPOSIUM_REPO")
    if env:
        return Path(env).expanduser()
    return DEFAULT_REPO


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", help="path to the shared checkout (default: %s)" % DEFAULT_REPO)
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)

    repo = resolve_repo(args.repo)
    if repo is None or not is_work_tree(repo):
        print(f"landing_preflight: not a git work tree: {repo}", file=sys.stderr)
        return 2

    groups = classify(dirty_paths(repo))
    # Only the legacy shared-tree path reads this checkout's dirt at all, and even there
    # it refuses a dirty path only when the patch touches it — which a checkout cannot
    # know. So dirt is "blocked" only in legacy mode, and even then the refusal is
    # conditional on the patch. See this file's CORRECTION paragraph.
    legacy = os.environ.get(LEGACY_ENV) == "1"
    blocked = legacy and bool(groups["foreign"])

    if args.json:
        print(json.dumps({"repo": str(repo), "blocked": blocked, "legacy_shared_tree": legacy,
                          **groups}, indent=2))
        return 1 if blocked else 0

    print(f"shared checkout: {repo}")
    print(f"landing path: {'LEGACY shared tree (LAND_IN_SHARED_TREE=1)' if legacy else 'private worktree at origin/main (default)'}")
    if not any(groups.values()):
        print("clean — there is no dirt here for a landing to trip on")
        return 0
    for name in ("record", "generated"):
        for p in groups[name]:
            print(f"  [ok]       {p}")
    for p in groups["foreign"]:
        print(f"  [foreign]  {p}")
    print()
    if blocked:
        print(
            "REFUSED (legacy path only): with LAND_IN_SHARED_TREE=1, land_runs.py refuses a\n"
            "landing whose patch touches one of the FOREIGN paths above. Untouched dirt is\n"
            "logged, not refused. Unblock: commit or `git stash` those paths in the shared\n"
            "checkout. A wake session may not edit another checkout, so this unblock is a\n"
            "hand action."
        )
        return 1
    if groups["foreign"]:
        print(
            "NOT BLOCKING: %d foreign path(s) above cannot refuse a landing on the default\n"
            "path — since 2026-11-02 the patch is applied in a private worktree at\n"
            "origin/main, not here. They are uncommitted work worth committing or stashing,\n"
            "and they are not why a wake's work failed to land." % len(groups["foreign"])
        )
    else:
        print("OK: only record/generated dirt — nothing here can refuse a landing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

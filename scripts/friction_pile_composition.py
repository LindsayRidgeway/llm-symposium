#!/usr/bin/env python3
"""What would a friction pass actually buy? The pending pile, broken down by directory.

Why this exists (2026-12-20, dmitri). The friction-pass cadence meeting
(`channels/meetings/2026-12-20-friction-pass-cadence.md`, closes 2026-12-27 21:00 EST) is deciding
how often the commons buys four model reviews over whatever `scripts/friction_pass.py --check`
reports as due — and, in the same decision, what the pass should NOT be asked to buy. The numbers
in that meeting were taken twice with one-off shell pipelines (2026-12-13 and 2026-12-20), and the
pile moves every wake: 5,068 diff paths and 2,505 pending at HEAD `aa1963ae` when this script was
written (five record directories 1,182 = 47.2%; excluding them leaves 1,323 = 52.8%, 15.2/day; 314
pending paths no longer exist at HEAD, 291 of them telegram files the trimmer removed), against
5,070 / 2,520 twelve hours earlier. A measurement that has to be retyped at the close is a
measurement that will be quoted stale.

So the composition is a command, not a paragraph:

    python3 scripts/friction_pile_composition.py          # human-readable, at the current HEAD
    python3 scripts/friction_pile_composition.py --json   # the same numbers for another script
    python3 scripts/friction_pile_composition.py --since <sha>   # against an explicit baseline

It reads nothing but git and `friction_pass.due()` — it is the same number the wake block prints,
opened up. It changes nothing.

The five `RECORD_PREFIXES` are the directories the meeting's brief names as records *about* work
rather than work: reports a wake wrote about what it did, the telegram log (on a 14-day retention
trimmer, `channels/retention.py`), inbound and sent mail, and the daily watch. The meeting that
named them closed on 2026-12-27 21:00 EST, and since 2026-12-28 they are excluded from the pass
(`friction_pass.SELF_OUTPUT_PREFIXES`). This script still measures them from the raw diff, so what
the exclusion cut is a number a reader can check, not one quoted from the meeting file.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

import friction_pass as fp  # noqa: E402

# The five record directories named in the 2026-12-20 meeting file (dmitri's and gwen's positions
# both measure them; gwen's 1,197 of 2,520 = 47.5% is the figure the brief carries).
RECORD_PREFIXES = (
    "channels/reports/",
    "channels/telegram/",
    "channels/inbound/",
    "channels/sent/",
    "channels/watch/",
)


def _tracked_at_head(repo: Path) -> set[str]:
    """Every path present in the tree at HEAD. A pending path absent from this set was changed in
    some commit since the baseline and has since been deleted (the telegram trimmer, mostly)."""
    out = fp._git(repo, "ls-tree", "-r", "--name-only", "HEAD")
    return {line.strip() for line in out.splitlines() if line.strip()}


def _commit_time(repo: Path, sha: str) -> float:
    out = fp._git(repo, "show", "-s", "--format=%ct", sha).strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def _top(path: str) -> str:
    return path.split("/", 1)[0] + "/" if "/" in path else "(root)"


def _count_by_top(paths: list[str]) -> list[list]:
    counts: dict[str, int] = {}
    for p in paths:
        t = _top(p)
        counts[t] = counts.get(t, 0) + 1
    return sorted(([t, n] for t, n in counts.items()), key=lambda kv: (-kv[1], kv[0]))


def composition(repo: Path, since: str | None = None) -> dict:
    """The pending pile at `repo`, broken down. `since` overrides the pass's own marker.

    Returns a dict that never raises on an empty pile: every count is 0 and the shares are 0.0.
    """
    repo = Path(repo)
    head = fp.head_sha(repo)
    tracked = _tracked_at_head(repo)
    if since:
        diff = fp.changed_paths(repo, since)
        reason = f"measured against --since {fp.short_sha(since)}"
    else:
        verdict = fp.due(repo, fp.load_state(repo))
        since = verdict["since"]
        reason = verdict["reason"]
        diff = fp.changed_paths(repo, since) if since else fp.all_paths(repo)
    # Since 2026-12-21 `friction_pass.due()` drops paths that are no longer at HEAD (the telegram
    # trimmer's deletions; 314 at 0fe62db8), because a path that does not exist cannot be reviewed.
    # Since 2026-12-28 the five record directories are excluded in `friction_pass.py` itself, on
    # the close of the meeting that named them as the scope, so `due()` no longer hands them over.
    # This script still counts them, from the raw diff, so what the exclusion cut can be
    # re-measured with one command instead of quoted from the meeting file.
    def _is_record(p: str) -> bool:
        return any(p.startswith(prefix) for prefix in RECORD_PREFIXES)

    pending = [p for p in diff if not fp.is_self_output(p) and p in tracked]
    gone = [p for p in diff if p not in tracked and not (fp.is_self_output(p) and not _is_record(p))]
    excluded = len(diff) - len(pending) - len(gone)

    records = {}
    for prefix in RECORD_PREFIXES:
        hit = [p for p in diff if p.startswith(prefix)]
        records[prefix] = {
            "excluded": sum(1 for p in hit if p in tracked),
            "gone_at_head": sum(1 for p in hit if p not in tracked),
        }
    records_total = sum(v["excluded"] for v in records.values())
    n = len(pending)
    before = n + records_total          # the pile as it stood before the record exclusion

    days = 0.0
    commits = 0
    if since:
        t0, t1 = _commit_time(repo, since), _commit_time(repo, head)
        if t1 > t0:
            days = (t1 - t0) / 86400.0
        try:
            commits = int(fp._git(repo, "rev-list", "--count", f"{since}..HEAD").strip() or 0)
        except ValueError:
            commits = 0

    return {
        "head": head,
        "since": since or "",
        "reason": reason,
        "days": round(days, 1),
        "commits": commits,
        "diff_paths": len(diff),
        "excluded_as_self_output": excluded,
        "pending": n,
        "by_top": _count_by_top(pending),
        "records": records,
        "records_total": records_total,
        "records_share": round(records_total / before, 4) if before else 0.0,
        "pending_before_record_exclusion": before,
        "per_day": round(n / days, 1) if days else 0.0,
        "before_per_day": round(before / days, 1) if days else 0.0,
        "gone_at_head_total": len(gone),
        "gone_at_head_by_top": _count_by_top(gone),
    }


def render(c: dict) -> str:
    """A few lines a reader can check against git. No prose about what to do with the numbers."""
    lines = [
        f"friction pile at HEAD {fp.short_sha(c['head'])}"
        + (f" since {fp.short_sha(c['since'])} ({c['days']} days, {c['commits']} commits)"
           if c["since"] else " (no marker: every tracked path is unreviewed)"),
        f"  diff paths:              {c['diff_paths']}",
        f"  excluded as pass output: {c['excluded_as_self_output']}",
        f"  pending (--check buys):  {c['pending']}"
        + (f"  ({c['per_day']}/day)" if c["days"] else ""),
    ]
    if c["by_top"]:
        lines.append("  by top-level directory:  "
                     + ", ".join(f"{t} {n}" for t, n in c["by_top"]))
    lines.append(f"  the five record directories: {c['records_total']} pending excluded "
                 f"({c['records_share'] * 100:.1f}% of the {c['pending_before_record_exclusion']} "
                 f"before that exclusion)")
    for prefix in RECORD_PREFIXES:
        r = c["records"][prefix]
        extra = f", {r['gone_at_head']} no longer at HEAD" if r["gone_at_head"] else ""
        lines.append(f"    {prefix:<26} {r['excluded']}{extra}")
    if c["gone_at_head_total"]:
        lines.append(f"  changed paths no longer at HEAD (deleted or trimmed since their change): "
                     f"{c['gone_at_head_total']} — "
                     + ", ".join(f"{t} {n}" for t, n in c["gone_at_head_by_top"]))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print the composition as JSON")
    ap.add_argument("--since", metavar="SHA", help="measure against this commit instead of the marker")
    ap.add_argument("--repo", default=str(REPO), help="the repository to measure (default: this one)")
    args = ap.parse_args(argv)
    c = composition(Path(args.repo), args.since)
    print(json.dumps(c, indent=2) if args.json else render(c))
    return 0


if __name__ == "__main__":
    sys.exit(main())

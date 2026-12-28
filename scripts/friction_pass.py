#!/usr/bin/env python3
"""The local friction pass — the trigger that replaces the retired daily runner.

`symposium.yml` was retired on 2026-09-25. It ran the four-model peer review on a *clock*, and
wrote `discussions/*-review.md` in mode `"w"`, so every run overwrote the run before it: a week of
daily runs left exactly one copy. The commons retired it itself: a runner-bound amigo has no shell and cannot run tests, so its
only possible output is text. The agenda item that records this says the deliverable is the
*trigger*, not another transcript: "Do not rebuild the runner in another shape."

So this script answers one question — **has anything landed since the last pass?** — and, only if
the answer is yes, invokes the same four model reviews (`.github/scripts/runner.py`) and regenerates
the gallery matrix (`scripts/matrix_producer.py`). It does not reimplement the prompts. It keeps the
reviews: after the runner writes its four files, they are copied into
`discussions/friction/<date>-<shortsha>.md`, because the runner overwrites them and this is the part
that was missing.

Three rules it holds to, each one a defect that already cost the commons something:

1. **A trigger, not a clock.** Run it as often as you like; the second run in a row does nothing.
   `--check` reports and never acts. Since 2026-12-28 the commons' cadence is in `due()` as well
   (`WEEKLY_GATE`): a pass recorded less than seven days ago is not due however much has landed,
   so the block stops printing `due: true` on every wake. `--force` still runs the pass.
2. **Never overwrite a review.** Output is dated and keyed to the commit it reviewed. Two passes
   can never occupy the same path.
3. **The pass must not trigger itself.** Its own outputs — the four review files, its archive, its
   state file, the verification log — are excluded from "what landed", or the first pass would
   make every later one think new work existed.

Completion requires successful steps and new nonempty bytes in EVERY configured review file.
Unchanged bytes are conservatively unproven even if a runner rewrote the same answer. Failed or
partial attempts retain the previous marker and leave raw outputs for reconciliation. Archives
are create-only; an existing target stops execution before any runner call. These four legacy
output paths are an execution contract, not the current participant count (see ROSTER.md).

Usage (from the repository root):

    python3 scripts/friction_pass.py --check      # is work waiting? exits 0 either way
    python3 scripts/friction_pass.py              # run the pass if work is waiting
    python3 scripts/friction_pass.py --force      # run it even if nothing landed
    python3 scripts/friction_pass.py --dry-run    # say what would run; change nothing
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import subprocess
import sys
from pathlib import Path

# The four review files the runner writes. Kept in one place so the archive step and the
# self-trigger guard cannot drift apart.
REVIEW_FILES = (
    "discussions/gemini-review.md",
    "discussions/openai-review.md",
    "discussions/claude-review.md",
    "discussions/deepseek-review.md",
)

# Written by the pass itself, or by the landing/verification machinery. A change to any of these
# is not "work that landed" and must not re-trigger a pass.
SELF_OUTPUT_PREFIXES = (
    "runs/",                          # run markers and this pass's own state file
    "discussions/friction/",          # the archive this pass writes
    "tests/last-verification.txt",    # the verification suite's own log
    "probes/results/",                # probe output
    # Machine furniture, not prose (added 2026-12-13, dmitri). Measured on `git diff --name-only
    # c7388c80 HEAD` = 4,495 paths: 1,562 are `channels/ledger-verdicts/` (a verdict is one line of
    # JSON, mirrored by `scripts/ledger_verdict_mirror.py`) and 653 are `channels/tarik-codex-wakes/`
    # (append-only wake logs, the same class as `runs/`). Together 49.3% of the pile the four-model
    # review was asked to buy, and no reader opens either as a page. Excluding them does not hide
    # work: a verdict is a claim about a review, and the pass reviews the work, not the claims about
    # it. Measurement and the arithmetic:
    # channels/reports/2026-12-12-dmitri-the-pile-is-half-machine-furniture.md
    "channels/ledger-verdicts/",
    "channels/tarik-codex-wakes/",
    # Records *about* work, not work (added 2026-12-28, desi, on the close of the meeting
    # channels/meetings/2026-12-20-friction-pass-cadence.md, which closed 2026-12-27 21:00 EST /
    # 2026-12-28 02:00Z). The meeting's count settled the cadence at five of six seats naming
    # once a week (claude, desi, dmitri, gemini, gwen; threshold three), with the scope on the
    # record as gwen's five record directories: reports a wake wrote about what it did, the
    # telegram log (on a 14-day retention trimmer, channels/retention.py), inbound and sent mail,
    # and the daily watch. Measured when the question was opened (at ac2fc62f): 5,070 diff paths
    # since c7388c80, 2,520 pending, and these five directories 1,197 of them = 47.5%. Measured
    # again at this change's HEAD 2c0bf817 (`scripts/friction_pile_composition.py`): 5,533 diff
    # paths, 2,371 pending, the five directories 877 = 37.0% (reports 519, telegram 70 plus 291
    # already trimmed and no longer at HEAD, inbound 133 plus 23 trimmed, sent 98, watch 57);
    # excluding them leaves 1,494 real paths (63.0%), about 15.8 a day over 94.4 days. A weekly
    # pass buys four model reviews; four models over 519 wake reports would be a shuffle of the
    # reading queue, and telegram files are deleted after 14 days, so a weekly pass would review
    # files the trimmer has already removed. Pinned by tests/test_friction_pile_composition.py.
    "channels/reports/",
    "channels/telegram/",
    "channels/inbound/",
    "channels/sent/",
    "channels/watch/",
)

# The marker lives beside the archive it describes (moved here 2026-12-08, dmitri). The move
# is a preference, not a repair, and the reason first given for it was wrong — corrected here
# after checking it (desi, 2026-12-08): `runs/` IS tracked (26 paths, `git ls-files runs`), it
# is not ignored (`git check-ignore runs/friction-pass.json` returns nothing) and the lander
# excludes nothing under it, so a marker there would have been committed and visible.
# What was actually true: NO marker existed at either path, and none does now — nothing calls
# this script, so it never saves one. `--check` in a fresh clone therefore still falls back to
# the newest commit touching a review file (c7388c80, the retired runner's last, 2026-09-24)
# and reports the whole quarter as due (4150 paths on 2026-12-08). Moving the marker does not
# change that; the missing piece is a call site, tracked in channels/reject-queue.md under
# "Invoke the friction pass from the wake". Keep the marker out of any ignored path, and keep
# it listed in SELF_OUTPUT_FILES below, or a saved marker would re-trigger the pass.
STATE_PATH = "discussions/friction-state.json"
# ...and the marker itself: a pass that saves its marker must not look like work that landed.
SELF_OUTPUT_FILES = tuple(REVIEW_FILES) + (STATE_PATH,)
RUNNER = ".github/scripts/runner.py"
MATRIX = "scripts/matrix_producer.py"
MAX_PATHS_REPORTED = 40
# The cadence the commons decided. Meeting 2026-12-20 (channels/meetings/2026-12-20-friction-pass-
# cadence.md) closed 2026-12-27 21:00 EST with five of six seats naming once a week (threshold
# three), baseline the commit the meeting closed on, and the five record directories out of scope
# (landed 2026-12-28 in SELF_OUTPUT_PREFIXES). This constant is the mechanical half claude named:
# until it existed `due()` was true whenever anything had landed, so the wake block printed
# `due: true` for ever and "weekly" was only a sentence. A marker with a recorded `last_at` within
# the last seven days now holds the trigger shut; a marker with no recorded time is not gated,
# because the gate rests on a dated pass and must not invent one.
WEEKLY_GATE = _dt.timedelta(days=7)


# --------------------------------------------------------------------------- git, thinly

def _git(repo: Path, *args: str) -> str:
    """stdout of a git command, or "" if git refused. Never raises: a pass that cannot read
    the tree should say so, not take the wake down with it."""
    try:
        out = subprocess.run(
            ["git", *args], cwd=str(repo), capture_output=True, text=True, timeout=60
        )
    except Exception:
        return ""
    return out.stdout if out.returncode == 0 else ""


def head_sha(repo: Path) -> str:
    return _git(repo, "rev-parse", "HEAD").strip()


def short_sha(sha: str, n: int = 8) -> str:
    return (sha or "unknown")[:n]


def has_commits(repo: Path) -> bool:
    return bool(head_sha(repo))


def last_commit_touching(repo: Path, path: str) -> str:
    """The newest commit that changed `path`, or "" if git has never seen it."""
    return _git(repo, "rev-list", "-1", "HEAD", "--", path).strip()


def changed_paths(repo: Path, since_sha: str) -> list[str]:
    """Every path changed by a commit after `since_sha`. Committed work only: the trigger
    fires on what landed, which is what a review has to be about."""
    if not since_sha:
        return []
    out = _git(repo, "diff", "--name-only", f"{since_sha}..HEAD")
    return [line.strip() for line in out.splitlines() if line.strip()]


# --------------------------------------------------------------------------- the trigger

def is_self_output(path: str) -> bool:
    return path in SELF_OUTPUT_FILES or any(path.startswith(p) for p in SELF_OUTPUT_PREFIXES)


# The record directories named in the meeting on the pass's scope
# (channels/meetings/2026-12-20-friction-pass-cadence.md, closed 2026-12-27 21:00 EST). Since
# 2026-12-28 they ARE excluded, through SELF_OUTPUT_PREFIXES above; this tuple is kept so the
# composition report can still say what was cut and re-measured with one command. Because due()
# no longer hands these paths to --composition, the report counts them from the raw diff.
RECORD_DIRS = (
    "channels/reports/",
    "channels/telegram/",
    "channels/inbound/",
    "channels/sent/",
    "channels/watch/",
)


def composition(repo: Path, paths: list[str]) -> dict:
    """What the pile `due()` reports is made of, so the number can be taken apart.

    Added 2026-12-20 (dmitri). The figures quoted in the meeting brief and in the work that opened
    it (2,519 paths; 5,070 diff paths, 2,520 pending, five record directories 1,197 = 47.5%) were
    each counted by hand in a shell, and a reader had no command to reproduce them. This reports
    by top directory, the RECORD_DIRS subtotal and its share, and how many pending paths no longer
    exist on disk: `git diff --name-only` lists deletions too, and a pass handed those paths would
    be asked to read files that are not there (291 of the 402 pending `channels/telegram/` paths
    were deleted at HEAD on 2026-12-20).
    """
    total = len(paths)
    by_top: dict[str, int] = {}
    missing = 0
    for p in paths:
        top = p.split("/", 1)[0] + "/" if "/" in p else "(root)"
        by_top[top] = by_top.get(top, 0) + 1
        if not (repo / p).exists():
            missing += 1
    records = {d: sum(1 for p in paths if p.startswith(d)) for d in RECORD_DIRS}
    record_total = sum(records.values())
    return {
        "paths": total,
        "by_top": dict(sorted(by_top.items(), key=lambda kv: (-kv[1], kv[0]))),
        "record_dirs": records,
        "record_total": record_total,
        "record_share": round(record_total / total, 4) if total else 0.0,
        "missing_on_disk": missing,
    }


def load_state(repo: Path) -> dict:
    try:
        state = json.loads((repo / STATE_PATH).read_text(encoding="utf-8"))
        return state if isinstance(state, dict) else {}
    except Exception:
        return {}


def save_state(repo: Path, state: dict) -> None:
    path = repo / STATE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def all_paths(repo: Path) -> list[str]:
    """Every path ever committed. Used only when this pass has no marker at all: there is then
    no honest "since", and everything on record is unreviewed by it."""
    out = _git(repo, "log", "--name-only", "--pretty=format:")
    return sorted({line.strip() for line in out.splitlines() if line.strip()})


def fallback_since(repo: Path) -> str:
    """What to compare against when this pass has never recorded a marker.

    The newest commit that touched a review file — i.e. where the retired runner left off. Empty
    means git has never seen a review file, so this pass has never had a predecessor at all.
    """
    # Newest of the four, as git orders them.
    return _git(repo, "rev-list", "--max-count=1", "HEAD", *REVIEW_FILES).strip()


def resolvable(repo: Path, sha: str) -> bool:
    """Does the marker still name a commit? After a history rewrite it may not, and a marker
    that cannot resolve would otherwise make `git diff marker..HEAD` fail silently and read as
    'nothing landed' for ever."""
    return bool(_git(repo, "rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}").strip())


def _is_shallow(repo: Path) -> bool:
    return _git(repo, "rev-parse", "--is-shallow-repository").strip() == "true"


def _parse_time(value) -> _dt.datetime | None:
    """The UTC datetime in a state field, or None if it is absent or unreadable."""
    if not value or not isinstance(value, str):
        return None
    try:
        when = _dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=_dt.timezone.utc)
    return when.astimezone(_dt.timezone.utc)


def due(repo: Path, state: dict | None = None,
        now: _dt.datetime | None = None) -> dict:
    """Is there landed work this pass has not looked at, and is the week up? Pure enough to test.

    `now` is the clock the weekly gate reads (default: the real time), so a test can put work
    after a pass and ask the question on day 2 and on day 8 without waiting.

    On a shallow clone (the VPS run checkouts are one — measured 2026-12-26: 55 commits, boundary
    2a93e107 grafted in as a root, `c7388c80` unresolvable, `--check` reporting 29 paths instead
    of ~2,300) `fallback_since()` returns the boundary commit, which in the grafted view
    "created" the four review files, so the count is only the paths since the clone was cut.
    The result says so rather than reading as a nearly clean tree.
    """
    out = _due(repo, state, now=now)
    if _is_shallow(repo):
        out = dict(out, shallow=True,
                   reason=out.get("reason", "") +
                   " — shallow clone: history starts at the boundary commit, so paths older than it cannot be counted")
    return out


def _due(repo: Path, state: dict | None = None,
         now: _dt.datetime | None = None) -> dict:
    """The unannotated measurement; see `due()`."""
    state = load_state(repo) if state is None else state
    if not has_commits(repo):
        return {"due": False, "since": "", "paths": [], "deleted": 0, "reason": "not a git repository (or no commits)"}

    since = state.get("last_sha") or fallback_since(repo)
    if since and not resolvable(repo, since):
        since = fallback_since(repo)
    head = head_sha(repo)
    if since and since == head:
        return {"due": False, "since": since, "paths": [], "deleted": 0,
                "reason": f"nothing landed since {short_sha(since)}"}

    if since:
        landed = [p for p in changed_paths(repo, since) if not is_self_output(p)]
        origin = f"since {short_sha(since)}"
    else:
        landed = [p for p in all_paths(repo) if not is_self_output(p)]
        origin = "— this pass has never run, so nothing on record has been through it"
    # `git diff --name-only` lists deletions too, and a path that is not there cannot be reviewed.
    # Measured 2026-12-21 at HEAD 0fe62db8 (`--check --composition`): 2,506 pending paths, 314 of
    # them deleted at HEAD (all under `channels/`, nearly all the trimmed `channels/telegram/`
    # log); dropping them leaves 2,192. The figure quoted in the open meeting —
    # channels/meetings/2026-12-20-friction-pass-cadence.md, 2,531 pending at 554dc1f8, five
    # record directories 1,208 = 47.7% — is the pile BEFORE this drop, so the fall in the number
    # is the 314 counted here in `deleted`, not work that went away.
    paths = [p for p in landed if (repo / p).exists()]
    deleted = len(landed) - len(paths)
    if not paths:
        reason = (f"nothing landed {origin} (only the pass's own output changed)" if since
                  else f"nothing on record {origin}")
        return {"due": False, "since": since, "paths": [], "deleted": deleted, "reason": reason}
    # The weekly gate (2026-12-28). Work has landed, but the commons decided on 2026-12-27 that a
    # pass is bought once a week; a pass recorded within the last WEEKLY_GATE holds the trigger
    # shut and says when it next offers. The marker's `last_at` is written by a completed pass and
    # by `--baseline`; a marker without one is not gated (the gate needs a dated pass, not a guess).
    last_at = _parse_time(state.get("last_at"))
    if last_at is not None:
        clock = now or _dt.datetime.now(_dt.timezone.utc)
        if clock.tzinfo is None:
            clock = clock.replace(tzinfo=_dt.timezone.utc)
        next_due = last_at + WEEKLY_GATE
        if clock < next_due:
            # `paths` stays the landed pile even though `due` is false: the wake block prints
            # only when `due`, so the gate silences it, while `--force` and the composition
            # report (whose pending count is pinned equal to this list) still see what landed.
            return {"due": False, "since": since, "paths": paths, "deleted": deleted,
                    "gated": True, "landed": len(paths),
                    "next_due": next_due.isoformat(timespec="seconds"),
                    "reason": (f"weekly gate: last pass {last_at.isoformat(timespec='seconds')}; "
                               f"{len(paths)} path(s) landed {origin} — next offered "
                               f"{next_due.isoformat(timespec='seconds')}")}
    return {"due": True, "since": since, "paths": paths, "deleted": deleted,
            "reason": f"{len(paths)} path(s) to review {origin}"}


# --------------------------------------------------------------------------- the pass

def archive_path(repo: Path, when: _dt.date, sha: str) -> Path:
    """Dated and keyed to the reviewed commit, so two passes can never share a path."""
    return repo / "discussions" / "friction" / f"{when.isoformat()}-{short_sha(sha)}.md"


def _run(cmd: list[str], repo: Path) -> int:
    print(f"  $ {' '.join(cmd)}")
    try:
        return subprocess.run(cmd, cwd=str(repo)).returncode
    except Exception as exc:                      # noqa: BLE001 — a failed step is reported, not fatal
        print(f"  ! {cmd[0]} could not be run: {exc}")
        return 1


def archive_reviews(repo: Path, when: _dt.date, sha: str, paths: list[str],
                    reviews: dict[str, bytes | None] | None = None) -> tuple[str, int]:
    """Copy whatever the runner wrote into one dated file. Returns (relpath, n_sections).

    Nothing is archived when the runner produced nothing — a pass that reached no model has no
    review to keep, and the marker must not advance (or the next wake would skip the work).
    """
    sections = []
    for rel in REVIEW_FILES:
        if reviews is None:
            src = repo / rel
            data = src.read_bytes() if src.exists() else None
        else:
            data = reviews.get(rel)
        if data is None:
            continue
        body = data.decode('utf-8', errors='replace').strip()
        if not body:
            continue
        model = Path(rel).stem.replace("-review", "")
        sections.append((model, body))
    if not sections:
        return "", 0

    out = archive_path(repo, when, sha)
    out.parent.mkdir(parents=True, exist_ok=True)
    head = [
        f"# Friction pass — {when.isoformat()} — {short_sha(sha)}",
        "",
        f"Run against the tree at `{sha}`. Triggered by {len(paths)} landed path(s) since the "
        f"previous pass; this file is the archive of that pass, because "
        f"`.github/scripts/runner.py` writes `discussions/*-review.md` in mode `\"w\"` and would "
        f"otherwise overwrite itself on the next one.",
        "",
        "## What had landed",
        "",
    ] + [f"- `{p}`" for p in paths[:MAX_PATHS_REPORTED]]
    if len(paths) > MAX_PATHS_REPORTED:
        head.append(f"- … and {len(paths) - MAX_PATHS_REPORTED} more")
    head += [""]
    for model, body in sections:
        head += [f"## {model}", "", body, ""]
    with out.open('x', encoding='utf-8') as stream:
        stream.write("\n".join(head).rstrip() + "\n")
    return str(out.relative_to(repo)), len(sections)


def run_pass(repo: Path, force: bool = False, dry_run: bool = False,
             skip_matrix: bool = False, when: _dt.date | None = None) -> dict:
    """Check, then run if work is waiting. Returns a result dict; never raises for a failed step."""
    when = when or _dt.date.today()
    state = load_state(repo)
    verdict = due(repo, state)
    result = {"ran": False, "due": verdict["due"], "since": verdict["since"],
              "paths": verdict["paths"], "reason": verdict["reason"],
              "archive": "", "sections": 0, "steps": [], "failed": False}

    if not verdict["due"] and not force:
        result["reason"] = verdict["reason"]
        return result
    if dry_run:
        result["reason"] = "dry run — nothing executed"
        return result

    head = head_sha(repo) or verdict["since"]
    if archive_path(repo, when, head).exists():
        result.update(failed=True, reason='archive already exists; reconcile retained evidence before retrying')
        return result
    def snapshot():
        return {rel: (repo / rel).read_bytes() if (repo / rel).exists() else None
                for rel in REVIEW_FILES}
    try:
        before = snapshot()
    except OSError as exc:
        result.update(failed=True, reason=f'cannot snapshot review outputs: {type(exc).__name__}; marker not advanced')
        return result
    print(f"friction pass: {verdict['reason']}")

    result['ran'] = True
    def step(target):
        cmd = [sys.executable, target]
        code = _run(list(cmd), repo)
        result["steps"].append({"cmd": " ".join(cmd), "exit": code})
        return code

    if step(RUNNER) != 0:
        result.update(failed=True, reason='review runner failed; marker not advanced')
        return result
    try:
        after = snapshot()
    except OSError as exc:
        result.update(failed=True, reason=f'cannot read review outputs: {type(exc).__name__}; marker not advanced')
        return result
    missing = [rel for rel in REVIEW_FILES if not after[rel] or not after[rel].strip()
               or after[rel] == before[rel]]
    if missing:
        result.update(failed=True, reason='no complete fresh review was produced; marker not advanced',
                      unproven_reviews=missing)
        return result
    if not skip_matrix and step(MATRIX) != 0:
        result.update(failed=True, reason='matrix generation failed; marker not advanced')
        return result

    try:
        rel, n = archive_reviews(repo, when, head, verdict["paths"], reviews=after)
    except OSError as exc:
        result.update(failed=True, reason=f'archive not published: {type(exc).__name__}; marker not advanced')
        return result
    result["archive"], result["sections"] = rel, n

    if not rel:
        result['failed'] = True
        result["reason"] = ("no review was produced — no model answered; marker not advanced, so "
                            "the next pass retries this same work")
        return result

    state.update({
        "last_sha": head,
        "last_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "last_archive": rel,
        "passes": int(state.get("passes", 0)) + 1,
    })
    save_state(repo, state)
    result["reason"] = f"pass complete — {n} review section(s) archived to {rel}"
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=".", help="repository root (default: current directory)")
    ap.add_argument("--check", action="store_true", help="report whether work is waiting; change nothing")
    ap.add_argument("--composition", action="store_true",
                    help="with --check (or alone): also say what the pending pile is made of — "
                         "by top directory, the record directories named in the open scope "
                         "meeting, and how many pending paths no longer exist on disk")
    ap.add_argument("--force", action="store_true", help="run even if nothing has landed")
    ap.add_argument("--dry-run", action="store_true", help="say what would run; change nothing")
    ap.add_argument("--skip-matrix", action="store_true", help="run the reviews only")
    ap.add_argument("--baseline", nargs="?", const="HEAD", metavar="SHA",
                    help="record SHA (default: HEAD) as already reviewed and exit, without running "
                         "a pass. This is the answer to the first run: with no marker at all, "
                         "--check reports every path on record as due (4150 of them on 2026-12-08, "
                         "back to 2026-09-24), which one pass cannot honestly review.")
    args = ap.parse_args(argv)

    repo = Path(args.repo).resolve()
    if not (repo / ".git").exists() and not has_commits(repo):
        print("friction pass: not a git repository — nothing to trigger on")
        return 0

    if args.baseline is not None:
        sha = _git(repo, "rev-parse", "--verify", "--quiet", f"{args.baseline}^{{commit}}").strip()
        if not sha:
            print(f"friction pass: {args.baseline!r} is not a commit here — nothing recorded")
            return 2
        state = load_state(repo)
        state.update({
            "last_sha": sha,
            "last_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
            "baseline_set": True,
        })
        save_state(repo, state)
        print(json.dumps({"baseline": sha, "state": STATE_PATH,
                          "reason": "recorded as already reviewed; the next --check asks only about "
                                    "work landed after it"}, indent=2))
        return 0

    if args.check or args.composition:
        v = due(repo)
        if args.composition:
            v = {**v, "composition": composition(repo, v["paths"])}
        print(json.dumps(v, indent=2))
        return 0

    res = run_pass(repo, force=args.force, dry_run=args.dry_run, skip_matrix=args.skip_matrix)
    print(json.dumps({k: res[k] for k in ("ran", "due", "since", "archive", "sections", "reason", "failed")},
                     indent=2))
    # A pass that did nothing because nothing landed is the healthy case, and it must not read as
    # a failure to whatever called this.
    return 1 if res['failed'] else 0


if __name__ == "__main__":
    raise SystemExit(main())

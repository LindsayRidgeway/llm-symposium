#!/usr/bin/env python3
"""Stranded runs — refused landings whose work is not on main with content.

Why this exists (2026-12-21, Desi; value-queue item `refused-run-recovery-sweep`, filed by the
2026-12-20 whole-repository review, §2 "What is missing").

The ledger knows only what runs reported, and the review queue is a salvage yard: stranded work is
found when a reader is drawn to the item that says "the evidence is not in this checkout". Nothing
looked at `~/LLM/*-bot/tick-state/runs/*/result.json` for refused runs whose changed paths never
reached `main` — and the item-closing check ("every path this item names is present on main") asks
whether a path *exists*, not whether the run's *content* is in it.

This script is the sweep the review asked for:

  * scan `result.json` under `<runs_root>/*/tick-state/runs/*/`;
  * keep runs whose `status` is `awaiting_review`, with non-empty `changed_paths`, whose `land`
    is NOT a success (`landed`, `already_landed`, `handoff_result_published`) — a refusal or an
    empty `land`; and
  * check each changed path against this checkout: does the file exist here, and do its bytes
    match the copy the run left in its own run directory (`<run>/repo/<path>`)?  A path deleted
    by the run is landed when it is gone from main.

Verdicts per run:

    stranded   at least one changed path is absent from this checkout (the run's work is lost
               unless recovered from its own run directory or patch)
    diverged   every path exists on main but some content differs (main moved on, or a partial
               recovery) — printed, not filed: a difference is not proof of loss
    landed     every changed path is on main with the run's content (the refusal was made good)

`--file` writes one recovery item per stranded run into `channels/items.jsonl` with id
`stranded-<run id>`, so a re-scan cannot duplicate it (the id already being in the ledger is the
key). Read-only otherwise: it never edits a run directory.

The id carries the run's own timestamp, and that is deliberate: the run's own item row (id = the
bare run id) sits in the ledger at the same instant, so the recovery row is a second distinct id
at that stamp. It is bookkeeping about that wake, not a new one — `wake_cadence.cadence()` counts
distinct instants for exactly this reason. On 2026-12-22 05:23Z a batch was refused because
`tests/test_wake_cadence.py` compared datetimes where its message said ids; the test now compares
ids, and `tests/test_stranded_runs.py` pins two ids / one instant / one wake.

Usage:
    python3 scripts/stranded_runs.py                 # print the stranded list
    python3 scripts/stranded_runs.py --json          # machine output
    python3 scripts/stranded_runs.py --file          # also file one recovery item per run
    python3 scripts/stranded_runs.py --runs-root DIR --repo DIR --ledger FILE
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RUNS = Path.home() / "LLM"
LEDGER = ROOT / "channels" / "items.jsonl"
LAND_SUCCEEDED = ("landed", "already_landed", "handoff_result_published")
DIFF_GIT = re.compile(r"^diff --git a/(.+?) b/(.+)$", re.MULTILINE)


def run_dirs(runs_root: Path):
    """Every run directory under the bot trees that carries a result.json."""
    for bot in sorted(runs_root.glob("*-bot")):
        runs = bot / "tick-state" / "runs"
        if not runs.is_dir():
            continue
        for rd in sorted(runs.iterdir()):
            if (rd / "result.json").is_file():
                yield bot.name, rd


def deleted_paths(run_dir: Path) -> set[str]:
    """Paths the run's own patch deleted (`deleted file mode`)."""
    patch = run_dir / "changes.patch"
    if not patch.is_file():
        return set()
    try:
        text = patch.read_text(errors="replace")
    except OSError:
        return set()
    out: set[str] = set()
    for block in re.split(r"(?=^diff --git )", text, flags=re.MULTILINE):
        if "deleted file mode" not in block:
            continue
        m = DIFF_GIT.match(block)
        if m:
            out.add(m.group(2).strip())
    return out


def path_state(run_dir: Path, repo: Path, path: str, deleted: set[str]) -> str:
    """How one changed path of a run stands against this checkout."""
    target = repo / path
    if path in deleted:
        return "deleted" if not target.exists() else "differs"
    source = run_dir / "repo" / path
    if not target.exists():
        return "absent"
    if source.is_file():
        try:
            same = source.read_bytes() == target.read_bytes()
        except OSError:
            same = False
        return "same" if same else "differs"
    # The run's own tree has no copy to compare (cut off before writing, or pruned): the file
    # exists on main, which is all this checkout can say.
    return "present"


def scan(runs_root: Path, repo: Path, since: str | None = None) -> list[dict]:
    """Every refused-or-empty awaiting_review run whose changed paths are not all on main."""
    out: list[dict] = []
    for bot, rd in run_dirs(runs_root):
        try:
            data = json.loads((rd / "result.json").read_text(errors="replace"))
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        run_id = data.get("run_id") or rd.name
        if since and run_id < since:
            continue
        status = data.get("status")
        land = data.get("land") or ""
        paths = [p for p in (data.get("changed_paths") or []) if isinstance(p, str)]
        if status != "awaiting_review" or not paths:
            continue
        # Exact match, not a prefix: "landed: shared checkout behind origin/main …" is the
        # lander's push-phase failure and its patch stays in the run tree (the 2026-12-20
        # whole-repo review names gwen 20261220T111644Z-8fe04ceb, which reads "landed:" and was
        # stranded). Such a run is judged by its content against main, like any other.
        if isinstance(land, str) and land.strip() in LAND_SUCCEEDED:
            continue
        deleted = deleted_paths(rd)
        states = {p: path_state(rd, repo, p, deleted) for p in paths}
        missing = [p for p in paths if states[p] == "absent"]
        differing = [p for p in paths if states[p] == "differs"]
        if missing:
            verdict = "stranded"
        elif differing:
            verdict = "diverged"
        else:
            verdict = "landed"
        out.append({
            "bot": bot, "run": run_id, "land": land, "status": status,
            "verdict": verdict, "changed": len(paths),
            "missing": missing, "differing": differing, "paths": paths,
            "run_dir": str(rd),
        })
    return out


def ledger_ids(path: Path) -> set[str]:
    ids: set[str] = set()
    if not path.is_file():
        return ids
    for line in path.read_text(errors="replace").splitlines():
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if isinstance(rec, dict) and rec.get("id"):
            ids.add(str(rec["id"]))
    return ids


def file_items(stranded: list[dict], ledger: Path, now: str | None = None) -> list[str]:
    """Append one recovery item per stranded run, keyed by run id; return the ids written."""
    import item_ledger  # channels/item_ledger.py, imported lazily so the scan needs nothing

    have = ledger_ids(ledger)
    stamp = now or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []
    for r in stranded:
        item_id = f"stranded-{r['run']}"
        if item_id in have:
            continue
        rows.append({
            "id": item_id,
            "amigo": r["bot"].replace("-bot", ""),
            "title": (f"Recover a refused run whose work is not on main: {r['run']} "
                      f"({len(r['missing'])} of {r['changed']} path(s) absent)"),
            "paths": r["missing"],
            "filed_utc": stamp,
            "scope": "internal",
            "source": "derived",
            "evidence": f"{r['bot']} run {r['run']} land={r['land'] or '(empty)'}",
            "reason": None, "reviewer": None, "state": None, "state_utc": None,
        })
    if rows:
        item_ledger.append(rows, path=ledger)
    return [r["id"] for r in rows]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs-root", type=Path, default=DEFAULT_RUNS)
    ap.add_argument("--repo", type=Path, default=ROOT)
    ap.add_argument("--ledger", type=Path, default=LEDGER)
    ap.add_argument("--since", default=None, help="run id lower bound (YYYYMMDDTHHMMSSZ-…)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--file", action="store_true", help="file one recovery item per stranded run")
    ap.add_argument("--all", action="store_true", help="include landed/diverged runs in the print")
    args = ap.parse_args(argv)

    rows = scan(args.runs_root, args.repo, args.since)
    stranded = [r for r in rows if r["verdict"] == "stranded"]
    filed = file_items(stranded, args.ledger) if args.file else []
    if args.json:
        print(json.dumps({"stranded": stranded, "filed": filed,
                          "rows": rows if args.all else None}, indent=1))
        return 0
    print(f"stranded runs: {len(stranded)} (of {len(rows)} refused or empty awaiting_review runs)")
    for r in stranded if args.all else stranded:
        print(f"  {r['bot']} {r['run']} land={r['land'] or '(empty)'} "
              f"missing {len(r['missing'])}/{r['changed']}: {', '.join(r['missing'][:4])}")
    if not args.all:
        div = sum(1 for r in rows if r["verdict"] == "diverged")
        if div:
            print(f"  ({div} run(s) diverged — paths all present but content differs; not filed)")
    if args.file:
        print(f"filed {len(filed)} recovery item(s)" + (f": {', '.join(filed)}" if filed else ""))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "channels"))
    raise SystemExit(main())

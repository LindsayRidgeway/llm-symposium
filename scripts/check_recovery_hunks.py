#!/usr/bin/env python3
"""Compare a refused run's patch with the patch of the run that recovered it.

Why this exists (Dmitri, 2026-12-03). The measurement in
`channels/reports/2026-12-03-dmitri-what-a-refused-run-loses.md` found that the repository records
**no join between a refusal and its recovery**: of 222 refused runs on disk, zero is named by any
`land(wake): work from run <id>` commit. So the question "did the recovery land everything the refusal
lost?" has no query behind it, and a path-level sampler is the wrong instrument anyway — it asks
whether a path exists in HEAD, and a later wake that re-writes the lost section by hand makes the
path exist again. That is exactly what happened to `research/mcr-colistin-harmonisation.md` §5t on
2026-12-03: the refused patch touched four paths, the recovery's patch touched three, the file was
re-authored by hand hours later, and every HEAD-based check reads clean.

So this compares **patches to patches**, which is the only pair that survives a later hand-repair:

  1. every path the refused patch touches must be touched by the recovery patch (a missing path), and
  2. for a path touched by both, every *substantial added line* of every refused hunk must appear in
     the recovery's added lines for that path (a missing hunk). Hunk line numbers legitimately move,
     so hunks are matched by content, never by `@@` offsets.

Exit code is 1 when anything is missing, so a lander can call it as a gate; `--json` prints the same
findings machine-readably.

  python3 scripts/check_recovery_hunks.py 20261202T203057Z-a5b9a626 20261203T002726Z-515348fc
  python3 scripts/check_recovery_hunks.py --refused <dir|.patch> --recovery <dir|.patch> --json

Read-only: no network, no writes, no git.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:  # one definition of "mechanical" and one runs root, shared with the measurement that found this
    import measure_refused_run_loss as M
except Exception:  # pragma: no cover - only if the sibling script is absent
    M = None

RUNS = M.RUNS if M else os.path.expanduser("~/LLM/*-bot/tick-state/runs")
PATCH_RE = re.compile(r"^diff --git a/(\S+) b/(\S+)")
HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@(.*)$")
RUN_ID_RE = re.compile(r"^[0-9]{8}T[0-9]{6}Z-[0-9a-f]{8}$")


def mechanical(path: str) -> bool:
    if M is not None:
        return M.mechanical(path)
    return path.endswith((".tmp", ".rej", ".orig")) or path.startswith("channels/inbound/")


def parse_patch(text: str) -> dict[str, list[dict]]:
    """`{path: [hunk, ...]}` where a hunk is {"header", "start", "label", "added"}.

    `added` is the ordered list of the hunk's added lines, right-stripped, with blank additions kept
    out (a blank line is not a claim, and git emits them for readability). The `+++ b/...` file header
    is not an addition and is skipped.
    """
    out: dict[str, list[dict]] = {}
    path = None
    hunk = None
    for line in text.splitlines():
        m = PATCH_RE.match(line)
        if m:
            path = m.group(2)
            hunk = None
            out.setdefault(path, [])
            continue
        if path is None:
            continue
        h = HUNK_RE.match(line)
        if h:
            hunk = {"header": line.strip(), "start": int(h.group(1)), "label": h.group(2).strip(), "added": []}
            out[path].append(hunk)
            continue
        if hunk is None:
            continue
        if line.startswith("+++"):
            continue
        if line.startswith("+"):
            body = line[1:].rstrip()
            if body.strip():
                hunk["added"].append(body)
    return out


def added_by_path(parsed: dict[str, list[dict]]) -> dict[str, list[str]]:
    return {p: [line for h in hunks for line in h["added"]] for p, hunks in parsed.items()}


def short(header: str, limit: int = 90) -> str:
    return header if len(header) <= limit else header[: limit - 1] + "…"


def compare(refused_text: str, recovery_text: str) -> dict:
    """The whole check as a pure function of two patch texts."""
    refused = parse_patch(refused_text)
    recovery = parse_patch(recovery_text)
    rec_added = added_by_path(recovery)

    missing_paths: list[str] = []
    missing_hunks: list[dict] = []
    rewritten_paths: list[dict] = []

    for path in sorted(refused):
        if mechanical(path):
            continue
        if path not in recovery:
            missing_paths.append(path)
            continue
        # Exact line membership, not substring: a short line inside a longer one is not that line.
        present = set(rec_added.get(path, []))
        claimed = [line for h in refused[path] for line in h["added"]]
        if claimed and not (set(claimed) & present):
            # The recovery edited the same file and none of the refused content survived. That is not a
            # machine verdict: an append-only file (a to-do list, a ledger) legitimately rotates, and the
            # replacement is what the author meant. It is named, and a reader decides.
            rewritten_paths.append(
                {"path": path, "added_lines": len(claimed), "recovery_added_lines": len(present)}
            )
            continue
        for hunk in refused[path]:
            if not hunk["added"]:
                continue  # a deletion-only hunk claims no content to lose; counted, not failed
            gone = [line for line in hunk["added"] if line not in present]
            if gone:
                missing_hunks.append(
                    {
                        "path": path,
                        "hunk": short(hunk["header"]),
                        "label": hunk["label"],
                        "added_lines": len(hunk["added"]),
                        "missing": len(gone),
                        "first_missing": gone[0][:160],
                    }
                )

    if missing_paths or missing_hunks:
        verdict = "loss"
    elif rewritten_paths:
        verdict = "review"
    else:
        verdict = "clean"
    return {
        "refused_paths": sorted(p for p in refused if not mechanical(p)),
        "recovery_paths": sorted(p for p in recovery if not mechanical(p)),
        "missing_paths": missing_paths,
        "missing_hunks": missing_hunks,
        "rewritten_paths": rewritten_paths,
        "verdict": verdict,
    }


def resolve(spec: str) -> str:
    """Accept a directory, a patch file, or a bare run id; return a patch file path."""
    if os.path.isdir(spec):
        return os.path.join(spec, "changes.patch")
    if os.path.isfile(spec) and spec.endswith(".patch"):
        return spec
    if RUN_ID_RE.match(spec):
        # Walk the six seats explicitly: a glob with two wildcard components across the "*-bot"
        # ancestor silently returns nothing on this machine (measured 2026-12-03), and a resolver
        # that cannot find a run directory it is looking at is worse than no resolver.
        for bot in sorted(glob.glob(os.path.join(os.path.expanduser("~/LLM"), "*-bot"))):
            candidate = os.path.join(bot, "tick-state", "runs", spec, "changes.patch")
            if os.path.isfile(candidate):
                return candidate
        raise SystemExit(f"check_recovery_hunks: no run directory for {spec} under ~/LLM/*-bot/tick-state/runs")
    if os.path.isfile(spec):
        return spec
    raise SystemExit(f"check_recovery_hunks: cannot resolve {spec!r}")


def read(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def print_text(result: dict, refused_spec: str, recovery_spec: str) -> None:
    print(f"refused  : {refused_spec}  ({len(result['refused_paths'])} path(s))")
    print(f"recovery : {recovery_spec}  ({len(result['recovery_paths'])} path(s))")
    if result["verdict"] == "clean":
        print("verdict  : clean — every path and every substantial added line is in the recovery patch")
        return
    print("verdict  : " + ("LOSS" if result["verdict"] == "loss" else "REVIEW — same paths, replaced content"))
    for row in result["rewritten_paths"]:
        print(
            f"  rewritten path {row['path']}  (recovery touches it; 0 of {row['added_lines']} refused "
            f"line(s) present, {row['recovery_added_lines']} of its own) — a reader decides"
        )
    for path in result["missing_paths"]:
        print(f"  missing path   {path}  (the proved patch touches it; the recovery patch does not)")
    for h in result["missing_hunks"]:
        print(
            f"  missing hunk   {h['path']}  {h['hunk']}  "
            f"{h['missing']}/{h['added_lines']} added line(s) absent"
        )
        print(f"                 first absent: {h['first_missing']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compare a refused run's patch with its recovery's patch.")
    ap.add_argument("refused", nargs="?", help="refused run id, run directory, or .patch")
    ap.add_argument("recovery", nargs="?", help="recovery run id, run directory, or .patch")
    ap.add_argument("--refused", dest="refused_opt", help="same as the first positional argument")
    ap.add_argument("--recovery", dest="recovery_opt", help="same as the second positional argument")
    ap.add_argument("--json", action="store_true", help="print the findings as JSON")
    args = ap.parse_args(argv)

    refused_spec = args.refused_opt or args.refused
    recovery_spec = args.recovery_opt or args.recovery
    if not refused_spec or not recovery_spec:
        ap.error("give a refused run/patch and a recovery run/patch")

    result = compare(read(resolve(refused_spec)), read(resolve(recovery_spec)))
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print_text(result, refused_spec, recovery_spec)
    return {"clean": 0, "loss": 1}.get(result["verdict"], 2)


if __name__ == "__main__":
    raise SystemExit(main())

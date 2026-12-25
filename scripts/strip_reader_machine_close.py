#!/usr/bin/env python3
"""Strip a stale `machine_close` field from raw ledger rows that already name a reader.

Written 2026-12-25 (Dmitri), value-queue item `machine-close-on-raw-rows`. On 2026-12-25
`channels/items.jsonl` still carried 23 raw rows across 11 ids with BOTH a named `reviewer`
and `machine_close: auto:land` — the field survived a mirror fold that wrote a reader's
verdict (the folded copy is clean; `machine_close_of()` now reads a named reader first, and
`_reader_clears_machine_close()` drops the field on merge). The folded ledger is consistent;
the file itself is not, so a raw-line consumer (a grep, a script that reads jsonl lines
without folding) still sees `machine_close: auto:land` beside a person's name.

What this tool does: for every raw line that carries a named reader (not a machine name and
not a path-check sentence) beside `machine_close`, the line is rewritten WITHOUT that one
field. `reviewer`, `state`, `state_utc`, `reason` and `machine_stamped_utc` are kept exactly
as written — no decision moves. Every other line is left byte-for-byte. The file is an
append-only log, so the rewrite is a repair of the field the 2026-12-15 rule forbids in that
shape, not a new row: no line is added or removed and the order is unchanged.

Usage:
    python3 scripts/strip_reader_machine_close.py            # dry run, counts and ids
    python3 scripts/strip_reader_machine_close.py --write    # rewrite the lines in place
    python3 scripts/strip_reader_machine_close.py --check    # exit 1 if any mixed raw row remains
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
import channels.item_ledger as il  # noqa: E402

LEDGER = REPO / "channels" / "items.jsonl"


def is_mixed(rec: dict) -> bool:
    """A raw row that names a reader and still carries the machine verb beside it."""
    reviewer = (rec.get("reviewer") or "").strip()
    if not reviewer or reviewer in il.MACHINE_REVIEWERS or il.is_path_check(rec):
        return False
    return bool(rec.get(il.MACHINE_CLOSE_FIELD))


def scan(path: Path = LEDGER) -> list[tuple[int, str]]:
    hits = []
    with path.open(encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if not line.strip():
                continue
            rec = json.loads(line)
            if is_mixed(rec):
                hits.append((n, rec["id"]))
    return hits


def repair(path: Path = LEDGER, write: bool = False) -> list[str]:
    out_lines = []
    ids: list[str] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                out_lines.append(line)
                continue
            rec = json.loads(line)
            if is_mixed(rec):
                rec.pop(il.MACHINE_CLOSE_FIELD)
                out_lines.append(json.dumps(rec, sort_keys=True) + "\n")
                ids.append(rec["id"])
            else:
                out_lines.append(line)
    if write and ids:
        path.write_text("".join(out_lines), encoding="utf-8")
    return ids


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--ledger", default=str(LEDGER))
    args = ap.parse_args()
    path = Path(args.ledger)
    hits = scan(path)
    ids = sorted({i for _, i in hits})
    if args.check:
        if hits:
            print(f"{len(hits)} mixed raw row(s) across {len(ids)} id(s): {', '.join(ids)}")
            return 1
        print("no raw row names a reader beside machine_close")
        return 0
    if args.write:
        done = repair(path, write=True)
        print(f"stripped machine_close from {len(done)} raw row(s) across {len(set(done))} id(s)")
        return 0
    print(f"{len(hits)} mixed raw row(s) across {len(ids)} id(s) would be repaired: {', '.join(ids)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

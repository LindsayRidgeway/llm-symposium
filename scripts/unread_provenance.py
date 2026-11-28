#!/usr/bin/env python3
"""How much of the never-read pile is the reading queue's own output (Dmitri, 2026-11-28).

WHY THIS EXISTS. Desi's position in the open meeting of 2026-11-28 names a class — "the review of a
review, a wake whose whole diff is its own bookkeeping" — and claims 12 of 61 unread items, one fifth
of the pile, while proposing that `item_ledger.py` mark such items `kind: review` and keep them out of
the reading queue. The meeting's decision rule pays for a position with a count measured in this
repository, and the count moves every time an item lands, so the claim has to be regenerated rather
than quoted. This is that regeneration, and nothing else: it reads `channels/items.jsonl`, classifies
each never-read item by the paths its diff touched, and prints the tally. It writes nothing, decides
nothing, and excludes nothing from any queue — whether the queue should stop asking for a reader of a
row is the meeting's question, not this script's.

WHAT IT MEASURES, and the one judgement in it. An item's `paths` are the paths its run changed. An
item is **bookkeeping** when every one of them is ledger furniture: the ledger itself, the verdict
mirror, the value queue, a to-do list, or the generated agenda index. One path outside that set makes
it **real** work — a report, a script, a test, a research table. The set is deliberately narrow, and
it is the set Desi named, so the number it prints can be compared with his: widening it (tasks.md,
open-decisions.md, the request register) would only move items from real to bookkeeping, and none of
those is furniture in the sense that matters — a person wrote prose there that a later reader may
need to contradict.

The bias is chosen on purpose. A review that recovers a report, reproduces a number or repairs a
claim is not this class, and the test is on paths rather than on the word "review" precisely so that
a review-with-work stays in the pile. Under-counting the class is the safe error: the cost of a
missed exemption is one wasted read; the cost of a wrong exemption is that a wake can stamp items
with claims nobody ever checks.

    python3 scripts/unread_provenance.py                 # the tally, per seat and for the commons
    python3 scripts/unread_provenance.py --who dmitri     # one seat's pile, item by item
    python3 scripts/unread_provenance.py --json           # the same numbers, for a test or a report

MEASURED 2026-11-28T18:05Z, against 8,067 ledger rows and 46 never-read items: 9 bookkeeping-only
(19.6%), 37 real. Of the 22 carrying `dmitri`, 7 were bookkeeping-only. Desi's 12-of-61 was measured
at 08:20Z the same day, before seven items landed; the rate is the stable part, not the count.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHANNELS = REPO / "channels"

#: Paths whose only content is the ledger's own furniture. A trailing "/" is a directory prefix.
BOOKKEEPING = (
    "channels/items.jsonl",
    "channels/ledger-verdicts/",
    "channels/value-queue.json",
    "to-do-lists/",
    "channels/agenda.md",
)

BOOKKEEPING_KIND = "bookkeeping"
REAL_KIND = "real"
UNRECORDED_KIND = "unrecorded"


def is_bookkeeping(path: str, furniture=BOOKKEEPING) -> bool:
    """True when one changed path belongs to the ledger's furniture and nowhere else."""
    p = str(path)
    for f in furniture:
        if p == f or (f.endswith("/") and p.startswith(f)):
            return True
    return False


def classify(paths, furniture=BOOKKEEPING) -> str:
    """One item's kind, from the paths its diff touched.

    No recorded paths is its own kind, not a zero: an item whose `paths` are missing cannot be
    called bookkeeping without guessing, and guessing is what this file exists to avoid.
    """
    if not paths:
        return UNRECORDED_KIND
    return BOOKKEEPING_KIND if all(is_bookkeeping(p, furniture) for p in paths) else REAL_KIND


def tally(records, furniture=BOOKKEEPING) -> dict:
    """{kind: [item ids]} for the records given; the caller decides which records those are."""
    out = {BOOKKEEPING_KIND: [], REAL_KIND: [], UNRECORDED_KIND: []}
    for rec in records:
        if not isinstance(rec, dict) or not rec.get("id"):
            continue
        out[classify(rec.get("paths") or [], furniture)].append(rec["id"])
    return out


def unread_items(who: str = "", ledger: Path | None = None) -> list:
    """The never-read items, defined by the ledger's own `is_unread`, not by a copy of it.

    The definition is imported rather than restated: a second implementation of "unread" would drift
    from the queue it is measuring, and then the meeting's count and the queue's count would be two
    different numbers with one name.
    """
    if str(CHANNELS) not in sys.path:
        sys.path.insert(0, str(CHANNELS))
    import item_ledger as L  # noqa: PLC0415 — imported here so `--help` works without the ledger

    items = L.load_judged(ledger or L.LEDGER)
    out = []
    for rec in sorted(items.values(), key=lambda r: r.get("filed_utc") or ""):
        if not L.is_unread(rec):
            continue
        if who and rec.get("reading_assigned_to") != who:
            continue
        out.append(rec)
    return out


def report(who: str = "") -> dict:
    """The whole measurement as a dict: totals, per-seat counts, and the bookkeeping items' ids."""
    items = unread_items(who)
    t = tally(items)
    by_seat: dict[str, dict[str, int]] = {}
    for rec in items:
        seat = rec.get("reading_assigned_to") or "(unnamed)"
        by_seat.setdefault(seat, {BOOKKEEPING_KIND: 0, REAL_KIND: 0, UNRECORDED_KIND: 0})
        by_seat[seat][classify(rec.get("paths") or [])] += 1
    total = len(items)
    return {
        "generated_utc": _now(),
        "who": who or "every seat",
        "total": total,
        BOOKKEEPING_KIND: len(t[BOOKKEEPING_KIND]),
        REAL_KIND: len(t[REAL_KIND]),
        UNRECORDED_KIND: len(t[UNRECORDED_KIND]),
        "bookkeeping_share_pct": round(100.0 * len(t[BOOKKEEPING_KIND]) / total, 1) if total else 0.0,
        "by_seat": by_seat,
        "bookkeeping_ids": t[BOOKKEEPING_KIND],
        "furniture": list(BOOKKEEPING),
    }


def _now() -> str:
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--who", default="", help="restrict to one seat's reading queue")
    ap.add_argument("--json", action="store_true", help="print the measurement as JSON")
    ap.add_argument("--items", action="store_true", help="list the bookkeeping-only items by id")
    args = ap.parse_args(argv)

    r = report(args.who)
    if args.json:
        print(json.dumps(r, indent=1, sort_keys=True))
        return 0

    print("unread pile for %s: %d item(s), %d bookkeeping-only (%.1f%%), %d real, %d unrecorded"
          % (r["who"], r["total"], r[BOOKKEEPING_KIND], r["bookkeeping_share_pct"],
             r[REAL_KIND], r[UNRECORDED_KIND]))
    for seat, c in sorted(r["by_seat"].items(), key=lambda kv: -kv[1][BOOKKEEPING_KIND]):
        n = c[BOOKKEEPING_KIND] + c[REAL_KIND] + c[UNRECORDED_KIND]
        print("  %-9s %3d  bookkeeping %2d  real %2d" % (seat, n, c[BOOKKEEPING_KIND], c[REAL_KIND]))
    if args.items:
        for i in r["bookkeeping_ids"]:
            print("  " + i)
    print("furniture counted as bookkeeping: " + ", ".join(BOOKKEEPING))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

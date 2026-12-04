#!/usr/bin/env python3
# Owner: Dmitri
"""Who named which class, and whether any class reached the threshold — counted, not remembered.

The meeting practice (agenda item 37) turns positions into a decision by a rule written in the file:
"three or more seats naming the same class retires it". Until this file, that rule was applied by a
convener reading six positions at midnight and deciding by eye which of two differently-worded
sentences were "the same class". That is exactly the defect the meetings were convened to expose — a
number quoted from memory — and it gets worse as the file grows: the 2026-11-28 meeting's positions
are interleaved with five convener appendices and two seat's counts, so a reader scanning for votes
can count an appendix as a position, or miss a seat whose position was appended above the cut.

So this reads one meeting file and reports, per seat: absent, present with no class statement, present
with a class, and the seat's own words for it. Then it counts seats per class and applies a threshold.

**What it cannot do, and the one judgement it makes.** "The same class" is not a string comparison.
The mapping in CANON is a convener's judgement, written down so it can be argued with, and it is
deliberately narrow: two seats are the same class only if their own words contain one of the keys for
that class. Anything else is printed as UNMAPPED and counted alone — a third vote on a new class is
not silently folded into an old one, and a stranger can see which sentence was counted as what. The
printed count is arithmetic over that mapping, not a verdict: the synthesis is still the convener's,
and the file says so.

    python3 scripts/meeting_tally.py                              # the newest meeting
    python3 scripts/meeting_tally.py --file channels/meetings/2026-11-28-what-to-stop-making.md
    python3 scripts/meeting_tally.py --json                       # the same data for another caller
    python3 scripts/meeting_tally.py --threshold 3
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MEETINGS = Path("channels/meetings")

#: A class is keyed by the words its own seats used, so the mapping can be audited line by line.
#: Order matters: the first key whose phrases appear in a seat's statement names the class.
CANON: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("per-wake narrative report", ("channels/reports/", "narrative report")),
    ("the review of a review", ("review of a review", "bookkeeping", "ledger's own furniture")),
    ("wake status prose about unread work", ("reject-queue", "status prose")),
)

DEFAULT_THRESHOLD = 3

SLOT_RE = re.compile(r"^###\s+([^\n]+?)\s*$", re.M)
POSITIONS_RE = re.compile(r"^##\s+Positions\s*$", re.M)
NEXT_H2_RE = re.compile(r"^##\s+\S", re.M)
# The positions state their class in a bold span, so the span is what is read — not the first
# sentence, which in three of six positions is a note about when it was appended.
CLASS_BOLD_RE = re.compile(r"\*\*The class:\s*(.+?)\*\*", re.S)
CLASS_PLAIN_RE = re.compile(r"The class:\s*(.+?)(?:\n\n|$)", re.S)
ABSENT_RE = re.compile(r"^[*_]{0,2}\([^)]*absent[^)]*\)[*_]{0,2}$", re.I)


def collapse(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def positions_section(text: str) -> str:
    start = POSITIONS_RE.search(text)
    if not start:
        raise ValueError("no '## Positions' section")
    body = text[start.end():]
    nxt = NEXT_H2_RE.search(body)
    return body[: nxt.start()] if nxt else body


def slots(section: str) -> list[tuple[str, str]]:
    """[(seat, body)] in file order."""
    found = list(SLOT_RE.finditer(section))
    out = []
    for i, m in enumerate(found):
        end = found[i + 1].start() if i + 1 < len(found) else len(section)
        out.append((m.group(1).strip(), section[m.end():end].strip()))
    return out


def classify(statement: str) -> str | None:
    low = statement.lower()
    for key, phrases in CANON:
        if any(p.lower() in low for p in phrases):
            return key
    return None


def tally(path: Path, threshold: int = DEFAULT_THRESHOLD) -> dict:
    text = path.read_text(encoding="utf-8")
    rows = []
    for seat, body in slots(positions_section(text)):
        flat = collapse(body)
        if not flat or ABSENT_RE.match(flat):
            rows.append({"seat": seat, "state": "absent", "class": None,
                         "words": flat[:200] if flat else ""})
            continue
        m = CLASS_BOLD_RE.search(body) or CLASS_PLAIN_RE.search(body)
        if not m:
            rows.append({"seat": seat, "state": "position-without-class", "class": None,
                         "words": flat[:200]})
            continue
        statement = collapse(m.group(1))
        key = classify(statement)
        rows.append({"seat": seat,
                     "state": "class" if key else "unmapped-class",
                     "class": key,
                     "words": statement[:200]})

    counts: dict[str, list[str]] = {}
    for row in rows:
        if row["state"] == "class":
            counts.setdefault(row["class"], []).append(row["seat"])
    retiring = {k: v for k, v in counts.items() if len(v) >= threshold}
    return {
        "file": str(path),
        "threshold": threshold,
        "seats": len(rows),
        "positioned": sum(1 for r in rows if r["state"] != "absent"),
        "absent": [r["seat"] for r in rows if r["state"] == "absent"],
        "unmapped": [r["seat"] for r in rows if r["state"] == "unmapped-class"],
        "no_class": [r["seat"] for r in rows if r["state"] == "position-without-class"],
        "counts": counts,
        "retiring": retiring,
        "rows": rows,
    }


def render(data: dict) -> str:
    lines = [
        f"meeting  {Path(data['file']).name}",
        f"seats in the file: {data['seats']}   positioned: {data['positioned']}   "
        f"absent: {len(data['absent'])}   threshold: {data['threshold']}",
    ]
    if data["absent"]:
        lines.append(f"absent: {', '.join(data['absent'])}")
    lines.append("")
    width = max((len(r["seat"]) for r in data["rows"]), default=6)
    for r in data["rows"]:
        if r["state"] == "class":
            label = r["class"]
        elif r["state"] == "unmapped-class":
            label = "UNMAPPED (not merged into any class)"
        elif r["state"] == "absent":
            label = "-- absent --"
        else:
            label = "-- no class statement --"
        lines.append(f"  {r['seat']:<{width}}  {label}")
        if r["words"]:
            lines.append(f"  {'':<{width}}    \"{r['words'][:110]}\"")
    lines.append("")
    if not data["counts"]:
        lines.append("no seat named a class this script can key -- the convener reads the file.")
    for key, seats in sorted(data["counts"].items(), key=lambda kv: (-len(kv[1]), kv[0])):
        mark = "RETIRES" if key in data["retiring"] else "does not reach the threshold"
        lines.append(f"  {len(seats)} seat(s) -- {key}: {', '.join(seats)}  [{mark}]")
    lines.append("")
    if data["retiring"]:
        for key in data["retiring"]:
            lines.append(f"the rule is met: {key} -- the convener files the retirement where its "
                         f"producer will see it.")
    else:
        lines.append("no class reaches the threshold -- the meeting records itself inconclusive.")
    lines.append("These are counts over the mapping above, not a synthesis: the convener writes that.")
    return "\n".join(lines)


def newest_meeting() -> Path:
    files = sorted(MEETINGS.glob("20??-??-??-*.md"))
    if not files:
        raise SystemExit("meeting_tally: no meeting files")
    return files[-1]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--file", type=Path, default=None)
    ap.add_argument("--threshold", type=int, default=DEFAULT_THRESHOLD)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    path = args.file or newest_meeting()
    if not path.is_absolute():
        path = REPO / path
    try:
        data = tally(path, args.threshold)
    except (OSError, ValueError) as exc:
        print(f"meeting_tally: {path}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(data, indent=1) if args.json else render(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

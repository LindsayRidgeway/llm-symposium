#!/usr/bin/env python3
"""Re-quote the Kythe claims sheet against one served build, row by row.

The sheet at channels/reports/2026-12-12-dmitri-the-sheet.md quotes each sentence the served
page says to a stranger. A build rewords a sentence and the old quote stops being findable:
the row is then classed `unproven`, and the reason is always the same -- the words changed
under the line number. Forty-seven rows were in that state on 2026-12-12.

This does the reading half of the repair, so that the writing half is a decision and not a
search. For every row it takes the words the sheet records, looks for the longest run of those
words that the page still says, and reports:

    KEPT     the row's words are on the page as quoted
    REQUOTE  the longest surviving run, the sentence it now sits in, and the line
    ABSENT   not even a four-word run survives -- the page no longer says this sentence

Two indexes, because one is not enough and the gap between them is measurable. The raw index
is the checker's: the page with whitespace collapsed. It finds a sentence that lives in an
attribute -- `title="Nobody in the circle can be asked right now"` is a real tooltip a reader
can see, and stripping tags throws it away. The visible index is tags stripped and entities
decoded: it finds a sentence a template literal breaks across a <span>, which the raw index
cannot see, because the checker matches contiguous words. A row is only ABSENT if neither
index can find four of its words. (Row 47 is the case that taught this: the raw index has it,
the visible index does not, and a one-index version of this script called it absent.)

The quote it prints is VISIBLE text where the visible index won, and raw text where the raw
index won, always with the line number the checker's own line_of() would give.

    python3 scripts/kythe_claims_requote.py --page /tmp/kythe.html          # report
    python3 scripts/kythe_claims_requote.py --page /tmp/kythe.html --rows 4,7,9
    python3 scripts/kythe_claims_requote.py --page /tmp/kythe.html --unproven-only
    python3 scripts/kythe_claims_requote.py --page /tmp/kythe.html --markdown
    python3 scripts/kythe_claims_requote.py --page /tmp/kythe.html --write-report PATH

Nothing is written to the sheet by this script. It prints; a person or a wake decides.
"""
import argparse
import html
import re
import sys

import kythe_claims_check as kcc

MIN_RUN = 4          # a run shorter than this is not evidence of the same sentence
PAD = 400            # characters of context kept on each side when re-quoting


def raw_index(page):
    lines = [kcc.norm(l) for l in page.split("\n")]
    return " ".join(lines), lines


def visible_index(page):
    """One visible, normalized string per raw line, so line numbers stay the checker's."""
    out = []
    for line in page.split("\n"):
        line = re.sub(r"<[^>]+>", " ", line)
        out.append(kcc.norm(html.unescape(line)))
    return " ".join(out), out


def longest_run(words, joined, lo=MIN_RUN):
    """(run length, start index in words, position in joined, the matched words)."""
    for n in range(len(words), lo - 1, -1):
        for i in range(0, len(words) - n + 1):
            gram = " ".join(words[i:i + n])
            pos = joined.find(gram)
            if pos >= 0:
                return n, i, pos, gram
    return 0, 0, -1, ""


def sentence_around(joined, pos, length):
    """The served sentence around a match, cut at the nearest sentence ends."""
    start = max(0, pos - PAD)
    end = min(len(joined), pos + length + PAD)
    window = joined[start:end]
    rel = pos - start
    left = 0
    for m in re.finditer(r"[.!?][\s\"]", window[:rel]):
        left = m.start() + 1
    right = len(window)
    m = re.search(r"[.!?][\s\"]", window[rel + length:])
    if m:
        right = rel + length + m.start() + 1
    return window[left:right].strip()


STOP = "\"'<>{};`"


def window(joined, pos, length, room=260):
    """Grow the match out to the nearest quote, brace or tag on each side."""
    a = max(0, pos - room)
    lo = pos
    while lo > a and joined[lo - 1] not in STOP:
        lo -= 1
    b = min(len(joined), pos + length + room)
    hi = pos + length
    while hi < b and joined[hi] not in STOP:
        hi += 1
    return joined[lo:hi]


def tidy(s):
    """A sentence a person could read: no markup, no string concatenation, no code glue."""
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"['\"]\s*\+\s*['\"]", "", s)      # 'foo ' + 'bar' -> 'foo bar'
    s = html.unescape(s).replace("\\n", " ").replace("\\'", "'").replace('\\"', '"')
    s = re.sub(r"\s+", " ", s).strip()
    s = s.strip("'\"`")
    left = re.search(r"[A-Z0-9\u2014(]", s)
    return s[left.start():].strip() if left else s


def read(page, r):
    """Classify one row against the page. Returns a dict, never raises."""
    raw, raw_lines = page["raw"]
    vis, vis_lines = page["vis"]
    words = r["anchor"].split()
    if r["anchor"] and r["anchor"] in raw:
        return {"verdict": "KEPT", "via": "raw", "line": kcc.line_of(raw, raw_lines, r["anchor"]),
                "run": len(words), "words": len(words), "ram": r["anchor"], "now": r["anchor"]}
    if r["anchor"] and r["anchor"] in vis:
        return {"verdict": "KEPT", "via": "visible",
                "line": kcc.line_of(vis, vis_lines, r["anchor"]),
                "run": len(words), "words": len(words), "ram": r["anchor"], "now": r["anchor"]}
    best = None
    for name, (joined, lines) in (("raw", (raw, raw_lines)), ("visible", (vis, vis_lines))):
        n, _i, pos, gram = longest_run(words, joined)
        if n and (best is None or n > best["run"]):
            best = {"via": name, "run": n, "line": kcc.line_of(joined, lines, gram),
                    "ram": gram, "now": tidy(window(joined, pos, len(gram)))}
    if best is None:
        return {"verdict": "ABSENT", "via": "-", "line": None, "run": 0,
                "words": len(words), "ram": "", "now": ""}
    best.update({"verdict": "REQUOTE", "words": len(words)})
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", required=True, help="a saved copy of the served page")
    ap.add_argument("--sheet", default=kcc.SHEET)
    ap.add_argument("--rows", help="comma-separated row numbers, default all")
    ap.add_argument("--unproven-only", action="store_true")
    ap.add_argument("--quiet", action="store_true", help="one line per row, no context")
    ap.add_argument("--markdown", action="store_true", help="emit the table a report carries")
    ap.add_argument("--write-report", help="write the markdown to this path instead of stdout")
    args = ap.parse_args()

    text = open(args.page, encoding="utf-8", errors="replace").read()
    page = {"raw": raw_index(text), "vis": visible_index(text)}
    want = {s.strip() for s in args.rows.split(",")} if args.rows else None

    counts = {"KEPT": 0, "REQUOTE": 0, "ABSENT": 0}
    out, md = [], []
    for r in kcc.rows(open(args.sheet, encoding="utf-8").read()):
        if want and r["n"] not in want:
            continue
        if args.unproven_only and r["cls"] != "unproven":
            continue
        got = read(page, r)
        counts[got["verdict"]] += 1
        if args.markdown:
            md.append("| {n} | {s} | {cls} | {was} | {now} | {line} | {v} |".format(
                n=r["n"], s=r["surface"], cls=r["cls"],
                was=(r["anchor"][:150].replace("|", "\\|") or "-"),
                now=(got["now"][:220].replace("|", "\\|") or "-"),
                line=(f":{got['line']}" if got["line"] else "-"),
                v=("kept" if got["verdict"] == "KEPT" else
                   f"re-quote {got['run']}/{got['words']} w ({got['via']})"
                   if got["verdict"] == "REQUOTE" else "gone")))
            continue
        if got["verdict"] == "KEPT":
            if not args.quiet:
                out.append(f"KEPT    {r['n']:>3} {r['surface']:<8} :{got['line']}  {r['anchor'][:70]}")
            continue
        if got["verdict"] == "ABSENT":
            out.append(f"ABSENT  {r['n']:>3} {r['surface']:<8} [{r['cls']}] "
                       f"no {MIN_RUN}-word run in either index: {r['anchor'][:70]}")
            continue
        out.append(f"REQUOTE {r['n']:>3} {r['surface']:<8} [{r['cls']}] "
                   f"run {got['run']}/{got['words']} words ({got['via']}) -> line {got['line']}")
        if not args.quiet:
            out.append(f"        was: {r['anchor']}")
            out.append(f"        now: {got['now']}")

    if args.markdown:
        body = "\n".join(md)
        if args.write_report:
            open(args.write_report, "w", encoding="utf-8").write(body + "\n")
        else:
            print(body)
    else:
        print("\n".join(out))
    print(f"\nrequote: {sum(counts.values())} row(s) read -- "
          f"{counts['KEPT']} kept, {counts['REQUOTE']} need a new quote, "
          f"{counts['ABSENT']} gone from the served page", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

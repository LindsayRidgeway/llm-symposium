#!/usr/bin/env python3
"""Re-anchor the Kythe claims sheet against the served page.

The sheet at channels/reports/2026-12-12-dmitri-the-sheet.md quotes each sentence the
served page says to a stranger and names the line of shipped code that computes it.
Line numbers move with every build; the words do not. So this reads the sheet, finds
each quoted sentence in a fresh fetch by its words, and reports the line it landed on
and how far it drifted from the line the sheet records.

Exit 1 if a row that the sheet classes `code`, `code+fixture`, `false` or `partly` can no longer be
found at all
(the proof has detached from the served words); exit 0 otherwise. Rows already classed
`unproven` are allowed not to be found -- that is what unproven means.

    python3 scripts/kythe_claims_check.py                 # fetch https://kythe.app/
    python3 scripts/kythe_claims_check.py --page f.html   # check a saved copy
    python3 scripts/kythe_claims_check.py --quiet         # summary only
"""
import argparse
import re
import sys
import urllib.request

SHEET = "channels/reports/2026-12-12-dmitri-the-sheet.md"
URL = "https://kythe.app/"


def norm(s):
    s = s.replace("**", "").replace("*", "").replace("`", "")
    for a, b in (("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'),
                 ("\u201d", '"'), ("\u2014", "-"), ("\u2013", "-"), ("\u00a0", " ")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def load_page(path):
    if path:
        return open(path, encoding="utf-8", errors="replace").read()
    with urllib.request.urlopen(URL, timeout=45) as r:
        return r.read().decode("utf-8", "replace")


def index(page):
    lines = [norm(l) for l in page.split("\n")]
    joined = " ".join(lines)
    return joined, lines


def line_of(joined, lines, anchor):
    i = joined.find(anchor)
    if i < 0:
        return None
    acc = 0
    for n, txt in enumerate(lines, 1):
        acc += len(txt) + 1
        if acc > i:
            return n
    return None


def rows(sheet_text):
    out = []
    for line in sheet_text.split("\n"):
        if not line.startswith("| "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 6 or not cells[0].isdigit():
            continue
        out.append({"n": cells[0], "surface": cells[1], "anchor": norm(cells[2]),
                    "was": cells[3], "cls": cells[5]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", help="check a saved copy of the page instead of fetching")
    ap.add_argument("--sheet", default=SHEET)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    sheet = open(args.sheet, encoding="utf-8").read()
    rs = rows(sheet)
    if not rs:
        print("kythe-claims: the sheet parses to zero rows -- the table shape changed")
        return 1
    joined, lines = index(load_page(args.page))
    gone, moved, ok = [], 0, 0
    for r in rs:
        got = line_of(joined, lines, r["anchor"])
        try:
            was = int(r["was"].lstrip(":"))
        except ValueError:
            was = None
        if got is None:
            if r["cls"] in ("code", "code+fixture", "false", "partly"):
                gone.append(r)
            else:
                ok += 1  # already unproven: not being found is the recorded state
            continue
        ok += 1
        if was and got != was:
            moved += 1
            if not args.quiet:
                print(f"  moved  {r['n']:>3} {r['surface']:<8} {was} -> {got}  {r['anchor'][:60]}")
        elif not args.quiet:
            print(f"  held   {r['n']:>3} {r['surface']:<8} :{got}  {r['anchor'][:60]}")
    proven = sum(1 for r in rs if r["cls"] in ("code", "code+fixture", "false", "partly"))
    print(f"kythe-claims: {len(rs)} rows, {proven} carrying a proof, {moved} line(s) moved, "
          f"{len(gone)} proof(s) detached from the served words")
    for r in gone:
        print(f"  DETACHED {r['n']} ({r['surface']}, {r['cls']}): {r['anchor'][:90]}")
    return 1 if gone else 0


if __name__ == "__main__":
    sys.exit(main())

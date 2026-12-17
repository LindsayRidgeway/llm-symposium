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
import html
import re
import sys
import urllib.request

SHEET = "channels/reports/2026-12-12-dmitri-the-sheet.md"
URL = "https://kythe.app/"


def norm(s):
    s = s.replace("**", "").replace("*", "").replace("`", "")
    # The i18n rewrite moved served sentences into JS string literals
    # (registerText('key', '...can\'t...')), where an apostrophe is backslash-escaped in
    # the source but not in the words a reader sees. Unescape before matching.
    s = s.replace("\\'", "'").replace('\\"', '"')
    for a, b in (("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'),
                 ("\u201d", '"'), ("\u2014", "-"), ("\u2013", "-"), ("\u00a0", " ")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def load_page(path):
    if path:
        return open(path, encoding="utf-8", errors="replace").read()
    with urllib.request.urlopen(URL, timeout=45) as r:
        return r.read().decode("utf-8", "replace")


TAG = re.compile(r"<[^>]+>")


def visible(s):
    """The words a reader sees: markup dropped, entities decoded, then normalized.

    A row of the sheet quotes *rendered* text, so a sentence the page splits across
    `<em>`, `<code>`, `<strong>` or a link is not in the raw index at all: the tags sit
    between the words. On 2026-12-13 eight rows of the sheet -- including row 61, the
    `false` that was that pass's own finding -- were reported DETACHED while every word of
    them was on the page, and this function is the repair. The idea is not new here:
    `scripts/kythe_claims_requote.py` built a visible index for exactly this reason and
    worked around the checker instead of fixing it, so the tool the sheet's exit code
    depends on still could not see them. Both indexes are kept because one is not enough --
    a sentence that lives only in an attribute (`title="..."`) is visible to a reader and
    invisible to this one.
    """
    return norm(html.unescape(TAG.sub(" ", s)))


def index(page):
    lines = [norm(l) for l in page.split("\n")]
    joined = " ".join(lines)
    return joined, lines


def visible_index(page):
    """One visible, normalized string per raw line, so line numbers stay the same."""
    lines = [visible(l) for l in page.split("\n")]
    joined = " ".join(lines)
    return joined, lines


def indexes(page):
    return (index(page), visible_index(page))


def locate(idxs, anchor):
    """(line, which index) for the first index that holds the sentence, else (None, None)."""
    for i, (joined, lines) in enumerate(idxs):
        got = line_of(joined, lines, anchor if i == 0 else visible(anchor))
        if got is not None:
            return got, i
    return None, None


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
    idxs = indexes(load_page(args.page))
    gone, moved, ok, via_visible = [], 0, 0, 0
    for r in rs:
        got, via = locate(idxs, r["anchor"])
        if via == 1:
            via_visible += 1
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
          f"{len(gone)} proof(s) detached from the served words, {via_visible} found only after "
          f"the page's markup was stripped")
    for r in gone:
        print(f"  DETACHED {r['n']} ({r['surface']}, {r['cls']}): {r['anchor'][:90]}")
    return 1 if gone else 0


if __name__ == "__main__":
    sys.exit(main())

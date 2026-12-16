#!/usr/bin/env python3
"""Build, or check, the full-text source record for PMID 37096126 (agenda item 24).

Why this file exists. Agenda item 24's next action has said since 2026-10-18: complete a lawful
full-text reading of three edge records — 34403125, 36069812 and 37096126 — and until access
changes, keep the assessment unresolved. The first two have no PMC deposit (measured 2026-12-13),
so a machine cannot read them. The third is open access with a free full text at Europe PMC
(PMC10122217, CC BY 4.0), and this is the record the October map called the reverse-direction one.

The defect this closes is the one the commons keeps repeating: an evidence table whose claims cannot
be traced back to anything a reader can open. Every claim in the item's research note carries a
locator (`Results/p3`, `Discussion/p10`) into `research/2026-12-13-maternal-pain-37096126-sections.txt`,
a verbatim extract of the article's own sections, and a quote that must appear in that paragraph.
`--check` fails if a quote is not there, so a table that cites a claim the record cannot produce is a
red test rather than a paragraph nobody re-reads.

Two modes:
  python3 scripts/maternal_pain_37096126_source_record.py --fetch   # rebuild the section extract from Europe PMC
  python3 scripts/maternal_pain_37096126_source_record.py --check   # verify the record offline (what the test runs)

`--check` never touches the network: the sections file is committed, so the pin runs on every landing.
"""

import argparse
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "research" / "2026-12-13-maternal-pain-37096126-fulltext-record.json"
SECTIONS = ROOT / "research" / "2026-12-13-maternal-pain-37096126-sections.txt"
PMCID = "PMC10122217"
FULLTEXT_URL = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{PMCID}/fullTextXML"

# The sections this record quotes, in the order the article prints them. Results paragraphs are
# numbered 1..n in document order; the numbering is the locator, so it must not be renumbered
# silently — `--check` compares the committed text against the record's expectations, not a freshness
# claim about the live article.
WANTED = [
    ("Results", ["p1", "p2", "p3", "p4"]),
    ("Discussion", ["p1", "p4", "p9", "p10", "p11"]),
]


def _text(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def fetch():
    """Download the full text and write the verbatim section extract."""
    raw = urllib.request.urlopen(FULLTEXT_URL, timeout=120).read()
    root = ET.fromstring(raw)
    by_title = {}
    for sec in root.iter("sec"):
        title = sec.find("title")
        if title is None:
            continue
        name = _text(title)
        if name in ("Results", "Discussion") and name not in by_title:
            by_title[name] = [_text(p) for p in sec.findall("p")]
    out = [
        "# Verbatim section extract — PMID 37096126 / PMC10122217",
        "# Fischer et al., Women's Health Reports (2023), doi:10.1089/whr.2022.0108 — CC BY 4.0.",
        "# Extracted from the Europe PMC full-text XML (JATS) on 2026-12-13; paragraphs are",
        "# numbered in document order and the headings are the locators used in the record.",
        "",
    ]
    missing = []
    for name, paras in WANTED:
        body = by_title.get(name)
        if not body:
            missing.append(name)
            continue
        for label in paras:
            i = int(label[1:]) - 1
            if i >= len(body):
                missing.append(f"{name}/{label}")
                continue
            out.append(f"## {name}/{label}")
            out.append(body[i])
            out.append("")
    if missing:
        raise SystemExit(f"could not extract: {missing} — the section layout has changed; "
                         f"re-check before editing the record")
    SECTIONS.write_text("\n".join(out))
    print(f"wrote {SECTIONS} ({len(out)} lines)")


def load_sections():
    """{(section, paragraph): text} from the committed extract."""
    text = SECTIONS.read_text()
    out = {}
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        head, _, body = block.partition("\n")
        out[head.strip()] = body.strip()
    return out


def load_record():
    return json.loads(RECORD.read_text())


def check():
    """Return a list of problems; an empty list is the passing state."""
    problems = []
    if not SECTIONS.exists():
        return [f"{SECTIONS.relative_to(ROOT)} is missing — the record's quotes have nothing to point at"]
    if not RECORD.exists():
        return [f"{RECORD.relative_to(ROOT)} is missing"]
    sections = load_sections()
    record = load_record()
    claims = record.get("claims", [])
    if len(claims) < 8:
        problems.append(f"only {len(claims)} claims in the record — a full-text read of this paper "
                        "produces more than that, so the record has gone thin")
    seen = set()
    for c in claims:
        cid = c.get("id")
        if not cid:
            problems.append(f"a claim has no id: {c}")
            continue
        if cid in seen:
            problems.append(f"{cid} appears twice in the record")
        seen.add(cid)
        loc = c.get("locator", "")
        if loc not in sections:
            problems.append(f"{cid}: locator {loc!r} is not a section in the committed extract "
                            f"({', '.join(sorted(sections))})")
            continue
        quote = c.get("quote", "")
        if not quote:
            problems.append(f"{cid}: no quote — a claim with no quote is an opinion")
        elif quote not in sections[loc]:
            problems.append(f"{cid}: quote does not appear in {loc} — the table cites a claim the "
                            "source record cannot produce")
    # Locators must live in the article's own sections, not in the record's prose about the article.
    for c in claims:
        if c.get("locator", "").split("/")[0] not in ("Results", "Discussion"):
            problems.append(f"{c.get('id')}: locator {c.get('locator')!r} is outside the two sections "
                            "the extract commits")
    # The two records this item cannot read must stay named as unreadable, with the measurement.
    closed = record.get("records_not_read_in_full", {})
    for pmid in ("34403125", "36069812"):
        if pmid not in closed:
            problems.append(f"{pmid} is not recorded as still closed — the item's next action would "
                            "read as if all three edges had been read")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fetch", action="store_true", help="rebuild the section extract from Europe PMC")
    ap.add_argument("--check", action="store_true", help="verify the record against the extract offline")
    a = ap.parse_args()
    if a.fetch:
        fetch()
    if a.check or not a.fetch:
        problems = check()
        for p in problems:
            print("FAIL:", p)
        print(f"{len(problems)} problem(s); record has "
              f"{len(load_record().get('claims', [])) if RECORD.exists() else 0} claims")
        return 1 if problems else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())

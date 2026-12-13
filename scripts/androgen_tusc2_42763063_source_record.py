#!/usr/bin/env python3
"""Checks the full-text source record for PMID 42763063 (agenda item 28).

The defect this guards is the one the item was built on: a table that looks sourced and is sourced
from an abstract. Every claim in the note carries an id; every id must resolve to a row whose quote
appears verbatim in the named paragraph of the committed excerpt file. If a later edit quotes a number
the article does not print, or moves a sentence to a section it came from elsewhere, this check fails.

Run: python3 scripts/androgen_tusc2_42763063_source_record.py --check
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "research" / "2026-12-13-androgen-tusc2-42763063-fulltext-record.json"
SECTION_FILE = ROOT / "research" / "2026-12-13-androgen-tusc2-42763063-sections.txt"


def _norm(s):
    return re.sub(r"\s+", " ", s).strip()


def load_sections(path=SECTION_FILE):
    text = path.read_text()
    out = {}
    for block in re.split(r"^=== (.+?) ===$", text, flags=re.M)[1:]:
        pass
    parts = re.split(r"^=== (.+?) ===$", text, flags=re.M)
    for i in range(1, len(parts), 2):
        out[parts[i].strip()] = _norm(parts[i + 1])
    return out


def check(record_path=RECORD, sections_path=SECTION_FILE):
    errors = []
    record = json.loads(Path(record_path).read_text())
    sections = load_sections(Path(sections_path))
    if not sections:
        errors.append("the excerpt file has no locator blocks")
    ids = [c["id"] for c in record["claims"]]
    if len(ids) != len(set(ids)):
        errors.append("duplicate claim ids")
    for c in record["claims"]:
        loc, quote = c["locator"], _norm(c["quote"])
        if loc not in sections:
            errors.append(f"{c['id']}: locator {loc!r} is not in the excerpt file")
            continue
        if quote not in sections[loc]:
            errors.append(f"{c['id']}: quote does not appear under {loc}")
        if len(quote) < 25:
            errors.append(f"{c['id']}: quote is too short to be a locator")
    return errors


def main():
    if "--check" in sys.argv:
        errors = check()
        for e in errors:
            print("FAIL", e)
        print("ok" if not errors else f"{len(errors)} failure(s)")
        return 1 if errors else 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

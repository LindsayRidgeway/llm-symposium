#!/usr/bin/env python3
"""Build (or verify) the full-text source record for PMID 40935122 — item 32's second record.

Why this exists. `research/affective-pain-neuromodulation-evidence-map.md` §14 transcribes Table 2 of
40935122 to carry an argument about item 32. Until 2026-12-13 that table was pinned only against
itself: `tests/test_affective_pain_fulltext_read_40935122.py` read the markdown and asserted that the
markdown still said what it said. A cell could be typed wrong and every test would still pass.

This script makes the paper the authority instead of the map. It fetches (or is handed) the published
PDF, extracts the text page by page, and for each claim in CLAIMS it keeps the **row or sentence as
printed**, whitespace-normalised, with the page it came from. The record it writes is what the test
compares the map against, and `--verify` re-derives every quote from the PDF so the record cannot drift
from the paper without this failing.

What it already caught, on first run, 2026-12-13: §14 said the PDF was 23 pages (it is 7), and its
Table 2 carried exact p values in parentheses — `.019`, `.018`, `.049`, `.024`, and `0.006` for FIQR —
that the paper never prints. The paper prints thresholds (P < 0.05 / P < 0.01 / P < 0.001 / NS) and, for
PCS only, P = 0.070. The map was corrected to the printed values in the same change.

Usage:
    python3 scripts/affective_pain_40935122_source_record.py --write research/<record>.json
    python3 scripts/affective_pain_40935122_source_record.py --verify research/<record>.json
    python3 scripts/affective_pain_40935122_source_record.py --pdf /tmp/paper.pdf --write ...

Network: one GET, 793,324 bytes, when --pdf is not given. Requires pypdf.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path

PDF_URL = ("https://iris.univpm.it/bitstream/11566/347521/1/"
           "Lommano_Non-invasive-auricular-vagus-nerve_2025.pdf")
EXPECTED_BYTES = 793324
EXPECTED_SHA256 = "ea08eb146da67781823ac3ba8d1d7a901bdd8477ea607f7d1f7ac9ce9b79cad2"
EXPECTED_PAGES = 7

# Every claim the map's §14 is allowed to make. `quote` is checked against the PDF text, so it must be
# the paper's words; `map_label` is the row name the map uses, where it differs from the printed label.
CLAIMS = [
    # --- Table 2, page 5: the pre/post cells the map transcribes ---
    {"id": "t2-compass31-total", "map_label": "COMPASS-31 total", "locator": "Table 2",
     "quote": "COMPASS-31 total 49.4 ± 19.1 43.1 ± 16.6"},
    {"id": "t2-orthostatic", "map_label": "— orthostatic", "locator": "Table 2",
     "quote": "Orthostatic 21.6 ± 13.6 16.0 ± 11.6"},
    {"id": "t2-vasomotor", "map_label": "— vasomotor", "locator": "Table 2",
     "quote": "Vasomotor 1.96 ± 1.74 1.58 ± 1.55"},
    {"id": "t2-secretomotor", "map_label": "— secretomotor", "locator": "Table 2",
     "quote": "Secretomotor 8.66 ± 2.88 8.42 ± 3.01"},
    {"id": "t2-gastrointestinal", "map_label": "— gastrointestinal", "locator": "Table 2",
     "quote": "Gastrointestinal 10.9 ± 4.39 10.8 ± 3.85"},
    {"id": "t2-pupillomotor", "map_label": "— pupillomotor", "locator": "Table 2",
     "quote": "Pupillomotor 3.54 ± 1.10 3.19 ± 1.06"},
    {"id": "t2-bladder", "map_label": "— bladder", "locator": "Table 2",
     "quote": "Bladder function 2.81 ± 2.70 3.01 ± 2.27"},
    {"id": "t2-pdq", "map_label": "PDQ (PainDETECT)", "printed_label": "PDQ", "locator": "Table 2",
     "quote": "PDQ 23.0 ± 5.33 21.2 ± 6.05"},
    {"id": "t2-csi9", "map_label": "CSI-9", "locator": "Table 2",
     "quote": "CSI-9 30.3 ± 3.35 29.1 ± 3.42"},
    {"id": "t2-pcs-total", "map_label": "PCS total", "locator": "Table 2",
     "quote": "PCS total 32.6 ± 10.3 30.4 ± 10.0"},
    {"id": "t2-fiqr-total", "map_label": "FIQR total", "locator": "Table 2",
     "quote": "FIQR total 69.1 ± 17.5 62.2 ± 19.1"},
    # --- The significance the paper prints, which is a threshold, not an exact p ---
    {"id": "t2-footnote", "map_label": "(the p column of every Table 2 row)", "locator": "Table 2 footnote",
     "quote": ("P < 0.05 for: COMPASS31 total, Orthostatic, Vasomotor, Pupillomotor, CSI-9. "
               "P < 0.01 for: PDQ. P < 0.001 for: FIQR total. Not significant for: PCS total, "
               "Secretomotor, Gastrointestinal, Bladder function.")},
    # --- The one exact p in the paper, and the FIQR value printed two ways ---
    {"id": "pcs-p-070", "map_label": "PCS total (the exact p)", "locator": "Abstract, Results",
     "quote": "a downward trend, the change was not statistically significant (P = 0.070)."},
    {"id": "fiqr-abstract", "map_label": "FIQR total (abstract)", "locator": "Abstract, Results",
     "quote": "decreased from 69.12 ± 17.58 to 62.24 ± 19.19 (P < 0.01)"},
    {"id": "fiqr-results", "map_label": "FIQR total (§3.1)", "locator": "§3.1",
     "quote": "significantly decreased from mean of 69.1 ± 17.5 to 62.2 ± 19.1 (P < 0.01)"},
    # --- §2.5, the whole statistical plan; §4 last paragraph, the paper recommending HRV ---
    {"id": "methods-shapiro", "map_label": "(the statistical plan)", "locator": "§2.5",
     "quote": "Data normality was assessed with the Shapiro–Wilk test."},
    {"id": "methods-cohens-d", "map_label": "(the statistical plan)", "locator": "§2.5",
     "quote": "Effect sizes were calculated using Cohen's d for paired comparisons"},
    {"id": "methods-spss", "map_label": "(the statistical plan)", "locator": "§2.5",
     "quote": "Statistical analyses on original data were conducted using IBM SPSS Statistics 28."},
    {"id": "discussion-objective-markers", "map_label": "no HRV measured", "locator": "§4, final paragraph",
     "quote": ("Objective markers like HRV or functional neuroimaging could further elucidate "
               "mechanisms of action")},
]

# Words the paper uses for significance. A cell outside this set is a claim the source record cannot
# produce, and the test refuses it.
PRINTED_SIGNIFICANCE = ["P < 0.05", "P < 0.01", "P < 0.001", "NS", "P = 0.070"]


def normalise(text: str) -> str:
    text = (text.replace("ﬁ", "fi").replace("ﬂ", "fl")
                .replace("\u2019", "'").replace("\u2018", "'")
                .replace("\u2013", "-").replace("\u2014", "-")
                .replace("\u2009", " ").replace("\u00a0", " "))
    return re.sub(r"\s+", " ", text).strip()


def fold(text: str) -> str:
    """Comparison form: no case, no whitespace, no hyphens.

    The paper's text layer hyphenates across lines ("compar-\nisons", "non-invasive" at a break), and
    the same word is printed with and without a hyphen in different places ("COMPASS-31" in Table 2,
    "COMPASS31" in its footnote). Folding all three away lets a quote be matched as the words the
    paper prints without pretending the line breaks are absent.
    """
    return re.sub(r"[-\s]", "", text.lower())


def extract(pdf_path: Path) -> list[str]:
    from pypdf import PdfReader  # imported here so --help works without the dependency

    reader = PdfReader(str(pdf_path))
    pages = []
    for page in reader.pages:
        try:
            pages.append(normalise(page.extract_text() or ""))
        except Exception:  # a page that will not extract is recorded as empty, not guessed
            pages.append("")
    return pages


def build(pdf_path: Path) -> dict:
    raw = pdf_path.read_bytes()
    pages = extract(pdf_path)
    claims, missing = [], []
    for claim in CLAIMS:
        quote = normalise(claim["quote"])
        target = fold(quote)
        page_no = next((i for i, p in enumerate(pages, 1) if target in fold(p)), None)
        if page_no is None:
            missing.append(claim["id"])
            continue
        entry = {"id": claim["id"], "map_label": claim["map_label"],
                 "locator": claim["locator"], "page": page_no, "quote": quote}
        if "printed_label" in claim:
            entry["printed_label"] = claim["printed_label"]
        claims.append(entry)
    record = {
        "item": 32,
        "pmid": "40935122",
        "doi": "10.1016/j.jbspin.2025.105966",
        "citation": "Joint Bone Spine 93 (2026) 105966",
        "source": {
            "url": PDF_URL,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "pages": len(pages),
            "extractor": "pypdf, page by page, text layer only",
            "licence": "CC BY (Unpaywall oa_status = hybrid); published PDF served by the authors' "
                       "institution, iris.univpm.it, handle 11566/347521",
            "fetched": "2026-12-08 (first read, map §14); re-fetched byte-identical 2026-12-13",
        },
        "printed_significance_values": PRINTED_SIGNIFICANCE,
        "claims": claims,
    }
    if missing:
        record["missing_claims"] = missing
    return record


def check_integrity(record: dict) -> None:
    src = record["source"]
    if src["bytes"] != EXPECTED_BYTES:
        raise SystemExit(f"byte count is {src['bytes']}, expected {EXPECTED_BYTES}")
    if src["sha256"] != EXPECTED_SHA256:
        raise SystemExit(f"sha256 is {src['sha256']}, expected {EXPECTED_SHA256}")
    if src["pages"] != EXPECTED_PAGES:
        raise SystemExit(f"page count is {src['pages']}, expected {EXPECTED_PAGES}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", type=Path, help="a local copy; otherwise the URL is fetched")
    ap.add_argument("--write", type=Path, help="write the record here")
    ap.add_argument("--verify", type=Path, help="re-derive the quotes and compare to this record")
    args = ap.parse_args(argv)

    if args.pdf:
        pdf = args.pdf
    else:
        tmp = Path(sys.argv[0]).resolve().parent / ".affective40935122.pdf"
        tmp.write_bytes(urllib.request.urlopen(PDF_URL, timeout=120).read())
        pdf = tmp
        try:
            return run(args, pdf)
        finally:
            tmp.unlink(missing_ok=True)
    return run(args, pdf)


def run(args, pdf: Path) -> int:
    record = build(pdf)
    check_integrity(record)
    if record.get("missing_claims"):
        raise SystemExit(f"claims not found verbatim in the PDF: {record['missing_claims']}")
    if args.verify:
        committed = json.loads(Path(args.verify).read_text(encoding="utf-8"))
        problems = []
        for kind in ("source", "claims"):
            if committed.get(kind) != record.get(kind):
                problems.append(kind)
        if problems:
            raise SystemExit(f"the record no longer matches the paper: {', '.join(problems)} differ")
        print(f"verified: {len(record['claims'])} claims, {record['source']['pages']} pages, "
              f"sha256 {record['source']['sha256'][:12]}")
        return 0
    if args.write:
        Path(args.write).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n",
                                    encoding="utf-8")
        print(f"wrote {args.write}: {len(record['claims'])} claims, {record['source']['pages']} pages")
        return 0
    print(json.dumps(record, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

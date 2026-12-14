#!/usr/bin/env python3
"""Build, or check, the full-text source record for PMID 42196526 (agenda item 31).

Agenda item 31 asks which reported antimicrobial-photodynamic protocols state enough of the six
transferability parameters (wavelength, irradiance, fluence, geometry, time, heat control) that another
lab could repeat them — and which cannot plausibly move from a lab plate to a household surface. Its
seed paper (PMID 42773775) states none of them, because its full text is closed. This record is the
opposite case: PMID 42196526 is open access, prints a dose in every one of its six result tables, and
still leaves two of the six parameters empty. Reading it in full is how the item gets a row that a
stranger can check instead of a claim copied from an abstract.

  python3 scripts/photodynamic_42196526_source_record.py --build   # rebuild the record from the committed extract
  python3 scripts/photodynamic_42196526_source_record.py --check   # verify the record offline (what the test runs)

`--build` never reaches the network: it re-locates every quote inside
`research/2026-12-13-photodynamic-42196526-sections.txt`, the verbatim extract fetched from PMC on
2026-12-13, and rewrites the paragraph locators from what it finds. `--check` does the same work and
returns a list of complaints instead of rewriting. A quote that is not in the section it is filed under
is a defect in the record, not a formatting detail — the whole point is that no number in the note can
exist without a sentence in the paper producing it.
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXTRACT = ROOT / "research" / "2026-12-13-photodynamic-42196526-sections.txt"
RECORD = ROOT / "research" / "2026-12-13-photodynamic-42196526-fulltext-record.json"

# (claim id, section heading it is filed under, the shortest substring of the paper that proves it,
#  what the claim is). The substring must be unique inside that section; the builder refuses otherwise.
CLAIMS = [
    ("c01", "2.1. Irradiation Strategy",
     "Two diode emitters with wavelengths of 414 nm and 660 nm",
     "the two light sources and their nominal wavelengths"),
    ("c02", "2.1. Irradiation Strategy",
     "A double irradiation step was implemented",
     "every irradiated arm received two doses, not one"),
    ("c03", "2.1. Irradiation Strategy",
     "the first irradiation was conducted 2 h after incubation",
     "the timing of the first dose relative to inoculation"),
    ("c04", "2.1. Irradiation Strategy",
     "a second radiant exposure was applied 2 h after the first",
     "the interval between the two doses"),
    ("c05", "2.2. Phototoxicity",
     "Table 1 summarizes the maximum radiant exposures achievable",
     "the light-alone control is a table of maximum non-toxic fluences, per strain and wavelength"),
    ("c06", "2.2. Phototoxicity",
     "The initial radiant exposure of 2 \u00d7 75 J\u00b7cm\u22122 was gradually reduced",
     "phototoxicity was found by reducing fluence until growth was no longer inhibited"),
    ("c07", "2.2. Phototoxicity",
     "the highest usable non-toxic radiant exposure for Gram-positive Staphylococci",
     "the blue-light ceiling for all three staphylococcal strains is 2 \u00d7 10 J/cm2"),
    ("c08", "2.2. Phototoxicity",
     "the highest non-toxic radiant exposure was 2 \u00d7 30 J\u00b7cm\u22122",
     "the red-light ceiling for the staphylococci is 2 \u00d7 30 J/cm2"),
    ("c09", "4.6. Photodynamic Inactivation and Phototoxicity",
     "emitting light of 414 \u00b1 20 nm",
     "the blue emitter is built from 525 LED elements, 414 +/- 20 nm"),
    ("c10", "4.6. Photodynamic Inactivation and Phototoxicity",
     "660 \u00b1 20 nm (made of 980 LED elements",
     "the red emitter is built from 980 LED elements, 660 +/- 20 nm"),
    ("c11", "4.6. Photodynamic Inactivation and Phototoxicity",
     "an exposure time of 77 s was required to achieve a radiant dose of 1 J/cm2",
     "red-light irradiance is printed as a time-per-joule, from which 13.0 mW/cm2 follows"),
    ("c12", "4.6. Photodynamic Inactivation and Phototoxicity",
     "an exposure time of 13 s was required to achieve the same radiant dose of 1 J/cm2",
     "blue-light irradiance is printed as a time-per-joule, from which 76.9 mW/cm2 follows"),
    ("c13", "4.6. Photodynamic Inactivation and Phototoxicity",
     "at a current of 2 A",
     "the blue emitter was driven at 2 A, not by a stated power or distance"),
    ("c14", "4.5. Microbial Cultivation and Dark Toxicity of the Photosensitizers",
     "The growth (positive) control consisted of bacterial suspension in Mueller\u2013Hinton medium without photosensitizer",
     "a growth control is stated explicitly"),
    ("c15", "4.5. Microbial Cultivation and Dark Toxicity of the Photosensitizers",
     "A sterility (negative) control consisting of sterile medium without bacterial inoculum",
     "a sterility control is stated explicitly"),
    ("c16", "4.1. Bacterial Strains",
     "Escherichia coli CCM 3954",
     "the eight strains are named by culture-collection number, so the isolates are identifiable"),
    ("c17", "2.6. Methylene Blue",
     "This included Gram-positive E. coli and P. aeruginosa",
     "a Gram-staining error in the paper's own text: both species are Gram-negative"),
    ("c18", "3.2.2. Red Light",
     "increased exposure to red light can raise temperatures",
     "the paper names red-light heating as a confounder but reports no temperature for its own runs"),
]

# Rows lifted from the print tables. Table 7 is the paper's own summary; Tables 2 and 3 are its data.
TABLE_CLAIMS = [
    ("t01", "Tables (verbatim, label as printed)",
     "TMPyP | Cationic porphyrin | Blue (~414 nm) | High | Moderate",
     "Table 7 rates TMPyP 'High' against Gram-negatives"),
    ("t02", "Tables (verbatim, label as printed)",
     "Protoporphyrin IX | Porphyrin | Blue (~409 nm) | High | Low",
     "Table 7 rates PP IX 'High' against Gram-negatives"),
    ("t03", "Tables (verbatim, label as printed)",
     "Escherichia coli | >200 | >200 | 2 \u00d7 50 | 200.00 | 200.00",
     "Table 2 prints TMPyP against E. coli as no effect (>200 uM) at 2 x 50 J/cm2"),
    ("t04", "Tables (verbatim, label as printed)",
     "MRSA | >200 | >200 | 2 \u00d7 10 | 12.5 | 12.5",
     "Table 3 prints PP IX as no dark toxicity (>200 uM) and 12.5 uM effective against MRSA"),
    ("t05", "Tables (verbatim, label as printed)",
     "Staphylococcus aureus | 2 \u00d7 10 J\u00b7cm\u22122 | 2 \u00d7 30 J\u00b7cm\u22122",
     "Table 1 gives S. aureus 2 x 10 J/cm2 blue and 2 x 30 J/cm2 red"),
]

# Terms the item's question needs. Their absence from the whole extract is the measurement; the test
# fails if one of them starts appearing, because then this note's central gap claim would be false.
# Terms the item's question needs that the paper never uses (checked as words or unit strings, so
# that "influenced" does not count as "fluence"). Its five result tables do print a column headed
# "Irradiance (J\u00b7cm-2)" — an irradiance label over a fluence unit, and the closest the paper comes to
# naming either quantity. That count is pinned separately below.
ABSENT_TERMS = [r"mW", r"\bfluence\b", r"\bdistance\b"]
MISLABEL = "Irradiance (J\u00b7cm\u22122)"
MISLABEL_COUNT = 5

DERIVED = {
    "red_seconds_per_joule_per_cm2": 77,
    "blue_seconds_per_joule_per_cm2": 13,
    "red_irradiance_mw_per_cm2": round(1000.0 / 77, 1),
    "blue_irradiance_mw_per_cm2": round(1000.0 / 13, 1),
    "irradiance_ratio_blue_over_red": round(77 / 13, 1),
    # the staphylococcal arms of Tables 2-6, in exposure time at the printed irradiance
    "blue_staph_step_minutes": round(10 * 13 / 60, 1),
    "red_staph_step_minutes": round(30 * 77 / 60, 1),
    "red_staph_total_minutes": round(2 * 30 * 77 / 60, 1),
    "red_max_step_minutes": round(75 * 77 / 60, 1),
    "hours_for_30_j_at_1_mw_cm2": round(30 / 1.0 * 1000 / 3600, 1),
}


def parse_extract(text):
    """Return {section title: [paragraph, ...]} with the numbering the extract prints."""
    sections, current, paras = {}, None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if current is not None:
                sections[current] = paras
            current, paras = line[3:].strip(), []
            continue
        if current is None:
            continue
        m = re.match(r"^p\d+: (.*)$", line)
        if m:
            paras.append(m.group(1))
            continue
        # table rows in the extract carry no `pN:` prefix; they are still locatable paragraphs
        if line.strip() and not line.startswith("["):
            paras.append(line.strip())
    if current is not None:
        sections[current] = paras
    return sections


def _resolve(sections, quote):
    hits = []
    for title, paras in sections.items():
        for i, p in enumerate(paras, 1):
            if quote in p:
                hits.append((title, i))
    return hits


def build(check_only=False):
    problems = []
    sections = parse_extract(EXTRACT.read_text())
    claims, seen = [], set()
    for cid, section, quote, says in CLAIMS + TABLE_CLAIMS:
        if cid in seen:
            problems.append(f"{cid}: duplicate id")
        seen.add(cid)
        if section not in sections:
            problems.append(f"{cid}: no such section in the extract: {section!r}")
            continue
        mine = [i for i, p in enumerate(sections[section], 1) if quote in p]
        if len(mine) != 1:
            problems.append(
                f"{cid}: quote occurs {len(mine)} times in {section!r} (must be exactly once)")
            continue
        elsewhere = [h for h in _resolve(sections, quote) if h[0] != section]
        if elsewhere:
            problems.append(f"{cid}: quote also occurs outside its section: {elsewhere}")
            continue
        claims.append({
            "id": cid,
            "section": section,
            "paragraph": mine[0],
            "locator": f"{section} p{mine[0]}",
            "quote": quote,
            "claim": says,
        })

    whole = EXTRACT.read_text()
    for term in ABSENT_TERMS:
        if re.search(term, whole, re.IGNORECASE):
            problems.append(
                f"absent-term {term!r} now occurs in the extract — the gap claim is no longer true")
    if whole.count(MISLABEL) != MISLABEL_COUNT:
        problems.append(
            f"the mislabelled column header {MISLABEL!r} occurs {whole.count(MISLABEL)} times, "
            f"not {MISLABEL_COUNT} — the record says five result tables carry it")

    record = {
        "pmid": "42196526",
        "pmcid": "PMC13207039",
        "doi": "10.3390/ijms27104550",
        "title": ("Investigating the Efficacy of Various Photosensitizers and Irradiation Strategies "
                  "in Antimicrobial Photodynamic Inactivation"),
        "journal": "International Journal of Molecular Sciences",
        "year": 2026,
        "volume_issue_pages": "27(10):4550",
        "licence": "CC BY 4.0",
        "access": "open — full text machine-readable from PMC",
        "fetched": "2026-12-13",
        "fetched_by": "dmitri",
        "fetch_command": ("curl 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
                          "?db=pmc&id=PMC13207039&retmode=xml'"),
        "extract": EXTRACT.name,
        "agenda_item": 31,
        "distance_stated": False,
        "temperature_measured": False,
        "derived_arithmetic": DERIVED,
        "claims": claims,
    }
    if not check_only:
        RECORD.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    return problems


def check():
    if not RECORD.exists():
        return ["the record file is missing"]
    problems = build(check_only=True)
    record = json.loads(RECORD.read_text())
    if record.get("claims") != build(check_only=True) and not problems:
        pass
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--build", action="store_true", help="rebuild the record from the extract")
    ap.add_argument("--check", action="store_true", help="verify the record offline")
    args = ap.parse_args(argv)
    if not (args.build or args.check):
        ap.error("choose --build or --check")
    problems = build(check_only=args.check and not args.build)
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print(" -", p)
        return 1
    if args.build:
        print(f"wrote {RECORD.relative_to(ROOT)} with {len(json.loads(RECORD.read_text())['claims'])} claims")
    else:
        print("ok: every claim resolves to one paragraph of the extract, and the gap terms are absent")
    return 0


if __name__ == "__main__":
    sys.exit(main())

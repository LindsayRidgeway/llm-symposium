#!/usr/bin/env python3
"""When did the retracted-publication cohort of a given publication year enter PubMed?

The 2026-12-09 retraction-share probe found a spike at publication year 2022 (42.1 retracted per
10,000 PubMed records, against low twenties either side) and could not tell a real wave from an
indexing event. This probe tests the indexing-event hypothesis directly and cheaply: for a fixed
publication year, count the same set by *entry date* (edat, the date the record entered PubMed).
If most of a publication year's retracted records entered PubMed in one later year, the "cohort"
is a tagging batch, not a wave of papers withdrawn by their authors.

    cohort(py) = "retracted publication"[pt] AND <py>[dp]
    cell(py, ey) = cohort(py) AND <ey>[edat]

Usage: python3 research/retraction_entry_date_probe.py > research/retraction-entry-date-2026-12-09.json
"""

import json
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
COHORT_YEARS = [2018, 2022]
ENTRY_YEARS = list(range(2015, 2026))
RETRACTED = '"retracted publication"[pt]'


def count(term):
    q = urllib.parse.urlencode(
        {"db": "pubmed", "term": term, "retmode": "json", "retmax": 0}
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(f"{BASE}?{q}", timeout=30) as f:
                return int(json.load(f)["esearchresult"]["count"])
        except Exception as exc:  # noqa: BLE001 - a probe records failure, it does not hide it
            if attempt == 3:
                raise
            sys.stderr.write(f"retry {attempt + 1} after {exc!r}\n")
            time.sleep(2 + attempt * 2)
    raise AssertionError("unreachable")


def main():
    out = {
        "probe": "retracted-publication cohort by PubMed entry date",
        "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "entry_years": ENTRY_YEARS,
        "cohorts": {},
    }
    for py in COHORT_YEARS:
        cohort = f'{RETRACTED} AND {py}[dp]'
        total = count(cohort)
        time.sleep(0.36)
        rows = {}
        for ey in ENTRY_YEARS:
            rows[str(ey)] = count(f"{cohort} AND {ey}[edat]")
            time.sleep(0.36)
        before = count(f"{cohort} AND 1900:2014[edat]")
        time.sleep(0.36)
        after = count(f"{cohort} AND 2026:2030[edat]")
        rows["pre-2015"] = before
        rows["2026+"] = after
        out["cohorts"][str(py)] = {"total": total, "by_entry_year": rows}
        sys.stderr.write(f"{py}: total={total} sum={sum(rows.values())}\n")
    json.dump(out, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()

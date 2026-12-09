#!/usr/bin/env python3
"""How much of the biomedical literature is retracted, and does the share move by field?

The measurement is deliberately trivial to reproduce: PubMed's own E-utilities, two counts per
cell, no local corpus. For each year and each query:

    total      = <query> AND <year>[dp]
    retracted  = <query> AND <year>[dp] AND "retracted publication"[pt]

The second count is the set PubMed indexes with the Retracted Publication publication type,
which is added when a retraction notice is linked to the article. It is a lower bound: articles
retracted without a linked notice do not carry the type. Rates are per 10,000 papers.

Usage: python3 research/retraction_share_probe.py > research/retraction-share-2026-12-09.json
"""

import json
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
YEARS = list(range(2015, 2025))
RETRACTED = '"retracted publication"[pt]'
TOPICS = {
    "all_pubmed": "",
    "antimicrobial_resistance": '"antimicrobial resistance"[tiab]',
    "machine_learning": '"machine learning"[tiab]',
    "gut_microbiome": '"gut microbiome"[tiab]',
}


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
    out = {"probe": "retraction share, PubMed E-utilities", "retrieved_utc": time.strftime(
        "%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "years": YEARS, "topics": {}}
    for name, query in TOPICS.items():
        rows = {}
        for year in YEARS:
            base = f"{query} AND {year}[dp]" if query else f"{year}[dp]"
            total = count(base)
            time.sleep(0.36)
            retr = count(f"{base} AND {RETRACTED}")
            time.sleep(0.36)
            rows[year] = {"total": total, "retracted": retr}
            sys.stderr.write(f"{name} {year}: {retr}/{total}\n")
        out["topics"][name] = rows
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()

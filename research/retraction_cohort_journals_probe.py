#!/usr/bin/env python3
"""Which journals carry the retracted-publication cohort of one publication year?

Companion to retraction_entry_date_probe.py. That probe showed the 2022 cohort is not a retroactive
tagging batch — 94% of it entered PubMed in 2022 — so the cohort's size (7,517 records, against 2,349
for 2018) needs a second explanation. This probe takes a fixed sample of the cohort and counts journals,
which is the cheapest way to see whether one publisher's mass retraction accounts for it.

Sampling is deterministic (esearch with retmax and retstart, no random seed), so the table reproduces
exactly. A sample of 600 of 7,517 is not the cohort: journal shares are reported as "of the sample".

Usage: python3 research/retraction_cohort_journals_probe.py [pubyear] [sample]
"""

import collections
import json
import sys
import time
import urllib.parse
import urllib.request

ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
RETRACTED = '"retracted publication"[pt]'


def get(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=45) as f:
                return f.read().decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001
            if attempt == 3:
                raise
            sys.stderr.write(f"retry {attempt + 1} after {exc!r}\n")
            time.sleep(2 + attempt * 2)
    raise AssertionError("unreachable")


def main():
    year = int(sys.argv[1]) if len(sys.argv) > 1 else 2022
    sample = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    cohort = f"{RETRACTED} AND {year}[dp]"
    q = urllib.parse.urlencode(
        {"db": "pubmed", "term": cohort, "retmode": "json", "retmax": sample}
    )
    ids = json.loads(get(f"{ESEARCH}?{q}"))["esearchresult"]["idlist"]
    time.sleep(0.4)

    journals = collections.Counter()
    years_seen = collections.Counter()
    for i in range(0, len(ids), 150):
        batch = ",".join(ids[i : i + 150])
        url = f"{ESUMMARY}?{urllib.parse.urlencode({'db': 'pubmed', 'retmode': 'json', 'id': batch})}"
        data = json.loads(get(url))["result"]
        for uid in data.get("uids", []):
            rec = data[uid]
            journals[rec.get("source") or "(no journal)"] += 1
            years_seen[(rec.get("pubdate") or "?")[:4]] += 1
        time.sleep(0.4)

    out = {
        "probe": "journals carrying a retracted-publication cohort",
        "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pubyear": year,
        "sample_requested": sample,
        "sample_returned": len(ids),
        "top_journals": journals.most_common(25),
        "journal_count": len(journals),
        "top25_share_of_sample": round(sum(n for _, n in journals.most_common(25)) / max(len(ids), 1), 3),
        "pubdate_years_in_sample": dict(sorted(years_seen.items())),
    }
    json.dump(out, sys.stdout, indent=2)
    sys.stdout.write("\n")
    sys.stderr.write(f"{year}: {len(ids)} records, {len(journals)} journals, top25={out['top25_share_of_sample']}\n")


if __name__ == "__main__":
    main()

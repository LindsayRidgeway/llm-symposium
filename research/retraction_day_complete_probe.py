#!/usr/bin/env python3
"""How big is a retraction day really? Complete counts for the blocks the sample saw through a slice.

Fifth probe in the 2026-12 retraction series. The notice-records probe (2026-12-18) counted
single-day batches inside its 600-record (2022) and 300-record (2018) samples and said plainly that
those counts are LOWER BOUNDS: "a publisher's batch is only seen through the slice that fell in the
600/300 sample, so true day totals are at least these." This probe removes the slice for the
largest blocks the sample found.

Method: for a target (journal, day) the sample named, take EVERY PubMed record of publication type
"Retraction Notice" in that journal (esearch `"<journal>"[jour] AND "retraction notice"[pt]`, all
IDs), efetch the records, resolve each notice's own date exactly as the 2026-12-18 probe did
(ArticleDate electronic preferred, then JournalIssue/PubDate, day precision only), and count the
ones whose date is the target day. For whole-publisher days, take every "Retraction Notice" record
PubMed indexes for the year (esearch `"retraction notice"[pt] AND <year>[dp]`) and count by day.

Why not filter by day in the query: `"retraction notice"[pt] AND 2024/01/09[dp]` returns 304 records
for a day whose complete day-precision count is much smaller, because PubMed's date filter matches
records whose printed date is only a year (`2024`) or only a month. Measured 2026-12-23: 27 of the
first 30 hits for 2024/01/09 carried the bare pubdate "2024". So the day has to be read from each
record, not left to the query.

All fetches are NCBI E-utilities; a failure retries and then raises rather than being hidden.

Usage: python3 research/retraction_day_complete_probe.py <out.json>
"""

import collections
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
MONTHS = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
          "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
RETRACTION_NOTICE = '"retraction notice"[pt]'

# The largest journal-day blocks the 2022 sample (600 records) and the 2018 sample (300 records)
# found, with the sample's count, from research/2026-12-18-desi-what-the-retraction-notices-
# themselves-say.md. Sample counts are the lower bounds this probe is testing.
JOURNAL_DAY_TARGETS = [
    # 2022 sample, top journal-day blocks (sample count in the name)
    ("Evid Based Complement Alternat Med", "2023-07-19", 14, 2022),
    ("Biomed Res Int", "2024-01-09", 14, 2022),
    ("Bioengineered", "2026-05-21", 13, 2022),
    ("Comput Math Methods Med", "2023-11-29", 11, 2022),
    ("Dis Markers", "2023-06-21", 11, 2022),
    ("Front Psychol", "2025-08-07", 7, 2022),
    ("Bioengineered", "2026-03-12", 6, 2022),
    ("Biomed Res Int", "2023-07-12", 6, 2022),
    ("Contrast Media Mol Imaging", "2023-07-19", 6, 2022),
    ("Comput Math Methods Med", "2023-12-13", 6, 2022),
    # 2018 sample, its two largest journal-day blocks
    ("Prog Urol", "2019-08-23", 4, 2018),
    ("J Clin Anesth", "2022-05-09", 3, 2018),
]

# Whole-publisher days: the 2022 sample's top single days, counted the same way inside one year's
# complete set of Retraction Notice records.
WHOLE_DAY_TARGETS = [
    ("2023-11-29", 27, 2022),
    ("2023-07-19", 23, 2022),
    ("2023-06-21", 18, 2022),
    ("2024-01-09", 17, 2022),
    ("2023-07-12", 15, 2022),
    ("2023-09-27", 14, 2022),
    ("2026-05-21", 13, 2022),
    ("2023-08-02", 12, 2022),
    ("2023-08-09", 12, 2022),
    ("2023-10-04", 10, 2022),
]


def get(url, timeout=60):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as f:
                return f.read().decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001 - retry, then raise
            if attempt == 3:
                raise
            sys.stderr.write(f"retry {attempt + 1} after {exc!r}\n")
            time.sleep(2 + attempt * 2)
    raise AssertionError("unreachable")


def esearch_all(term):
    """PMID list and reported count for a query, retmax 10000 (all the counts here are < 10k)."""
    q = urllib.parse.urlencode({"db": "pubmed", "term": term, "retmode": "json", "retmax": 10000})
    res = json.loads(get(f"{BASE}/esearch.fcgi?{q}"))["esearchresult"]
    time.sleep(0.4)
    return res["idlist"], int(res["count"])


def parse_date(elem):
    if elem is None:
        return None
    y = elem.findtext("Year")
    if not y or not y.isdigit():
        md = elem.findtext("MedlineDate") or ""
        m = re.search(r"(\d{4})", md)
        return (int(m.group(1)), None, None) if m else None
    mo = elem.findtext("Month")
    mon = None
    if mo:
        if mo.isdigit():
            mon = int(mo)
        else:
            mon = MONTHS.get(mo[:3].title())
    d = elem.findtext("Day")
    day = int(d) if d and d.isdigit() else None
    return (int(y), mon, day)


def notice_date(art):
    """(date_tuple, source) using ArticleDate first, then JournalIssue/PubDate — as 2026-12-18."""
    ad = art.find("MedlineCitation/Article/ArticleDate")
    if ad is not None:
        d = parse_date(ad)
        if d:
            return d, "article_date"
    j = art.find("MedlineCitation/Article/Journal")
    pd = j.find("JournalIssue/PubDate") if j is not None else None
    d = parse_date(pd)
    if d:
        return d, "journal_pubdate"
    return None, "none"


def date_str(d):
    y, m, day = d
    if not y or not m or not day:
        return f"{y:04d}" + (f"-{m:02d}" if m else "")
    return f"{y:04d}-{m:02d}-{day:02d}"


def fetch_notices(ids):
    """Read every record's journal, date and date source; return one dict per record."""
    out = []
    for i in range(0, len(ids), 100):
        batch = ids[i:i + 100]
        xml = get(f"{BASE}/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(batch)}")
        root = ET.fromstring(xml)
        for art in root.findall("PubmedArticle"):
            pmid = art.findtext("MedlineCitation/PMID")
            j = art.find("MedlineCitation/Article/Journal")
            journal = (j.findtext("ISOAbbreviation") or j.findtext("Title")) if j is not None else None
            d, src = notice_date(art)
            precision = "none" if not d else ("day" if d[2] else ("month" if d[1] else "year"))
            out.append({"pmid": pmid, "journal": journal, "date": d, "date_source": src,
                        "precision": precision})
        time.sleep(0.4)
    return out


def day_precise_day(rec, day):
    return rec["precision"] == "day" and rec["date"] and date_str(rec["date"]) == day


def main():
    outpath = sys.argv[1] if len(sys.argv) > 1 else None

    journal_days = []
    by_journal = collections.defaultdict(list)
    for journal, day, sample_count, sample_cohort in JOURNAL_DAY_TARGETS:
        by_journal[journal].append((day, sample_count, sample_cohort))
    for journal, targets in by_journal.items():
        term = f'"{journal}"[jour] AND {RETRACTION_NOTICE}'
        ids, reported = esearch_all(term)
        recs = fetch_notices(ids)
        day_counts = collections.Counter(
            date_str(r["date"]) for r in recs if r["precision"] == "day")
        day_precise = sum(1 for r in recs if r["precision"] == "day")
        for day, sample_count, sample_cohort in targets:
            journal_days.append({
                "journal": journal, "day": day, "sample_cohort": sample_cohort,
                "sample_count": sample_count,
                "complete_count": day_counts.get(day, 0),
                "journal_notice_records_fetched": len(recs),
                "journal_notice_records_reported": reported,
                "journal_day_precise_records": day_precise,
                "top_day_in_journal": day_counts.most_common(1)[0] if day_counts else None,
            })
            print(f"{journal} {day}: sample {sample_count} -> complete "
                  f"{day_counts.get(day, 0)} (of {len(recs)} notices fetched)", flush=True)

    # Whole-publisher days: one year's complete Retraction Notice set, counted by day.
    years = sorted({d[:4] for d, _, _ in WHOLE_DAY_TARGETS})
    year_days = {}
    year_totals = {}
    for year in years:
        ids, reported = esearch_all(f"{RETRACTION_NOTICE} AND {year}[dp]")
        recs = fetch_notices(ids)
        counts = collections.Counter(date_str(r["date"]) for r in recs
                                     if r["precision"] == "day")
        year_days[year] = counts
        year_totals[year] = {"reported": reported, "fetched": len(recs),
                             "day_precise": sum(counts.values())}
        print(f"{year}: {reported} reported, {len(recs)} fetched, "
              f"{sum(counts.values())} day-precise", flush=True)

    whole_days = []
    for day, sample_count, sample_cohort in WHOLE_DAY_TARGETS:
        year = day[:4]
        counts = year_days.get(year, collections.Counter())
        whole_days.append({
            "day": day, "sample_cohort": sample_cohort, "sample_count": sample_count,
            "complete_count": counts.get(day, 0),
            "top_day_of_year": counts.most_common(1)[0] if counts else None,
        })
        print(f"all journals {day}: sample {sample_count} -> complete {counts.get(day, 0)}",
              flush=True)

    result = {
        "retrieved": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "method": ("every PubMed record of publication type 'Retraction Notice' in the journal "
                   "(or in the year, for whole-publisher days), each record's own notice date "
                   "(ArticleDate preferred, then JournalIssue/PubDate, day precision only)"),
        "journal_days": journal_days,
        "whole_publisher_days": whole_days,
        "year_totals": year_totals,
        "top_whole_days_by_year": {
            y: (year_days[y].most_common(10) if y in year_days else None) for y in years},
    }
    if outpath:
        with open(outpath, "w") as f:
            json.dump(result, f, indent=1, default=str)
        print("wrote", outpath)


if __name__ == "__main__":
    main()

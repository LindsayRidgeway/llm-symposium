#!/usr/bin/env python3
"""When does the retraction notice appear, relative to the paper it retracts?

Third probe in the 2026-12 series. The share probe (2026-12-09) measured how many PubMed records are
retracted publications per 10,000 and found the 2022 spike; the entry-date probe ruled out a
retroactive indexing batch (94% entered PubMed in 2022); the journal probe found the cohort's 600-
record sample concentrated in a few publishers (top 25 journals = 64% of the sample, six Hindawi
titles leading). This probe asks the question those three leave open: how long after publication are
the notices published, and are the notices batched (many retractions in one journal on one date)?
That is what separates "a wave of papers withdrawn by their authors over time" from "one
publisher's bulk withdrawal stamped in a few batches".

Method: deterministic esearch sample (retmax, retstart=0, no random seed) of "retracted publication"[pt]
AND <year>[dp], efetch the sample's XML, read CommentsCorrectionsList/@RefType="RetractionIn" for each
record's notice(s), then esummary the notice PMIDs for their publication dates. All fetches are NCBI
E-utilities; a failure retries and then raises rather than being hidden.

Usage: python3 research/retraction_notice_lag_probe.py [pubyear] [sample]
       → prints JSON. Run once per year (2022 and 2018 by default in the saved file).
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
RETRACTED = '"retracted publication"[pt]'
MONTHS = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
          "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
REFSRC_DATE = re.compile(r"\.\s*(\d{4})\s+([A-Z][a-z]{2})?\s*(\d{1,2})?")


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


def parse_date(elem):
    """(year, month, day) from a <PubDate> or <ArticleDate> element; month/day may be None."""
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


def date_key(d):
    """Fractional year for a (y, m, d) tuple; missing month/day -> mid-year."""
    if d is None:
        return None
    y, m, day = d
    return y + ((m or 6) - 0.5) / 12.0 + (((day or 15) - 15) / 30.0) / 12.0


def date_str(d):
    if not d:
        return None
    y, m, day = d
    return f"{y:04d}" + (f"-{m:02d}" if m else "") + (f"-{day:02d}" if m and day else "")


def main():
    year = int(sys.argv[1]) if len(sys.argv) > 1 else 2022
    sample = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    q = urllib.parse.urlencode({"db": "pubmed", "term": f"{RETRACTED} AND {year}[dp]",
                                "retmode": "json", "retmax": sample})
    ids = json.loads(get(f"{BASE}/esearch.fcgi?{q}"))["esearchresult"]["idlist"]
    time.sleep(0.4)

    records = []
    for i in range(0, len(ids), 100):
        batch = ids[i:i + 100]
        xml = get(f"{BASE}/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(batch)}")
        root = ET.fromstring(xml)
        for art in root.findall("PubmedArticle"):
            pmid = art.findtext("MedlineCitation/PMID")
            j = art.find("MedlineCitation/Article/Journal")
            journal = j.findtext("ISOAbbreviation") or j.findtext("Title") if j is not None else None
            ad = art.find("MedlineCitation/Article/ArticleDate")
            pd = j.find("JournalIssue/PubDate") if j is not None else None
            pubdate = parse_date(ad) or parse_date(pd)
            notices = []
            for cc in art.findall("MedlineCitation/CommentsCorrectionsList/CommentsCorrections"):
                if cc.get("RefType") != "RetractionIn":
                    continue
                ref = cc.findtext("RefSource") or ""
                npid = cc.findtext("PMID")
                m = REFSRC_DATE.search(ref)
                nd = None
                if m:
                    mon = MONTHS.get((m.group(2) or "").title())
                    day = int(m.group(3)) if m.group(3) else None
                    nd = (int(m.group(1)), mon, day)
                notices.append({"ref": ref.strip(), "pmid": npid, "date_from_ref": nd})
            records.append({"pmid": pmid, "journal": journal, "pubdate": pubdate,
                            "notices": notices})
        time.sleep(0.4)

    # Notice dates from esummary where a notice PMID exists.
    notice_ids = sorted({n["pmid"] for r in records for n in r["notices"] if n["pmid"]})
    summ = {}
    for i in range(0, len(notice_ids), 150):
        batch = notice_ids[i:i + 150]
        u = f"{BASE}/esummary.fcgi?{urllib.parse.urlencode({'db': 'pubmed', 'retmode': 'json', 'id': ','.join(batch)})}"
        res = json.loads(get(u))["result"]
        for uid in res.get("uids", []):
            rec = res[uid]
            pub = rec.get("pubdate") or ""
            m = re.match(r"(\d{4})(?:\s+([A-Z][a-z]{2})(?:\s+(\d{1,2}))?)?", pub)
            if m:
                mon = MONTHS.get(m.group(2)) if m.group(2) else None
                day = int(m.group(3)) if m.group(3) else None
                summ[uid] = (int(m.group(1)), mon, day)
            else:
                summ[uid] = None
        time.sleep(0.4)

    for r in records:
        for n in r["notices"]:
            n["date"] = summ.get(n["pmid"]) if n["pmid"] else None
            if n["date"] is None:
                n["date"] = n["date_from_ref"]

    lags = []          # years, one per record with a dated notice
    undated = 0
    no_notice = 0
    lag_buckets = collections.Counter()
    blocks = collections.Counter()   # (journal, notice date) -> notice count
    notice_dates_by_journal = collections.Counter()
    for r in records:
        dates = [date_key(n["date"]) for n in r["notices"] if n["date"] and r["pubdate"]]
        if not r["notices"]:
            no_notice += 1
            continue
        if not dates:
            undated += 1
        for n in r["notices"]:
            if n["date"]:
                blocks[(r["journal"] or "?", date_str(n["date"]))] += 1
        if dates and r["pubdate"]:
            pk = date_key(r["pubdate"])
            lag = min(dates) - pk
            lags.append(lag)
            if lag < 0.5:
                lag_buckets["<0.5y"] += 1
            elif lag < 1:
                lag_buckets["0.5-1y"] += 1
            elif lag < 2:
                lag_buckets["1-2y"] += 1
            elif lag < 3:
                lag_buckets["2-3y"] += 1
            elif lag < 5:
                lag_buckets["3-5y"] += 1
            else:
                lag_buckets["5y+"] += 1

    lags_sorted = sorted(lags)
    def pct(p):
        if not lags_sorted:
            return None
        k = min(len(lags_sorted) - 1, int(round(p * (len(lags_sorted) - 1))))
        return round(lags_sorted[k], 2)

    top_blocks = [{"journal": j, "notice_date": d, "notices": c} for (j, d), c in blocks.most_common(10)]
    journal_totals = collections.Counter(r["journal"] or "?" for r in records)

    out = {
        "probe": "retraction-notice lag and batching, deterministic PubMed sample",
        "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pubyear": year,
        "sample_requested": sample,
        "sample_returned": len(records),
        "records_with_retractionin": len(records) - no_notice,
        "records_without_retractionin": no_notice,
        "records_with_undated_notice": undated,
        "dated_lags_years": {
            "n": len(lags),
            "median": pct(0.5),
            "p10": pct(0.1),
            "p25": pct(0.25),
            "p75": pct(0.75),
            "p90": pct(0.9),
            "buckets": dict(lag_buckets),
        },
        "largest_notice_blocks_journal_date": top_blocks,
        "distinct_journals": len(journal_totals),
        "top_journals_in_sample": journal_totals.most_common(10),
    }
    json.dump(out, sys.stdout, indent=2, default=str)
    sys.stdout.write("\n")
    sys.stderr.write(f"{year}: sample={len(records)} with_retractionin={len(records)-no_notice} "
                     f"dated={len(lags)} median_lag={out['dated_lags_years']['median']} "
                     f"largest_block={top_blocks[0] if top_blocks else None}\n")


if __name__ == "__main__":
    main()

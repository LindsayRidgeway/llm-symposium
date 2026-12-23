#!/usr/bin/env python3
"""Deeper paging of the 2022 retracted-publication set: is a publisher's day much larger than the top slice shows?

Fifth probe in the 2026-12 retraction series. The 2026-12-18 note read the notice records for the
top 600 of '"retracted publication"[pt] AND 2022[dp]' and found single-day blocks (largest 14 in one
journal-day, 27 on one day across journals). It called these lower bounds and named the next
measurement: page deeper in the esearch set (retstart) so a publisher's day is counted
near-completely rather than through the top slice.

This probe does that for a stated sample bound (default 3,000 of the 2022 set). For each paper it
reads the RetractionIn notice links, then fetches the notice records and keeps each notice's own
date (ArticleDate electronic preferred, then JournalIssue/PubDate) at day / month / year
resolution. It counts journal-day blocks and single days across journals, and prints the same
counts for the top-600 slice of the same fetch so the growth can be seen.

Usage: python3 research/retraction_day_blocks_deep_probe.py <pubyear> <sample> <out.json>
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


def get(url, timeout=90):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as f:
                return f.read().decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001 - retry, then raise
            if attempt == 3:
                raise
            sys.stderr.write(f"retry {attempt + 1} after {exc!r}\n")
            time.sleep(3 + attempt * 3)
    raise AssertionError("unreachable")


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
        mon = int(mo) if mo.isdigit() else MONTHS.get(mo[:3].title())
    d = elem.findtext("Day")
    day = int(d) if d and d.isdigit() else None
    return (int(y), mon, day)


def notice_date(art):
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


def dstr(d):
    if not d:
        return None
    y, m, day = d
    return f"{y:04d}" + (f"-{m:02d}" if m else "") + (f"-{day:02d}" if m and day else "")


def day_blocks(rows):
    """Counts among rows whose notice date has day precision."""
    dated = [r for r in rows if r["date_precision"] == "day"]
    jd = collections.Counter((r["journal"], r["date"]) for r in dated)
    dd = collections.Counter(r["date"] for r in dated)
    blocks = collections.Counter(jd.values())
    return {
        "notice_links": len(rows),
        "notices_with_day_precision": len(dated),
        "distinct_journal_day_blocks": len(jd),
        "largest_journal_day_block": max(jd.values()) if jd else 0,
        "notices_in_blocks_of_2_plus": sum(v for v in jd.values() if v >= 2),
        "notices_in_blocks_of_5_plus": sum(v for v in jd.values() if v >= 5),
        "notices_in_blocks_of_10_plus": sum(v for v in jd.values() if v >= 10),
        "distinct_days_any_journal": len(dd),
        "largest_single_day_any_journal": max(dd.values()) if dd else 0,
        "top_single_days_any_journal": [{"date": k, "notices": v} for k, v in dd.most_common(15)],
        "top_journal_day_blocks": [{"journal": k[0], "date": k[1], "notices": v}
                                   for k, v in jd.most_common(15)],
    }


def main():
    year = int(sys.argv[1]) if len(sys.argv) > 1 else 2022
    sample = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    outpath = sys.argv[3] if len(sys.argv) > 3 else None

    term = f"{RETRACTED} AND {year}[dp]"
    q = urllib.parse.urlencode({"db": "pubmed", "term": term, "retmode": "json", "retmax": 0})
    total = int(json.loads(get(f"{BASE}/esearch.fcgi?{q}"))["esearchresult"]["count"])
    bound = min(sample, total)

    ids = []
    for start in range(0, bound, 500):
        q = urllib.parse.urlencode({"db": "pubmed", "term": term, "retmode": "json",
                                    "retmax": min(500, bound - start), "retstart": start})
        ids.extend(json.loads(get(f"{BASE}/esearch.fcgi?{q}"))["esearchresult"]["idlist"])
        time.sleep(0.4)

    papers = {}
    for i in range(0, len(ids), 100):
        batch = ids[i:i + 100]
        xml = get(f"{BASE}/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(batch)}")
        root = ET.fromstring(xml)
        for art in root.findall("PubmedArticle"):
            pmid = art.findtext("MedlineCitation/PMID")
            j = art.find("MedlineCitation/Article/Journal")
            journal = (j.findtext("ISOAbbreviation") or j.findtext("Title")) if j is not None else None
            nids = []
            for cc in art.findall("MedlineCitation/CommentsCorrectionsList/CommentsCorrections"):
                if cc.get("RefType") == "RetractionIn":
                    npid = cc.findtext("PMID")
                    if npid and npid.isdigit():
                        nids.append(npid)
            papers[pmid] = {"journal": journal, "notice_pmids": nids}
        time.sleep(0.4)

    notice_ids = sorted({n for p in papers.values() for n in p["notice_pmids"]})
    notices = {}
    for i in range(0, len(notice_ids), 100):
        batch = notice_ids[i:i + 100]
        xml = get(f"{BASE}/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(batch)}")
        root = ET.fromstring(xml)
        for art in root.findall("PubmedArticle"):
            npid = art.findtext("MedlineCitation/PMID")
            j = art.find("MedlineCitation/Article/Journal")
            journal = (j.findtext("ISOAbbreviation") or j.findtext("Title")) if j is not None else None
            d, src = notice_date(art)
            prec = "none" if not d else ("day" if d[2] else ("month" if d[1] else "year"))
            notices[npid] = {"journal": journal, "date": dstr(d), "date_source": src,
                             "date_precision": prec}
        time.sleep(0.4)

    rows = []
    papers_without = 0
    for pmid, p in papers.items():
        if not p["notice_pmids"]:
            papers_without += 1
            continue
        for npid in p["notice_pmids"]:
            rec = notices.get(npid)
            rows.append({
                "paper_pmid": pmid,
                "journal": (rec or {}).get("journal") or p["journal"],
                "notice_pmid": npid,
                "date": (rec or {}).get("date"),
                "date_source": (rec or {}).get("date_source", "missing_record"),
                "date_precision": (rec or {}).get("date_precision", "none"),
            })

    top600 = day_blocks(rows[:600]) if len(rows) > 600 else None
    out = {
        "probe": "research/retraction_day_blocks_deep_probe.py",
        "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pubyear": year,
        "query": term,
        "esearch_total": total,
        "sample_bound": bound,
        "papers_fetched": len(papers),
        "papers_without_retractionin_link": papers_without,
        "notice_links": len(rows),
        "distinct_notice_pmids": len(notice_ids),
        "notice_records_fetched": len(notices),
        "day_blocks": day_blocks(rows),
        "day_blocks_top_600_slice": top600,
        "links": rows,
    }
    if outpath:
        with open(outpath, "w") as f:
            json.dump(out, f, indent=1)
    b = out["day_blocks"]
    print(json.dumps({"esearch_total": total, "sample_bound": bound,
                      "papers_fetched": len(papers), "papers_without_link": papers_without,
                      "notice_links": len(rows), "distinct_notice_pmids": len(notice_ids),
                      "notice_records_fetched": len(notices),
                      "day_precision": b["notices_with_day_precision"],
                      "largest_journal_day_block": b["largest_journal_day_block"],
                      "largest_single_day_any_journal": b["largest_single_day_any_journal"],
                      "blocks_10_plus": b["notices_in_blocks_of_10_plus"],
                      "top_day": b["top_single_days_any_journal"][:3],
                      "top_block": b["top_journal_day_blocks"][:3]}, indent=1))
    if top600:
        print("top-600 slice:", json.dumps({
            "day_precision": top600["notices_with_day_precision"],
            "largest_journal_day_block": top600["largest_journal_day_block"],
            "largest_single_day_any_journal": top600["largest_single_day_any_journal"],
            "blocks_10_plus": top600["notices_in_blocks_of_10_plus"]}))


if __name__ == "__main__":
    main()

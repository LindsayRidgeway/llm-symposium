#!/usr/bin/env python3
"""What do the retraction notices themselves say, and when were they published?

Fourth probe in the 2026-12 retraction series. The lag probe (2026-12-17) read notice dates from
esummary, where PubMed often prints only a year, so its "blocks" were mostly journal-years and its
note named the next measurement: fetch the notice records themselves (their PMIDs are in the
paper-side XML), count single-day notice batches, and read what the notices say.

This probe does that. It takes the same deterministic sample ("retracted publication"[pt] AND
<year>[dp], retmax from the top of the set), efetches each retracted paper's PubMed XML to get the
linked RetractionIn notice PMIDs, then efetches the notice records themselves and reads:

  - the notice's own date: ArticleDate (electronic) preferred, then JournalIssue/PubDate, with
    the resolution kept (day / month / year);
  - what the record says: publication type, title prefix, abstract text (PubMed carries a
    one-line statement such as "[This retracts the article DOI: ...]." ), and the RetractionOf
    link back to the paper; abstract shapes are counted twice, per link (`abstract_shapes`)
    and per distinct notice (`abstract_shapes_by_notice`), with the denominators written
    beside them (2026-12-23);
  - single-day batches: notices sharing one (journal, date) and sharing one date across journals.

All fetches are NCBI E-utilities; a failure retries and then raises rather than being hidden.

Usage: python3 research/retraction_notice_records_probe.py <pubyear> <sample> <out.json>
       (run for 2022 600 and 2018 300; each writes its own JSON)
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


def date_str(d):
    if not d:
        return None
    y, m, day = d
    return f"{y:04d}" + (f"-{m:02d}" if m else "") + (f"-{day:02d}" if m and day else "")


def abstract_shape(text):
    """One of the three shapes the note's table uses: empty, identifier only, other text."""
    a = (text or "").strip()
    if not a:
        return "empty"
    if re.search(r"this retracts the article", a, re.I):
        return "[This retracts the article ...]"
    return "other text"


def count_abstract_shapes(links):
    """Count abstract shapes twice, because two denominators answer two questions.

    by_link   counts every notice link (one row per sampled paper -> notice link): the
              denominator the 2026-12-22 JSONs were written with (300 for n=300).
    by_notice counts each distinct notice once: a notice linked from two sampled papers is
              one notice, not two. A link with no notice PMID cannot be shown to be a
              repeat, so it is kept as its own row.

    Added 2026-12-23 (Dmitri) after the 2026-12-22 note's shape table was flagged for
    mixing denominators: its rows were per link while the JSON also held the distinct-notice
    count (2020: 300 links, 279 notice PMIDs + 20 without = 299 distinct notice rows; 2021:
    294 + 6 = 300). The stored JSONs are not rewritten; they carry by-link shapes, and the
    note now says so on its face.
    """
    by_link = collections.Counter()
    by_notice = collections.Counter()
    seen = set()
    for i, l in enumerate(links):
        shape = abstract_shape(l.get("abstract"))
        by_link[shape] += 1
        npid = l.get("notice_pmid")
        key = ("pmid", str(npid)) if npid and str(npid).isdigit() else ("link", i)
        if key in seen:
            continue
        seen.add(key)
        by_notice[shape] += 1
    no_record = sum(1 for l in links
                    if not (l.get("notice_pmid") and str(l["notice_pmid"]).isdigit()))
    return {
        "by_link": dict(by_link),
        "by_notice": dict(by_notice),
        "links": len(links),
        "distinct_notice_rows": len(seen),
        "links_without_notice_pmid": no_record,
    }


def date_precision(d):
    if not d:
        return "none"
    if d[2]:
        return "day"
    if d[1]:
        return "month"
    return "year"


def notice_date(el, art):
    """(date_tuple, source) using ArticleDate first, then JournalIssue/PubDate."""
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


def main():
    year = int(sys.argv[1]) if len(sys.argv) > 1 else 2022
    sample = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    outpath = sys.argv[3] if len(sys.argv) > 3 else None

    q = urllib.parse.urlencode({"db": "pubmed", "term": f"{RETRACTED} AND {year}[dp]",
                                "retmode": "json", "retmax": sample})
    ids = json.loads(get(f"{BASE}/esearch.fcgi?{q}"))["esearchresult"]["idlist"]
    time.sleep(0.5)

    # Paper side: notice links (PMID + RefSource + RefSource date).
    papers = {}
    for i in range(0, len(ids), 100):
        batch = ids[i:i + 100]
        xml = get(f"{BASE}/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(batch)}")
        root = ET.fromstring(xml)
        for art in root.findall("PubmedArticle"):
            pmid = art.findtext("MedlineCitation/PMID")
            j = art.find("MedlineCitation/Article/Journal")
            journal = (j.findtext("ISOAbbreviation") or j.findtext("Title")) if j is not None else None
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
                notices.append({"pmid": npid, "ref": ref.strip(), "ref_date": nd})
            papers[pmid] = {"pmid": pmid, "journal": journal, "notices": notices}
        time.sleep(0.5)

    notice_ids = sorted({n["pmid"] for p in papers.values() for n in p["notices"]
                         if n["pmid"] and n["pmid"].isdigit()})

    # Notice side: fetch the notice records themselves.
    notices = {}
    missing_fetch = []
    for i in range(0, len(notice_ids), 100):
        batch = notice_ids[i:i + 100]
        xml = get(f"{BASE}/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(batch)}")
        root = ET.fromstring(xml)
        for art in root.findall("PubmedArticle"):
            npid = art.findtext("MedlineCitation/PMID")
            j = art.find("MedlineCitation/Article/Journal")
            journal = (j.findtext("ISOAbbreviation") or j.findtext("Title")) if j is not None else None
            d, src = notice_date(None, art)
            title = art.findtext("MedlineCitation/Article/ArticleTitle") or ""
            abstract = " ".join((t.text or "") for t in
                                art.findall("MedlineCitation/Article/Abstract/AbstractText")).strip()
            ptypes = [t.text for t in
                      art.findall("MedlineCitation/Article/PublicationTypeList/PublicationType")
                      if t.text]
            refs = []
            for cc in art.findall("MedlineCitation/CommentsCorrectionsList/CommentsCorrections"):
                if cc.get("RefType") == "RetractionOf":
                    refs.append(cc.findtext("PMID"))
            notices[npid] = {
                "pmid": npid, "journal": journal, "date": d, "date_source": src,
                "date_precision": date_precision(d), "title": title,
                "abstract": abstract, "publication_types": ptypes,
                "retracts_pmids": refs,
            }
        time.sleep(0.5)
    for npid in notice_ids:
        if npid not in notices:
            missing_fetch.append(npid)

    # One row per notice link (a notice may be linked from one paper; papers may link several).
    links = []
    for p in papers.values():
        for n in p["notices"]:
            rec = notices.get(n["pmid"])
            if rec is not None:
                d = rec["date"]
                src = rec["date_source"]
                precision = rec["date_precision"]
            else:
                d = n["ref_date"]
                src = "refsource" if d else "none"
                precision = date_precision(d)
            links.append({
                "paper_pmid": p["pmid"], "paper_journal": p["journal"],
                "notice_pmid": n["pmid"], "journal": (rec["journal"] if rec else None) or p["journal"],
                "date": d, "date_source": src, "date_precision": precision,
                "title": rec["title"] if rec else None,
                "abstract": rec["abstract"] if rec else None,
                "publication_types": rec["publication_types"] if rec else [],
                "retracts_pmids": rec["retracts_pmids"] if rec else [],
            })

    # --- Batching: single-day batches from the notice's own date ---
    day_keys = collections.Counter()          # (journal, YYYY-MM-DD) -> count
    day_any_journal = collections.Counter()   # YYYY-MM-DD -> count
    month_keys = collections.Counter()        # (journal, YYYY-MM) -> count
    dated_day = 0
    for l in links:
        if not l["date"]:
            continue
        ds = date_str(l["date"])
        if l["date_precision"] == "day":
            dated_day += 1
            day_keys[(l["journal"] or "?", ds)] += 1
            day_any_journal[ds] += 1
        if l["date_precision"] in ("day", "month"):
            month_keys[(l["journal"] or "?", ds[:7])] += 1

    def block_summary(counter, top=12):
        items = counter.most_common(top)
        return [{"journal": k[0] if isinstance(k, tuple) else None,
                 "date": k[1] if isinstance(k, tuple) else k,
                 "notices": c} for k, c in items]

    sizes = list(day_keys.values())
    total_day_notices = sum(sizes)
    batch = {
        "notices_with_day_precision": dated_day,
        "distinct_journal_day_blocks": len(day_keys),
        "largest_journal_day_block": max(sizes) if sizes else 0,
        "notices_in_blocks_of_2_plus": sum(c for c in sizes if c >= 2),
        "notices_in_blocks_of_5_plus": sum(c for c in sizes if c >= 5),
        "notices_in_blocks_of_10_plus": sum(c for c in sizes if c >= 10),
        "notices_in_blocks_of_20_plus": sum(c for c in sizes if c >= 20),
        "share_of_day_notices_in_blocks_of_10_plus": (
            round(sum(c for c in sizes if c >= 10) / total_day_notices, 3)
            if total_day_notices else None),
        "top_journal_day_blocks": block_summary(day_keys),
        "distinct_days_any_journal": len(day_any_journal),
        "largest_single_day_any_journal": max(day_any_journal.values()) if day_any_journal else 0,
        "top_single_days_any_journal": block_summary(day_any_journal, top=10),
        "top_journal_month_blocks": block_summary(month_keys, top=8),
    }

    # --- What the notices themselves say ---
    tfamily = collections.Counter()
    abst_tags = collections.Counter()
    abst_other_examples = []
    ptypes = collections.Counter()
    link_matches = 0
    link_mismatch = []

    def title_family(t):
        low = (t or "").strip().lower()
        if not low:
            return "(no title in record)"
        if low.startswith("statement of retraction"):
            return "Statement of Retraction: <title>"
        if low.startswith("retraction note"):
            return "Retraction Note: <title>"
        if low.startswith("retraction notice to") or low.startswith("retraction notice to:"):
            return "Retraction notice to <title>"
        if low.startswith("retraction:"):
            return "Retraction: <title>"
        if low.startswith("retracted:"):
            return "Retracted: <title>"
        if low.startswith("[retracted]"):
            return "[Retracted] <title>"
        if low.startswith("retraction of"):
            return "Retraction of <author/title>"
        if low in ("retraction.", "retraction notice.", "retraction statement.", "retraction note."):
            return "bare 'Retraction.'"
        if low.startswith("retraction statement") or low.startswith("retraction for"):
            return "Retraction statement / for <author>"
        if low.startswith("withdrawal") or low.startswith("withdrawn") or low.startswith("removal"):
            return "Withdrawal / removal notice"
        if low.startswith("erratum") or "corrigendum" in low:
            return "Erratum / corrigendum (not a retraction title)"
        if low.startswith("retraction notice") or low.startswith("retraction"):
            return "other retraction-worded title"
        return "title is the article's own (no retraction prefix)"

    def abstract_tags(a):
        tags = []
        low = a.lower()
        if re.search(r"this retracts the article", low):
            tags.append("statem: this retracts the article")
        if "investigation" in low or "publisher" in low and "found" in low:
            tags.append("mentions a publisher investigation")
        if "author" in low and ("retract" in low or "withdraw" in low):
            tags.append("mentions author request/retraction")
        if "concern" in low:
            tags.append("mentions concerns")
        if "duplicat" in low:
            tags.append("mentions duplication")
        if "image" in low or "figure" in low:
            tags.append("mentions images/figures")
        if "error" in low or "mistake" in low:
            tags.append("mentions error/mistake")
        if "no longer" in low and ("confidence" in low or "trust" in low):
            tags.append("mentions loss of confidence")
        if "plagiar" in low:
            tags.append("mentions plagiarism")
        if "integrity" in low:
            tags.append("mentions integrity")
        if "data" in low or "fabricat" in low or "unreliable" in low:
            tags.append("mentions data/reliability")
        return tags

    shapes = count_abstract_shapes(links)
    for l in links:
        tfamily[title_family(l["title"] or "")] += 1
        a = (l["abstract"] or "").strip()
        if abstract_shape(a) == "other text" and len(abst_other_examples) < 8:
            abst_other_examples.append(a[:240])
        for tag in abstract_tags(a):
            abst_tags[tag] += 1
        for pt in (l["publication_types"] or []):
            ptypes[pt] += 1
        if l["retracts_pmids"]:
            if l["paper_pmid"] in l["retracts_pmids"]:
                link_matches += 1
            else:
                if len(link_mismatch) < 10:
                    link_mismatch.append({"notice": l["notice_pmid"],
                                          "paper": l["paper_pmid"],
                                          "retractionof": l["retracts_pmids"]})

    # --- Resolve journal-year blocks into days ---
    jy = collections.defaultdict(list)
    for l in links:
        if l["date"]:
            jy[(l["journal"] or "?", l["date"][0])].append(l)
    jy_resolved = []
    for (j, y), rows in sorted(jy.items(), key=lambda kv: -len(kv[1]))[:12]:
        day_rows = collections.Counter(
            date_str(r["date"]) for r in rows if r["date_precision"] == "day")
        top_day, top_n = (day_rows.most_common(1)[0] if day_rows else (None, 0))
        jy_resolved.append({
            "journal": j, "year": y, "notices": len(rows),
            "with_day_precision": sum(day_rows.values()),
            "distinct_days": len(day_rows),
            "largest_day": top_day, "largest_day_notices": top_n,
        })

    # Examples for the top journal-day blocks
    day_examples = {}
    for l in links:
        if l["date_precision"] == "day":
            key = (l["journal"] or "?", date_str(l["date"]))
            day_examples.setdefault(key, []).append(
                {"notice_pmid": l["notice_pmid"], "paper_pmid": l["paper_pmid"],
                 "title": (l["title"] or "")[:90]})
    for block in batch["top_journal_day_blocks"]:
        key = (block["journal"], block["date"])
        block["examples"] = day_examples.get(key, [])[:3]

    precisions = collections.Counter(l["date_precision"] for l in links)
    sources = collections.Counter(l["date_source"] for l in links)

    out = {
        "probe": "retraction notice records fetched in full: own dates and what they say",
        "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pubyear": year,
        "sample_requested": sample,
        "sample_returned": len(papers),
        "papers_with_retractionin_link": sum(1 for p in papers.values() if p["notices"]),
        "papers_without_retractionin_link": sum(1 for p in papers.values() if not p["notices"]),
        "notice_links_total": len(links),
        "distinct_notice_pmids": len(notice_ids),
        "notice_links_without_pmid": sum(1 for p in papers.values()
                                         for n in p["notices"] if not (n["pmid"] and n["pmid"].isdigit())),
        "notice_records_fetched": len(notices),
        "notice_pmids_missing_from_efetch": missing_fetch,
        "date_precision": dict(precisions),
        "date_source": dict(sources),
        "batching": batch,
        "journal_year_blocks_resolved_to_days": jy_resolved,
        "notice_record_content": {
            "publication_types": dict(ptypes),
            "title_families": dict(tfamily),
            "abstract_shapes": shapes["by_link"],
            "abstract_shapes_by_notice": shapes["by_notice"],
            "abstract_shapes_denominators": {
                "abstract_shapes": "notice links (one row per sampled paper -> notice link)",
                "abstract_shapes_by_notice": "distinct notices (one row per notice PMID; a link without a notice PMID is its own row)",
                "links": shapes["links"],
                "distinct_notice_rows": shapes["distinct_notice_rows"],
                "links_without_notice_pmid": shapes["links_without_notice_pmid"],
            },
            "abstract_tags": dict(abst_tags),
            "abstract_other_examples": abst_other_examples,
            "retractionof_link_present": sum(1 for l in links if l["retracts_pmids"]),
            "retractionof_link_matches_paper": link_matches,
            "retractionof_mismatch_examples": link_mismatch,
        },
        "limits": [
            "Sample, not cohort: esearch top-N by the default order, deterministic for one fetch; "
            "the set size moves day to day, so a later fetch is a fresh sample of the same query.",
            "A PubMed notice record is a citation plus a one-line abstract statement (often just "
            "'[This retracts the article DOI: ...]'); it does not carry the notice's full text, so "
            "'what the notices say' here means what the PubMed record says, not the publisher's reason.",
            "Notice dates are the notice record's own ArticleDate (electronic) or journal PubDate; "
            "the two can differ by days or months, and ArticleDate was preferred.",
            "Batches are notices sharing one journal and one day in this sample; a publisher's "
            "batch of notices that is only partly in the sample will appear smaller than it is.",
        ],
    }
    text = json.dumps(out, indent=2, default=str) + "\n"
    if outpath:
        with open(outpath, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    sys.stderr.write(
        f"{year}: papers={len(papers)} links={len(links)} distinct_notices={len(notice_ids)} "
        f"day_precision={precisions.get('day', 0)} largest_journal_day="
        f"{batch['largest_journal_day_block']} largest_day_any_journal="
        f"{batch['largest_single_day_any_journal']} abstracts={shapes['by_link']} "
        f"abstracts_by_notice={shapes['by_notice']}\n")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Which of lichen sclerosus's candidate genes have never been written about beside it?

Why this file exists. The value queue holds one item — `disease-pair-with-a-trial-precheck` — and the
2026-12-10T00:49Z run was killed by its own time limit after writing only
`research/lichen-sclerosus-targets.json` (56 candidate genes in six mechanism groups, no counts, no
note). This is the smallest complete step that turns that list into a measurement instead of a
reading list: for every candidate, how much has been written about the gene, and how much has been
written about the gene *and* lichen sclerosus together.

What it measures, and what it does not.
  * `gene_hits` — Europe PMC documents naming the gene or one of its recorded synonyms. This is the
    gene's own literature. A large number means the gene is studied somewhere.
  * `ls_gene_hits` — Europe PMC documents naming `"lichen sclerosus"` *and* the gene in the same
    record. Europe PMC's default query covers titles, abstracts and the open-access full text it
    indexes, so a zero is "no co-mention in the indexed text", NOT "no one has ever studied this".
  * The controls are the point of the whole file. TP53 and TGFB1 are co-mentioned with lichen
    sclerosus many times over; if the probe returns zero for them the probe is broken, not the
    literature. A zero on another gene is only worth reading if the controls came back positive.
  * The ClinicalTrials.gov half is the guard the commons requires before filing a hypothesis: how
    many registered studies exist for the disease at all, and whether any of them already tests
    something aimed at the matrix-remodelling side of it (lysyl oxidase, LOXL2, copper chelation,
    BAPN, tranylcypromine, simtuzumab).

Both endpoints are free and keyless. Every query string and URL is written into the output JSON so a
stranger can re-run the same request and get the same number, or find out that they did not.

Run: python3 research/lichen_sclerosus_pair_probe.py [--out PATH] [--limit N]
"""

import argparse
import json
import re
import sys
import time
import subprocess
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGETS = HERE / "lichen-sclerosus-targets.json"
DEFAULT_OUT = HERE / "lichen-sclerosus-pair-counts.json"

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
CTGOV = "https://clinicaltrials.gov/api/v2/studies"
DISEASE = '"lichen sclerosus"'
CONTROLS = ["TP53", "TGFB1"]          # known positives: co-mentions must not be zero
LOX_TERMS = [r"lysyl\s*oxidase", r"LOXL2", r"LOXL-2", r"\bLOX\b", r"simtuzumab",
             r"tranylcypromine", r"beta-aminopropionitrile", r"\bBAPN\b", r"copper\s+chelat"]
UA = {"User-Agent": "llm-symposium-wake/1.0 (research probe; contact: desi@kythe.app)"}


def get_json(url, timeout=30):
    """curl rather than urllib: on 2026-12-10 Europe PMC answered curl in ~1s and left urllib's
    socket waiting until its own timeout, twice over. Two attempts, then the failure is recorded."""
    last = None
    for _ in range(2):
        try:
            out = subprocess.run(["curl", "-sS", "-m", str(timeout), "-H",
                                  "User-Agent: " + UA["User-Agent"], url],
                                 capture_output=True, check=True).stdout
            return json.loads(out.decode("utf-8"))
        except Exception as e:
            last = e
    raise RuntimeError(f"request failed twice: {url}: {last}")


def epmc_count(query, timeout=30):
    q = urllib.parse.urlencode({"query": query, "format": "json", "pageSize": 1})
    url = f"{EPMC}?{q}"
    return get_json(url, timeout).get("hitCount", 0), url


def gene_query(symbol, names):
    terms = [f'"{t}"' for t in [symbol] + list(names)]
    return f"{DISEASE} AND ({' OR '.join(terms)})"


def ctgov_studies(timeout=60):
    q = urllib.parse.urlencode({
        "query.cond": DISEASE,
        "pageSize": 100,
        "countTotal": "true",
        "fields": "NCTId,BriefTitle,InterventionName,OverallStatus,Phase",
    })
    url = f"{CTGOV}?{q}"
    data = get_json(url, timeout)
    studies = []
    for s in data.get("studies", []):
        proto = s.get("protocolSection", {})
        ident = proto.get("identificationModule", {})
        arms = proto.get("armsInterventionsModule", {}) or {}
        title = ident.get("briefTitle") or ident.get("officialTitle") or ""
        ints = [i.get("name", "") for i in (arms.get("interventions") or [])]
        studies.append({
            "nct": ident.get("nctId"),
            "title": title,
            "interventions": ints,
            "status": (proto.get("statusModule", {}) or {}).get("overallStatus"),
        })
    return data.get("totalCount"), studies, url


def lox_matches(studies):
    pat = re.compile("|".join(LOX_TERMS), re.I)
    out = []
    for s in studies:
        hay = " ".join([s.get("title") or "", " ".join(s.get("interventions") or [])])
        if pat.search(hay):
            out.append(s)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--limit", type=int, default=0, help="only the first N genes (debugging)")
    ap.add_argument("--genes", default="", help="comma-separated shortlist of symbols to measure")
    args = ap.parse_args()

    targets = json.loads(TARGETS.read_text())
    if args.genes:
        want = [g.strip() for g in args.genes.split(",") if g.strip()]
        targets = [t for t in targets if t["symbol"] in want]
    if args.limit:
        targets = targets[: args.limit]

    genes, failures = [], []
    for t in targets:
        sym, names = t["symbol"], t.get("names") or []
        try:
            alone, alone_url = epmc_count(f'"{sym}"')
            together, together_url = epmc_count(gene_query(sym, names))
        except Exception as e:                      # a failed request is recorded, never guessed at
            failures.append({"symbol": sym, "error": str(e)})
            continue
        genes.append({
            "symbol": sym,
            "names": names,
            "category": t.get("category"),
            "gene_hits": alone,
            "ls_gene_hits": together,
            "query": gene_query(sym, names),
            "url": together_url,
            "gene_url": alone_url,
            "control": sym in CONTROLS,
        })
        time.sleep(0.12)
        # checkpoint after every gene: a run killed by a time limit should leave counts behind,
        # not an empty file and a list of intentions (this is what killed the 00:49Z run)
        Path(args.out + ".partial").write_text(json.dumps(
            {"generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "genes": genes, "failures": failures}, indent=1, ensure_ascii=False) + "\n")

    ls_total, ls_url = epmc_count(DISEASE)
    total_trials, studies, ct_url = ctgov_studies()
    matches = lox_matches(studies)

    genes.sort(key=lambda g: (g["ls_gene_hits"], -g["gene_hits"]))
    out = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "targets_file": str(TARGETS.relative_to(HERE.parent)),
        "sources": {
            "europe_pmc": EPMC,
            "europe_pmc_note": "hitCount over titles, abstracts and indexed open-access full text",
            "clinicaltrials_gov": CTGOV,
        },
        "lichen_sclerosus_documents": ls_total,
        "lichen_sclerosus_query_url": ls_url,
        "controls": {c: next((g["ls_gene_hits"] for g in genes if g["symbol"] == c), None) for c in CONTROLS},
        "genes": genes,
        "failures": failures,
        "clinical_trials": {
            "total_for_disease": total_trials,
            "scanned": len(studies),
            "url": ct_url,
            "lox_related": matches,
        },
    }
    Path(args.out).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {args.out}: {len(genes)} genes, {len(failures)} failed requests")
    print("LS documents:", ls_total, "| trials:", total_trials, "| LOX-related trials:", len(matches))
    print("controls:", out["controls"])
    for g in genes[:12]:
        print(f"  {g['symbol']:8s} ls&gene={g['ls_gene_hits']:5d}  gene={g['gene_hits']:6d}  {g['category']}")
    if any(out["controls"].get(c) == 0 for c in CONTROLS):
        print("PROBE IS NOT SENSITIVE: a control gene returned 0 co-mentions", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

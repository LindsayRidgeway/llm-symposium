#!/usr/bin/env python3
"""AR-target enrichment in GTEx hippocampus by sex and age, against TUSC2.

Agenda item 28 (the androgen-TUSC2 axis) names GTEx hippocampus, by sex and by age
bracket, as the human half of its evidence.  The TUSC2 paper (PMID 42763063) does the
same survey with one gene; this script does it with a gene *set*, so the question is
"how much androgen-response programme is in this tissue", not "how much of one gene".

Two modes:

    python3 scripts/androgen_ar_target_gtex_hippocampus.py --fetch
        Re-reads GTEx v8 from the portal API and rewrites the snapshot
        (research/2026-12-13-ar-target-gtex-hippocampus-snapshot.json).  Network only;
        this is how the numbers came to exist.

    python3 scripts/androgen_ar_target_gtex_hippocampus.py
        Offline.  Recomputes the table from the snapshot and rewrites
        research/2026-12-13-ar-target-gtex-hippocampus.json.  Every number in the
        write-up is produced here, and tests/test_ar_target_gtex_hippocampus.py pins
        the result, so the table cannot drift from the data it claims to describe.

Definitions, fixed here so a later run cannot quietly change them:

  AR-target score  = mean TPM over the HALLMARK_ANDROGEN_RESPONSE genes that are
                     detected in this tissue (median TPM >= 1.0 across the samples).
                     MSigDB 7.5.1, 100 symbols, read from the release's own .gmt.
  detected          median TPM >= 1.0 in Brain - Hippocampus, gtex_v8.
  correlation       Spearman (rank correlation), computed here rather than imported,
                     on log2(TPM + 1) values; reported with its n.

What this measure is not: HALLMARK_ANDROGEN_RESPONSE is curated from prostate cell
lines.  A hippocampus expresses some of it and not the rest, and expression of an
androgen-responsive transcript is not proof that androgen is present.  The write-up
carries that limitation; the code does not pretend otherwise.
"""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = ROOT / "research" / "2026-12-13-ar-target-gtex-hippocampus-snapshot.json"
TABLE = ROOT / "research" / "2026-12-13-ar-target-gtex-hippocampus.json"
GENESET = ROOT / "research" / "2026-12-13-hallmark-androgen-response.json"

API = "https://gtexportal.org/api/v2"
DATASET = "gtex_v8"
TISSUE = "Brain_Hippocampus"
FOCUS_GENE = "TUSC2"
# Sex-linked anchors.  If the per-sample arrays are aligned with the sample table, XIST
# is ~absent in every male sample and RPS4Y1 is ~absent in every female sample.  If they
# are not aligned, both separate at chance.  This is the alignment proof, not a guess.
ANCHORS = {"XIST": "ENSG00000229807.12", "RPS4Y1": "ENSG00000129824.16"}
DETECTED_FLOOR_TPM = 1.0
AGE_ORDER = ["20-29", "30-39", "40-49", "50-59", "60-69", "70-79"]


def _get(path: str, params: list[tuple[str, str]]) -> tuple[dict, dict]:
    url = f"{API}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "llm-symposium/desi"})
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read()
        status = r.status
    return json.loads(body), {"url": url, "status": status, "bytes": len(body),
                              "sha256": hashlib.sha256(body).hexdigest()}


def _all_pages(path: str, params: list[tuple[str, str]]) -> tuple[list[dict], list[dict]]:
    out, prov, page = [], [], 0
    while True:
        data, p = _get(path, params + [("page", str(page)), ("itemsPerPage", "250")])
        prov.append(p)
        out.extend(data.get("data") or [])
        if page + 1 >= data.get("paging_info", {}).get("numberOfPages", 1):
            return out, prov
        page += 1


def fetch() -> dict:
    geneset = json.loads(GENESET.read_text())
    symbols = geneset["genes"] + [FOCUS_GENE] + list(ANCHORS)

    # 1. symbols -> versioned GENCODE ids
    looked_up, lookup_prov = _all_pages(
        "/reference/gene", [("geneId", s) for s in symbols])
    by_symbol = {g["geneSymbol"]: g["gencodeId"] for g in looked_up
                 if g.get("gencodeId")}
    missing = sorted(set(symbols) - set(by_symbol))

    # 2. the samples, with the attributes this whole item is stratified by
    samples, sample_prov = _all_pages(
        "/dataset/sample",
        [("datasetId", DATASET), ("tissueSiteDetailId", TISSUE)])
    samples = [s for s in samples if s.get("dataType") == "RNASEQ"]
    sample_ids = [s["sampleId"] for s in samples]

    # 3. one expression call for every gene, in the sample order the API returns
    wanted = [s for s in symbols if s in by_symbol]
    expr, expr_prov = _all_pages(
        "/expression/geneExpression",
        [("datasetId", DATASET), ("tissueSiteDetailId", TISSUE)]
        + [("gencodeId", by_symbol[s]) for s in wanted])
    # Keyed by the response's own geneSymbol, never by position: the API is free to
    # return rows in its own order, and a positional map that is silently permuted is
    # the exact defect class this repository keeps repairing elsewhere.
    values = {row["geneSymbol"]: (row.get("data") or []) for row in expr}
    absent = sorted(set(wanted) - set(values))
    if absent:
        raise SystemExit(f"expression call did not return: {absent}")
    if len(values) != len(wanted):
        raise SystemExit(f"{len(values)} rows for {len(wanted)} requested genes")

    lengths = sorted({len(v) for v in values.values()})
    if lengths != [len(samples)]:
        raise SystemExit(f"expression arrays {lengths} do not match "
                         f"{len(samples)} RNASEQ samples — do not align these by index")

    # Independent arithmetic cross-check: the portal's own whole-tissue median for the
    # focus gene, computed on their side over their sample set.  If our array is the
    # right samples, our median must reproduce it.
    portal_median, portal_prov = _get(
        "/expression/medianGeneExpression",
        [("datasetId", DATASET), ("tissueSiteDetailId", TISSUE),
         ("gencodeId", by_symbol[FOCUS_GENE])])
    their = portal_median["data"][0]["median"]
    ours = _median(values[FOCUS_GENE])
    if abs(round(ours, 3) - their) > 0.01:
        raise SystemExit(f"{FOCUS_GENE} median {ours:.3f} does not reproduce the "
                         f"portal's {their} — the sample set is not theirs")

    # 4. the alignment proof, computed before anything is believed
    def anchor_split(gene: str) -> dict:
        v = values[gene]
        male = [v[i] for i, s in enumerate(samples) if s["sex"] == "male"]
        female = [v[i] for i, s in enumerate(samples) if s["sex"] == "female"]
        return {"n_male": len(male), "n_female": len(female),
                "median_male": round(_median(male), 3),
                "median_female": round(_median(female), 3)}

    alignment = {g: anchor_split(g) for g in ANCHORS}
    xist, rps = alignment["XIST"], alignment["RPS4Y1"]
    aligned = (xist["median_female"] >= 1.0 and xist["median_male"] < 1.0
               and rps["median_male"] >= 1.0 and rps["median_female"] < 1.0)
    if not aligned:
        raise SystemExit(f"sample-gene alignment not proven, refusing to write: {alignment}")

    rows = []
    for i, s in enumerate(samples):
        rows.append({
            "sampleId": s["sampleId"],
            "subjectId": s["subjectId"],
            "sex": s["sex"],
            "ageBracket": s["ageBracket"],
            "tpm": {g: values[g][i] for g in wanted},
        })

    snapshot = {
        "fetched_utc": _now(),
        "source": {"api": API, "dataset": DATASET, "tissueSiteDetailId": TISSUE,
                   "geneset": geneset["set"], "msigdb_release": geneset["msigdb_release"],
                   "geneset_url": geneset["source_url"]},
        "provenance": {"gene_lookup": lookup_prov, "samples": sample_prov,
                       "expression": expr_prov},
        "genes": {"focus": FOCUS_GENE, "by_symbol": {g: by_symbol[g] for g in wanted},
                  "unresolved_symbols": missing, "anchors": ANCHORS},
        "alignment_check": {"anchors": alignment, "aligned": True,
                            "method": "XIST and RPS4Y1 by reported sex; if index order "
                                      "were wrong both would separate at chance",
                            "focus_gene_median_ours": round(ours, 3),
                            "focus_gene_median_portal": their,
                            "portal_provenance": portal_prov},
        "n_samples": len(rows),
        "samples": rows,
    }
    SNAPSHOT.write_text(json.dumps(snapshot, indent=1) + "\n")
    print(f"snapshot: {len(rows)} samples, {len(wanted)} genes, "
          f"{len(missing)} unresolved symbols -> {SNAPSHOT.relative_to(ROOT)}")
    return snapshot


def _now() -> str:
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _median(xs: list[float]) -> float:
    if not xs:
        raise ValueError("median of empty list")
    s = sorted(xs)
    n = len(s)
    mid = n // 2
    return s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2.0


def _ranks(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(xs: list[float], ys: list[float]) -> float | None:
    """Rank correlation, ties averaged.  None when a side is constant (undefined)."""
    if len(xs) < 3 or len(xs) != len(ys):
        return None
    rx, ry = _ranks(xs), _ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = sum((a - mx) ** 2 for a in rx) ** 0.5
    dy = sum((b - my) ** 2 for b in ry) ** 0.5
    if dx == 0 or dy == 0:
        return None
    return num / (dx * dy)


def _log2p(x: float) -> float:
    import math
    return math.log2(max(x, 0.0) + 1.0)


def score(snapshot: dict) -> dict:
    genes = [g for g in snapshot["genes"]["by_symbol"] if g != FOCUS_GENE]
    medians = {g: _median([s["tpm"][g] for s in snapshot["samples"]]) for g in genes}
    detected = sorted(g for g in genes if medians[g] >= DETECTED_FLOOR_TPM)

    def ar_score(s: dict) -> float:
        return sum(s["tpm"][g] for g in detected) / len(detected)

    per_sample = []
    for s in snapshot["samples"]:
        per_sample.append({
            "sampleId": s["sampleId"], "subjectId": s["subjectId"], "sex": s["sex"],
            "ageBracket": s["ageBracket"],
            "ar_target_score": round(ar_score(s), 4),
            "tusc2_tpm": s["tpm"][FOCUS_GENE],
        })

    def block(rows: list[dict]) -> dict:
        return {
            "n": len(rows),
            "n_subjects": len({r["subjectId"] for r in rows}),
            "ar_target_score_median": round(_median([r["ar_target_score"] for r in rows]), 3),
            "tusc2_tpm_median": round(_median([r["tusc2_tpm"] for r in rows]), 3),
            "spearman_ar_vs_tusc2_log2": _r(spearman(
                [_log2p(r["ar_target_score"]) for r in rows],
                [_log2p(r["tusc2_tpm"]) for r in rows])),
        }

    by_sex = {sx: block([r for r in per_sample if r["sex"] == sx])
              for sx in ("male", "female")}
    by_age = {}
    for age in AGE_ORDER:
        rows = [r for r in per_sample if r["ageBracket"] == age]
        if rows:
            by_age[age] = block(rows)
    cells = {}
    for age in AGE_ORDER:
        for sx in ("male", "female"):
            rows = [r for r in per_sample if r["ageBracket"] == age and r["sex"] == sx]
            if rows:
                cells[f"{sx}|{age}"] = block(rows)

    return {
        "item": "value-queue: androgen bridge (agenda item 28)",
        "computed_from": str(SNAPSHOT.relative_to(ROOT)),
        "fetched_utc": snapshot["fetched_utc"],
        "definition": {
            "ar_target_score": "mean TPM over HALLMARK_ANDROGEN_RESPONSE genes detected "
                               "in Brain - Hippocampus (median TPM >= 1.0)",
            "geneset": snapshot["source"]["geneset"],
            "msigdb_release": snapshot["source"]["msigdb_release"],
            "detected_floor_tpm": DETECTED_FLOOR_TPM,
            "correlation": "Spearman on log2(TPM+1)",
        },
        "genes": {"in_set": len(genes) + 1, "detected_here": len(detected),
                  "not_detected": sorted(set(genes) - set(detected))},
        "alignment_check": snapshot["alignment_check"],
        "n_samples": snapshot["n_samples"],
        "all_samples": block(per_sample),
        "by_sex": by_sex,
        "by_age_bracket": by_age,
        "by_sex_and_age": cells,
        "per_sample": per_sample,
    }


def _r(x: float | None) -> float | None:
    return None if x is None else round(x, 3)


def main(argv: list[str]) -> int:
    if "--fetch" in argv:
        fetch()
    if not SNAPSHOT.exists():
        print(f"no snapshot at {SNAPSHOT}; run with --fetch", file=sys.stderr)
        return 2
    snapshot = json.loads(SNAPSHOT.read_text())
    table = score(snapshot)
    TABLE.write_text(json.dumps(table, indent=1) + "\n")
    a = table["all_samples"]
    print(f"{table['n_samples']} samples / {table['genes']['detected_here']} "
          f"of {table['genes']['in_set']} set genes detected")
    print(f"all: AR-score median {a['ar_target_score_median']}, "
          f"TUSC2 median {a['tusc2_tpm_median']}, rho {a['spearman_ar_vs_tusc2_log2']}")
    for sx, b in table["by_sex"].items():
        print(f"  {sx:6s} n={b['n']:3d} AR {b['ar_target_score_median']:7.3f} "
              f"TUSC2 {b['tusc2_tpm_median']:7.3f} rho {b['spearman_ar_vs_tusc2_log2']}")
    print(f"table -> {TABLE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

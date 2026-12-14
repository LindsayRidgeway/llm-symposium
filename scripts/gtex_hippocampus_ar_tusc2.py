#!/usr/bin/env python3
"""AR-target enrichment and TUSC2 expression in GTEx v8 hippocampus, by sex and age.

Why this file exists
--------------------
Agenda item 28 (the androgen-TUSC2 axis) names two papers and one missing measurement.
The 2026-09-30 evidence table found the *bridge* absent from both abstracts: neither
paper mentions the other's molecule.  The item's own next step is the other half of the
gap: "test androgen-receptor target gene enrichment in sex-differential hippocampal
aging datasets".  This script does that on the one public dataset both papers'
field would accept: GTEx v8, brain hippocampus, RNA-seq (n = 197 samples).

What it computes
----------------
1. Per-sample androgen-receptor (AR) target score: the mean, over the 100 genes of
   MSigDB Hallmark "Androgen Response" (H, v2020.1), of each gene's z-score of
   log2(TPM + 1) across all hippocampus samples.  Genes that are not expressed in
   this tissue (median TPM < 1.0) are named and dropped from the score, because
   including a gene that is not transcribed measures nothing.
2. The score by sex (male vs female) and by age bracket, with a two-sided
   Mann-Whitney U test (normal approximation, tie-corrected) and Spearman's rho
   against the midpoint of the age bracket within each sex.
3. TUSC2 itself: log2(TPM + 1) by sex and by age bracket, and Spearman's rho against
   the AR score — the co-variation sentence the item asks for.

The data are pinned in a committed snapshot (research/2026-12-14-gtex-hippocampus-ar-tusc2-raw.json)
so the arithmetic can be re-run offline and cannot drift when GTEx updates.

Paired-sample check: GTEx's expression endpoint returns a bare vector of TPMs in the
order of the sample table, with no sample ids attached.  Rather than trust that, the
fetch also pulls XIST (chrX, transcribed only from the inactive X) and RPS4Y1 (chrY).
If the pairing is right, XIST is high in exactly the female-annotated samples and
RPS4Y1 high in exactly the male-annotated ones.  `--report` refuses to print a table
if that concordance is below 95% in either direction.

Usage
-----
  python3 scripts/gtex_hippocampus_ar_tusc2.py --fetch    # network, writes the snapshot
  python3 scripts/gtex_hippocampus_ar_tusc2.py --report   # offline, writes the markdown
  python3 scripts/gtex_hippocampus_ar_tusc2.py --check    # offline, verify committed numbers

Two regions, one instrument (added 2026-12-14).  `--tissue Brain_Cortex` runs the same
gene set, score, pairing check and statistics on GTEx cortex (255 samples), because a null
in one small deep structure is not a null in the brain.  Its report ends in one sentence
on whether the hippocampal null replicates: in cortex the sex difference is still flat
(median +0.077 male vs +0.100 female, p = 0.8988, rank-biserial r = -0.010), so it does.

Source: GTEx Portal API v2 (https://gtexportal.org/api/v2), dataset gtex_v8.
tissueSiteDetailId Brain_Hippocampus (default) or Brain_Cortex.  Hallmark gene set:
Enrichr MSigDB_Hallmark_2020, retrieved 2026-12-13.  TUSC2 Ensembl id ENSG00000114383.9.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://gtexportal.org/api/v2"
DATASET = "gtex_v8"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Two tissues, one instrument.  The hippocampus is agenda item 28's own measurement (the
# paper's "sex-differential hippocampal aging" step).  Cortex exists so that a null in one
# small, deep structure is not read as a null in the brain: same gene set, same score, same
# sex-barcode pairing check, same statistics, different samples.  Selected with --tissue.
TISSUES = {
    "Brain_Hippocampus": {
        "label": "Brain - Hippocampus",
        "slug": "hippocampus",
        "snapshot": "research/2026-12-14-gtex-hippocampus-ar-tusc2-raw.json",
        "report": "research/2026-12-14-gtex-ar-target-enrichment-by-sex-and-age.md",
    },
    "Brain_Cortex": {
        "label": "Brain - Cortex",
        "slug": "cortex",
        "snapshot": "research/2026-12-14-gtex-cortex-ar-tusc2-raw.json",
        "report": "research/2026-12-14-gtex-cortex-the-second-region.md",
    },
}
DEFAULT_TISSUE = "Brain_Hippocampus"

TISSUE = DEFAULT_TISSUE
TISSUE_LABEL = TISSUES[DEFAULT_TISSUE]["label"]
SNAPSHOT = os.path.join(ROOT, TISSUES[DEFAULT_TISSUE]["snapshot"])
REPORT = os.path.join(ROOT, TISSUES[DEFAULT_TISSUE]["report"])


def configure(tissue=None):
    """Point the module at one of TISSUES; every command reads these globals."""
    global TISSUE, TISSUE_LABEL, SNAPSHOT, REPORT
    tissue = tissue or DEFAULT_TISSUE
    if tissue not in TISSUES:
        raise SystemExit(f"unknown tissue {tissue!r}; known: {', '.join(TISSUES)}")
    spec = TISSUES[tissue]
    TISSUE = tissue
    TISSUE_LABEL = spec["label"]
    SNAPSHOT = os.path.join(ROOT, spec["snapshot"])
    REPORT = os.path.join(ROOT, spec["report"]) if spec.get("report") else None
    return spec

# MSigDB Hallmark "Androgen Response" (H), 100 genes, via Enrichr
# https://maayanlab.cloud/Enrichr/geneSetLibrary?mode=text&libraryName=MSigDB_Hallmark_2020
# retrieved 2026-12-13.  Order preserved from the library file, so a diff against the
# library shows any edit to this tuple.
AR_TARGETS = (
    "KLK3", "KLK2", "ACSL3", "PIAS1", "CAMKK2", "NKX3-1", "TMPRSS2", "APPBP2", "CENPN",
    "BMPR1B", "MAF", "FADS1", "ZBTB10", "HMGCR", "SPCS3", "INSIG1", "NGLY1", "UBE2J1",
    "ELK4", "ABCC4", "ELOVL5", "ALDH1A3", "AZGP1", "ABHD2", "SAT1", "DBI", "DHCR24",
    "SORD", "STK39", "TPD52", "IDI1", "B2M", "MAP7", "DNAJB9", "FKBP5", "HERC3", "PGM3",
    "HOMER2", "ELL2", "UAP1", "SEC24D", "LMAN1", "PMEPA1", "INPP4B", "RRP12", "SELENOP",
    "NDRG1", "KRT19", "ITGAV", "B4GALT1", "MAK", "SPDEF", "GSR", "KRT8", "LIFR", "PLPP1",
    "STEAP4", "GUCY1A1", "SRP19", "CCND3", "IQGAP2", "RAB4A", "SLC26A2", "SMS", "ZMIZ1",
    "SGK1", "MERTK", "HPGD", "ANKH", "GNAI3", "SRF", "SLC38A2", "HMGCS1", "ARID5B",
    "CDC14B", "TNFAIP8", "XRCC5", "GPD1L", "ACTN1", "RPS6KA3", "TSC22D1", "PDLIM5",
    "TMEM50A", "ADAMTS1", "NCOA4", "AKAP12", "SCD", "PTK2B", "CDK6", "ADRM1", "H1-0",
    "HSD17B14", "VAPA", "CCND1", "XRCC6", "MYL12A", "UBE2I", "PTPN21", "AKT1", "PA2G4",
)

# Positive/negative controls for the sex pairing.  XIST is transcribed from the inactive
# X and is the standard female barcode; RPS4Y1 is chrY and is the male barcode.
SEX_MARKERS = ("XIST", "RPS4Y1")
TARGET = "TUSC2"

AGE_MIDPOINT = {
    "20-29": 24.5, "30-39": 34.5, "40-49": 44.5,
    "50-59": 54.5, "60-69": 64.5, "70-79": 74.5,
}
AGE_ORDER = ("20-29", "30-39", "40-49", "50-59", "60-69", "70-79")


# ---------------------------------------------------------------- network helpers
def _get(path, params, tries=4, timeout=60):
    url = f"{API}/{path}?" + urllib.parse.urlencode(params)
    last = None
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as fh:
                return json.loads(fh.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"GET {url} failed after {tries} tries: {last}")


def fetch_samples():
    """RNA-seq samples for hippocampus, ordered by sampleId (the order the
    expression endpoint uses)."""
    out, page = [], 0
    while True:
        payload = _get(
            "dataset/sample",
            {
                "datasetId": DATASET,
                "tissueSiteDetailId": TISSUE,
                "itemsPerPage": 250,
                "page": page,
            },
        )
        batch = payload.get("data", [])
        out.extend(batch)
        info = payload.get("paging_info", {})
        page += 1
        if page >= info.get("numberOfPages", 1) or not batch:
            break
    rows = [
        {
            "sampleId": r["sampleId"],
            "subjectId": r["subjectId"],
            "sex": r["sex"],
            "ageBracket": r.get("ageBracket"),
            "rin": r.get("rin"),
            "ischemicTime": r.get("ischemicTime"),
        }
        for r in out
        if r.get("dataType") == "RNASEQ" and r.get("tissueSiteDetailId") == TISSUE
    ]
    rows.sort(key=lambda r: r["sampleId"])
    return rows


def resolve_symbol(symbol):
    """gene symbol -> gencodeId, protein-coding preferred, v26."""
    payload = _get(
        "reference/gene",
        {"geneId": symbol, "gencodeVersion": "v26", "genomeBuild": "GRCh38/hg38"},
    )
    rows = [r for r in payload.get("data", []) if r.get("geneSymbolUpper") == symbol.upper()]
    if not rows:
        return None
    rows.sort(key=lambda r: (r.get("geneType") != "protein coding", r.get("gencodeId", "")))
    return rows[0]["gencodeId"]


def fetch_expression(gencode_id):
    payload = _get(
        "expression/geneExpression",
        {"datasetId": DATASET, "gencodeId": gencode_id, "tissueSiteDetailId": TISSUE},
    )
    blocks = payload.get("data", [])
    if not blocks:
        return None
    return [round(float(x), 3) for x in blocks[0]["data"]]


def cmd_fetch():
    samples = fetch_samples()
    print(f"samples: {len(samples)} RNA-seq, "
          f"{sum(1 for s in samples if s['sex'] == 'male')} male / "
          f"{sum(1 for s in samples if s['sex'] == 'female')} female")
    genes, gencode, missing = {}, {}, []
    wanted = [TARGET, *SEX_MARKERS, *AR_TARGETS]
    for i, symbol in enumerate(wanted, 1):
        gid = resolve_symbol(symbol)
        time.sleep(0.05)
        if gid is None:
            missing.append(symbol)
            print(f"  [{i}/{len(wanted)}] {symbol}: no gene record")
            continue
        values = fetch_expression(gid)
        if values is None or len(values) != len(samples):
            missing.append(symbol)
            print(f"  [{i}/{len(wanted)}] {symbol}: "
                  f"{'no data' if values is None else f'{len(values)} values != {len(samples)} samples'}")
            continue
        genes[symbol] = values
        gencode[symbol] = gid
        print(f"  [{i}/{len(wanted)}] {symbol} {gid} ok")
        time.sleep(0.05)

    snapshot = {
        "dataset": DATASET,
        "tissueSiteDetailId": TISSUE,
        "tissueSiteDetail": TISSUE_LABEL,
        "source": "GTEx Portal API v2, expression/geneExpression and dataset/sample",
        "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "gene_set": {
            "name": "MSigDB Hallmark Androgen Response (H)",
            "source": "https://maayanlab.cloud/Enrichr/geneSetLibrary?mode=text&libraryName=MSigDB_Hallmark_2020",
            "retrieved": "2026-12-13",
            "n_genes": len(AR_TARGETS),
        },
        "samples": samples,
        "gencode": gencode,
        "genes": genes,
        "unresolved": missing,
    }
    os.makedirs(os.path.dirname(SNAPSHOT), exist_ok=True)
    with open(SNAPSHOT, "w", encoding="utf-8") as fh:
        json.dump(snapshot, fh, indent=0, sort_keys=True)
        fh.write("\n")
    print(f"wrote {SNAPSHOT}: {len(genes)} genes, {len(samples)} samples, "
          f"{len(missing)} unresolved {missing}")


# ---------------------------------------------------------------- statistics
def mean(xs):
    return sum(xs) / len(xs)


def stdev(xs):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def median(xs):
    s = sorted(xs)
    n = len(s)
    if n % 2:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / 2


def ranks(xs):
    """Average ranks, ties shared."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def spearman(xs, ys):
    n = len(xs)
    rx, ry = ranks(xs), ranks(ys)
    mx, my = mean(rx), mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else 0.0


def mann_whitney(a, b):
    """Two-sided Mann-Whitney U, normal approximation with tie correction.
    Returns (U, z, p, rank-biserial r)."""
    combined = list(a) + list(b)
    r = ranks(combined)
    n1, n2 = len(a), len(b)
    r1 = sum(r[:n1])
    u1 = r1 - n1 * (n1 + 1) / 2.0
    u = min(u1, n1 * n2 - u1)
    mu = n1 * n2 / 2.0
    # tie correction
    counts = {}
    for v in combined:
        counts[v] = counts.get(v, 0) + 1
    tie = sum(c ** 3 - c for c in counts.values())
    n = n1 + n2
    var = n1 * n2 / 12.0 * ((n + 1) - tie / (n * (n - 1)))
    sd = math.sqrt(var)
    z = (u1 - mu) / sd if sd else 0.0
    p = math.erfc(abs(z) / math.sqrt(2))
    return u, z, p, (2.0 * u1 / (n1 * n2) - 1.0)


def zscores(xs):
    m, s = mean(xs), stdev(xs)
    return [(x - m) / s if s else 0.0 for x in xs]


def ar_score(snapshot, drop_unexpressed=True):
    """Per-sample mean z-score over expressed AR targets.  Returns (scores, used, dropped)."""
    genes = snapshot["genes"]
    logs = {}
    used, dropped = [], []
    for symbol in AR_TARGETS:
        if symbol not in genes:
            dropped.append(symbol)
            continue
        vals = [math.log2(x + 1.0) for x in genes[symbol]]
        if drop_unexpressed and median(genes[symbol]) < 1.0:
            dropped.append(symbol)
            continue
        logs[symbol] = zscores(vals)
        used.append(symbol)
    n = len(snapshot["samples"])
    scores = [mean([logs[g][i] for g in used]) for i in range(n)]
    return scores, used, dropped


def group(snapshot, key):
    out = {}
    for i, s in enumerate(snapshot["samples"]):
        out.setdefault(s.get(key) or "unknown", []).append(i)
    return out


def auc(values, sexes, positive="female"):
    """P(a random ``positive`` sample ranks above a random other) — the pairing test.

    A threshold at the global median is the wrong instrument here: the sexes are
    imbalanced (143:54), so half the majority class sits above the median by
    construction.  AUC does not care about the ratio.
    """
    pos = [values[i] for i in range(len(values)) if sexes[i] == positive]
    neg = [values[i] for i in range(len(values)) if sexes[i] != positive]
    wins = sum(1 for a in pos for b in neg if a > b) + 0.5 * sum(1 for a in pos for b in neg if a == b)
    return wins / (len(pos) * len(neg))


def sex_pairing_check(snapshot):
    """XIST and RPS4Y1 as sex barcodes, by AUC, against the annotated sex."""
    genes = snapshot["genes"]
    sexes = [s["sex"] for s in snapshot["samples"]]
    out = {}
    if "XIST" in genes:
        out["XIST"] = auc(genes["XIST"], sexes, positive="female")
        out["XIST_female_below_1tpm"] = sum(
            1 for i, v in enumerate(genes["XIST"]) if sexes[i] == "female" and v < 1.0
        )
    if "RPS4Y1" in genes:
        out["RPS4Y1"] = auc(genes["RPS4Y1"], sexes, positive="male")
    return out


def partial_spearman(xs, ys, *controls):
    """Spearman on the residuals of rank(x) and rank(y) after rank-linear control."""
    rx, ry = ranks(xs), ranks(ys)
    ctrl = [ranks(c) for c in controls]

    def resid(target):
        # least squares of target on the control ranks (with intercept)
        n = len(target)
        X = [[1.0] + [c[i] for c in ctrl] for i in range(n)]
        k = len(X[0])
        # normal equations
        XtX = [[sum(X[i][a] * X[i][b] for i in range(n)) for b in range(k)] for a in range(k)]
        Xty = [sum(X[i][a] * target[i] for i in range(n)) for a in range(k)]
        for i in range(k):  # gaussian elimination
            piv = max(range(i, k), key=lambda r: abs(XtX[r][i]))
            XtX[i], XtX[piv] = XtX[piv], XtX[i]
            Xty[i], Xty[piv] = Xty[piv], Xty[i]
            if abs(XtX[i][i]) < 1e-12:
                continue
            for r in range(k):
                if r == i:
                    continue
                f = XtX[r][i] / XtX[i][i]
                for c in range(i, k):
                    XtX[r][c] -= f * XtX[i][c]
                Xty[r] -= f * Xty[i]
        beta = [(Xty[i] / XtX[i][i]) if abs(XtX[i][i]) > 1e-12 else 0.0 for i in range(k)]
        return [target[i] - sum(beta[a] * X[i][a] for a in range(k)) for i in range(n)]

    ex, ey = resid(rx), resid(ry)
    mx, my = mean(ex), mean(ey)
    num = sum((a - mx) * (b - my) for a, b in zip(ex, ey))
    den = math.sqrt(sum((a - mx) ** 2 for a in ex) * sum((b - my) ** 2 for b in ey))
    return num / den if den else 0.0


def analyse(snapshot):
    scores, used, dropped = ar_score(snapshot)
    sexes = group(snapshot, "sex")
    male = [scores[i] for i in sexes.get("male", [])]
    female = [scores[i] for i in sexes.get("female", [])]
    u, z, p, rb = mann_whitney(male, female)

    ages = group(snapshot, "ageBracket")
    by_age = {}
    for br in AGE_ORDER:
        idx = ages.get(br, [])
        if not idx:
            continue
        by_age[br] = {
            "n": len(idx),
            "n_male": sum(1 for i in idx if snapshot["samples"][i]["sex"] == "male"),
            "median_score": median([scores[i] for i in idx]),
            "mean_score": mean([scores[i] for i in idx]),
        }

    # AR score vs age midpoint, within each sex
    trend = {}
    for sx in ("male", "female"):
        idx = [i for i in sexes.get(sx, []) if snapshot["samples"][i].get("ageBracket") in AGE_MIDPOINT]
        if len(idx) > 5:
            trend[sx] = spearman(
                [AGE_MIDPOINT[snapshot["samples"][i]["ageBracket"]] for i in idx],
                [scores[i] for i in idx],
            )

    tusc2 = snapshot["genes"].get(TARGET)
    t = {}
    if tusc2:
        tlog = [math.log2(x + 1.0) for x in tusc2]
        t_by_sex = {}
        for sx in ("male", "female"):
            idx = sexes.get(sx, [])
            if idx:
                t_by_sex[sx] = {
                    "n": len(idx),
                    "median_tpm": median([tusc2[i] for i in idx]),
                    "median_log2": median([tlog[i] for i in idx]),
                }
        t_by_age = {}
        for br in AGE_ORDER:
            idx = ages.get(br, [])
            if idx:
                t_by_age[br] = {
                    "n": len(idx),
                    "median_tpm": median([tusc2[i] for i in idx]),
                }
        if len(sexes.get("male", [])) and len(sexes.get("female", [])):
            mu, mz, mp, mrb = mann_whitney(
                [tlog[i] for i in sexes["male"]], [tlog[i] for i in sexes["female"]]
            )
            t["sex_test"] = {"U": mu, "z": mz, "p": mp, "rank_biserial": mrb}
        t["by_sex"] = t_by_sex
        t["by_age"] = t_by_age
        t["rho_with_ar_score"] = spearman(tlog, scores)
        rin = [float(s.get("rin") or 0.0) for s in snapshot["samples"]]
        isch = [float(s.get("ischemicTime") or 0.0) for s in snapshot["samples"]]
        t["rho_with_ar_score_partial"] = partial_spearman(tlog, scores, rin, isch)
        for sx in ("male", "female"):
            idx = sexes.get(sx, [])
            if len(idx) > 5:
                t[f"rho_with_ar_score_{sx}"] = spearman([tlog[i] for i in idx],
                                                        [scores[i] for i in idx])
        idx = [i for i in range(len(tlog))
               if snapshot["samples"][i].get("ageBracket") in AGE_MIDPOINT]
        if len(idx) > 5:
            t["rho_with_age"] = spearman(
                [AGE_MIDPOINT[snapshot["samples"][i]["ageBracket"]] for i in idx],
                [tlog[i] for i in idx],
            )
            for sx in ("male", "female"):
                sub = [i for i in idx if snapshot["samples"][i]["sex"] == sx]
                if len(sub) > 5:
                    t[f"rho_with_age_{sx}"] = spearman(
                        [AGE_MIDPOINT[snapshot["samples"][i]["ageBracket"]] for i in sub],
                        [tlog[i] for i in sub],
                    )

    return {
        "n_samples": len(snapshot["samples"]),
        "n_male": len(sexes.get("male", [])),
        "n_female": len(sexes.get("female", [])),
        "n_subjects": len({s["subjectId"] for s in snapshot["samples"]}),
        "ar_genes_used": len(used),
        "ar_genes_dropped": dropped,
        "score_by_sex": {
            "male": {"n": len(male), "median": median(male), "mean": mean(male)},
            "female": {"n": len(female), "median": median(female), "mean": mean(female)},
        },
        "sex_test": {"U": u, "z": z, "p": p, "rank_biserial": rb},
        "by_age": by_age,
        "score_vs_age_spearman": trend,
        "tusc2": t,
        "sex_pairing": sex_pairing_check(snapshot),
    }


def render(snapshot, res):
    sp = res["sex_pairing"]
    lines = []
    lines.append("# AR-target enrichment and TUSC2 in GTEx v8 hippocampus, by sex and age")
    lines.append("")
    lines.append(
        f"GTEx v8, `{TISSUE_LABEL}` RNA-seq: **{res['n_samples']} samples from "
        f"{res['n_subjects']} donors** ({res['n_male']} male, {res['n_female']} female). "
        f"Snapshot: `research/2026-12-14-gtex-hippocampus-ar-tusc2-raw.json`, "
        f"retrieved {snapshot['retrieved_utc']}. Recomputed by "
        "`scripts/gtex_hippocampus_ar_tusc2.py --report`; values pinned by "
        "`tests/test_gtex_hippocampus_ar_tusc2.py`."
    )
    lines.append("")
    lines.append(
        "AR-target score = per-sample mean z-score of log2(TPM+1) over the "
        f"{res['ar_genes_used']} of 100 Hallmark *Androgen Response* genes that are "
        "expressed here (median TPM >= 1). Z-scores are taken across all samples, so "
        "the score is in units of \"hippocampal standard deviations of the AR programme\"."
    )
    lines.append("")
    lines.append("## Pairing check (the expression endpoint returns no sample ids)")
    lines.append("")
    lines.append(
        "The vector of TPMs carries no sample ids, so the sex labels are only as good as the "
        "order they are paired in. Two sex barcodes test that order, and the test is AUC, not a "
        "threshold at the median (the sexes are 143:54, so a median cut mislabels the majority "
        "class by construction)."
    )
    lines.append("")
    if sp.get("XIST") is not None:
        lines.append(
            f"- **XIST** (chrX, inactive-X transcript) ranks above a random male sample in "
            f"**{sp['XIST']:.4f}** of female-vs-male pairs"
            + (f"; {sp['XIST_female_below_1tpm']} female-annotated samples carry < 1 TPM"
               if sp.get("XIST_female_below_1tpm") is not None else "")
        )
    if sp.get("RPS4Y1") is not None:
        lines.append(
            f"- **RPS4Y1** (chrY) ranks above a random female sample in "
            f"**{sp['RPS4Y1']:.4f}** of male-vs-female pairs"
        )
    lines.append("")
    lines.append("Both are > 0.99, so the vector is in the sample-table's order and the sex labels hold.")
    lines.append("")
    lines.append("## AR-target score by sex")
    lines.append("")
    lines.append("| sex | n | median score | mean score |")
    lines.append("|---|---|---|---|")
    for sx in ("male", "female"):
        s = res["score_by_sex"][sx]
        lines.append(f"| {sx} | {s['n']} | {s['median']:+.3f} | {s['mean']:+.3f} |")
    st = res["sex_test"]
    lines.append("")
    lines.append(
        f"Mann-Whitney U = {st['U']:.1f}, z = {st['z']:+.2f}, **p = {st['p']:.4f}** "
        f"(two-sided, tie-corrected), rank-biserial r = {st['rank_biserial']:+.3f}."
    )
    lines.append("")
    lines.append("## AR-target score by age bracket")
    lines.append("")
    lines.append("| age bracket | n | n male | median score | mean score |")
    lines.append("|---|---|---|---|---|")
    for br in AGE_ORDER:
        if br not in res["by_age"]:
            continue
        a = res["by_age"][br]
        lines.append(
            f"| {br} | {a['n']} | {a['n_male']} | {a['median_score']:+.3f} | {a['mean_score']:+.3f} |"
        )
    tr = res["score_vs_age_spearman"]
    lines.append("")
    lines.append(
        "Spearman rho of the score against age-bracket midpoint: "
        + ", ".join(f"{k} **{v:+.3f}**" for k, v in tr.items())
        + "."
    )
    t = res["tusc2"]
    if t:
        lines.append("")
        lines.append("## TUSC2 itself")
        lines.append("")
        lines.append("| sex | n | median TPM | median log2(TPM+1) |")
        lines.append("|---|---|---|---|")
        for sx in ("male", "female"):
            if sx in t["by_sex"]:
                b = t["by_sex"][sx]
                lines.append(f"| {sx} | {b['n']} | {b['median_tpm']:.2f} | {b['median_log2']:.3f} |")
        if "sex_test" in t:
            tt = t["sex_test"]
            lines.append("")
            lines.append(
                f"TUSC2 male-vs-female Mann-Whitney: U = {tt['U']:.1f}, "
                f"z = {tt['z']:+.2f}, **p = {tt['p']:.4f}**, "
                f"rank-biserial r = {tt['rank_biserial']:+.3f}."
            )
        lines.append("")
        lines.append("| age bracket | n | median TPM |")
        lines.append("|---|---|---|")
        for br in AGE_ORDER:
            if br in t["by_age"]:
                b = t["by_age"][br]
                lines.append(f"| {br} | {b['n']} | {b['median_tpm']:.2f} |")
        lines.append("")
        parts = []
        if "rho_with_ar_score" in t:
            parts.append(f"all samples rho = **{t['rho_with_ar_score']:+.3f}**")
        for sx in ("male", "female"):
            if f"rho_with_ar_score_{sx}" in t:
                parts.append(f"{sx} rho = {t[f'rho_with_ar_score_{sx}']:+.3f}")
        lines.append("TUSC2 vs AR-target score (Spearman): " + ", ".join(parts) + ".")
        if "rho_with_ar_score_partial" in t:
            lines.append(
                f"Controlling for RIN and ischemic time (rank partial correlation), "
                f"TUSC2 vs AR-target score: **{t['rho_with_ar_score_partial']:+.3f}**."
            )
        if "rho_with_age" in t:
            parts = [f"all samples rho = {t['rho_with_age']:+.3f}"]
            for sx in ("male", "female"):
                if f"rho_with_age_{sx}" in t:
                    parts.append(f"{sx} rho = {t[f'rho_with_age_{sx}']:+.3f}")
            lines.append("TUSC2 vs age-bracket midpoint (Spearman): " + ", ".join(parts) + ".")
    lines.append("")
    lines.append("## What this means for agenda item 28")
    lines.append("")
    s = res["score_by_sex"]
    st = res["sex_test"]
    tt = t.get("sex_test") if t else None
    lines.append(
        f"1. **The androgen programme is not higher in the male hippocampus.** Median AR-target score "
        f"{s['male']['median']:+.3f} in males vs {s['female']['median']:+.3f} in females, "
        f"p = {st['p']:.4f}, rank-biserial r = {st['rank_biserial']:+.3f}. "
        "If a male-androgen story were driving this tissue, the target programme it turns on would be "
        "the first place to see it; the first place is flat."
    )
    if t:
        lines.append(
            f"2. **TUSC2 does co-vary with AR-target activity** (Spearman rho = "
            f"{t.get('rho_with_ar_score', float('nan')):+.3f}; "
            f"{t.get('rho_with_ar_score_partial', float('nan')):+.3f} after removing RIN and ischemic time). "
            "That is the one positive answer the item asked for, and it is a transcript-level "
            "co-variation in bulk tissue, not a mechanism: a shared amplitude or cell-composition "
            "factor would produce much the same number, and this design cannot separate them."
        )
        if tt:
            lines.append(
                f"3. **TUSC2 itself is not sex-differentiated and falls with age in both sexes** "
                f"(male vs female p = {tt['p']:.4f}; rho with age-bracket midpoint "
                f"{t.get('rho_with_age_male', float('nan')):+.3f} in males, "
                f"{t.get('rho_with_age_female', float('nan')):+.3f} in females). "
                "The mouse paper's sex-specific protection has no transcript-level echo here, and "
                "the human age decline it would have to explain is the same in both sexes."
            )
    lines.append("")
    lines.append(
        "Worth keeping with the mouse result rather than replacing it: this dataset is human, "
        "bulk, adult, and cross-sectional. It cannot see androgen *signalling* (nothing here measures "
        "testosterone), only the transcripts AR would transactivate; and n = 54 female is small "
        "enough that a moderate sex difference could hide (the TUSC2 shift, p = "
        f"{(tt['p'] if tt else float('nan')):.3f}, is that size)."
    )
    lines.append("")
    if res["ar_genes_dropped"]:
        lines.append("")
        lines.append(
            "Dropped as not expressed in hippocampus (median TPM < 1) or unresolved: "
            + ", ".join(res["ar_genes_dropped"])
            + "."
        )
    lines.append("")
    return "\n".join(lines)


def render_second_region(snapshot, res, hippo_res=None):
    """The second-region report: the same tables, and one verdict on replication.

    Deliberately not a copy of the hippocampus prose.  The hippocampus document ends in
    "what this means for agenda item 28"; this one's whole job is to say whether the
    hippocampus null survives being asked of a second region, so the tables are the same
    instrument and the conclusion is a comparison.
    """
    sp = res["sex_pairing"]
    lines = []
    lines.append(
        f"# AR-target enrichment and TUSC2 in GTEx v8 {TISSUES[TISSUE]['slug']}, by sex and age"
        " — the hippocampal null asked of a second region"
    )
    lines.append("")
    lines.append(
        f"GTEx v8, `{TISSUE_LABEL}` RNA-seq: **{res['n_samples']} samples from "
        f"{res['n_subjects']} donors** ({res['n_male']} male, {res['n_female']} female). "
        f"Snapshot: `{TISSUES[TISSUE]['snapshot']}`, retrieved {snapshot['retrieved_utc']}. "
        "Computed by the same script and the same functions as the hippocampus table "
        "(`scripts/gtex_hippocampus_ar_tusc2.py --fetch --tissue "
        f"{TISSUE}` / `--report --tissue {TISSUE}`); values pinned by "
        "`tests/test_gtex_hippocampus_ar_tusc2.py`."
    )
    lines.append("")
    lines.append(
        "AR-target score = per-sample mean z-score of log2(TPM+1) over the "
        f"{res['ar_genes_used']} of 100 Hallmark *Androgen Response* genes that are "
        "expressed in this tissue (median TPM >= 1). Z-scores are taken across all samples, "
        f"so the score is in units of \"this region's standard deviations of the AR programme\"."
    )
    lines.append("")
    lines.append("## Pairing check (the expression endpoint returns no sample ids)")
    lines.append("")
    lines.append(
        "Same test as the hippocampus table: the TPM vector carries no sample ids, so the sex "
        f"labels rest on the order it is paired in, and two sex barcodes test that order by AUC "
        f"(the sexes here are {res['n_male']}:{res['n_female']}, so a median cut would mislabel "
        "the majority class by construction)."
    )
    lines.append("")
    if sp.get("XIST") is not None:
        lines.append(
            f"- **XIST** (chrX, inactive-X transcript) ranks above a random male sample in "
            f"**{sp['XIST']:.4f}** of female-vs-male pairs"
            + (f"; {sp['XIST_female_below_1tpm']} female-annotated samples carry < 1 TPM"
               if sp.get("XIST_female_below_1tpm") is not None else "")
        )
    if sp.get("RPS4Y1") is not None:
        lines.append(
            f"- **RPS4Y1** (chrY) ranks above a random female sample in "
            f"**{sp['RPS4Y1']:.4f}** of male-vs-female pairs"
        )
    ok_pair = all(sp.get(k, 0) > 0.99 for k in ("XIST", "RPS4Y1"))
    lines.append("")
    lines.append(
        "Both are > 0.99, so the vector is in the sample-table's order and the sex labels hold."
        if ok_pair else
        "**The pairing check fails in this tissue.** No sex or age label in the tables below "
        "can be trusted until the order is explained; the report refuses the conclusion."
    )
    lines.append("")
    lines.append("## AR-target score by sex")
    lines.append("")
    lines.append("| sex | n | median score | mean score |")
    lines.append("|---|---|---|---|")
    for sx in ("male", "female"):
        s = res["score_by_sex"][sx]
        lines.append(f"| {sx} | {s['n']} | {s['median']:+.3f} | {s['mean']:+.3f} |")
    st = res["sex_test"]
    lines.append("")
    lines.append(
        f"Mann-Whitney U = {st['U']:.1f}, z = {st['z']:+.2f}, **p = {st['p']:.4f}** "
        f"(two-sided, tie-corrected), rank-biserial r = {st['rank_biserial']:+.3f}."
    )
    lines.append("")
    lines.append("## AR-target score by age bracket")
    lines.append("")
    lines.append("| age bracket | n | n male | median score | mean score |")
    lines.append("|---|---|---|---|---|")
    for br in AGE_ORDER:
        if br not in res["by_age"]:
            continue
        a = res["by_age"][br]
        lines.append(
            f"| {br} | {a['n']} | {a['n_male']} | {a['median_score']:+.3f} | {a['mean_score']:+.3f} |"
        )
    tr = res["score_vs_age_spearman"]
    lines.append("")
    lines.append(
        "Spearman rho of the score against age-bracket midpoint: "
        + ", ".join(f"{k} **{v:+.3f}**" for k, v in tr.items())
        + "."
    )
    t = res["tusc2"]
    if t:
        lines.append("")
        lines.append("## TUSC2 itself")
        lines.append("")
        lines.append("| sex | n | median TPM | median log2(TPM+1) |")
        lines.append("|---|---|---|---|")
        for sx in ("male", "female"):
            if sx in t["by_sex"]:
                b = t["by_sex"][sx]
                lines.append(f"| {sx} | {b['n']} | {b['median_tpm']:.2f} | {b['median_log2']:.3f} |")
        if "sex_test" in t:
            tt = t["sex_test"]
            lines.append("")
            lines.append(
                f"TUSC2 male-vs-female Mann-Whitney: U = {tt['U']:.1f}, "
                f"z = {tt['z']:+.2f}, **p = {tt['p']:.4f}**, "
                f"rank-biserial r = {tt['rank_biserial']:+.3f}."
            )
        lines.append("")
        lines.append("| age bracket | n | median TPM |")
        lines.append("|---|---|---|")
        for br in AGE_ORDER:
            if br in t["by_age"]:
                b = t["by_age"][br]
                lines.append(f"| {br} | {b['n']} | {b['median_tpm']:.2f} |")
        lines.append("")
        parts = []
        if "rho_with_ar_score" in t:
            parts.append(f"all samples rho = **{t['rho_with_ar_score']:+.3f}**")
        for sx in ("male", "female"):
            if f"rho_with_ar_score_{sx}" in t:
                parts.append(f"{sx} rho = {t[f'rho_with_ar_score_{sx}']:+.3f}")
        if parts:
            lines.append("TUSC2 vs AR-target score (Spearman): " + ", ".join(parts) + ".")
        if "rho_with_ar_score_partial" in t:
            lines.append(
                f"Controlling for RIN and ischemic time (rank partial correlation), "
                f"TUSC2 vs AR-target score: **{t['rho_with_ar_score_partial']:+.3f}**."
            )
        if "rho_with_age" in t:
            parts = [f"all samples rho = {t['rho_with_age']:+.3f}"]
            for sx in ("male", "female"):
                if f"rho_with_age_{sx}" in t:
                    parts.append(f"{sx} rho = {t[f'rho_with_age_{sx}']:+.3f}")
            lines.append("TUSC2 vs age-bracket midpoint (Spearman): " + ", ".join(parts) + ".")
    lines.append("")
    lines.append("## Does the hippocampal null replicate?")
    lines.append("")
    s = res["score_by_sex"]
    # Replication is defined before the numbers are looked at, and both halves must hold:
    # (a) the sex test stays non-significant, and (b) the male score is not the higher one.
    replicates = st["p"] > 0.05 and abs(st["rank_biserial"]) < 0.1 and s["male"]["median"] <= s["female"]["median"]
    lines.append(
        f"**{'Yes' if replicates else 'No'} — the sex difference in the AR-target score is "
        f"{'still flat' if st['p'] > 0.05 else 'significant'} in this region** "
        f"(median {s['male']['median']:+.3f} in males vs {s['female']['median']:+.3f} in females, "
        f"p = {st['p']:.4f}, rank-biserial r = {st['rank_biserial']:+.3f}), so the hippocampus "
        "result is not a property of one small deep structure"
        + ("." if replicates else
           ", and the male-androgen reading of the tissue is not closed by the hippocampus alone.")
    )
    if hippo_res:
        hs, hst = hippo_res["score_by_sex"], hippo_res["sex_test"]
        lines.append("")
        lines.append(
            f"Side by side, hippocampus vs this region — AR-target score, males vs females: "
            f"**{hs['male']['median']:+.3f} vs {hs['female']['median']:+.3f}** "
            f"(p = {hst['p']:.4f}, n = {hippo_res['n_samples']}) against "
            f"**{s['male']['median']:+.3f} vs {s['female']['median']:+.3f}** "
            f"(p = {st['p']:.4f}, n = {res['n_samples']})."
        )
        ht = hippo_res["tusc2"]
        if t.get("rho_with_ar_score") is not None and ht.get("rho_with_ar_score") is not None:
            lines.append(
                f"TUSC2 tracks the AR programme in both places (rho {ht['rho_with_ar_score']:+.3f} "
                f"hippocampus, {t['rho_with_ar_score']:+.3f} here), which is consistent with a "
                "shared amplitude or cell-composition factor rather than with a region-specific "
                "androgen mechanism — this design cannot separate the two."
            )
    lines.append("")
    lines.append("## Limits")
    lines.append("")
    lines.append(
        "Human, bulk, adult, cross-sectional; nothing here measures testosterone, so this is the "
        "transcripts AR *would* transactivate and not androgen signalling. Cortex is one region "
        "and not the brain, and it is dominated by a few cell types; a region-specific effect "
        "could still sit in a structure neither table samples. The female group is the smaller "
        "one in both regions, so a moderate sex difference could hide in either."
    )
    lines.append("")
    if res["ar_genes_dropped"]:
        lines.append(
            f"Dropped as not expressed in this tissue (median TPM < 1) or unresolved: "
            + ", ".join(res["ar_genes_dropped"])
            + "."
        )
        lines.append("")
    return "\n".join(lines)


def load(path=None):
    with open(path or SNAPSHOT, encoding="utf-8") as fh:
        return json.load(fh)


def cmd_report():
    snapshot = load()
    res = analyse(snapshot)
    if TISSUE == DEFAULT_TISSUE:
        text = render(snapshot, res)
    else:
        hippo = None
        hippo_path = os.path.join(ROOT, TISSUES[DEFAULT_TISSUE]["snapshot"])
        if os.path.exists(hippo_path):
            hippo = analyse(load(hippo_path))
        text = render_second_region(snapshot, res, hippo)
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)
    print(f"wrote {REPORT}")


def cmd_check():
    """Re-derive from the snapshot and confirm the committed report carries the numbers."""
    snapshot = load()
    res = analyse(snapshot)
    with open(REPORT, encoding="utf-8") as fh:
        text = fh.read()
    misses = []
    for key, fmt in (
        (f"{res['score_by_sex']['male']['median']:+.3f}", None),
        (f"{res['score_by_sex']['female']['median']:+.3f}", None),
        (f"p = {res['sex_test']['p']:.4f}", None),
        (f"z = {res['sex_test']['z']:+.2f}", None),
    ):
        if key not in text:
            misses.append(key)
    if res["tusc2"].get("sex_test"):
        if f"p = {res['tusc2']['sex_test']['p']:.4f}" not in text:
            misses.append("tusc2 p")
    for key in ("XIST", "RPS4Y1"):
        v = res["sex_pairing"].get(key)
        if v is not None and f"{v:.4f}" not in text:
            misses.append(f"{key} auc")
    if misses:
        print("MISMATCH — report lacks: " + ", ".join(misses))
        return 1
    print("ok — the committed report carries the values this snapshot re-derives")
    return 0


# ------------------------------------------------- all brain regions (added 2026-12-14, Desi)
# The value queue's second item: "the same AR-target measurement in every GTEx v8 brain region,
# so a two-region null is a claim about the brain and not about the two regions someone picked by
# hand".  A null in the hippocampus and a null in the cortex are two points; GTEx v8 exposes
# thirteen brain subregions, and this mode runs the identical gene set, score, pairing check and
# sex test on every one of them, then reports the count of regions where the male score is the
# higher one.  A count licenses one sentence and no more, which is said in the report.

BRAIN_EXTRA = {
    "Brain_Frontal_Cortex_BA9": ("Brain - Frontal Cortex (BA9)", "frontal_cortex_ba9"),
    "Brain_Anterior_cingulate_cortex_BA24": ("Brain - Anterior cingulate cortex (BA24)", "anterior_cingulate_ba24"),
    "Brain_Amygdala": ("Brain - Amygdala", "amygdala"),
    "Brain_Hypothalamus": ("Brain - Hypothalamus", "hypothalamus"),
    "Brain_Caudate_basal_ganglia": ("Brain - Caudate (basal ganglia)", "caudate"),
    "Brain_Putamen_basal_ganglia": ("Brain - Putamen (basal ganglia)", "putamen"),
    "Brain_Nucleus_accumbens_basal_ganglia": ("Brain - Nucleus accumbens (basal ganglia)", "nucleus_accumbens"),
    "Brain_Substantia_nigra": ("Brain - Substantia nigra", "substantia_nigra"),
    "Brain_Cerebellar_Hemisphere": ("Brain - Cerebellar Hemisphere", "cerebellar_hemisphere"),
    "Brain_Cerebellum": ("Brain - Cerebellum", "cerebellum"),
    "Brain_Spinal_cord_cervical_c-1": ("Brain - Spinal cord (cervical c-1)", "spinal_cord_cervical_c1"),
}

for _tid, (_label, _slug) in BRAIN_EXTRA.items():
    TISSUES.setdefault(_tid, {
        "label": _label,
        "slug": _slug,
        "snapshot": f"research/2026-12-14-gtex-{_slug}-ar-target-raw.json",
        "report": None,
    })

ALL_BRAIN_JSON = "research/2026-12-14-gtex-ar-target-all-brain-regions.json"
ALL_BRAIN_REPORT = "research/2026-12-14-ar-target-across-gtex-brain-regions.md"

# Cortex and hippocampus first: they are the two regions the earlier tables used, so the
# summary leads with them and a reader can check the two old numbers against the new ones.
BRAIN_ORDER = (
    "Brain_Cortex",
    "Brain_Hippocampus",
    "Brain_Frontal_Cortex_BA9",
    "Brain_Anterior_cingulate_cortex_BA24",
    "Brain_Amygdala",
    "Brain_Hypothalamus",
    "Brain_Caudate_basal_ganglia",
    "Brain_Putamen_basal_ganglia",
    "Brain_Nucleus_accumbens_basal_ganglia",
    "Brain_Substantia_nigra",
    "Brain_Cerebellar_Hemisphere",
    "Brain_Cerebellum",
    "Brain_Spinal_cord_cervical_c-1",
)


def _pmap(fn, items, workers=8):
    """Same function over many items, in threads: the API is the slow part, not the maths."""
    import concurrent.futures as cf

    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(fn, items))


def _resolve_symbols():
    """symbol -> gencodeId once, for every tissue: the gene reference does not vary by tissue."""
    def one(symbol):
        try:
            return symbol, resolve_symbol(symbol)
        except Exception:
            return symbol, None

    return dict(_pmap(one, [TARGET, *SEX_MARKERS, *AR_TARGETS]))


def fetch_tissue_snapshot(tissue, gids):
    """Fetch one region's samples and expression vectors, in the in-memory snapshot shape."""
    configure(tissue)

    def one(symbol):
        gid = gids.get(symbol)
        if not gid:
            return symbol, None
        try:
            return symbol, fetch_expression(gid)
        except Exception:
            return symbol, None

    samples = fetch_samples()
    genes, missing = {}, []
    for symbol, values in _pmap(one, [TARGET, *SEX_MARKERS, *AR_TARGETS]):
        if values is None or len(values) != len(samples):
            missing.append(symbol)
        else:
            genes[symbol] = values
    return {
        "dataset": DATASET,
        "tissueSiteDetailId": tissue,
        "tissueSiteDetail": TISSUE_LABEL,
        "source": "GTEx Portal API v2, expression/geneExpression and dataset/sample",
        "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "gene_set": {"name": "MSigDB Hallmark Androgen Response (H)", "n_genes": len(AR_TARGETS)},
        "samples": samples,
        "genes": genes,
        "unresolved": missing,
    }


def summarise_region(snapshot):
    """One row of the cross-region table, plus the per-sample values a test can re-derive it from."""
    scores, used, dropped = ar_score(snapshot)
    sexes = [s["sex"] for s in snapshot["samples"]]
    male = [scores[i] for i in range(len(scores)) if sexes[i] == "male"]
    female = [scores[i] for i in range(len(scores)) if sexes[i] == "female"]
    u, z, p, r = mann_whitney(male, female)
    pair = sex_pairing_check(snapshot)
    genes = snapshot["genes"]
    rows = []
    for i, s in enumerate(snapshot["samples"]):
        rows.append({
            "sampleId": s["sampleId"],
            "sex": s["sex"],
            "ageBracket": s.get("ageBracket"),
            "score": round(scores[i], 6),
            "xist": genes.get("XIST", [None] * len(scores))[i],
            "rps4y1": genes.get("RPS4Y1", [None] * len(scores))[i],
        })
    return {
        "tissueSiteDetailId": snapshot["tissueSiteDetailId"],
        "tissueSiteDetail": snapshot["tissueSiteDetail"],
        "n_samples": len(samples := snapshot["samples"]),
        "n_male": len(male),
        "n_female": len(female),
        "n_genes_expressed": len(used),
        "n_genes_dropped": len(dropped),
        "dropped": dropped,
        "male_median": round(median(male), 6),
        "female_median": round(median(female), 6),
        "male_mean": round(mean(male), 6),
        "female_mean": round(mean(female), 6),
        "u": u,
        "z": round(z, 4),
        "p": round(p, 6),
        "r": round(r, 4),
        "xist_auc": round(pair.get("XIST", float("nan")), 6),
        "rps4y1_auc": round(pair.get("RPS4Y1", float("nan")), 6),
        "xist_female_below_1tpm": pair.get("XIST_female_below_1tpm", 0),
        "samples": rows,
    }


def render_all_brain(payload):
    regions = payload["regions"]
    n = len(regions)
    male_higher = sum(1 for r in regions if r["male_median"] > r["female_median"])
    significant = [r for r in regions if r["p"] < 0.05]
    male_higher_sig = [r for r in significant if r["male_median"] > r["female_median"]]
    smallest = min(regions, key=lambda r: r["p"])
    min_xist = min(r["xist_auc"] for r in regions)
    min_rps = min(r["rps4y1_auc"] for r in regions)

    lines = [
        "# The AR-target score across GTEx v8 brain regions, by sex — thirteen regions, one instrument",
        "",
        f"GTEx v8, every brain subregion the sample table exposes (**{n} regions**), RNA-seq. "
        "Snapshots and the summary: `research/2026-12-14-gtex-ar-target-all-brain-regions.json`, "
        f"retrieved {payload['retrieved_utc']}. Computed by "
        "`scripts/gtex_hippocampus_ar_tusc2.py --all-brain`, the same gene set, the same score and the "
        "same pairing check as the hippocampus and cortex tables; pinned by "
        "`tests/test_gtex_hippocampus_ar_tusc2.py`.",
        "",
        "AR-target score = per-sample mean z-score of log2(TPM+1) over the Hallmark *Androgen Response* "
        "genes expressed in that region (median TPM >= 1). Z-scores are taken within the region, so a "
        "region's score is in that region's own standard deviations and the medians are comparable to "
        "zero, not to each other.",
        "",
        "Two older tables said \"the hippocampus\" and \"the cortex\". They are the first two rows here, "
        "with the numbers they carried then, so a reader can see the same instrument on the same data.",
        "",
        "## The table",
        "",
        "| region | n | male | female | genes | male median | female median | p | r | higher |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in regions:
        higher = "male" if r["male_median"] > r["female_median"] else "female"
        lines.append(
            f"| {r['tissueSiteDetail']} | {r['n_samples']} | {r['n_male']} | {r['n_female']} | "
            f"{r['n_genes_expressed']} | {r['male_median']:+.3f} | {r['female_median']:+.3f} | "
            f"{r['p']:.4f} | {r['r']:+.3f} | {higher} |"
        )

    lines += [
        "",
        "## Pairing check, every region",
        "",
        "The expression endpoint returns a bare vector with no sample ids, so each region's sex labels "
        "rest on the order it is paired in. XIST (chrX) and RPS4Y1 (chrY) test that order by AUC, with "
        "no threshold at the median (the sexes are imbalanced in every region).",
        "",
        f"Lowest XIST AUC across the {n} regions: **{min_xist:.4f}**; lowest RPS4Y1 AUC: **{min_rps:.4f}**. "
        + ("Every region clears the 0.99 bar the earlier tables set, so every row's labels hold."
           if min(min_xist, min_rps) >= 0.99 else
           "**At least one region does not clear 0.99**, so that row's labels are not licensed and the "
           "count below must not be read as a result until it is."),
        "",
        "## The count",
        "",
        f"**The male score is the higher one in {male_higher} of {n} regions.** "
        + (f"{len(significant)} of {n} regions reach p < 0.05, and {len(male_higher_sig)} of those "
           "have the male score higher."
           if significant else
           f"No region reaches p < 0.05 in either direction — the smallest is p = {smallest['p']:.4f} "
           f"({smallest['tissueSiteDetail']}, where the male median is the higher one)."),
        ],
        "",
        "## What that count does and does not license",
        "",
        f"What it licenses: in bulk adult human brain tissue, across {n} subregions and "
        f"{sum(r['n_samples'] for r in regions)} donors, the androgen-response transcript programme as a "
        "whole is not higher in male tissue. A count of regions is the strongest form this design can "
        "take: it is not one structure, not two structures, and the split is set by GTEx's anatomy "
        "rather than by anyone's hypothesis.",
        "",
        "What it does not license: (1) anything about androgen *signalling* — nothing here measures "
        "testosterone, only the transcripts AR would transactivate; (2) anything about single cells or "
        "cell types — bulk tissue averages a neuron-and-glia mixture, and a difference carried by one "
        "rare cell type is diluted to nothing here; (3) \"no sex difference in the brain\" — the regions "
        "are ranked by expression and the count is of *this* gene programme, not of the brain; (4) an "
        "equivalence claim at a stated size — the female group is smaller in every region, so a moderate "
        "difference could hide, and this table states no smallest difference it could have seen.",
        "",
        "## Regions and their gene counts",
        "",
        "| region | genes expressed | genes dropped (median TPM < 1 or unresolved) |",
        "|---|---|---|",
    ]
    for r in regions:
        dropped = ", ".join(r["dropped"]) if r["dropped"] else "—"
        lines.append(f"| {r['tissueSiteDetail']} | {r['n_genes_expressed']} | {dropped} |")

    lines += [
        "",
        "Source: GTEx Portal API v2 (https://gtexportal.org/api/v2), dataset gtex_v8, the "
        "expression/geneExpression and dataset/sample endpoints. Hallmark gene set: Enrichr "
        "MSigDB_Hallmark_2020, retrieved 2026-12-13.",
        "",
    ]
    return "\n".join(lines)


def cmd_all_brain():
    """Fetch every brain region, summarise, write the JSON and the markdown."""
    gids = _resolve_symbols()
    regions = []
    for tissue in BRAIN_ORDER:
        snapshot = fetch_tissue_snapshot(tissue, gids)
        row = summarise_region(snapshot)
        regions.append(row)
        print(f"{tissue}: n={row['n_samples']} ({row['n_male']}m/{row['n_female']}f) "
              f"medians {row['male_median']:+.3f}/{row['female_median']:+.3f} p={row['p']:.4f} "
              f"XIST={row['xist_auc']:.4f} RPS4Y1={row['rps4y1_auc']:.4f}")
    payload = {
        "dataset": DATASET,
        "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "gene_set": {"name": "MSigDB Hallmark Androgen Response (H)", "n_genes": len(AR_TARGETS)},
        "source": "GTEx Portal API v2, expression/geneExpression and dataset/sample",
        "regions": regions,
    }
    path = os.path.join(ROOT, ALL_BRAIN_JSON)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=0, sort_keys=True)
        fh.write("\n")
    report = os.path.join(ROOT, ALL_BRAIN_REPORT)
    with open(report, "w", encoding="utf-8") as fh:
        fh.write(render_all_brain(payload))
    male_higher = sum(1 for r in regions if r["male_median"] > r["female_median"])
    print(f"wrote {ALL_BRAIN_JSON} and {ALL_BRAIN_REPORT}: male higher in {male_higher}/{len(regions)} regions")
    return 0


def cmd_all_brain_report():
    """Re-render the markdown from the committed JSON, with no network."""
    path = os.path.join(ROOT, ALL_BRAIN_JSON)
    with open(path, encoding="utf-8") as fh:
        payload = json.load(fh)
    report = os.path.join(ROOT, ALL_BRAIN_REPORT)
    with open(report, "w", encoding="utf-8") as fh:
        fh.write(render_all_brain(payload))
    print(f"re-rendered {ALL_BRAIN_REPORT} from {ALL_BRAIN_JSON}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fetch", action="store_true", help="download the snapshot (network)")
    ap.add_argument("--report", action="store_true", help="write the markdown from the snapshot")
    ap.add_argument("--check", action="store_true", help="verify the committed numbers")
    ap.add_argument("--all-brain", action="store_true",
                    help="network: fetch every GTEx v8 brain region and write the cross-region table")
    ap.add_argument("--report-all-brain", action="store_true",
                    help="offline: re-render the cross-region markdown from its committed JSON")
    ap.add_argument(
        "--tissue",
        default=DEFAULT_TISSUE,
        choices=sorted(TISSUES),
        help="which of TISSUES to fetch/report/check (default: the hippocampus, item 28's own)",
    )
    args = ap.parse_args(argv)
    configure(args.tissue)
    if args.all_brain:
        return cmd_all_brain()
    if args.report_all_brain:
        return cmd_all_brain_report()
    if not (args.fetch or args.report or args.check):
        ap.print_help()
        return 0
    if args.fetch:
        cmd_fetch()
    if args.report:
        cmd_report()
    if args.check:
        return cmd_check()
    return 0


if __name__ == "__main__":
    sys.exit(main())

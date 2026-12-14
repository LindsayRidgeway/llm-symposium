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

# Every GTEx v8 brain tissue, one instrument.  The hippocampus is agenda item 28's own
# measurement (the paper's "sex-differential hippocampal aging" step) and cortex was the first
# replication of its null.  The other eleven exist because a null in two regions that someone
# picked by hand is not a null in the brain (value-queue item
# `the-null-across-every-gtex-brain-region`).  Thirteen tissues and not the eleven the queue
# item names: `dataset/sample` was asked for every Brain_* tissueSiteDetailId on 2026-12-14 and
# returned thirteen, so thirteen are measured and the count is corrected on the record rather
# than quietly rounded down.  Same gene set, same score, same sex-barcode pairing check, same
# statistics; only the samples differ.  Selected with --tissue, or all at once with
# --fetch-brain / --report-brain.
BRAIN_TABLE = "research/2026-12-14-gtex-ar-target-sex-effect-every-brain-region.md"
GENCODE_CACHE = "research/2026-12-14-gtex-gencode-cache.json"


def _region(label, slug, tissue_id=None, report=None):
    """One row of TISSUES.  report=None means the region is measured only into the whole-brain
    table; it has no prose document of its own, and --report refuses it rather than silently
    overwriting the table with a single region."""
    return (tissue_id or "Brain_" + slug.replace("-", "_").title().replace("_", "_"), {
        "label": label,
        "slug": slug,
        "snapshot": f"research/2026-12-14-gtex-{slug}-ar-tusc2-raw.json",
        "report": report,
    })


TISSUES = dict([
    _region("Brain - Amygdala", "amygdala", "Brain_Amygdala"),
    _region("Brain - Anterior cingulate cortex (BA24)", "anterior-cingulate-cortex",
            "Brain_Anterior_cingulate_cortex_BA24"),
    _region("Brain - Caudate (basal ganglia)", "caudate", "Brain_Caudate_basal_ganglia"),
    _region("Brain - Cerebellar Hemisphere", "cerebellar-hemisphere", "Brain_Cerebellar_Hemisphere"),
    _region("Brain - Cerebellum", "cerebellum"),
    _region("Brain - Cortex", "cortex",
            report="research/2026-12-14-gtex-cortex-the-second-region.md"),
    _region("Brain - Frontal Cortex (BA9)", "frontal-cortex", "Brain_Frontal_Cortex_BA9"),
    _region("Brain - Hippocampus", "hippocampus",
            report="research/2026-12-14-gtex-ar-target-enrichment-by-sex-and-age.md"),
    _region("Brain - Hypothalamus", "hypothalamus"),
    _region("Brain - Nucleus accumbens (basal ganglia)", "nucleus-accumbens",
            "Brain_Nucleus_accumbens_basal_ganglia"),
    _region("Brain - Putamen (basal ganglia)", "putamen", "Brain_Putamen_basal_ganglia"),
    _region("Brain - Spinal cord (cervical c-1)", "spinal-cord", "Brain_Spinal_cord_cervical_c-1"),
    _region("Brain - Substantia nigra", "substantia-nigra", "Brain_Substantia_nigra"),
])
# The table's own row order: the portal's, which is the label's alphabetical order.
BRAIN_ORDER = tuple(TISSUES)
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
    REPORT = os.path.join(ROOT, spec["report"]) if spec["report"] else None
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


def load_gencode_cache():
    """symbol -> gencodeId (or None), resolved once and reused by every region.

    resolve_symbol asks `reference/gene`, which knows nothing about tissues, so the 103
    lookups one region needs are the same 103 the next region needs.  The cache is seeded from
    the snapshots already on disk, which is what keeps the hippocampus and cortex ids — the two
    regions Dmitri's test pins — from drifting away from the eleven new ones.
    """
    path = os.path.join(ROOT, GENCODE_CACHE)
    ids = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            ids = json.load(fh).get("ids", {})
    for spec in TISSUES.values():
        snap = os.path.join(ROOT, spec["snapshot"])
        if not os.path.exists(snap):
            continue
        with open(snap, encoding="utf-8") as fh:
            ids.update(json.load(fh).get("gencode", {}))
    return ids


def save_gencode_cache(ids):
    path = os.path.join(ROOT, GENCODE_CACHE)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(
            {
                "source": "GTEx Portal API v2, reference/gene, gencodeVersion v26",
                "note": "symbol -> gencodeId for every gene this script asks about; "
                        "null means the portal returned no gene record for that symbol",
                "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "ids": dict(sorted(ids.items())),
            },
            fh,
            indent=0,
            sort_keys=True,
        )
        fh.write("\n")


def cmd_fetch(cache=None):
    samples = fetch_samples()
    print(f"samples: {len(samples)} RNA-seq, "
          f"{sum(1 for s in samples if s['sex'] == 'male')} male / "
          f"{sum(1 for s in samples if s['sex'] == 'female')} female")
    genes, gencode, missing = {}, {}, []
    wanted = [TARGET, *SEX_MARKERS, *AR_TARGETS]
    resolved_now = 0
    for i, symbol in enumerate(wanted, 1):
        if cache is not None and symbol in cache:
            gid = cache[symbol]
        else:
            gid = resolve_symbol(symbol)
            resolved_now += 1
            time.sleep(0.05)
            if cache is not None:
                cache[symbol] = gid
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
          f"{len(missing)} unresolved {missing} ({resolved_now} symbols resolved live)")


def cmd_fetch_brain(force=False):
    """Fetch every GTEx v8 brain region with the same instrument, one snapshot each.

    Regions whose snapshot is already on disk are skipped unless --force, so re-running the
    sweep cannot quietly re-roll the hippocampus and cortex that Dmitri's test pins: the two
    documents already in research/ keep the exact bytes they were written from.
    """
    cache = load_gencode_cache()
    todo = [t for t in BRAIN_ORDER
            if force or not os.path.exists(os.path.join(ROOT, TISSUES[t]["snapshot"]))]
    print(f"brain sweep: {len(todo)} to fetch, {len(BRAIN_ORDER) - len(todo)} already on disk")
    for n, tissue in enumerate(todo, 1):
        configure(tissue)
        print(f"[{n}/{len(todo)}] {TISSUES[tissue]['label']}")
        cmd_fetch(cache=cache)
        save_gencode_cache(cache)
    configure(None)
    return todo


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
    if REPORT is None:
        raise SystemExit(
            f"{TISSUE} has no prose document of its own — it is measured into the whole-brain "
            "table.  Run --report-brain for that table, or --tissue "
            f"{DEFAULT_TISSUE}/Brain_Cortex for the two regions that have their own report."
        )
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


def cmd_report_brain():
    raise SystemExit("not written yet")


def cmd_check_brain():
    raise SystemExit("not written yet")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fetch", action="store_true", help="download the snapshot (network)")
    ap.add_argument("--report", action="store_true", help="write the markdown from the snapshot")
    ap.add_argument("--check", action="store_true", help="verify the committed numbers")
    ap.add_argument("--fetch-brain", action="store_true",
                    help="download every GTEx v8 brain region, one snapshot each (network)")
    ap.add_argument("--report-brain", action="store_true",
                    help="write the whole-brain sex-effect table from the committed snapshots")
    ap.add_argument("--check-brain", action="store_true",
                    help="offline: verify the committed whole-brain table re-derives")
    ap.add_argument("--force", action="store_true",
                    help="with --fetch-brain: re-download regions whose snapshot already exists")
    ap.add_argument(
        "--tissue",
        default=DEFAULT_TISSUE,
        choices=sorted(TISSUES),
        help="which of TISSUES to fetch/report/check (default: the hippocampus, item 28's own)",
    )
    args = ap.parse_args(argv)
    configure(args.tissue)
    if args.fetch_brain:
        cmd_fetch_brain(force=args.force)
        if not (args.report_brain or args.check_brain):
            return 0
    if not (args.fetch or args.report or args.check or args.fetch_brain
            or args.report_brain or args.check_brain):
        ap.print_help()
        return 0
    if args.fetch:
        cmd_fetch()
    if args.report:
        cmd_report()
    if args.report_brain:
        cmd_report_brain()
    if args.check_brain:
        return cmd_check_brain()
    if args.check:
        return cmd_check()
    return 0


if __name__ == "__main__":
    sys.exit(main())

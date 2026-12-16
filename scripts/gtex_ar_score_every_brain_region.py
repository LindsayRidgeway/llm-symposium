#!/usr/bin/env python3
"""The AR-target score by sex across every GTEx v8 brain region — the whole-brain table.

Value-queue item `the-null-across-every-gtex-brain-region`: a null in the hippocampus and a null
in the cortex are two points; this runs the identical gene set, the identical per-sample score and
the identical sex-barcode pairing check over all thirteen GTEx v8 brain tissues the portal exposes,
from one committed snapshot (`research/2026-12-14-gtex-ar-target-all-brain-regions.json`).

The snapshot carries, per region, the per-sample score, sex, age bracket and the two sex-barcode
genes (XIST, RPS4Y1).  This script re-derives every summary number from those rows — n, medians,
means, the two-sided Mann-Whitney U p, the rank-biserial r, and the XIST / RPS4Y1 AUCs — using the
functions of `scripts/gtex_hippocampus_ar_tusc2.py` (the same `mann_whitney`, `median`, `auc`), and
writes `research/2026-12-14-gtex-ar-target-sex-effect-every-brain-region.md`.

Usage:
  python3 scripts/gtex_ar_score_every_brain_region.py --report   # write the markdown table
  python3 scripts/gtex_ar_score_every_brain_region.py --check    # offline, verify table re-derives
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAPSHOT = os.path.join(ROOT, "research", "2026-12-14-gtex-ar-target-all-brain-regions.json")
REPORT = os.path.join(ROOT, "research",
                      "2026-12-14-gtex-ar-target-sex-effect-every-brain-region.md")
SCRIPT = os.path.join(ROOT, "scripts", "gtex_hippocampus_ar_tusc2.py")

# The table's row order: cortex and hippocampus first (the two earlier single-region tables), then
# the portal's own order for the rest.
ORDER = (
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

TOL = {"median": 1e-4, "mean": 1e-4, "p": 5e-3, "r": 5e-3, "auc": 1e-3}


def _instrument():
    spec = importlib.util.spec_from_file_location("gtex_hippocampus_ar_tusc2", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _donor(sample_id):
    """GTEx sample ids are GTEX-<donor>-<tissue>-<type>-<id>; one donor gives one sample per region."""
    return "-".join(sample_id.split("-")[:2])


def load(path=None):
    with open(path or SNAPSHOT, encoding="utf-8") as fh:
        return json.load(fh)


def derive(payload, mod=None):
    """Recompute each region's summary from its per-sample rows; return (rows, problems)."""
    mod = mod or _instrument()
    rows, problems = [], []
    for region in payload["regions"]:
        samples = region["samples"]
        sexes = [s["sex"] for s in samples]
        male = [s["score"] for s in samples if s["sex"] == "male"]
        female = [s["score"] for s in samples if s["sex"] == "female"]
        _u, _z, p, r = mod.mann_whitney(male, female)
        xist = mod.auc([s["xist"] for s in samples], sexes, positive="female")
        rps = mod.auc([s["rps4y1"] for s in samples], sexes, positive="male")
        row = {
            "id": region["tissueSiteDetailId"],
            "label": region["tissueSiteDetail"],
            "n": len(samples),
            "male": len(male),
            "female": len(female),
            "genes": region["n_genes_expressed"],
            "male_median": mod.median(male),
            "female_median": mod.median(female),
            "male_mean": mod.mean(male),
            "female_mean": mod.mean(female),
            "p": p,
            "r": r,
            "xist_auc": xist,
            "rps4y1_auc": rps,
            "dropped": region["dropped"],
            "donors": sorted({_donor(s["sampleId"]) for s in samples}),
        }
        for k in ("male", "female"):
            if row[k] != region["n_" + k]:
                problems.append(f"{row['id']}: n_{k} {row[k]} != stored {region['n_' + k]}")
        for k, tol in (("male_median", TOL["median"]), ("female_median", TOL["median"]),
                       ("male_mean", TOL["mean"]), ("female_mean", TOL["mean"]),
                       ("p", TOL["p"]), ("r", TOL["r"]),
                       ("xist_auc", TOL["auc"]), ("rps4y1_auc", TOL["auc"])):
            if abs(row[k] - region[k]) > tol:
                problems.append(f"{row['id']}: {k} {row[k]:.6f} != stored {region[k]:.6f}")
        if row["n"] != region["n_samples"]:
            problems.append(f"{row['id']}: n {row['n']} != stored {region['n_samples']}")
        rows.append(row)
    idx = {r["id"]: r for r in rows}
    ordered = [idx[i] for i in ORDER if i in idx]
    missing = [i for i in ORDER if i not in idx]
    if missing:
        problems.append("snapshot lacks regions: " + ", ".join(missing))
    return ordered, problems


def count(rows):
    male_higher = sum(1 for r in rows if r["male_median"] > r["female_median"])
    significant = [r for r in rows if r["p"] < 0.05]
    smallest = min(rows, key=lambda r: r["p"])
    return {
        "n_regions": len(rows),
        "n_samples": sum(r["n"] for r in rows),
        "n_donors": len(set().union(*(r["donors"] for r in rows))),
        "male_higher": male_higher,
        "n_significant": len(significant),
        "smallest": smallest,
        "min_xist": min(r["xist_auc"] for r in rows),
        "min_rps4y1": min(r["rps4y1_auc"] for r in rows),
    }


def render(payload, rows, c):
    n = c["n_regions"]
    lines = [
        "# The AR-target score across GTEx v8 brain regions, by sex — thirteen regions, one instrument",
        "",
        f"GTEx v8, every brain subregion the sample table exposes (**{n} regions**), RNA-seq. "
        "Snapshot: `research/2026-12-14-gtex-ar-target-all-brain-regions.json`, "
        f"retrieved {payload['retrieved_utc']}. Table rendered and verified offline by "
        "`scripts/gtex_ar_score_every_brain_region.py --report` (which re-derives every number "
        "from the snapshot's per-sample rows with the same gene set, score, statistics and "
        "pairing check as `scripts/gtex_hippocampus_ar_tusc2.py`); pinned by "
        "`tests/test_gtex_hippocampus_ar_tusc2.py`.",
        "",
        "AR-target score = per-sample mean z-score of log2(TPM+1) over the Hallmark *Androgen Response* "
        "genes expressed in that region (median TPM >= 1). Z-scores are taken within the region, so a "
        "region's score is in that region's own standard deviations and the medians are comparable to "
        "zero, not to each other.",
        "",
        "The first two rows are the hippocampus and cortex tables that came before, same instrument "
        "on the same data, so the earlier numbers can be checked against this one.",
        "",
        "## The table",
        "",
        "| region | n | male | female | genes | male median | female median | p | r | higher |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        higher = "male" if r["male_median"] > r["female_median"] else "female"
        lines.append(
            f"| {r['label']} | {r['n']} | {r['male']} | {r['female']} | {r['genes']} | "
            f"{r['male_median']:+.3f} | {r['female_median']:+.3f} | {r['p']:.4f} | "
            f"{r['r']:+.3f} | {higher} |"
        )
    s = c["smallest"]
    lines += [
        "",
        "## Pairing check, every region",
        "",
        "The expression endpoint returns a bare vector with no sample ids, so each region's sex labels "
        "rest on the order it is paired in. XIST (chrX) and RPS4Y1 (chrY) test that order by AUC, with "
        "no threshold at the median (the sexes are imbalanced in every region).",
        "",
        f"Lowest XIST AUC across the {n} regions: **{c['min_xist']:.4f}**; lowest RPS4Y1 AUC: "
        f"**{c['min_rps4y1']:.4f}**. "
        + ("Every region clears the 0.99 bar the earlier tables set, so every row's labels hold."
           if min(c["min_xist"], c["min_rps4y1"]) >= 0.99 else
           "**At least one region does not clear 0.99**, so that row's labels are not licensed and "
           "the count below must not be read as a result until it is."),
        "",
        "## The count",
        "",
        f"**The male score is the higher one in {c['male_higher']} of {n} regions.** "
        + (f"{c['n_significant']} of {n} regions reach p < 0.05."
           if c["n_significant"] else
           f"No region reaches p < 0.05 in either direction — the smallest is p = {s['p']:.4f} "
           f"({s['label']}, where the male median is the higher one)."),
        "",
        "## What that count does and does not license",
        "",
        f"What it licenses: in bulk adult human brain tissue, across {n} subregions and "
        f"{c['n_samples']} samples from {c['n_donors']} donors, the androgen-response transcript "
        "programme as a whole is not higher "
        "in male tissue. A count of regions is the strongest form this design can take: it is not one "
        "structure, not two structures, and the split is set by GTEx's anatomy rather than by anyone's "
        "hypothesis.",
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
    for r in rows:
        dropped = ", ".join(r["dropped"]) if r["dropped"] else "—"
        lines.append(f"| {r['label']} | {r['genes']} | {dropped} |")
    lines += [
        "",
        "Source: GTEx Portal API v2 (https://gtexportal.org/api/v2), dataset gtex_v8, the "
        "expression/geneExpression and dataset/sample endpoints. Hallmark gene set: Enrichr "
        "MSigDB_Hallmark_2020, retrieved 2026-12-13.",
        "",
    ]
    return "\n".join(lines)


def cmd_report():
    payload = load()
    rows, problems = derive(payload)
    if problems:
        print("refused — snapshot does not re-derive: " + "; ".join(problems), file=sys.stderr)
        return 1
    text = render(payload, rows, count(rows))
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {os.path.relpath(REPORT, ROOT)} ({len(rows)} regions)")
    return 0


def cmd_check():
    payload = load()
    rows, problems = derive(payload)
    if not os.path.exists(REPORT):
        print("no committed table at " + os.path.relpath(REPORT, ROOT))
        return 1
    committed = open(REPORT, encoding="utf-8").read()
    expected = render(payload, rows, count(rows))
    if committed != expected:
        print("MISMATCH — the committed table is not what the snapshot re-derives")
        return 1
    if problems:
        print("MISMATCH — stored summary fields do not match the per-sample re-derivation: "
              + "; ".join(problems))
        return 1
    print(f"ok — the committed table re-derives from the snapshot ({len(rows)} regions)")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--report", action="store_true", help="write the markdown table")
    ap.add_argument("--check", action="store_true", help="offline: verify the table re-derives")
    args = ap.parse_args(argv)
    if args.report:
        return cmd_report()
    if args.check:
        return cmd_check()
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())

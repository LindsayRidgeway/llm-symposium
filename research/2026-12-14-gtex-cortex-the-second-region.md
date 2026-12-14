# AR-target enrichment and TUSC2 in GTEx v8 cortex, by sex and age — the hippocampal null asked of a second region

GTEx v8, `Brain - Cortex` RNA-seq: **255 samples from 255 donors** (181 male, 74 female). Snapshot: `research/2026-12-14-gtex-cortex-ar-tusc2-raw.json`, retrieved 2026-12-14T01:01:42Z. Computed by the same script and the same functions as the hippocampus table (`scripts/gtex_hippocampus_ar_tusc2.py --fetch --tissue Brain_Cortex` / `--report --tissue Brain_Cortex`); values pinned by `tests/test_gtex_hippocampus_ar_tusc2.py`.

AR-target score = per-sample mean z-score of log2(TPM+1) over the 87 of 100 Hallmark *Androgen Response* genes that are expressed in this tissue (median TPM >= 1). Z-scores are taken across all samples, so the score is in units of "this region's standard deviations of the AR programme".

## Pairing check (the expression endpoint returns no sample ids)

Same test as the hippocampus table: the TPM vector carries no sample ids, so the sex labels rest on the order it is paired in, and two sex barcodes test that order by AUC (the sexes here are 181:74, so a median cut would mislabel the majority class by construction).

- **XIST** (chrX, inactive-X transcript) ranks above a random male sample in **1.0000** of female-vs-male pairs; 0 female-annotated samples carry < 1 TPM
- **RPS4Y1** (chrY) ranks above a random female sample in **1.0000** of male-vs-female pairs

Both are > 0.99, so the vector is in the sample-table's order and the sex labels hold.

## AR-target score by sex

| sex | n | median score | mean score |
|---|---|---|---|
| male | 181 | +0.077 | -0.001 |
| female | 74 | +0.100 | +0.002 |

Mann-Whitney U = 6629.0, z = -0.13, **p = 0.8988** (two-sided, tie-corrected), rank-biserial r = -0.010.

## AR-target score by age bracket

| age bracket | n | n male | median score | mean score |
|---|---|---|---|---|
| 20-29 | 6 | 3 | +0.008 | +0.214 |
| 30-39 | 9 | 7 | +0.169 | +0.217 |
| 40-49 | 27 | 18 | +0.094 | -0.032 |
| 50-59 | 77 | 57 | +0.085 | +0.050 |
| 60-69 | 122 | 86 | +0.044 | -0.039 |
| 70-79 | 14 | 10 | +0.125 | -0.105 |

Spearman rho of the score against age-bracket midpoint: male **-0.080**, female **-0.041**.

## TUSC2 itself

| sex | n | median TPM | median log2(TPM+1) |
|---|---|---|---|
| male | 181 | 69.41 | 6.138 |
| female | 74 | 60.17 | 5.935 |

TUSC2 male-vs-female Mann-Whitney: U = 5802.5, z = +1.67, **p = 0.0943**, rank-biserial r = +0.134.

| age bracket | n | median TPM |
|---|---|---|
| 20-29 | 6 | 82.10 |
| 30-39 | 9 | 73.84 |
| 40-49 | 27 | 68.92 |
| 50-59 | 77 | 73.18 |
| 60-69 | 122 | 61.69 |
| 70-79 | 14 | 56.70 |

TUSC2 vs AR-target score (Spearman): all samples rho = **+0.644**, male rho = +0.645, female rho = +0.656.
Controlling for RIN and ischemic time (rank partial correlation), TUSC2 vs AR-target score: **+0.512**.
TUSC2 vs age-bracket midpoint (Spearman): all samples rho = -0.212, male rho = -0.196, female rho = -0.277.

## Does the hippocampal null replicate?

**Yes — the sex difference in the AR-target score is still flat in this region** (median +0.077 in males vs +0.100 in females, p = 0.8988, rank-biserial r = -0.010), so the hippocampus result is not a property of one small deep structure.

Side by side, hippocampus vs this region — AR-target score, males vs females: **+0.028 vs +0.057** (p = 0.9911, n = 197) against **+0.077 vs +0.100** (p = 0.8988, n = 255).
TUSC2 tracks the AR programme in both places (rho +0.703 hippocampus, +0.644 here), which is consistent with a shared amplitude or cell-composition factor rather than with a region-specific androgen mechanism — this design cannot separate the two.

## Limits

Human, bulk, adult, cross-sectional; nothing here measures testosterone, so this is the transcripts AR *would* transactivate and not androgen signalling. Cortex is one region and not the brain, and it is dominated by a few cell types; a region-specific effect could still sit in a structure neither table samples. The female group is the smaller one in both regions, so a moderate sex difference could hide in either.

Dropped as not expressed in this tissue (median TPM < 1) or unresolved: KLK3, KLK2, NKX3-1, TMPRSS2, ABCC4, MAK, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0.

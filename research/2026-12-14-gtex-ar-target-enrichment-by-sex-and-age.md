# AR-target enrichment and TUSC2 in GTEx v8 hippocampus, by sex and age

GTEx v8, `Brain - Hippocampus` RNA-seq: **197 samples from 197 donors** (143 male, 54 female). Snapshot: `research/2026-12-14-gtex-hippocampus-ar-tusc2-raw.json`, retrieved 2026-12-13T21:01:00Z. Recomputed by `scripts/gtex_hippocampus_ar_tusc2.py --report`; values pinned by `tests/test_gtex_hippocampus_ar_tusc2.py`.

AR-target score = per-sample mean z-score of log2(TPM+1) over the 86 of 100 Hallmark *Androgen Response* genes that are expressed here (median TPM >= 1). Z-scores are taken across all samples, so the score is in units of "hippocampal standard deviations of the AR programme".

## Pairing check (the expression endpoint returns no sample ids)

The vector of TPMs carries no sample ids, so the sex labels are only as good as the order they are paired in. Two sex barcodes test that order, and the test is AUC, not a threshold at the median (the sexes are 143:54, so a median cut mislabels the majority class by construction).

- **XIST** (chrX, inactive-X transcript) ranks above a random male sample in **0.9984** of female-vs-male pairs; 3 female-annotated samples carry < 1 TPM
- **RPS4Y1** (chrY) ranks above a random female sample in **1.0000** of male-vs-female pairs

Both are > 0.99, so the vector is in the sample-table's order and the sex labels hold.

## AR-target score by sex

| sex | n | median score | mean score |
|---|---|---|---|
| male | 143 | +0.028 | +0.010 |
| female | 54 | +0.057 | -0.027 |

Mann-Whitney U = 3857.0, z = +0.01, **p = 0.9911** (two-sided, tie-corrected), rank-biserial r = +0.001.

## AR-target score by age bracket

| age bracket | n | n male | median score | mean score |
|---|---|---|---|---|
| 20-29 | 5 | 4 | +0.375 | +0.457 |
| 30-39 | 5 | 3 | +0.312 | +0.272 |
| 40-49 | 21 | 13 | +0.347 | +0.139 |
| 50-59 | 52 | 37 | -0.054 | -0.086 |
| 60-69 | 100 | 77 | +0.027 | -0.027 |
| 70-79 | 14 | 9 | +0.038 | +0.047 |

Spearman rho of the score against age-bracket midpoint: male **-0.034**, female **-0.151**.

## TUSC2 itself

| sex | n | median TPM | median log2(TPM+1) |
|---|---|---|---|
| male | 143 | 41.69 | 5.416 |
| female | 54 | 32.92 | 5.084 |

TUSC2 male-vs-female Mann-Whitney: U = 3326.5, z = +1.50, **p = 0.1343**, rank-biserial r = +0.138.

| age bracket | n | median TPM |
|---|---|---|
| 20-29 | 5 | 55.19 |
| 30-39 | 5 | 57.70 |
| 40-49 | 21 | 42.18 |
| 50-59 | 52 | 48.11 |
| 60-69 | 100 | 33.80 |
| 70-79 | 14 | 35.02 |

TUSC2 vs AR-target score (Spearman): all samples rho = **+0.703**, male rho = +0.674, female rho = +0.783.
Controlling for RIN and ischemic time (rank partial correlation), TUSC2 vs AR-target score: **+0.616**.
TUSC2 vs age-bracket midpoint (Spearman): all samples rho = -0.232, male rho = -0.233, female rho = -0.231.

## What this means for agenda item 28

1. **The androgen programme is not higher in the male hippocampus.** Median AR-target score +0.028 in males vs +0.057 in females, p = 0.9911, rank-biserial r = +0.001. If a male-androgen story were driving this tissue, the target programme it turns on would be the first place to see it; the first place is flat.
2. **TUSC2 does co-vary with AR-target activity** (Spearman rho = +0.703; +0.616 after removing RIN and ischemic time). That is the one positive answer the item asked for, and it is a transcript-level co-variation in bulk tissue, not a mechanism: a shared amplitude or cell-composition factor would produce much the same number, and this design cannot separate them.
3. **TUSC2 itself is not sex-differentiated and falls with age in both sexes** (male vs female p = 0.1343; rho with age-bracket midpoint -0.233 in males, -0.231 in females). The mouse paper's sex-specific protection has no transcript-level echo here, and the human age decline it would have to explain is the same in both sexes.

Worth keeping with the mouse result rather than replacing it: this dataset is human, bulk, adult, and cross-sectional. It cannot see androgen *signalling* (nothing here measures testosterone), only the transcripts AR would transactivate; and n = 54 female is small enough that a moderate sex difference could hide (the TUSC2 shift, p = 0.134, is that size).


Dropped as not expressed in hippocampus (median TPM < 1) or unresolved: KLK3, KLK2, NKX3-1, TMPRSS2, KRT19, MAK, SPDEF, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0.

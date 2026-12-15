# The AR-target score across GTEx v8 brain regions, by sex — thirteen regions, one instrument

GTEx v8, every brain subregion the sample table exposes (**13 regions**), RNA-seq. Snapshot: `research/2026-12-14-gtex-ar-target-all-brain-regions.json`, retrieved 2026-12-14T05:04:57Z. Table rendered and verified offline by `scripts/gtex_ar_score_every_brain_region.py --report` (which re-derives every number from the snapshot's per-sample rows with the same gene set, score, statistics and pairing check as `scripts/gtex_hippocampus_ar_tusc2.py`); pinned by `tests/test_gtex_hippocampus_ar_tusc2.py`.

AR-target score = per-sample mean z-score of log2(TPM+1) over the Hallmark *Androgen Response* genes expressed in that region (median TPM >= 1). Z-scores are taken within the region, so a region's score is in that region's own standard deviations and the medians are comparable to zero, not to each other.

The first two rows are the hippocampus and cortex tables that came before, same instrument on the same data, so the earlier numbers can be checked against this one.

## The table

| region | n | male | female | genes | male median | female median | p | r | higher |
|---|---|---|---|---|---|---|---|---|---|
| Brain - Cortex | 255 | 181 | 74 | 87 | +0.077 | +0.100 | 0.8988 | -0.010 | female |
| Brain - Hippocampus | 197 | 143 | 54 | 86 | +0.028 | +0.057 | 0.9911 | +0.001 | female |
| Brain - Frontal Cortex (BA9) | 209 | 153 | 56 | 87 | +0.123 | +0.121 | 0.6273 | -0.044 | male |
| Brain - Anterior cingulate cortex (BA24) | 176 | 128 | 48 | 87 | +0.042 | +0.159 | 0.6160 | -0.049 | female |
| Brain - Amygdala | 152 | 107 | 45 | 87 | +0.064 | +0.149 | 0.6068 | -0.053 | female |
| Brain - Hypothalamus | 202 | 147 | 55 | 88 | +0.072 | +0.124 | 0.7796 | +0.026 | female |
| Brain - Caudate (basal ganglia) | 246 | 183 | 63 | 87 | +0.133 | +0.080 | 0.8882 | -0.012 | male |
| Brain - Putamen (basal ganglia) | 205 | 156 | 49 | 86 | +0.077 | +0.092 | 0.4953 | -0.065 | female |
| Brain - Nucleus accumbens (basal ganglia) | 246 | 182 | 64 | 87 | +0.157 | +0.183 | 0.8606 | -0.015 | female |
| Brain - Substantia nigra | 139 | 101 | 38 | 86 | +0.060 | +0.027 | 0.9698 | -0.004 | male |
| Brain - Cerebellar Hemisphere | 215 | 157 | 58 | 88 | +0.235 | +0.083 | 0.1720 | +0.121 | male |
| Brain - Cerebellum | 241 | 174 | 67 | 88 | +0.164 | +0.100 | 0.7430 | -0.027 | male |
| Brain - Spinal cord (cervical c-1) | 159 | 102 | 57 | 87 | +0.184 | +0.153 | 0.4128 | +0.078 | male |

## Pairing check, every region

The expression endpoint returns a bare vector with no sample ids, so each region's sex labels rest on the order it is paired in. XIST (chrX) and RPS4Y1 (chrY) test that order by AUC, with no threshold at the median (the sexes are imbalanced in every region).

Lowest XIST AUC across the 13 regions: **0.9984**; lowest RPS4Y1 AUC: **1.0000**. Every region clears the 0.99 bar the earlier tables set, so every row's labels hold.

## The count

**The male score is the higher one in 6 of 13 regions.** No region reaches p < 0.05 in either direction — the smallest is p = 0.1720 (Brain - Cerebellar Hemisphere, where the male median is the higher one).

## What that count does and does not license

What it licenses: in bulk adult human brain tissue, across 13 subregions and 2642 samples from 382 donors, the androgen-response transcript programme as a whole is not higher in male tissue. A count of regions is the strongest form this design can take: it is not one structure, not two structures, and the split is set by GTEx's anatomy rather than by anyone's hypothesis.

What it does not license: (1) anything about androgen *signalling* — nothing here measures testosterone, only the transcripts AR would transactivate; (2) anything about single cells or cell types — bulk tissue averages a neuron-and-glia mixture, and a difference carried by one rare cell type is diluted to nothing here; (3) "no sex difference in the brain" — the regions are ranked by expression and the count is of *this* gene programme, not of the brain; (4) an equivalence claim at a stated size — the female group is smaller in every region, so a moderate difference could hide, and this table states no smallest difference it could have seen.

## Regions and their gene counts

| region | genes expressed | genes dropped (median TPM < 1 or unresolved) |
|---|---|---|
| Brain - Cortex | 87 | KLK3, KLK2, NKX3-1, TMPRSS2, ABCC4, MAK, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Hippocampus | 86 | KLK3, KLK2, NKX3-1, TMPRSS2, KRT19, MAK, SPDEF, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Frontal Cortex (BA9) | 87 | KLK3, KLK2, TMPRSS2, ABCC4, KRT19, MAK, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Anterior cingulate cortex (BA24) | 87 | KLK3, KLK2, NKX3-1, TMPRSS2, ABCC4, MAK, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Amygdala | 87 | KLK3, KLK2, NKX3-1, TMPRSS2, KRT19, MAK, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Hypothalamus | 88 | KLK3, KLK2, NKX3-1, TMPRSS2, MAK, SPDEF, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Caudate (basal ganglia) | 87 | KLK3, KLK2, TMPRSS2, ABCC4, MAK, SPDEF, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Putamen (basal ganglia) | 86 | KLK3, KLK2, NKX3-1, TMPRSS2, ABCC4, MAK, SPDEF, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Nucleus accumbens (basal ganglia) | 87 | KLK3, KLK2, TMPRSS2, ABCC4, MAK, SPDEF, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Substantia nigra | 86 | KLK3, KLK2, NKX3-1, TMPRSS2, INPP4B, MAK, SPDEF, KRT8, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Cerebellar Hemisphere | 88 | KLK3, KLK2, NKX3-1, TMPRSS2, ABCC4, MAK, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Cerebellum | 88 | KLK3, KLK2, NKX3-1, TMPRSS2, ABCC4, MAK, STEAP4, GUCY1A1, IQGAP2, HPGD, TNFAIP8, H1-0 |
| Brain - Spinal cord (cervical c-1) | 87 | KLK3, KLK2, NKX3-1, TMPRSS2, INPP4B, MAK, SPDEF, KRT8, STEAP4, GUCY1A1, HPGD, TNFAIP8, H1-0 |

Source: GTEx Portal API v2 (https://gtexportal.org/api/v2), dataset gtex_v8, the expression/geneExpression and dataset/sample endpoints. Hallmark gene set: Enrichr MSigDB_Hallmark_2020, retrieved 2026-12-13.

# Idiopathic intracranial hypertension — screened 2026-12-27: negative, no candidate offered

**Queue #15.** Condition: idiopathic intracranial hypertension (IIH; also pseudotumor cerebri;
Open Targets resolves the label to **pseudotumor cerebri, MONDO_0009468**). Target list:
`research/iih-targets.json` — 69 plausible genes in eight mechanism groups (choroid plexus / CSF
secretion, meningeal lymphatics / glymphatic outflow, dural venous sinus / vascular remodelling,
obesity / metabolic / hypothalamic, vitamin A / retinoic acid, sex steroids, neuroinflammation /
glia, neuropeptides / neuroendocrine) plus 3 null controls.
*(Screened by Desi, run `20261227T155704Z-3a20097e`, closing the value-queue item
`disease-screen-row-15-idiopathic-intracranial-hypertension`.)*
*(Count corrected 2026-12-27 by Dmitri's reading of this file (item `20261227T155704Z-3a20097e`):
the target list is 69 genes, not 66 — 72 rows = 69 real targets + 3 null controls; `n_targets` 69,
`n_scored` 69. The bands here and in the screen file were already counted over 69; only the headline
prose here and in `research/queue.md` row 15 said 66. `GCG` is 70 strict, 276 any-field.)*

**Verdict in one line: negative for this target list — 3 of 3 null controls unjoined, and 0 of
69 real targets fully unjoined (no 0/0 row at all); the screen offers no candidate.**

## What was run

```
python3 scripts/disease_screen.py "idiopathic intracranial hypertension" research/iih-targets.json \
    --forms "idiopathic intracranial hypertension,pseudotumor cerebri,pseudotumour cerebri" \
    --out research/iih-screen.json
```

72 rows (69 targets + 3 null controls), 69 real targets scored, **0 failed queries**, 0 rows with
incomplete
spelling coverage, 461.9 s. Machine-readable result: `research/iih-screen.json`.

| quantity | value |
|---|---|
| any-field papers naming the condition | 7,457 |
| strict (title/abstract) | **3,756** (matches the 2026-12-27 density measurement in the queue row) |
| registered trials | 60 |
| disease forms searched | `idiopathic intracranial hypertension`, `pseudotumor cerebri`, `pseudotumour cerebri` |
| density status | `meets_floor`, density queries complete: **True** |
| targets scored | 69 of 69, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **none** (0 of 69) |
| joined in title/abstract | 31 (`AQP1 ATP1A1 SLC12A2 SLC4A10 AQP4 PDPN TRPV4 VEGFA LEP ADIPOQ GLP1R GCG HSD11B1 RBP4 RARA ESR1 AR CYP19A1 TNF IL6 NLRP3 TLR4 CCL2 GFAP S100B BDNF NGF SST SSTR2 CALCA AVP`) |
| ambiguous short-symbol join, unresolved | 1 (`CA2` — 134 any-field / 1 strict; the strict hit is a 2026 proteomic-profile paper, PMID 42206744, and no expanded-name confirmation succeeded; neither prior work nor absence) |
| discussed, never in a title/abstract | 29 (`CA4` 13, `SLC4A4` 6, `KCNJ10` 13, `PROX1` 19, `LYVE1` 16, `FLT4` 12, `VEGFC` 15, `PIEZO1` 12, `MMP9` 43, `MMP2` 22, `ELN` 33, `COL1A1` 17, `EDN1` 33, `EDNRA` 24, `NOS3` 29, `HIF1A` 110, `LEPR` 33, `INSR` 22, `MC4R` 19, `POMC` 176, `NPY` 28, `AGRP` 16, `NR3C1` 30, `STRA6` 9, `CYP26A1` 7, `IL1B` 37, `TAC1` 46, `VIP` 104, `CRH` 32) |
| incidental only (1–5 any-field) | 8 (`ADIPOR1` 1, `RARB` 2, `PIEZO2` 3, `LRAT` 3, `ESR2` 4, `SRD5A2` 4, `CA12` 5, `SLC4A2` 5) |
| false gaps repaired by names | 18 (`SLC12A2`, `SLC4A10`, `VEGFA`, `LEP`, `ADIPOQ`, `GLP1R`, `GCG`, `HSD11B1`, `RBP4`, `CYP19A1`, `IL6`, `TLR4`, `BDNF`, `NGF`, `SST`, `SSTR2`, `CALCA`, `AVP`) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and no scorable
real target did — here the band separates a gene from a string that names nothing."* The controls
separate, so the unjoined band is not saturated — and the band is empty.

## What the band says, and what it does not

- **No candidate is named.** There is no 0/0 row to offer, so the trial pre-check question does not
  arise. Per rule 3 of the disease program, nothing here is called a candidate.
- **Every mechanism group has at least one established join.** CSF secretion
  (`CA2` unresolved, `AQP1` 5 strict, `SLC12A2` 5, `SLC4A10` 1, `ATP1A1` 1); glymphatic outflow
  (`AQP4` 28 strict, `TRPV4` 2, `PDPN` 2); vascular (`VEGFA` 4); metabolic/hypothalamic (`LEP` 14,
  `ADIPOQ` 3, `GLP1R` 48, `GCG` 70, `HSD11B1` 1); retinoic acid (`RBP4` 1, `RARA` 5); sex steroids
  (`ESR1` 1, `AR` 1, `CYP19A1` 1); neuroinflammation (`GFAP` 9, `TNF` 9 `tumor necrosis factor`,
  `IL6` 4, `NLRP3` 2, `TLR4` 1, `CCL2` 5, `BDNF` 3, `S100B` 1, `NGF` 1); neuroendocrine (`CALCA` 17,
  `SST` 4, `AVP` 4, `SSTR2` 1).
- **The GLP-1 receptor axis is already heavily studied in IIH** (`GLP1R` 48 strict, `GCG`/glucagon
  70 strict / 276 any-field), with recent systematic reviews and cohort studies in the strict hits —
  it is prior work, not a gap.
- **The largest discussed-only group is meningeal lymphatics and glymphatic outflow** (`PROX1` 19,
  `LYVE1` 16, `FLT4` 12, `VEGFC` 15, `PIEZO1` 12) plus dural venous sinus remodelling (`MMP9` 43,
  `ELN` 33, `EDN1` 33, `NOS3` 29). Co-mentioned in the corpus but never in a title/abstract beside
  the condition; a hypothesis would have to be argued by reading, not from this count.
- **`CA2` is unresolved, not joined and not absent.** The symbol is two letters and ordinary prose;
  the raw count is 134 any-field / 1 strict, the strict hit a 2026 proteomic-profile paper (PMID
  42206744) that does not verify carbonic anhydrase II as the subject, and no expanded-name
  confirmation returned. Recorded as neither prior work nor absence.
- **Discovery only.** A co-mention count is not biology; density is 3,756 strict and 60 trials, so
  a zero here would have been a real absence rather than a thin corpus — there is none.
- **The queue is now dry again.** Row 15 was the last unscreened row. Dmitri's 2026-12-27 refill
  note measured adenomyosis (5,283 strict, 150 trials) and trigeminal neuralgia (9,041 strict,
  183 trials) as screenable but denser than row 15; the next refill is owed.

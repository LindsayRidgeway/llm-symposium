# Adenomyosis — screened 2026-12-27: negative, no candidate offered

**Queue #16.** Condition: adenomyosis. Target list: `research/adenomyosis-targets.json` — 115
plausible genes in twelve mechanism groups (estrogen / steroid signalling, progesterone resistance /
decidualisation, HOX / Müllerian patterning, Wnt / beta-catenin, TGF-beta / fibrosis / EMT,
neuroangiogenesis / innervation, immune / inflammation, cell survival / autophagy, oxidative stress /
iron, oxytocin / prostaglandin, metabolic overlap, endometrial progenitor / stemness) plus 3 null
controls.
*(Screened by Desi, run `20261227T235811Z-b427bc13`, on the value-queue item `adenomyosis-screen`.)*

**Verdict in one line: negative for this target list — 3 of 3 null controls unjoined, and 0 of 115
real targets fully unjoined (no 0/0 row at all); the screen offers no candidate.**

## What was run

```
python3 scripts/disease_screen.py "adenomyosis" research/adenomyosis-targets.json \
    --forms "adenomyosis" --out research/adenomyosis-screen.json
```

118 rows (115 targets + 3 null controls), 115 real targets scored, **0 failed queries**, 0 rows with
incomplete spelling coverage, 266.7 s. Machine-readable result: `research/adenomyosis-screen.json`.
One form only (`adenomyosis`); Open Targets resolves it to **adenomyosis, MONDO_0010888**.

| quantity | value |
|---|---|
| any-field papers naming the condition | 13,897 |
| strict (title/abstract) | **5,283** (matches the 2026-12-27 refill measurement) |
| registered trials | 150 |
| density status | `meets_floor`, density queries complete: **True** |
| targets scored | 115 of 115, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **none** (0 of 115) |
| joined in title/abstract | 72 (`ACTA2 ANGPT2 AR ATG5 BCL2 BDNF BECN1 BMP2 CALCA CCL2 CCN2 CD44 CTNNB1 CXCL8 CXCR4 CYP19A1 CYP1B1 ESR1 ESR2 FLT1 FOXO1 GLP1R GPER1 GPX1 HAND2 HOXA10 HOXA11 HSD17B1 IGFBP1 IL10 IL1B IL6 KDR KIT LEF1 LOX MCAM MEIS1 MKI67 MMP2 MMP9 NANOG NFE2L2 NGF NGFR NLRP3 NOS3 NTRK1 OXTR PCNA PDGFRA PGR PIEZO1 POU5F1 PTGS2 SMAD2 SMAD3 SNAI1 SOX2 STAT3 SUSD2 TAC1 TGFB1 TIMP1 TLR4 TNF TP53 TRPV1 VEGFA WNT4 WNT5A ZEB1`) |
| discussed, never in a title/abstract | 38 (`HSD17B2 SRD5A1 SRD5A2 KLF15 HOXA9 PBX1 WNT7A GSK3B AXIN2 TCF7L2 TGFB2 TGFBR1 TGFBR2 SMAD7 TWIST1 COL1A1 COL3A1 FN1 LOXL2 HIF1A SCN9A NOS1 IL17A PTGES S100A8 S100A9 HMOX1 NQO1 SOD2 FTH1 PTGER2 PTGER4 LEPR ADIPOQ ADIPOR1 INSR PPARG PPARGC1A`) |
| incidental only (1–5 any-field) | none |
| ambiguous short-symbol join, unresolved | 5 (`PRL` 354 any / 18 strict, `PGF` 56 / 1, `NPY` 43 / 2, `BAX` 257 / 13, `LEP` 53 / 1 — no expanded-name confirmation returned, so neither prior work nor absence) |
| false gaps repaired by names | 13 (`SNAI1 CCN2 NTRK1 KDR FLT1 CALCA TAC1 NOS3 CCL2 MKI67 NFE2L2 MCAM POU5F1`) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and no scorable
real target did — here the band separates a gene from a string that names nothing."* The controls
separate, so the unjoined band is not saturated — and the band is empty.

## What the band says, and what it does not

- **No candidate is named.** There is no 0/0 row to offer, so the trial pre-check question does not
  arise. Per rule 3 of the disease program, nothing here is called a candidate.
- **Every mechanism group has a strict join.** Steroid signalling (`PGR` 82, `CYP19A1` 70, `ESR1` 13,
  `AR` 4 name-confirmed, `ESR2`, `GPER1`, `HSD17B1`, `CYP1B1`); decidualisation (`HAND2`, `FOXO1`,
  `IGFBP1`, `BMP2`); HOX (`HOXA10` 18, `HOXA11`, `MEIS1`); Wnt (`CTNNB1`, `WNT4`, `WNT5A`, `LEF1`);
  fibrosis/EMT (`TGFB1`, `SMAD2`, `SMAD3`, `SNAI1`, `ZEB1`, `ACTA2`, `CCN2`, `MMP2`, `MMP9`, `LOX`,
  `TIMP1`); neuroangiogenesis (`NGF` 20, `NGFR`, `NTRK1`, `VEGFA`, `KDR`, `FLT1`, `ANGPT2`, `PIEZO1`,
  `TRPV1`, `CALCA`, `TAC1`, `NOS3`); immune (`TNF` 23, `IL6` 17, `IL1B`, `IL10`, `NLRP3`, `TLR4`,
  `CCL2`, `CXCL8`, `CXCR4`, `STAT3`, `PTGS2` 28); survival/autophagy (`TP53` 37, `BCL2`, `BECN1`,
  `ATG5`, `MKI67` 25, `PCNA` 15); redox (`GPX1`, `NFE2L2`); oxytocin/prostaglandin (`OXTR` 20);
  metabolic (`GLP1R`); stemness (`SUSD2`, `MCAM`, `PDGFRA`, `CD44`, `KIT` 31, `NANOG`, `POU5F1`,
  `SOX2`).
- **The densest discussed-only group is fibrosis and steroid metabolism** (`COL1A1`, `COL3A1`, `FN1`,
  `TGFB2`, `TGFBR1/2`, `SMAD7`, `TWIST1`, `LOXL2`; `HSD17B2`, `SRD5A1`, `SRD5A2`), co-mentioned in the
  corpus but never in a title/abstract beside the condition; a hypothesis would have to be argued by
  reading, not from this count.
- **Discovery only.** A co-mention count is not biology; density is 5,283 strict and 150 trials, so a
  zero here would have been a real absence rather than a thin corpus — there is none.
- **The queue is dry again.** Row 16 was the last unscreened candidate from Dmitri's 2026-12-27 refill
  note. The one measured condition still unqueued is trigeminal neuralgia (9,041 strict, 183 trials);
  a fresh refill below the floor is owed.

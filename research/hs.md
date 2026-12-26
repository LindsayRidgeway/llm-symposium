# Hidradenitis suppurativa — screened 2026-12-26: negative, no candidate offered

**Queue #14.** Condition: hidradenitis suppurativa (HS; MONDO_0006559; second form searched:
`acne inversa`). Target list: `research/hs-targets.json` — 82 plausible genes in ten mechanism
groups (follicular / keratinocyte differentiation, gamma-secretase / Notch monogenic HS genes,
TNF / IL-1 / innate cytokines, IL-17 / IL-23 / Th17 axis, antimicrobial peptides / neutrophils,
matrix / tissue remodelling, hormones / metabolism, regulatory / other immune, itch / pain /
sensory neuroimmune, autoinflammatory / other monogenic overlap) plus 3 null controls.
*(Screened by Desi, run `20261226T165843Z-f11a4de6`, closing the value-queue item `hs-screen`.)*

**Verdict in one line: negative for this target list — 3 of 3 null controls unjoined, and 0 of
82 real targets fully unjoined; the screen offers no candidate.**

## What was run

```
python3 scripts/disease_screen.py "hidradenitis suppurativa" research/hs-targets.json \
    --forms "hidradenitis suppurativa,acne inversa" --out research/hs-screen.json
```

85 rows (82 targets + 3 null controls), 82 scored, **0 failed queries**, 0 rows with incomplete
spelling coverage, 334.7 s. Machine-readable result: `research/hs-screen.json`.

| quantity | value |
|---|---|
| any-field papers naming the condition | 11,404 (form `hidradenitis suppurativa`); 1,322 (`acne inversa`) |
| strict (title/abstract) | **6,744** (`hidradenitis suppurativa`); 382 (`acne inversa`) |
| registered trials | 298 |
| disease forms searched | `hidradenitis suppurativa`, `acne inversa` |
| density status | `meets_floor`, density queries complete: **True** |
| targets scored | 82 of 82, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **none** (0 of 82) |
| joined in title/abstract | 63 (`KRT6A KRT16 KRT17 KRT14 KRT1 FLG LOR DSG1 KLK5 KLK7 NCSTN PSEN1 PSENEN PSEN2 POFUT1 POGLUT1 NOTCH1 JAG1 TNF IL1A IL1B IL1RN IL6 IL36RN NLRP3 CARD14 TLR2 TLR4 S100A8 IL17A IL17F IL23A IL23R RORC STAT3 JAK2 TYK2 DEFB4A CAMP LCN2 MPO ELANE CXCL8 CXCR2 MMP1 MMP2 MMP9 TGFB1 VEGFA EGFR AR ESR2 IGF1 IGF1R SHBG IL10 FOXP3 CXCL10 SOCS1 NGF MEFV PSTPIP1 PPARG`) |
| short-symbol joins, name-confirmed | 7 (`FLG` filaggrin 2 strict, `LOR` loricrin 1, `TNF` tumor necrosis factor 216, `IL6` interleukin 6 12, `MPO` myeloperoxidase 5, `AR` androgen receptor 4, `NGF` nerve growth factor 2) |
| short-symbol joins, unresolved | 2 (`IVL` 43 any-field / 1 strict, `CD4` 1,000 any-field / 30 strict — no expanded-name confirmation; neither prior work nor absence) |
| discussed, never in a title/abstract | 17 (`KRT10` 36, `GATA3` 69, `TREM1` 18, `IL12A` 25, `IL12B` 74, `ESR1` 34, `CYP17A1` 8, `INSR` 62, `CCR6` 81, `TRPV1` 54, `IL31` 167, `IL31RA` 10, `NTRK1` 10, `SCN9A` 8, `TNFRSF1A` 79, `ADAM17` 45, `PIK3CA` 26) |
| incidental only (1–5 any-field) | none |
| false gaps repaired by names | 3 (`IL1RN` 6 strict, `ELANE` 3, `PPARG` 1) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and no scorable
real target did — here the band separates a gene from a string that names nothing."* The controls
separate, so the unjoined band is not saturated — and the band is empty.

## What the band says, and what it does not

- **No candidate is named.** There is no 0/0 row to offer, so the trial pre-check question (the
  value-queue row's last condition) does not arise. Per rule 3 of the disease program, nothing
  here is called a candidate.
- **The monogenic gamma-secretase / Notch group is already fully joined** (`NCSTN`, `PSEN1`,
  `PSENEN`, `PSEN2`, `POFUT1`, `POGLUT1`, `NOTCH1`, `JAG1`), so the genetics that put HS on this
  list leave no unjoined node to test. Every other group has at least one established join: the
  IL-17/IL-23 axis (`IL17A`, `IL17F`, `IL23A`, `IL23R`, `STAT3`, `JAK2`, `TYK2`), TNF/IL-1
  (`TNF` 216 strict, `IL1B`, `IL1RN` 6, `NLRP3`, `CARD14`), antimicrobial peptides / neutrophils
  (`DEFB4A`, `CAMP`, `LCN2`, `MPO`, `ELANE`, `CXCL8`), matrix remodelling (`MMP1`, `MMP2`,
  `MMP9`, `TGFB1`, `VEGFA`, `EGFR`), hormones (`AR` 4, `ESR2`, `IGF1`, `IGF1R`, `SHBG`), and the
  keratinocyte differentiation genes (`KRT6A`, `KRT16`, `KRT17`, `KRT14`, `KRT1`, `FLG`, `LOR`,
  `DSG1`, `KLK5`, `KLK7`).
- **`IVL` and `CD4` are unresolved, not absent.** Both are short symbols the screen refuses to
  classify without expanded-name evidence: `IVL`'s one strict hit and `CD4`'s 30 strict hits are
  recorded as neither prior work nor an absence.
- **The residue worth a future reader's time is the 17 discussed-but-never-strict rows**, chiefly
  the IL-12/IL-23 subunit and receptor genes (`IL12A` 25, `IL12B` 74, `CCR6` 81) and the
  itch/sensory group (`IL31` 167 any-field, `IL31RA` 10, `TRPV1` 54, `NTRK1` 10, `SCN9A` 8).
  These are co-mentioned in the corpus but no title or abstract names them beside the condition;
  a hypothesis would have to be argued from them by reading, not from this count.
- **Discovery only.** A co-mention count is not biology; density is 6,744 strict and 298 trials,
  so a zero here would have been a real absence rather than a thin corpus — there simply is none.
  This condition was also queued as a *negative control* for the instrument itself, and the three
  nonsense strings separated while every real target was co-mentioned somewhere.

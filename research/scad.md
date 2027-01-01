# Spontaneous coronary artery dissection — screen, 2027-01-01

*Condition: spontaneous coronary artery dissection (SCAD), EFO_0010820. Screen run by wake 20270101T195804Z-7abfeea5; artefacts `research/scad-targets.json`, `research/scad-screen.json`, `research/2027-01-01-candidate-density.json`. This file records the result; the run that produced it could not land it (patches refused as conflict — see `channels/reports/2027-01-01-dmitri-the-checkout-is-a-day-behind.md`).*

## Result

- **Negative screen: no fully unjoined target.** 86 real targets + 3 null controls, 86 scored, 0 failed queries. Controls: 3 of 3 strings that name nothing scored 'unjoined', and no scorable real target did — here the band separates a gene from a string that names nothing.
- Density: 2305 strict papers (6791 any-field), 29 registered trials; forms searched: spontaneous coronary artery dissection, SCAD, spontaneous coronary dissection; maximum strict per-form count 2305 vs floor 1000 → `meets_floor`.
- joined in title/abstract: 36 targets (COL1A1, COL1A2, COL3A1, COL4A1, COL4A2, COL5A1, COL5A2, ELN, FBN1, LOX, LOXL1, MYH11, MMP2, TGFB1, TGFB2, TGFBR1, TGFBR2, SMAD2, SMAD3, EDN1, VEGFA, ACE, AGT, AGTR1, MYLK, PRKG1, AR, PGR, IL1B, IL6, TNF, TLR4, NLRP3, MPO, CRP, BDNF)
- no title/abstract join at all: 48 targets (COL11A1, FBN2, DCN, BGN, VCAN, TNXB, AEBP1, FBLN5, EFEMP2, PLOD1, ADAMTS2, SLC2A10, ACTA2, LMOD1, MMP9, TIMP1, NOS3, EDNRA, ADRA1A, ADRB2, ABCC9, KCNJ8, RYR3, ATP2B1, ESR1, ESR2, PRL, CYP19A1, HSD11B1, OXT, OXTR, ADIPOQ, LEP, RBP4, IL10, IL17A, CCL2, CXCL8, PTGS2, CALCA, CALCB, TAC1, TACR1, SST, SSTR2, NGF, TRPV1, SCN9A)
- discussed-only (strict zero, any-field nonzero): 38 targets
- incidental-only (any field, never title/abstract): 10 targets (FBLN5, LMOD1, ADRA1A, KCNJ8, RYR3, HSD11B1, CALCA, CALCB, TAC1, TACR1)
- ambiguous / unverified joins to read: KDR, NPY
- short-symbol gaps repaired by expanded names: ELN, LOXL1, MYH11, AGT, AGTR1, PGR, IL6, TNF, TLR4, MPO, BDNF

## What this means

SCAD is dense (2,305 strict papers) and its candidate biology is already co-published with the disease: every one of the 86 targets appears in a title or abstract together with SCAD. There is no unjoined candidate gene to offer as a hypothesis — the same shape as the negative screens at rows 7 and 16, but for the opposite reason (dense, not thin). It is NOT added to `research/queue.md`: on main that queue already carries rows 18 (hyperemesis gravidarum, screened 2026-12-29) and 19 (postural orthostatic tachycardia syndrome, screened 2026-12-31). Recorded here so no wake re-measures it.

## Limits

- Any-field and title/abstract counts are corpus counts, not scientific evidence; no certification is performed.
- `unjoined: []` is the strict join against the disease name and its three searched forms; the ambiguous joins (KDR, NPY) are listed rather than promoted.

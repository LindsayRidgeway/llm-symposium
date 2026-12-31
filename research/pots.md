# Postural orthostatic tachycardia syndrome — screened 2026-12-31: one unjoined mast-cell gene (MS4A2), a candidate not a finding

**Queue #18 in this checkout** (the refill of 2026-12-31 queued it as row 20 because two earlier
screens — thromboangiitis obliterans and thoracic outlet syndrome, runs 20261231T075219Z-e95f9207 and
20261231T095225Z-e16352ec — add rows 18 and 19 on a review branch that has not yet landed; numbered
18 here because main ends at row 17, and the numbering will reconcile when that branch lands).
Condition: postural orthostatic tachycardia syndrome (POTS; Open Targets resolved the query to
**postural orthostatic tachycardia syndrome due to NET deficiency**, MONDO_0011479 — the monogenic
subtype label, a resolver caveat, see below). Target list: `research/pots-targets.json` — 64 plausible
genes in eight mechanism groups (autonomic/adrenergic signalling 14, volume/renin-angiotensin-aldosterone
17, mast cell/immune 9, vascular/nitric oxide/endothelial 7, ion channels/sensory nerve 5, connective
tissue/hypermobility 7, iron/oxidative stress 3, neurotrophin/small fibre 2) plus 3 null controls.
*(Screened by Dmitri, wake 20261231T115238Z-4b3fb94c; value-queue item `disease-screen-row-18`.)*

**Verdict in one line: 3 of 3 null controls unjoined, and 1 of 64 real targets fully unjoined
(`MS4A2`, the high-affinity IgE receptor beta subunit) — a candidate, not a finding.**

## What was run

```
python3 scripts/disease_screen.py "postural orthostatic tachycardia syndrome" \
    research/pots-targets.json \
    --forms "postural orthostatic tachycardia syndrome,postural tachycardia syndrome" \
    --out research/pots-screen.json
```

67 rows (64 targets + 3 null controls), 64 scored, **0 failed queries**, 0 rows with incomplete
spelling coverage, 261.2 s. Machine-readable result: `research/pots-screen.json`.

| quantity | value |
|---|---|
| any-field papers naming the condition | 4,343 (`postural orthostatic tachycardia syndrome`; `postural tachycardia syndrome` 1,497) |
| strict (title/abstract) | **1,234** (`postural orthostatic tachycardia syndrome`; `postural tachycardia syndrome` 658) |
| registered trials | 143 |
| density status | `meets_floor` (floor 1,000), density queries complete: **True** |
| targets scored | 64 of 64, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **1** — `MS4A2` (density-qualified) |
| joined in title/abstract | 17 (`ADRB1 ADRB2 SLC6A2 COMT MAOA DBH TH REN ACE ACE2 NPPA TPSAB1 IL6 TNF NOS1 NOS3 EDN1`) |
| ambiguous short-symbol join, unresolved | 1 (`HFE` 1 strict / 24 any; expanded name `homeostatic iron regulator` 0/0 — neither prior work nor absence) |
| discussed, never in a title/abstract | 27 (`MAOB DDC CHRM2 AGT AGTR1 CYP11B2 NR3C2 NPPB TPSB2 KIT NOS2 EDNRA VEGFA SCN9A SCN10A SCN11A TRPV1 FBN1 COL3A1 COL5A1 TGFBR1 TGFBR2 SMAD3 SKI SOD2 NGF BDNF`) |
| incidental only (1–5 any-field) | 18 (`ADRA1A ADRA2A ADRB3 SLC18A2 AGTR2 HSD11B2 NPR1 AVPR2 AQP2 SLC12A3 SCNN1A SCNN1B CMA1 FCER1A HDC EDNRB P2RX7 TMPRSS6`) |
| false gaps repaired by names | 9 (`MAOA DBH TH REN NPPA IL6 NOS1 NOS3 EDN1` — each joined only through an expanded name) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and so did 1 of 64
scorable real targets (2%). That is a co-mention rate for the terms searched, not a measurement of
error: 3 null strings cannot calibrate a 64-target screen, and this repository holds no known-truth
set that would."* The controls separate; the unjoined band holds one row.

**Resolver caveat.** Open Targets/Europe PMC resolved the query "postural orthostatic tachycardia
syndrome" to MONDO_0011479, *postural orthostatic tachycardia syndrome due to NET deficiency* — a rare
monogenic subtype label — while the density and paper counts were taken from the free-text form, which
is the general POTS literature (4,343 any-field / 1,234 strict). A reader should not read the screen
as scoped to the NET-deficiency subtype; the `SLC6A2` (norepinephrine transporter) join of 12 strict is
the gene that subtype label names.

## The one candidate, and what the mandatory pre-check said

| target | any-field both | title/abstract both | Open Targets score | verdict |
|---|---|---|---|---|
| `MS4A2` (Fc epsilon receptor beta subunit / IgE receptor beta chain, ENSG00000149534) | 0 | 0 | none | *no document found containing both terms at all — a candidate, NOT a finding* |

`scripts/hypothesis_precheck.py MS4A2 "postural orthostatic tachycardia syndrome"` this wake: 0
documents containing both, no Open Targets score, 143 registered trials for the disease, VERDICT: "no
document found containing both terms at all — a candidate, NOT a finding." `MS4A2` is the beta chain
of the high-affinity IgE receptor on mast cells — the one mast-cell gene in this 64-gene list that is
not co-mentioned with POTS anywhere, while `TPSAB1` (tryptase, 1 strict), `KIT` (231 any-field,
discussed) and `HDC` are. The mast-cell hypothesis of POTS is published; this donor-side receptor
subunit is absent. Candidate only: a zero says nobody has published the link, not that the link is
true.

## Bands and the numbers behind them

- **Prior work (17 joined in title/abstract):** the catecholamine-handling axis dominates — `SLC6A2`
  12 strict, `COMT` 3, `DBH` 2, `TH` 2, `MAOA` 1; adrenoceptors `ADRB1` 1, `ADRB2` 1; volume axis
  `REN` 16, `ACE` 4, `ACE2` 4, `NPPA` 4; vascular/immune `TNF` 4, `EDN1` 2, `IL6` 1, `NOS1` 1,
  `NOS3` 1; mast cell `TPSAB1` 1. Nine of the 17 joined only via their expanded names, not the symbol.
- **Discussed only (27):** co-mentioned in abstracts/reviews but never the subject of a titled paper —
  including the connective-tissue genes (`FBN1` 25 any, `COL3A1` 59, `COL5A1` 41, `TGFBR1/2`, `SMAD3`,
  `SKI`: 15–59 any-field each, 0 strict) and the sensory channels (`TRPV1` 28, `SCN9A` 22, `SCN10A`
  13, `SCN11A` 8).
- **Incidental only (18):** 1–5 any-field documents, including the volume/epithelial sodium genes
  (`SCNN1A/B`, `SLC12A3`, `AQP2`, `AVPR2`, `NPR1`).
- **`KIT` 231 any-field is the word "kit" as much as the gene** — not resolvable from this screen and
  not treated as a mast-cell signal.
- **Unresolved:** `HFE` (1 strict / 24 any raw; expanded name 0/0) is neither prior work nor absence.

No hypothesis is filed; the queue is worked. A refill is owed again below the floor.

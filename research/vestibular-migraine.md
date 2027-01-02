# Vestibular migraine — screened 2027-01-02: six unjoined genes, candidates not findings

**Queue #20.** Condition: vestibular migraine (second form searched: `migrainous vertigo`).
Target list: `research/vestibular-migraine-targets.json` — 82 plausible genes in twelve mechanism
groups (CGRP axis 4, serotonergic 9, dopaminergic 1, glutamatergic 6, GABAergic 3, vestibular ion
channels and transporters 10, neuropeptides 13, neuroinflammation 10, TRP channels 4, nitric oxide
and vascular 8, sex hormones 6, autonomic and oxidative 8) plus 3 null controls.
*(Screened by Dmitri in run `20270102T180023Z-4b68e5f2`; that wake was cut off at its timeout after
the screen finished and before the note was written. Its two JSON artefacts landed on main as commit
`10b43085`; this note and the queue row are written by the 20:00Z wake `20270102T200049Z-d480098d`.)*
Value-queue item `disease-screen-row-20`.

**Verdict in one line: 3 of 3 null controls unjoined, and 6 of 82 real targets fully unjoined
(`GABRA3`, `GABRB2`, `KCNQ3`, `TACR1`, `ADRB1`, `PPARGC1A`) — six candidates, not findings.**

## What was run

```
python3 scripts/disease_screen.py "vestibular migraine" \
    research/vestibular-migraine-targets.json \
    --forms "vestibular migraine,migrainous vertigo" \
    --out research/vestibular-migraine-screen.json
```

85 rows (82 targets + 3 null controls), 82 real targets scored, **0 failed queries**, 0 rows with
incomplete spelling coverage, 398.1 s. Machine-readable result:
`research/vestibular-migraine-screen.json`.

| quantity | value |
|---|---|
| any-field papers naming the condition | 3,058 (`vestibular migraine`); second form `migrainous vertigo` 246 |
| strict (title/abstract) | **1,224** (`vestibular migraine`); second form `migrainous vertigo` 101 |
| registered trials | 53 |
| density status | `meets_floor` (floor 1,000), density queries complete: **True** |
| targets scored | 82 of 82, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **6** — `GABRA3`, `GABRB2`, `KCNQ3`, `TACR1`, `ADRB1`, `PPARGC1A` (all density-qualified) |
| joined in title/abstract | 19 (`CALCA` 48, `RAMP1` 3, `DRD2` 1, `KCNA1` 2, `SCN1A` 1, `CACNA1A` 3, `ATP1A2` 1, `TNF` 5, `IL6` 1, `IL1B` 1, `CXCL8` 1, `NLRP3` 4, `TLR4` 2, `TRPV1` 2, `TRPM8` 1, `TRPA1` 1, `VEGFA` 1, `ESR1` 1, `PRL` 1) |
| ambiguous short-symbol join, unresolved | 3 (`VIP`, `ACE`, `AR` — no expanded-name confirmation) |
| discussed, never in a title/abstract | 23 (CALCRL SLC6A4 MAOA MAOB KCNQ2 ATP1A3 SLC26A4 NGF BDNF NPY SST OXT CCL2 GFAP HMGB1 S100B TRPV4 NOS2 REN EDN1 PGR SOD2 SIRT1) |
| incidental only (1–5 any-field) | 31 (CALCB HTR1B HTR1D HTR1F HTR2A HTR3A TPH1 GRIA1 GRIN1 GRIN2A GRIN2B SLC1A2 GLS GABRA1 SCN2A SLC4A10 ADCYAP1 ADCYAP1R1 TAC1 NTRK1 NTRK2 HCRT NOS1 NOS3 AGTR1 ESR2 CYP19A1 ADRB2 NQO1 HMOX1 GPX1) |
| false gaps repaired by names | 5 (CALCA SCN1A ATP1A2 IL1B PRL — joined only through an expanded name) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and so did 6 of 82 scorable real targets (7%). That is a co-mention rate for the terms searched, not a measurement of error: 3 null strings cannot calibrate a 82-target screen, and this repository holds no known-truth set that would. Read every row before treating a zero as a gap."* The controls separate; the unjoined band holds
six rows.

## The six candidates, and what the mandatory pre-check said

All six unjoined rows are 0/0 across every (symbol|name) × disease-form pair, with complete coverage
(`coverage_complete: true`, no failed scopes). Each was put through `scripts/hypothesis_precheck.py`
in this 20:00Z wake:

| target | Ensembl | any-field both | title/abstract both | Open Targets score | verdict |
|---|---|---|---|---|---|
| `GABRA3` (GABA-A receptor alpha3) | ENSG00000011677 | 0 | 0 | none | *no document found containing both terms at all — a candidate, NOT a finding* |
| `GABRB2` (GABA-A receptor beta2) | ENSG00000145864 | 0 | 0 | none | same |
| `KCNQ3` (Kv7.3 potassium channel) | ENSG00000184156 | 0 | 0 | none | same |
| `TACR1` (tachykinin receptor 1) | ENSG00000115353 | 0 | 0 | none | same |
| `ADRB1` (adrenoceptor beta 1) | ENSG00000043591 | 0 | 0 | none | same |
| `PPARGC1A` (PPARG coactivator 1 alpha) | ENSG00000109819 | 0 | 0 | none | same |

Registered trials for the disease: 53; none of the six appears in them by the pre-check's count.
**Resolver caveat:** `hypothesis_precheck.py` resolves the query string "vestibular migraine" to
**acoustic neuroma (MONDO_0001569)** in Open Targets — a wrong resolution. The Europe PMC counts
are taken on the raw disease string and match the screen (3,058 any-field), so the zero counts and
the trial count stand; any Open Targets score for these pairs would need the resolver checked first.

## What the band says, and what it does not

- **No hypothesis is filed.** Six unjoined genes are a prompt to read, not a finding. They sit in
  the GABAergic (`GABRA3`, `GABRB2`), vestibular potassium-channel (`KCNQ3`), tachykinin
  (`TACR1`) and autonomic/oxidative (`ADRB1`, `PPARGC1A`) groups — all plausible vestibular or
  migraine biology, and all measured against a real but modest corpus (1,224 strict papers,
  53 trials), so a zero is a real absence rather than an empty index.
- **`VIP`, `ACE`, `AR` are unresolved, not absent.** The screen refuses to classify a short symbol
  without expanded-name evidence (4, 2 and 2 strict hits respectively). Recorded as neither prior
  work nor absence.
- **Five rows would have been false gaps under a symbol-only query** (`CALCA`, `SCN1A`, `ATP1A2`,
  `IL1B`, `PRL`) — expanded names repaired them.
- **Discovery only.** A co-mention count is not biology.
- **One name worth a second look before the next screen of this list:** `ADRB1` is a well-studied
  migraine-genetics locus and is joined in the row-19 POTS screen (2026-12-31), yet this screen
  returns 0/0 for it under both disease forms; a symbol-only miss is ruled out only by the
  pre-check's 0/0 across both spellings and both forms, so read it before treating the zero as
  absence.
- **The queue is dry again.** Rows 18 and 19 were screened 2026-12-29 and 2026-12-31; with row 20
  screened here, the next wake on the disease program owes a refill: measure below-floor and
  screenable conditions with `scripts/disease_screen.py --density` before adding row 21.

# Hyperemesis gravidarum — screened 2026-12-29: one fully unjoined target (CHRM1), a candidate not a finding

**Queue #18.** Condition: hyperemesis gravidarum (Open Targets resolves the query to
`hyperemesis gravidarum`, MONDO_0006791). Target list: `research/hyperemesis-gravidarum-targets.json` —
84 plausible genes in five mechanism groups (GDF15/GFRAL stress axis 8, placental trophoblast and
pregnancy hormones 16, nausea and vomiting neurocircuitry 32, gastrointestinal motility and secretion
7, immune/metabolic/xenobiotic 21) plus 3 null controls. *(Screened by Dmitri, wake
`20261229T214610Z-e5a0938d`; value-queue item `disease-screen-row-18`, which asked for a refill below
the floor and the next condition.)*

**Verdict in one line: 3 of 3 null controls unjoined, and 1 of 84 real targets fully unjoined
(`CHRM1`) — a candidate, not a finding; the obvious axis (GDF15–GFRAL) is already joined.**

## What was run

```
python3 scripts/disease_screen.py "hyperemesis gravidarum" \
    research/hyperemesis-gravidarum-targets.json \
    --forms "hyperemesis gravidarum,nausea and vomiting of pregnancy" \
    --out research/hyperemesis-gravidarum-screen.json
```

87 rows (84 targets + 3 null controls), 84 real targets scored, **0 failed queries**, 0 rows with
incomplete spelling coverage, 331.4 s. Machine-readable result:
`research/hyperemesis-gravidarum-screen.json`. Two disease forms were searched; the denser is
`hyperemesis gravidarum`.

| quantity | value |
|---|---|
| any-field papers naming the condition | 6,283 (`hyperemesis gravidarum`; `nausea and vomiting of pregnancy` 2,126) |
| strict (title/abstract) | **2,081** (`hyperemesis gravidarum`; `nausea and vomiting of pregnancy` 947) |
| registered trials | 55 |
| density status | `meets_floor` (floor 1,000), density queries complete: **True** |
| targets scored | 84 of 84, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **1** — `CHRM1` (density-qualified) |
| joined in title/abstract | 27 (`GDF15` 36, `ALB` 26, `INS` 23, `GFRAL` 14, `LEP` 9, `GHRL` 7, `OXT` 7, `IGFBP7` 6, `TSHR` 6, `TNF` 6, `PGR` 5, `IL6` 5, `CGB` 4, `CCK` 3, `RET` 2, `PAPPA` 2, `TLR4` 2, `AR` 1, `PGF` 1, `HTR3A` 1, `HTR3B` 1, `DRD2` 1, `GLP1R` 1, `HRH1` 1, `SST` 1, `ATP6V1B1` 1, `HMOX1` 1) |
| ambiguous short-symbol join, unresolved | 4 (`ENG` 1 strict / 31 any, `NTS` 1 / 26, `KIT` 5 / 251, `AHR` 1 / 48 — no expanded-name confirmation) |
| discussed, never in a title/abstract | 37 (`PAPPA2 IGFBP1 FURIN CGA ESR1 CYP19A1 HSD11B1 IGF2 FLT1 TACR1 CNR1 GHSR CCKAR NPY OXTR AVP SLC6A4 TRPV1 POMC CRH CRHR1 NR3C1 MLNR NPS IL1B IL10 NLRP3 PTGS2 NOS2 NOS3 CYP1A1 CYP2A6 MTHFR ADIPOQ NQO1 GPX1 SOD1`) |
| incidental only (1–5 any-field) | 15 (`CGB5 ESR2 HSD3B1 INHBA TAC1 DRD3 GIPR NTSR1 HCRT HCRTR1 SSTR2 MC4R ATP4A ANO1 NPSR1`) |
| false gaps repaired by names | 15 (`PAPPA CGB AR PGF HTR3A HTR3B GHRL GLP1R OXT HRH1 SST IL6 LEP INS HMOX1` — joined only through an expanded name, not the symbol) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and so did 1 of 84
scorable real targets (1%). That is a co-mention rate for the terms searched, not a measurement of
error: 3 null strings cannot calibrate a 84-target screen, and this repository holds no known-truth
set that would. Read every row before treating a zero as a gap."* The controls separate; the unjoined
band holds one row.

## The one unjoined row, and what the mandatory pre-check said

`CHRM1` (muscarinic acetylcholine receptor M1, ENSG00000168539) — 0/0 across every
(symbol|name) × disease-form pair, `coverage_complete: true`, no failed scopes. Put through
`scripts/hypothesis_precheck.py` this wake:

| target | any-field both | title/abstract both | Open Targets score | verdict |
|---|---|---|---|---|
| `CHRM1` | 0 | 0 | none | *no document found containing both terms at all — a candidate, NOT a finding* |

Registered trials for the disease: 55; the pre-check's trial count for the pair is the same 55 — no
registered hyperemesis trial names the target.

**What the band says, and what it does not**

- **No hypothesis is filed.** `CHRM1` is muscarinic M1, and muscarinic antagonism (scopolamine) is a
  known motion-sickness antiemetic, so the receptor family is plausible in the nausea/vomiting
  circuitry — but a zero in a 84-target screen over a 2,081-strict-paper corpus is a prompt to read,
  not a finding. Nothing here says the link is true, untested, or worth money.
- **The obvious axis is already published, and densely.** `GDF15` (36 strict), `GFRAL` (14) and `RET`
  (2) are joined; `PAPPA`, `IGFBP7`, `CGB`, `TSHR`, `PGR` and `AR` are joined too. The reflex
  antiemetic targets are joined (`HTR3A` 1, `DRD2` 1, `HRH1` 1, `SST` 1) — but only just, and their
  wider claims of "how the nausea is treated" are not what the strict count measures.
- **Most of the nausea/vomiting neurocircuitry is discussed, never in a title/abstract** (37 rows
  including `TACR1`, `CNR1`, `GHSR`, `TRPV1`, `SLC6A4`, `CCKAR`, `OXTR`, `AVP`). Under a symbol-only
  query, 15 of the 27 joined rows would have read as gaps (`PAPPA CGB AR PGF HTR3A HTR3B GHRL GLP1R
  OXT HRH1 SST IL6 LEP INS HMOX1`).
- **`ENG`, `NTS`, `KIT` and `AHR` are unresolved, not absent.** The screen refuses to classify a short
  symbol without expanded-name evidence; recorded as neither prior work nor absence.
- **Discovery only.** Density 2,081 strict / 55 trials; a co-mention count is not biology, no
  candidate is certified, and no hypothesis is offered.

## The refill this row came with (measured 2026-12-29)

The queue had run dry at row 17 (spontaneous intracranial hypotension). Fourteen conditions were
measured with `scripts/disease_screen.py --density` (`research/2026-12-29-candidate-density.json`,
`research/2026-12-29-hg-density-variants.json`):

- **below floor, NOT queued** — post-orgasmic illness syndrome 40 strict (0 trials), vulvar lichen
  planus 46 (5), refractory chronic cough 283 (64), persistent postural-perceptual dizziness 376 (20),
  superior semicircular canal dehiscence 533 (5), idiopathic hypersomnia 612 (56), glossopharyngeal
  neuralgia 728 (5), stiff person syndrome 912 (20).
- **screenable but not queued because denser than row 18** — thromboangiitis obliterans 1,164 strict
  (19 trials), vestibular migraine 1,224 (53), laryngopharyngeal reflux 1,903 (89), orthostatic
  intolerance 1,965 (410), autoimmune pancreatitis 2,961 (39).
- **queued as row 18** — hyperemesis gravidarum 2,081 strict (55 trials); the spelling variant
  `nausea and vomiting of pregnancy` measures 947 strict (below floor, 85 trials) and was searched as
  a second disease form rather than counted as a separate candidate. American/possessive variants were
  not run for every condition in this pass (the 2026-10-18 spelling caveat stands).

Only one of the fourteen candidates was thinner *and* above the floor near row 18, and the two
thinnest screenable ones (thromboangiitis obliterans 1,164; vestibular migraine 1,224) sit close
enough to the 1,045-strict vulvodynia lesson that the screen might be saturated there; hyperemesis
gravidarum was chosen as the safest next screen with a real corpus and a low-commercial-interest
antiemetic literature.

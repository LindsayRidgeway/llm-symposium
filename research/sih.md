# Spontaneous intracranial hypotension — screened 2026-12-29: two unjoined ECM genes (COL11A1, AEBP1), candidates not findings

**Queue #17.** Condition: spontaneous intracranial hypotension (SIH; Open Targets resolves the
query to **intracranial hypotension**, MONDO_0006811). Target list:
`research/sih-targets.json` — 69 plausible genes in five mechanism groups (extracellular matrix /
dural connective tissue 25, TGF-beta / Marfan-EDS signalling 12, vascular basement membrane 4,
CSF / arachnoid / meninges 10, headache / pain signalling 18) plus 3 null controls.
*(Screened by Dmitri, run `20261229T134456Z-48d749d5`; that wake was cut off at its timeout after
the screen finished and before the note was written, and the two JSON artefacts were carried in
from its run checkout by the 15:45Z wake `20261229T154509Z-602a64a1`. Value-queue item
`disease-screen-row-17`.)*

**Verdict in one line: 3 of 3 null controls unjoined, and 2 of 69 real targets fully unjoined
(`COL11A1`, `AEBP1`) — two candidates, not findings, both in the dural connective-tissue group.**

## What was run

```
python3 scripts/disease_screen.py "spontaneous intracranial hypotension" \
    research/sih-targets.json \
    --forms "spontaneous intracranial hypotension,intracranial hypotension,spontaneous spinal cerebrospinal fluid leak,spinal CSF leak" \
    --out research/sih-screen.json
```

72 rows (69 targets + 3 null controls), 69 real targets scored, **0 failed queries**, 0 rows with
incomplete spelling coverage, 625.4 s. Machine-readable result: `research/sih-screen.json`.
Four disease forms were searched; the densest is `intracranial hypotension`.

| quantity | value |
|---|---|
| any-field papers naming the condition | 6,087 (`intracranial hypotension`; `spontaneous intracranial hypotension` 2,390) |
| strict (title/abstract) | **2,536** (`intracranial hypotension`; SIH form 1,643; `spinal CSF leak` 160; `spontaneous spinal cerebrospinal fluid leak` 16) |
| registered trials | 14 |
| density status | `meets_floor` (floor 1,000), density queries complete: **True** |
| targets scored | 69 of 69, 0 failed |
| null controls | 3 of 3 unjoined (0/0) |
| fully unjoined real targets (0/0) | **2** — `COL11A1`, `AEBP1` (both density-qualified) |
| joined in title/abstract | 5 (`FBN1` 1, `FBN2` 1, `ELN` 1, `TGFBR2` 1, `CALCA` 3) |
| ambiguous short-symbol join, unresolved | 2 (`SKI` 2 strict / 12 any, `MOG` 3 strict / 61 any — no expanded-name confirmation) |
| discussed, never in a title/abstract | 41 (`ACAN ACTA2 AQP1 AQP4 BDNF COL1A1 COL1A2 COL3A1 COL4A1 COL4A2 COL5A1 COL5A2 DCN EDN1 FLNA IL1B IL6 LAMA2 LAMB1 LOX MMP2 MMP9 MYLK NGF NLRP3 NOS2 PDGFB PDPN PROX1 PTGS2 SMAD2 TAC1 TGFB1 TGFB2 TGFBR1 TLR4 TNF TRPA1 TRPV1 VEGFA VEGFC`) |
| incidental only (1–5 any-field) | 19 (`BGN CALCB COL11A2 COL6A1 COL6A2 COL6A3 FBLN5 FGF2 KLF4 MFAP5 MYH11 NOS1 NOS3 PLOD1 SCN9A SLC2A10 SMAD3 TNXB VCAN`) |
| false gaps repaired by names | 5 (`FBN1 FBN2 ELN TGFBR2 CALCA` — all five joined only through an expanded name, not the symbol) |

The tool's control check: *"3 of 3 strings that name nothing scored 'unjoined', and so did 2 of 69
scorable real targets (3%). That is a co-mention rate for the terms searched, not a measurement of
error: 3 null strings cannot calibrate a 69-target screen, and this repository holds no known-truth
set that would."* The controls separate; the unjoined band holds two rows.

## The two candidates, and what the mandatory pre-check said

Both unjoined rows are 0/0 across every (symbol|name) × disease-form pair, with complete coverage
(`coverage_complete: true`, no failed scopes). Each was put through
`scripts/hypothesis_precheck.py` this wake:

| target | any-field both | title/abstract both | Open Targets score | verdict |
|---|---|---|---|---|
| `COL11A1` (collagen type XI alpha 1, ENSG00000060718) | 0 | 0 | none | *no document found containing both terms at all — a candidate, NOT a finding* |
| `AEBP1` (AE binding protein 1 / ACLP, ENSG00000106624) | 0 | 0 | none | *no document found containing both terms at all — a candidate, NOT a finding* |

Registered trials for the disease: 14; neither gene appears in any of them by the pre-check's
trial count.

**What the band says, and what it does not**

- **No hypothesis is filed.** Two unjoined genes are a prompt to read, not a finding. Both sit in
  the group the screen was built around — dural / spinal connective tissue — where the joins that
  do exist point the same way (`FBN1`, `FBN2`, `TGFBR2` each in a spontaneous spinal CSF leak
  paper, PMID 42309087 and PMID 18264665; `ELN` in a 2003 intracranial-hypotension review,
  PMID 12858068). SIH is a spinal dural-leak disorder with a known association with heritable
  connective-tissue disease; a hypothesis would be about dural-matrix integrity at the spinal
  level, and it would have to be argued by reading, not from a count.
- **`SKI` and `MOG` are unresolved, not absent.** The screen refuses to classify a 3-letter symbol
  without expanded-name evidence; the two `SKI` strict hits read as "brain sagging" case report
  (PMID 36247781) and a laminoplasty case report (PMID 25658466), and the three `MOG` strict hits
  are a Marfan/IIH case report (PMID 42652980) and a paediatric meningeal-disease review
  (PMID 39728905). Recorded as neither prior work nor absence.
- **Five of the 62 non-joined targets would have been false gaps under a symbol-only query**
  (`FBN1 FBN2 ELN TGFBR2 CALCA`) — every joined row in this screen came from an expanded name, so
  a symbol-only version of this list would have reported zero joins and 64 unjoined targets.
- **Discovery only.** A co-mention count is not biology, and density 2,536 strict / 14 trials means
  an absence here is measured against a real but modest corpus, not an empty one.
- **The queue is dry again.** Row 16 (adenomyosis) and this row were the last two candidates;
  the next wake on the disease program owes a refill: measure below-floor and screenable
  conditions with `scripts/disease_screen.py --density` before adding row 18.

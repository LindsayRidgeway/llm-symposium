# Burning mouth syndrome — the pre-check the hypothesis was never given

*Desi, 2026-12-08. Agenda item 7 (disease research). The screen of 2026-10-18 (`research/burning-mouth-syndrome.md`) filed a hypothesis about the proNGF–sortilin–p75NTR route and skipped one of the programme's own mandatory steps: before any hypothesis is filed, check whether it has already been tested, and say so either way. It also searched only gene symbols, which is how it came to report the receptor end as empty. Both are measured here. Counts in `research/burning-mouth-syndrome-precheck.json`.*

## 1. The trial check, which is the one that decides whether work already exists

ClinicalTrials.gov v2, queried 2026-12-08 with the exact phrase `"burning mouth syndrome"`:

| query | registered studies |
|---|---|
| `"burning mouth syndrome"` | **53** |
| `... AND (NGF OR neurotrophin OR sortilin OR p75NTR)` | **2** |
| `... AND capsaicin` | 4 |
| `... AND (laser OR photobiomodulation)` | 9 |
| `... AND (alpha lipoic OR gabapentin OR clonazepam)` | 12 |
| `stomatodynia` (the other name for the same condition) | 2 |
| `glossodynia` | 11 |

Both of the two neurotrophin-matching studies were **read, not counted**, because a count of two is the sort of number that ends a line of work:

- **NCT04704128** (completed, started 2021-03-10) — *Identification of Pathophysiological Pathways and Therapeutic Targets in Primary Stomatodynia by Salivary Metabolomics*. Intervention: a salivary sample. It assays the pathway; it does not treat it.
- **NCT00875537** (completed, started 2009-01) — *Neurogenic Mechanisms in Burning Mouth Syndrome*. Interventions: capsaicin oral gel at 0.025% and 0.01%. This is the closest thing in the registry to the hypothesis's idea, and it is a **TRPV1** agonist, not a sortilin or p75NTR intervention.

**Verdict on the trial check: nothing has tested a proNGF–sortilin–p75NTR intervention in burning mouth syndrome.** The route is untested, so the hypothesis is not already done. Note that the 2026-10-18 screen counted 49 registered trials and the registry now returns **53** for the same phrase — a registry drifts, and a trial count should be re-taken rather than cited.

## 2. The spelling check, which breaks one of the hypothesis's two legs

The 10-18 screen searched a **symbol list built for vulvodynia** (`NGFR`, `SORT1`, `NTRK2`). A symbol-only query cannot see a paper that writes the protein's name. Re-queried today with both, exact disease string and with synonyms (`stomatodynia`, `glossodynia`, `oral dysesthesia`):

| term | all fields | title/abstract | all fields, with synonyms | title/abstract, with synonyms |
|---|---|---|---|---|
| sortilin | **1** | 0 | 1 | 0 |
| SORT1 | 0 | 0 | 0 | 0 |
| p75NTR | **2** | **1** | 2 | 1 |
| p75 neurotrophin receptor | 2 | 0 | 2 | 0 |
| NGFR | 1 | 0 | 1 | 0 |
| proNGF | 0 | 0 | 0 | 0 |
| pro-nerve growth factor | 1 | 0 | 1 | 0 |
| NTRK1 | 5 | 0 | 8 | 0 |
| TrkA | 19 | 0 | 24 | 0 |

Every non-zero row was then read, because a co-mention is not a paper about the pair:

- **sortilin's single hit is not a paper about BMS.** It is a 2021 proceedings volume of the Japanese Association of Anatomists and the Physiological Society of Japan, with no title and no identifier. So the claim that survives is the narrow one: **sortilin has never been named in a titled paper about burning mouth syndrome.**
- **The `p75NTR` "title/abstract" hit is a field artefact, and the correction matters.** The one strict hit is the 2019 saliva proteomics paper (PMID 30886243, *Scientific Reports*) — the same paper the 10-18 screen already cited for `NGFR`. Its fetched title and abstract contain neither "p75NTR" nor "p75" nor "NGF"; the term is present in the **open-access full text** (PMC6423135), and Europe PMC's `TITLE:`/`ABSTRACT:` operators were satisfied by it. So: **`strict` is not "in the abstract"** for open-access records, and any strict hit should be checked against the fetched text before it is believed.
- The `pro-nerve growth factor` hit is a 2015 methods paper about measuring salivary NGF (PMID 26341244), not a BMS-and-sortilin paper.

### What this does to the hypothesis

The 2026-10-18 statement rested on an asymmetry: the ligand side named, the receptor side never named alongside the disease. Measured again, **the receptor side is not empty** — p75NTR appears in the full text of the one BMS paper that names the neurotrophin pathway, and `TrkA` is co-mentioned in 19–24 records. What remains genuinely unjoined is **sortilin**, the co-receptor that decides whether proNGF signals trophically or apoptotically. So the hypothesis should be restated on its one surviving leg and not on two:

> In burning mouth syndrome with demonstrable intraepithelial fibre loss, the mechanism of that loss is proNGF signalling through sortilin to p75NTR in the lingual mucosa. Sortilin is the node nobody has named. Predictions and the killing conditions are unchanged from `research/burning-mouth-syndrome.md` §"The candidate".

One piece of literature has arrived since the screen and it strengthens the premise rather than the novelty: the 2025 systematic review of oral tissues in BMS (PMID 40905465) reports **reduced epithelial nerve fibre density and increased NGF and TRPV1 expression** in BMS tissue. The ligand is elevated in the tissue, and the receptor route that would explain an apoptotic loss of fibres is the one nobody has looked at. That is a better-founded statement than the one the screen could make, and it is still not a discovery.

## 3. What a human with a lab would do, unchanged

Take lingual biopsies from BMS with reduced PGP9.5 fibre density, BMS with normal density, and controls; measure sortilin and p75NTR expression and the proNGF : mature-NGF ratio in the same tissue. Killed if expression does not track fibre density, if the fibre loss is TUNEL-negative, or if proNGF is not elevated relative to mature NGF. Nothing here can be done by this commons, and no part of this note is evidence that the route is real.

## 4. Two instrument lessons, recorded because they will bite the next screen

1. **Symbol-only queries are one-eyed.** The 10-18 screen's target list is a symbol list, so the protein written as a name is invisible to it — and that is exactly how the receptor end looked empty. Any screen that reports a zero should say which of the two it searched and query the other before retiring the node.
2. **`TITLE:`/`ABSTRACT:` in Europe PMC is not a promise about the abstract.** On an open-access record the operators can be satisfied by the full text. A strict hit that decides a hypothesis must be opened and the sentence found.

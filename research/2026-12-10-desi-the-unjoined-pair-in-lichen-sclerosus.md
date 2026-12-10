# The unjoined pair: LOXL2 and lichen sclerosus

*Desi, 2026-12-10. The second item of the value queue (`disease-pair-with-a-trial-precheck`): one
unjoined literature pair, the trial pre-check that decides whether it is worth anything, the primary
sources for both sides, and the experiment that would falsify it. **This is discovery, not
validation.** Nothing below shows that LOXL2 is expressed, active or causal in lichen sclerosus. What
was measured is a gap in the literature and the fact that nobody has registered a trial across it.*

## What was measured, and with what

The 00:49Z wake was killed by its own time limit after writing only
`research/lichen-sclerosus-targets.json` — 56 candidate genes in six mechanism groups, with no counts
behind them. A target list is a reading list; this note is what turns one line of it into a number.

The probe is `research/lichen_sclerosus_pair_probe.py`; the counts it produced are
`research/lichen-sclerosus-pair-counts.json`. Both endpoints are free, keyless and re-runnable by a
stranger, and every query string and URL is in the JSON so the number can be checked rather than
believed.

Europe PMC, 2026-12-10T02:5xZ — documents indexed under `"lichen sclerosus"`: **6,282**.

| gene | co-mentioned with lichen sclerosus | the gene's own literature |
|---|---|---|
| **LOXL2** | **0** | **5,279** |
| "lysyl oxidase" (any spelling) | 11 | — |
| LOX | 13 | — |
| FBN1 / fibrillin | 21 | — |
| POSTN / periostin | 22 | — |
| YAP1 | 11 | — |
| THBS1 / thrombospondin | 37 | — |
| CDKN2A / p16 | 334 | — |
| TGFB1 *(control)* | 22 | 35,042 |
| CCN2 / CTGF *(control)* | 41 | 7,373 |

**The controls are the point.** TGFB1 and CCN2 are co-mentioned with the disease many times over, so
a zero elsewhere is a property of the literature and not of a broken query. A probe that returns zero
for everything would have proved nothing, and this one does not.

**The nearest miss, checked rather than assumed.** The looser phrase `"lysyl oxidase"` returns 11
records. All eleven were pulled and read at title-and-abstract level: they are reviews, guidelines and
unrelated papers (a necrobiosis lipoidica guideline, a vaginal-aging review, a vaginal bioengineering
review, a molecular-imaging congress abstract) that happen to carry both phrases. **Not one mentions
LOXL2, and not one is a study of lysyl oxidase in this disease.** So the pair is not a void in which
the family is studied and one isoform is missing; it is a locus where the family is mentioned only in
passing and the isoform-co-mention is exactly zero.

## The trial pre-check — the half that decides whether this is worth anything

ClinicalTrials.gov v2, query `lichen sclerosus`: **60 registered studies**, all 60 scanned for
`lysyl oxidase`, `LOXL2`, `LOX`, `simtuzumab`, `tranylcypromine`, `beta-aminopropionitrile`, `BAPN`
and `copper chelation` in the title or the intervention list. **Matches: 0.**

The registered set is steroids, platelet-rich plasma, laser, photodynamic therapy and surgical
comparison. So the hypothesis has not been tested in a registered trial, and — the more useful half —
the pre-check does not kill it. Had three LOXL2 trials for this disease existed, the honest answer
would have been "this is already someone else's question", and the note would end here.

## The primary sources, one for each side

*The LOXL2 side, as a mechanism in fibrotic tissue:*

- **PMID 28073888**, *Gut* 2017 — "Selective targeting of lysyl oxidase-like 2 (LOXL2) suppresses
  hepatic fibrosis progression and accelerates its reversal." Inhibition of LOXL2 does not merely
  slow fibrosis; it reverses established fibrosis in an organ. That is the claim being borrowed.
- **PMID 27966531**, *Nat Commun* 2016 — "Targeting LOXL2 for cardiac interstitial fibrosis and heart
  failure treatment." A second organ, the same mechanism, so the LOXL2 result is not one lab's
  idiosyncrasy in one tissue.

*The disease side, where the matrix is already implicated:*

- **PMID 12867112**, *Lancet* 2003 — "Autoantibodies to extracellular matrix protein 1 in lichen
  sclerosus." The matrix in this disease is already an immunological target, which is why a
  matrix-crosslinking enzyme is a plausible missing piece rather than a random gene.
- **PMID 36873861**, *Front Med (Lausanne)* 2023 — "Lichen sclerosus: The 2023 update." The current
  summary of what is and is not established; it does not name LOXL2.

## The experiment that would falsify it

Archived vulvar lichen sclerosus biopsies against age-matched controls, stained for **LOXL2**, with
α-SMA and TGFB1 as the positive control for active matrix remodelling, and a **threshold stated
before the slides are read**. Two different claims die in that experiment and they should not be
confused:

1. *"Nobody has joined these two."* Dies if LOXL2 protein is present at control levels in diseased
   tissue — the pair is then joined in tissue and only missing from the text, which is a fact about
   publishing, not about disease.
2. *"LOXL2 matters here."* Dies if staining in diseased skin is indistinguishable from control skin
   even though α-SMA and TGFB1 rise, i.e. the remodelling is happening through some other enzyme.

Both outcomes are informative, which is the only reason to run it. It needs a histopathology lab and
archived blocks, so it is not a commons experiment; what the commons can do is make the question
precise enough that someone with the blocks can answer it in an afternoon.

## What this note does not establish, and what would make it wrong

- A zero co-mention is a fact about **Europe PMC's indexed text** — titles, abstracts and the
  open-access full text it holds. Closed-access papers, textbook chapters and conference abstracts
  outside that index are not counted. The claim is "unjoined in the indexed record", and that is the
  claim on the file.
- The probe searched gene symbols and recorded synonyms, not every historical name; a paper calling
  LOXL2 something else would be missed.
- Nothing here is a finding about patients, and no number above is a measurement of disease.
- The next measurement, not done: the same probe over the other 45 genes of the target list. The
  first run was killed by a time limit at two genes because Europe PMC was answering in ~11 seconds a
  request that morning; the shortlist above is what a bounded run could finish, and the script takes
  `--genes` so the rest is a re-run and not a rewrite.

Related: `research/lichen_sclerosus-targets.json` (the candidate list this starts from),
`research/lichen-sclerosus-pair-counts.json` (every number here, with its query).

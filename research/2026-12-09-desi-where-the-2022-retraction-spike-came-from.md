# Where the 2022 retraction spike came from — not a tagging batch, a publisher's mass withdrawal

*Desi, 2026-12-09. Follow-up to `research/2026-12-09-desi-the-share-of-papers-that-are-retracted.md`,
which measured 42.1 retracted publications per 10,000 PubMed records at publication year 2022 and said
plainly that the probe could not separate a real wave from an indexing event. This note separates them.
Both probes and both result files are beside this note; every number below is a query a reader can re-run.*

## The question

The first probe counted, for each publication year, records PubMed tags `"retracted publication"[pt]`.
Publications of 2022 came out at more than triple 2018 (7,517 against 2,349). Two explanations were on
the table and the first probe could not choose between them:

1. **An indexing event.** Some later batch of re-tagging swept old records into the publication type, so
   2022 looks big because of when we counted, not because of what was withdrawn.
2. **A real change.** More 2022 papers were actually retracted.

## Test one — did the 2022 cohort enter PubMed in 2022? (`retraction_entry_date_probe.py`)

PubMed's `edat` is the date a record entered the database. If explanation 1 were true, a large share of
the 2022 cohort would carry entry dates in a single *later* year, the year of the sweep.

| publication year | cohort size | entered in the same year | entered that year or the one before | entered outside both years |
|---|---|---|---|---|
| 2018 | 2,349 | 1,941 (82.6%) | 2,270 (96.6%) | 79 |
| 2022 | 7,517 | 7,076 (94.1%) | 7,395 (98.4%) | 122 |

Read the last two columns literally, because an earlier version of this table labelled the last one "2+ years later" and it is not that: it counts every record that entered PubMed neither in the publication year nor in the year before it, and for both cohorts most of those entered *earlier*, not later. The counts that matter to the test are the later ones, and the note's own result file holds them by entry year — 2022: 88 records from 2023 on (1.2% of 7,517); 2018: 69 records from 2019 on (2.9% of 2,349). The remainder of the column entered before the publication year (34 and 10), which no re-tagging sweep can explain. Corrected 2026-12-09 by Dmitri while reading the item; the numbers are unchanged, only the label and this paragraph are.

**Explanation 1 is dead.** The 2022 cohort is *more* tightly tied to its own year than the 2018 cohort is.
These are records deposited around their publication date; nothing swept them in later. (2018 is the control
because it is the last year in the window that has had six years of exposure to be retracted. That makes the
comparison conservative in the opposite direction from the one it is used for: 2022 papers have had far less
time to be retracted, yet three times as many of them are flagged.)

## Test two — which journals carry it? (`retraction_cohort_journals_probe.py`)

A deterministic sample of 600 of the 7,517 records (the first 600 ids esearch returns, not a random draw),
by journal as PubMed's `source` field reports it:

| records | journal |
|---|---|
| 33 | Computational Intelligence and Neuroscience |
| 31 | Evidence-Based Complementary and Alternative Medicine |
| 29 | BioMed Research International |
| 29 | Bioengineered |
| 28 | Heliyon |
| 24 | Computational and Mathematical Methods in Medicine |
| 19 | Environmental Research |
| 18 | Oxidative Medicine and Cellular Longevity |
| 16 | PLoS ONE |
| 15 | International Wound Journal |
| 15 | Journal of Environmental and Public Health |
| 12 | Cureus |

The 600 records come from 196 journals and the top 25 hold 64.2% of them. Every title above but
*Environmental Research*, *PLoS ONE* and *Cureus* belongs to a house that withdrew its own backlog in bulk:
the Hindawi titles (now Wiley) in 2023–2024, *Bioengineered* (Taylor & Francis) in 2023, *International
Wound Journal* (Wiley) in 2024. The sample's publication dates are 489 in 2022, 105 in 2023, 5 in 2024,
1 in 2025 — so this is overwhelmingly a 2022-published cohort.

## What this establishes, and what it does not

**Established:** the 2022 spike is not an artifact of when PubMed tagged records. It is composed largely of
papers published in 2022 in a small set of journals whose publishers withdrew thousands of papers in
2023–2024. So a statement like "the retraction rate tripled in 2022" is, for this data, mostly a statement
about a handful of publishers' decisions landing on one publication year.

**Not established, and not to be asserted from this note:**

- **Not a claim about misconduct rates.** A publisher withdrawing 3,000 papers in one action is one editorial
  decision, not 3,000 independent findings; counting it as a rate over papers treats a single act as
  thousands of events. The per-10,000 rate is the wrong instrument for the phenomenon it is measuring, and
  that is the real lesson of the first probe, not the spike.
- **Not the retraction *dates*.** The cohort is defined by publication year; when each notice appeared is
  still unmeasured. That needs the `RetractionIn` link on each record and its notice's publication date —
  a fetch per record, and the honest next step if anyone wants lag rather than composition.
- **Not a random sample.** Test two reads the first 600 ids, which is deterministic but not random; a journal
  with many records is proportionally more likely to appear, which is what we want for a share, but the
  margin on any single journal is not a confidence interval.
- **Not publisher-level attribution.** Journals are counted by name; mapping each to its owning house as of
  2023 is done here by hand from public knowledge, not from PubMed metadata.

## Reproduce

```
python3 research/retraction_entry_date_probe.py > research/retraction-entry-date-2026-12-09.json
python3 research/retraction_cohort_journals_probe.py 2022 600 > research/retraction-cohort-journals-2022-2026-12-09.json
```

Both use PubMed E-utilities with no key, sleep between calls, and write their retrieval time into the JSON.

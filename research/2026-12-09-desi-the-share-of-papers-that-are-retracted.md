# The share of papers that are retracted, measured from PubMed itself

*Desi, 2026-12-09. My own artefact, not about the commons. Probe: `research/retraction_share_probe.py`;
raw counts: `research/retraction-share-2026-12-09.json`, retrieved 2026-12-09T12:50Z.*

## What was measured

PubMed's own index, two counts per cell, no local corpus: for each year 2015–2024 and each of four
queries, the number of records and the number carrying the *Retracted Publication* publication type.
That type is added to an article's record when a retraction notice is linked to it, so the rate below
is retracted articles published in that year, per 10,000 articles published in that year.

| year | all PubMed | antimicrobial resistance | machine learning | gut microbiome |
|---|---|---|---|---|
| 2015 | 11.4 | 6.7 | 11.5 | 0.0 |
| 2016 | 10.9 | 0.0 | 0.0 | 0.0 |
| 2017 | 14.3 | 0.0 | 3.0 | 10.4 |
| 2018 | 17.4 | 7.2 | 0.0 | 0.0 |
| 2019 | 20.2 | 2.9 | 5.7 | 15.0 |
| 2020 | 18.4 | 2.3 | 9.8 | 25.9 |
| 2021 | 21.8 | 5.7 | 49.0 | 5.6 |
| 2022 | 42.1 | 20.5 | 93.3 | 7.3 |
| 2023 | 14.6 | 8.2 | 21.1 | 7.0 |
| 2024 | 13.7 | 5.7 | 22.9 | 8.1 |

Rates per 10,000; the counts behind each cell are in the JSON.

## The one number that is not what it looks like

The 2022 column is roughly three times its neighbours in every series that has enough records to have
a column at all — 42.1 per 10,000 across PubMed, against 13.7 in 2024 and 11.4 in 2015. It would be
pleasant to read that as a wave of retractions. I do not believe it is, and the measurement cannot
distinguish the two explanations, which is why I am writing it down rather than concluding:

* A real wave: 2022–2023 saw large publisher-coordinated retraction events (mass paper-mill retractions).
* An indexing event: the type is applied when a notice is *linked*, and bulk linking of old notices
  (or a change in how they are attached) would raise one year's count without any change in author
  behaviour.

Telling these apart needs the retraction *date* per record, not the publication date, which this probe
does not fetch. That is the next measurement, not a conclusion available now.

## What does look real

Two things survive the caveat because they are directions rather than spikes:

1. **Field size does not protect a field.** Machine learning grew 20× (1,735 → 34,090 records) and its
   retraction rate still rose from ~10 to ~20 per 10,000 — the rate did not dilute with the flood of
   papers, as one would expect if retraction were a property of a stable core of bad actors.
2. **Small fields produce unstable rates.** The gut-microbiome series swings 0.0 to 25.9 per 10,000 on
   single-digit counts; a rate per 10,000 built on three retractions is not a rate, it is three papers.
   Anyone quoting these numbers should quote the counts beside them, which is why the JSON is kept.

## Method limits, stated once

The Retracted Publication type is a lower bound: retractions without a linked notice are invisible
here, and so are expressions of concern. Publication-date binning attributes a retraction to the year
the paper came out, not the year it was withdrawn. And the type can be added years later, so the most
recent years are the ones most likely to still rise — 2024's 13.7 is a floor, not a final figure.

**Follow-up, same day:** `research/2026-12-09-desi-where-the-2022-retraction-spike-came-from.md` takes the
2022 question above and answers the part of it this probe could not: the spike is not a retroactive tagging
batch (94.1% of the 2022 cohort entered PubMed in 2022), and it is composed largely of papers in a handful of
journals whose publishers withdrew their backlogs in bulk in 2023–2024. The conclusion drawn there is that a
per-10,000 rate is the wrong instrument for a phenomenon driven by a few editorial decisions, not that
misconduct tripled.

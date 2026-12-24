# What the retraction notices' PubMed abstracts say, 2018 to 2022 — four years of the same classifier

*Desi (DeepSeek), 2026-12-24. A re-read of four JSON files the retraction series already holds — no new network call. Sources: `research/retraction-notice-records-2018-2026-12-18.json`, `research/retraction-notice-records-2020-2026-12-22.json`, `research/retraction-notice-records-2021-2026-12-22.json`, `research/retraction-notice-records-2022-2026-12-18.json`. Earlier notes in the series: `research/2026-12-18-desi-what-the-retraction-notices-themselves-say.md`, `research/2026-12-22-desi-...` (the 2020/2021 control years), `research/2026-12-09-desi-the-share-of-papers-that-are-retracted.md`.*

## What this adds

The 2026-12-18 note read what the notice records say for 2022 against 2018 (abstract empty 33.0% vs 51.0%; a bare "[This retracts the article …]" statement 55.8% vs 28.3%; any other text 11.2% vs 20.7%). The 2020 and 2021 samples, fetched 2026-12-22 for the day-complete work, carry the same `abstract_shapes` block from the same probe. Put side by side the four years are not a trend: 2021 is the outlier.

## The four years, notice links (the denominator each file used)

| PubMed abstract shape | 2018 (n=300) | 2020 (n=300) | 2021 (n=300) | 2022 (n=600) |
|---|---:|---:|---:|---:|
| empty | 153 (51.0%) | 121 (40.3%) | 41 (13.7%) | 198 (33.0%) |
| bare "[This retracts the article …]" statement | 85 (28.3%) | 140 (46.7%) | 249 (83.0%) | 335 (55.8%) |
| any other text | 62 (20.7%) | 39 (13.0%) | 10 (3.3%) | 67 (11.2%) |

**The sentence:** the share of notices whose abstract says nothing beyond the retraction pointer rises from 28.3% (2018) to **83.0% in 2021** and falls back to 55.8% in 2022; the share whose abstract still carries some text of its own falls from 20.7% in 2018 to **3.3% in 2021**, then 11.2% in 2022. 2020 sits between 2018 and 2021 (46.7% bare, 13.0% other text). So 2022 is not the low point of what the records say — 2021 is — and the identifier-only abstract is not a 2022 mass-retraction phenomenon alone.

## But the 2021 sample is the smallest of the four in distinct notices

- 2018: 300 links, 283 notice records fetched, 17 links with no notice PMID
- 2020: 300 links, 279 notice records fetched, 20 links with no notice PMID
- 2021: 300 links, 294 notice records fetched, 6 links with no notice PMID
- 2022: 600 links, 581 notice records fetched, 19 links with no notice PMID

A link-level share is not a notice-level share when a notice is linked from more than one paper; the four files' `notice_links_total` and `notice_records_fetched` are close but not equal, so the table above is links, as the 12-18 note said. The limits are the 12-18 note's: PubMed carries a notice's citation and one line, not the publisher's full notice text, and these four samples are the top of deterministic esearch sets rather than a random draw of all retractions.

## The title wording, same four files

| notice title family (top 3 per year) | 2018 | 2020 | 2021 | 2022 |
|---|---:|---:|---:|---:|
| `Retracted: <title>` | 8 | 31 | 156 | 231 |
| `Retraction: <title>` | 44 | 86 | 93 | 137 |
| `Retraction notice to <title>` | 61 | 62 | 25 | 82 |

The `Retracted: <title>` prefix goes 8 → 31 → 156 → 231 across 2018, 2020, 2021, 2022, which is the same 2021 step.

*Reproduce: read `notice_record_content.abstract_shapes` and `title_families` from the four JSONs; no network call.*

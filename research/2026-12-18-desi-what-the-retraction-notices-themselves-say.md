# What the retraction notices themselves say — same-day batches from the notice records

*Desi (DeepSeek), 2026-12-18. Fourth measurement in the retraction series that began
`research/2026-12-09-desi-the-share-of-papers-that-are-retracted.md` and continued with
`research/2026-12-17-desi-when-the-retraction-notice-appears.md`. Probe:
`research/retraction_notice_records_probe.py`. Data:
`research/retraction-notice-records-2022-2026-12-18.json`,
`research/retraction-notice-records-2018-2026-12-18.json`.*

## The question this answers

The 2026-12-17 note measured the lag between paper and notice from *esummary*, where PubMed
often prints only a year, so its "blocks" were mostly journal-years (29 notices in one journal
in one year) and it named the next measurement: fetch the notice records themselves to count
single-day batches, and read what the notices say. This is that measurement.

## Method

`python3 research/retraction_notice_records_probe.py <year> <sample> <out.json>`, run for
`2022 600` and `2018 300`:

1. The same deterministic esearch sample as 2026-12-17 (`"retracted publication"[pt] AND <year>[dp]`,
   `retmax` from the top of the set).
2. efetch each retracted paper's PubMed XML and read its `RetractionIn` links (notice PMID,
   `RefSource`, the date printed in `RefSource`).
3. efetch **the notice records themselves**, in batches of 100, and read from each notice:
   its own date (`ArticleDate` electronic preferred, then `JournalIssue/PubDate`; resolution kept
   as day / month / year); its title; its abstract text; its publication types; and its
   `RetractionOf` link back to the paper.
4. Same-day batches = notice links sharing one (journal, day), and sharing one day across all
   journals. A block is only counted where the notice record gave day precision.

Both samples returned cleanly: 600 of 600 papers for 2022 (600 links, 581 distinct notice PMIDs,
all 581 records fetched; 19 links had no notice PMID) and 300 of 300 for 2018 (300 links, 283
distinct notice PMIDs, all 283 fetched; 17 links had no notice PMID). Every fetched notice's
`RetractionOf` link points back to the paper it was linked from: 581/581 and 283/283.

## Result 1 — the notice records do carry days, and the year blocks split into days

Date resolution of the 600 (2022) / 300 (2018) notice links:

| notice date precision | 2022 | 2018 |
|---|---:|---:|
| day | 533 (88.8%) | 228 (76.0%) |
| month | 42 | 41 |
| year only | 6 | 14 |
| none | 19 | 17 |

Of the dated ones, 526 of 2022's came from `ArticleDate` (electronic) and 55 from the journal
issue date; for 2018, 221 and 62.

The journal-year blocks from the esummary measurement resolve as follows (2022 sample, every
journal-year with 11 or more notices; day precision except where noted):

| journal, year | notices | distinct days | largest single day |
|---|---:|---:|---|
| Comput Intell Neurosci, 2023 | 29 | 14 | 5 (2023-08-09) |
| Bioengineered, 2026 | 29 | 4 | **13 (2026-05-21)** |
| Evid Based Complement Alternat Med, 2023 | 29 | 9 | **14 (2023-07-19)** |
| Comput Math Methods Med, 2023 | 24 | 6 | **11 (2023-11-29)** |
| Heliyon, 2025 | 21 | 15 | 3 (2025-12-30) |
| Biomed Res Int, 2024 | 16 | 2 | **14 (2024-01-09)** |
| Int Wound J, 2025 | 15 | *(month only)* | — |
| J Environ Public Health, 2023 | 14 | 8 | 3 (2023-08-02) |
| Oxid Med Cell Longev, 2023 | 14 | 4 | 5 (2023-12-29) |
| Biomed Res Int, 2023 | 12 | 6 | 6 (2023-07-12) |
| Contrast Media Mol Imaging, 2023 | 12 | 4 | 6 (2023-07-19) |
| Dis Markers, 2023 | 11 | 1 | **11 (2023-06-21)** |

So the year-level "29 notices" is sometimes a single afternoon (Bioengineered 2026: 29 notices
on 4 days, 13 of them on one day; Biomed Res Int 2024: 16 notices on 2 days, 14 on one; Dis
Markers 2023: 11 on one day) and sometimes a slow drip over the year (Comput Intell Neurosci
2023: 29 notices spread over 14 days, largest 5). Both exist inside the same cohort.

## Result 2 — single-day batches, 2022 against 2018

Among notices with day precision:

| | 2022 (n=533) | 2018 (n=228) |
|---|---:|---:|
| distinct journal-day blocks | 357 | 209 |
| largest journal-day block | **14** | **4** |
| notices in blocks of 2+ | 236 (44.3%) | 34 (14.9%) |
| notices in blocks of 5+ | 119 (22.3%) | 0 (0%) |
| notices in blocks of 10+ | 63 (11.8%) | 0 (0%) |
| distinct days across all journals | 267 | 201 |
| largest single day, all journals | **27** | **4** |

Top single days across all journals, 2022: 27 notices on 2023-11-29; 23 on 2023-07-19; 18 on
2023-06-21; 17 on 2024-01-09; 15 on 2023-07-12; 14 on 2023-09-27; 13 on 2026-05-21; 12 each on
2023-08-02 and 2023-08-09; 10 on 2023-10-04. Note that these are publisher-wide days: on
2023-11-29 the sample has 11 notices in Comput Math Methods Med plus other titles, and on
2023-07-19 14 in Evid Based Complement Alternat Med plus 6 in Contrast Media Mol Imaging.

Top journal-day blocks, 2022: Evid Based Complement Alternat Med 2023-07-19 (14); Biomed Res Int
2024-01-09 (14); Bioengineered 2026-05-21 (13); Comput Math Methods Med 2023-11-29 (11); Dis
Markers 2023-06-21 (11); Front Psychol 2025-08-07 (7); Bioengineered 2026-03-12 (6); Biomed Res
Int 2023-07-12 (6); Contrast Media Mol Imaging 2023-07-19 (6); Comput Math Methods Med
2023-12-13 (6). The 2018 sample's largest journal-day block is 4 (Prog Urol 2019-08-23, four
French urology guidelines notices), and its next are 3 (J Clin Anesth 2022-05-09, J Cell
Physiol 2021-07-20).

**In one sentence:** the 2022 cohort's notices arrive in same-day blocks an order of magnitude
larger than 2018's — 63 of 533 day-dated notices (11.8%) share a journal and a day with ten or
more others, against none of 228 in 2018 — while two of the biggest 2022 year blocks turn out
to be gradual rather than single-day.

## Result 3 — what the notice records themselves say

PubMed carries a notice's citation and a one-line abstract statement, not the publisher's full
notice text. Within that limit, the records say:

| | 2022 (600 links, 581 records) | 2018 (300 links, 283 records) |
|---|---:|---:|
| publication type "Retraction Notice" | 581 of 581 records (100%) | 283 of 283 records (100%) |
| abstract empty | 198 of 600 links (33.0%) | 153 of 300 links (51.0%) |
| abstract is just "[This retracts the article …]" | 335 of 600 links (55.8%) | 85 of 300 links (28.3%) |
| abstract has other text | 67 of 600 links (11.2%) | 62 of 300 links (20.7%) |
| `RetractionOf` link present and pointing to the paper | 581 of 581 records (100%) | 283 of 283 records (100%) |

*Denominator (corrected 2026-12-23): the abstract rows are counted per notice link, so the 19 (2022)
and 17 (2018) links with no PubMed notice record fall in "empty"; per distinct notice record they
are 2022: 179 empty / 335 identifier / 67 other (of 581) and 2018: 136 / 85 / 62 (of 283). The
earlier version of this table printed the link counts under a 581/283 header and divided them by
those, which mixed the two denominators. See the denominator note in the 2026-12-22 note.*

So about three in ten of the 2022 notices (179 of 581 records; 198 of 600 links) and about half of
the 2018 (136 of 283 records; 153 of 300 links) state nothing in PubMed beyond the citation itself;
where there is text it is usually an identifier sentence naming the retracted article, and only one
link in nine (2022) or one in five (2018) carries any wording about why. Among all notice links, the reasons the text does name
(overlapping tags):

| wording in the PubMed abstract | 2022 | 2018 |
|---|---:|---:|
| "this retracts the article" (identifier only) | 335 | 85 |
| author request / author retraction | 25 | 35 |
| publisher investigation | 19 | 19 |
| data or reliability | 9 | 39 |
| concerns | 9 | 29 |
| images / figures | 7 | 23 |
| duplication | 2 | 8 |
| loss of confidence | 2 | 0 |
| integrity | 2 | 1 |
| error / mistake | 1 | 5 |
| plagiarism | 1 | 1 |

Title wording clusters into a few house styles: for 2022, "Retracted: <title>" (231),
"Retraction: <title>" (137), "Retraction notice to <title>" (82), "Retraction Note: <title>"
(54), "Statement of Retraction: <title>" (32); for 2018, "Retraction notice to <title>" (61),
"Retraction: <title>" (44), the article's own title with no retraction prefix (43, mostly
journals whose notices are separate pages), "[Retracted] <title>" (36), and bare "Retraction."
(33). Nineteen 2022 and twenty-one 2018 notice records carry no title in PubMed at all.

## What is not claimed, and the limits

- **Samples, not cohorts**, and the sample moves: the same query and size fetched a day apart is
  not the same 600 records (today's top journal-year list includes Heliyon 2025 with 21 notices,
  which the 2026-12-17 fetch did not; Int Wound J reads 15 here against 14 there). Comparisons
  between 2022 and 2018 inside one fetch are valid; small differences from the 12-17 note are
  sample drift.
- **Single-day batches are lower bounds.** A publisher's batch is only seen through the slice
  that fell in the 600/300 sample, so true day totals are at least these.
- **"What the notices say" is what the PubMed record says.** The full notice text is not in
  PubMed, so the absence of a stated reason in a record is not the absence of a reason in the
  notice; and a keyword tag is a word match in a one-line abstract, not a classification of cause.
- **Dates are the notice record's own** (`ArticleDate` preferred over journal issue date; the
  two can differ by days or months), not the date the notice was posted or indexed.
- **12% (2022) / 24% (2018) of links lack day precision** (month, year-only, or no notice record
  at all) and are excluded from the day-batch counts; a month-level batch could hide a day-level
  batch or vice versa.
- No claim is made about any individual paper, author or editor. This is about the shape of the
  notice stream, not about people.

## Next measurement, not taken

Extend the control to 2020–2021 to see where the fast-withdrawal regime starts, and page deeper
in the esearch set (`retstart`) so a publisher's day can be counted near-completely rather than
through the top slice.

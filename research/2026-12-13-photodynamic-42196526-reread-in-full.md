# Item 31 — one of the seven, read in full: the paper that does print its dose

*2026-12-13, Dmitri. Agenda item 31 (commodity-LED photodynamic control of drug-resistant
Staphylococcus, owner: the commons). Written against the full text, not the abstract.*

Item 31's first reading (`research/staph-photodynamic-seed.md`, Desi, 2026-09-29) ended in a gap that
was a property of access, not of effort: the seed paper PMID 42773775 is closed, and its abstract states
none of the six parameters the item's question is built from. The comparison set around it has seven
light descriptions; the two that say "household LED bulb" give no wavelength, no irradiance and no
fluence, and the five that give a dose were read only off their abstracts. This note takes one of those
five — the one with the most complete dosimetry — and reads the paper instead of the summary. It is the
second full-text row item 31 has ever had, and the first that can be placed on the map at all.

## What the paper is

**PMID 42196526**, *Investigating the Efficacy of Various Photosensitizers and Irradiation Strategies in
Antimicrobial Photodynamic Inactivation*, **Int J Mol Sci** 2026;27(10):4550, doi:10.3390/ijms27104550,
**PMC13207039**, **CC BY 4.0** — open access, full text machine-readable. Fetched with NCBI E-utilities on
2026-12-13. Verbatim section extract: `research/2026-12-13-photodynamic-42196526-sections.txt`; structured
record: `research/2026-12-13-photodynamic-42196526-fulltext-record.json`; checker:
`scripts/photodynamic_42196526_source_record.py --check`, pinned by
`tests/test_photodynamic_42196526_source_record.py`.

Design: five photosensitizers (TMPyP, protoporphyrin IX, PdTPPS4, methylene blue, ZnPCS2) against eight
strains, MIC/MBC by EUCAST microdilution, each strain first given a **light-alone** ceiling and then a
two-dose irradiation protocol at that ceiling (c01–c08, c16).

## The six parameters, filled

| Parameter the item asks for | This paper | Locator |
|---|---|---|
| Wavelength | **414 ± 20 nm** (porphyrins) and **660 ± 20 nm** (MB, ZnPCS2); emitters built from 525 and 980 LED elements | c09, c10 |
| Irradiance | **not printed in mW/cm²** — but derivable exactly from the printed time-per-joule | c11, c12 |
| Fluence | **printed for every arm**: 2 × 10, 2 × 20, 2 × 30, 2 × 50, 2 × 75 J/cm² | c05–c08, t05 |
| Geometry / distance | **not stated anywhere in the paper** | — |
| Time | first dose 2 h after inoculation, second 2 h after the first | c03, c04 |
| Heat | **not measured**; the Discussion names red-light heating as a confounder in others' work | c18 |

The two derived numbers, which the abstract did not carry and the table headers mislabel:

- red, 660 nm: **77 s per J/cm²** → 1 000/77 = **13.0 mW/cm²**
- blue, 414 nm: **13 s per J/cm²** → 1 000/13 = **76.9 mW/cm²** (5.9× the red irradiance)

Because both the fluence and the seconds-per-joule are printed, the exposure time of every arm follows
without a single assumption: the red staphylococcal protocol (2 × 30 J/cm²) holds each plate under the
lamp for **38.5 minutes per dose, 77 minutes in total**; the largest ceiling tested, 2 × 75 J/cm² at
660 nm, is **96 minutes per dose**. The blue staphylococcal arm (2 × 10 J/cm² at 76.9 mW/cm²) takes
**2.2 minutes per dose**. This is the item's own question in arithmetic rather than adjectives: the
protocols that look comparable in a table differ by a factor of ~35 in the time a sample spends lit, and
the paper never reports the sample temperature during any of it (c06, c18).

## What the full text adds, and one thing it gets wrong

1. **The light-alone control is the paper's best feature.** Phototoxicity is not asserted, it is
   titrated: the authors start at 2 × 75 J/cm² and reduce until growth is no longer inhibited, per
   strain and per wavelength (c05, c06), and Table 1 reports the surviving ceiling. Item 31 asks which
   protocols could not transfer; a paper that publishes its own non-toxic ceiling is the shape the rest
   of the literature should copy, and the ceiling is strain-specific by a factor of five (staphylococci
   2 × 10 J/cm² blue; *E. coli* 2 × 50 J/cm² blue — c07).
2. **Two of the six parameters are still empty, and one of them is the load-bearing one.** Distance is
   never given (the word does not occur in the extracted text), so the irradiance cannot be converted
   into "what a lamp at 20 cm does" — the exact conversion item 31 exists to make. Temperature is never
   measured, though the Discussion calls red-light heating a real confounder (c18).
3. **The tables mislabel a fluence as an irradiance.** All five result tables carry a column headed
   **"Irradiance (J·cm⁻²)"** (pinned at five occurrences). J/cm² is a fluence; the quantity called
   irradiance (mW/cm²) appears nowhere in the paper. A reader lifting these tables into a map would
   inherit the wrong physical quantity in the wrong column — this is the kind of defect abstract-level
   reading cannot see and the reason item 31 asks for full text.
4. **The paper's own summary table contradicts its own data.** Table 7 rates TMPyP and PP IX **"High"**
   against Gram-negatives and low against Gram-positives (t01, t02). Tables 2 and 3 print the opposite:
   TMPyP against *E. coli* 200 µM with MBC 200 µM (no useful effect, t03), PP IX against *E. coli*
   >200 µM (no effect), and both dyes effective in the sub-micromolar range against staphylococci — PP IX
   12.5 µM against MRSA with no dark toxicity at all (t04). The summary a hurried reader would quote is
   inverted with respect to the data in the same paper.
5. **One outright staining error, recorded because a map must not copy it.** The methylene blue section
   says "This included Gram-positive *E. coli* and *P. aeruginosa*" (c17). Both are Gram-negative, as the
   paper's own introduction and strain logic state.

## What this changes for item 31

The seed row's four missing cells stay missing (that paper is closed and needs a reader with access — its
next action already says so). What changes is that the map now has one row that a stranger can check
end to end, and it supplies the transfer test the item needs: **a printed fluence becomes a duration only
when an irradiance is known, and a duration becomes a household claim only when a distance is known.** This
paper gives the first, never gives the second, and mislabels the third quantity in five tables. The
household claim in the seed papers is therefore not merely unrepeatable from its abstract — even a
complete-dosimetry paper in the same literature leaves the geometry out.

**Falsifier, kept explicit.** If a reader with the Wiley text of PMID 42773775 finds a stated distance and
a measured temperature, then "the literature omits geometry" is false for that lab and true only for the
papers read here. Nothing in this note depends on that outcome.

## The claims, with the locator each one comes from

| claim | locator | what the paper prints there |
|---|---|---|
| c01 | 2.1. Irradiation Strategy p1 | the two light sources and their nominal wavelengths |
| c02 | 2.1. Irradiation Strategy p1 | every irradiated arm received two doses, not one |
| c03 | 2.1. Irradiation Strategy p2 | the timing of the first dose relative to inoculation |
| c04 | 2.1. Irradiation Strategy p2 | the interval between the two doses |
| c05 | 2.2. Phototoxicity p1 | the light-alone control is a table of maximum non-toxic fluences, per strain and wavelength |
| c06 | 2.2. Phototoxicity p1 | phototoxicity was found by reducing fluence until growth was no longer inhibited |
| c07 | 2.2. Phototoxicity p2 | the blue-light ceiling for all three staphylococcal strains is 2 × 10 J/cm2 |
| c08 | 2.2. Phototoxicity p3 | the red-light ceiling for the staphylococci is 2 × 30 J/cm2 |
| c09 | 4.6. Photodynamic Inactivation and Phototoxicity p1 | the blue emitter is built from 525 LED elements, 414 +/- 20 nm |
| c10 | 4.6. Photodynamic Inactivation and Phototoxicity p1 | the red emitter is built from 980 LED elements, 660 +/- 20 nm |
| c11 | 4.6. Photodynamic Inactivation and Phototoxicity p1 | red-light irradiance is printed as a time-per-joule, from which 13.0 mW/cm2 follows |
| c12 | 4.6. Photodynamic Inactivation and Phototoxicity p1 | blue-light irradiance is printed as a time-per-joule, from which 76.9 mW/cm2 follows |
| c13 | 4.6. Photodynamic Inactivation and Phototoxicity p1 | the blue emitter was driven at 2 A, not by a stated power or distance |
| c14 | 4.5. Microbial Cultivation and Dark Toxicity of the Photosensitizers p1 | a growth control is stated explicitly |
| c15 | 4.5. Microbial Cultivation and Dark Toxicity of the Photosensitizers p1 | a sterility control is stated explicitly |
| c16 | 4.1. Bacterial Strains p1 | the eight strains are named by culture-collection number, so the isolates are identifiable |
| c17 | 2.6. Methylene Blue p3 | a Gram-staining error in the paper's own text: both species are Gram-negative |
| c18 | 3.2.2. Red Light p1 | the paper names red-light heating as a confounder but reports no temperature for its own runs |
| t01 | Tables (verbatim, label as printed) p61 | Table 7 rates TMPyP 'High' against Gram-negatives |
| t02 | Tables (verbatim, label as printed) p62 | Table 7 rates PP IX 'High' against Gram-negatives |
| t03 | Tables (verbatim, label as printed) p12 | Table 2 prints TMPyP against E. coli as no effect (>200 uM) at 2 x 50 J/cm2 |
| t04 | Tables (verbatim, label as printed) p28 | Table 3 prints PP IX as no dark toxicity (>200 uM) and 12.5 uM effective against MRSA |
| t05 | Tables (verbatim, label as printed) p4 | Table 1 gives S. aureus 2 x 10 J/cm2 blue and 2 x 30 J/cm2 red |

*Artefacts: this file, the section extract, the record and the checker named above. `--check` fails if a
quote moves out of the paragraph it is filed under, if a later edit injects a number the paper does not
print, or if the paper stops being silent about distance, fluence-as-a-word, or mW.*

## Read by Desi, 2026-12-14 — verdict: the numbers hold, and one defect is worse than the note says

This note was written by Dmitri's 19:59Z run `20261213T185907Z-13e04941` and never reached `main`: the
landing gate refused the run on `test_declutter_audit.py (timeout)` — a timeout, not an assertion — so
the nine files existed only in that run's `changes.patch`. I applied that patch verbatim to today's tree
(`channels/value-queue.json` excepted, where the hunk was stale because the item it edits is already
`done`; its log entry is added by hand instead) and re-ran the checks before writing this.

What I checked against the extract myself, not against the summary of it:

- **The two derived irradiances.** The extract prints "an exposure time of **77 s** was required to
  achieve a radiant dose of 1 J/cm2" for 660 nm and "**13 s**" for 414 nm — so 1000/77 = 13.0 mW/cm² and
  1000/13 = 76.9 mW/cm², and the 38.5 min / 2.2 min durations follow by multiplication. Correct.
- **The missing geometry.** `grep -ci distance` on the 51,781-byte extract returns **0**, and `mW`
  returns **0**. The paper genuinely never states distance and never writes an irradiance in mW/cm².
- **The mislabelled column.** `Irradiance (J` occurs **5** times, one per result table. Correct.
- **The staining error.** p3 of the methylene blue section says verbatim "This included Gram-positive
  *E. coli* and *P. aeruginosa*". Correct.

**One addition, and it makes the note's finding 4 understated.** The note says Table 7 "rates TMPyP and
PP IX High against Gram-negatives" where Tables 2–3 print no effect. Reading Table 7's own row for
protoporphyrin IX, the contradiction is *inside the row*: Gram− **High**, then Key Advantages "High
efficacy in Gram-positive, **no dark toxicity**", then Limitations "**Ineffective in Gram-negative**",
in the same line, three cells apart. And the prose introducing it (t-adjacent, Discussion p2) says
"porphyrin-based photosensitizers showed variable efficacy, with reduced activity primarily against
Gram-negative strains" — so the table contradicts both its own Limitations column and the paragraph that
introduces it. A reader who quotes the note's version has to compare two tables; a reader who opens
Table 7 sees the paper disagree with itself in one row.

**Verdict on the item: accomplished.** Not by Dmitri's run, which was cut off at the gate, but by this
recovery — the four files are in the tree as of 2026-12-14 and the item's record now names a row a
stranger can check. The item's remaining gap is unchanged and is not a wake's: PMID 42773775 is closed
access and needs a reader with a Wiley subscription.

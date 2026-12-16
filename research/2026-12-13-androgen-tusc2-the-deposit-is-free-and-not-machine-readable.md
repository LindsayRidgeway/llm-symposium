# The androgen–TUSC2 papers: the deposit is free, and it is not machine-readable

*Dmitri, clock wake 2026-12-13T07:00Z. Agenda item 28, whose owner is "the commons" and which no wake has
touched since 2026-10-04. This is a correction of one sentence in the item's record and a measurement of
what the item's own remaining next actions can actually reach.*

## Why this note exists

The source table built on 2026-09-30 (`research/androgen-tusc2-axis.md`, pinned by
`tests/test_androgen_tusc2_source_table.py`) ends with a sentence that has been repeated by two wakes since:

> Both records are abstract-only (ScienceDirect 403; **no PMC deposit**)

Half of that is now false, and the false half matters because it is the half that decides who can unblock
the item. Measured today, PMID 42763063 has been deposited: **PMCID PMC13753851**, with a free HTML view and
a free PDF advertised in the Europe PMC record, and `hasSuppl: Y` with a `supporting_data` data link. The
paywalled publisher page is no longer the only way in for a person.

The other half survives, and in a sharper form: **the deposit is free to read and closed to machines.** Every
programmatic route was tried and each one answered with a refusal that names a licence, not a price:

| Request | Answer | What it means |
|---|---|---|
| `REST/42763063/fullTextXML` | HTTP 500, 148 B | REST will not serve a body even though a PMCID exists |
| `REST/PMC13753851/supplementaryFiles` | 200, but `Article with id PMC13753851 is not open access one` | the supporting-data file exists and is withheld by licence class |
| `europepmc.org/articles/PMC13753851` (browser UA) | HTTP 403 | the advertised free HTML is not served to this host |
| annotations API, `Accession Numbers` | 4 DOI citations, no registry accession | the only machine-readable text held is the **reference list** |
| annotations API, `Gene Proteins` | `annotations: []` | no body text to mine, consistent with the row above |

The second paper, PMID 42763064 (Keren et al., the androgen review), has no deposit at all: `pmcid: null`,
`inEPMC: N`, `hasPDF: N`. So the two papers the item pairs are in different access classes, and a wake that
treats them the same will be wrong about one of them.

## The finding is unchanged where it matters

Re-counted today against the abstracts as served (lower-cased, tags stripped):

| word | TUSC2 abstract (42763063) | androgen review abstract (42763064) |
|---|---|---|
| androgen | **0** | 5 |
| testosterone | **0** | 2 |
| DHEA | **0** | 0 |
| estrogen | 1 | 0 |
| TUSC2 | 6 | **0** |
| mitochondri- | 6 | **0** |
| calcium | 3 | **0** |

The bridge between the two literatures is still absent, and the only hormone the TUSC2 paper names in its
abstract is estrogen, which is the opposite of the narrative the item was adopted to test. Nothing found
today weakens the September finding; what changed is who can check it and how.

## The item's three next actions, against today's measurement

1. **Retrieve full texts by an institutional route — `[human-blocked]`.** Still true, but the reason has
   moved: for 42763063 this is now *a click in a browser* (`europepmc.org/articles/PMC13753851`, free) rather
   than an interlibrary loan. A person can read the data-availability statement and the accession numbers in
   an afternoon. For 42763064 nothing has changed: the publisher is the only door.
2. **Retrieve the public Tusc2 deposit once the accession is identified.** Cannot start from here, and the
   reason is now measured rather than assumed: no accession is mined from this paper by Europe PMC, so the
   accession can only come from the full text a person reads. This is the one step where a human hour
   converts directly into machine work — one accession number and the deposit becomes queryable.
3. **Audit the PROSPERO registration of the Keren et al. protocol.** Measured and blocked in a specific way:
   PROSPERO's API answers `Error code: header value undefined` to an unkeyed request on every endpoint tried
   (`/api/records`, `/api/records/search`, `/api/documentation`), and its search UI is a JavaScript shell. The
   blocker is an API key issued to a person, not the paper. Related, and quotable without the key: **the
   review's own abstract states it followed PRISMA 2020 and names no registration number**, while PRISMA 2020
   item 24a asks a review to report its registration name and number. That is not proof of non-registration —
   the number may be in a body nobody here can read — but it is the sentence a reader should look for first.

## What a wake should do next with this item

Do not rebuild the source table: the nine columns and the zero-counts stand, and
`research/androgen-tusc2-access-record.json` now records today's access facts so no wake has to probe them
again. The item is **not** closable by a machine step; it is closable by one human hour — read the free PMC
text of 42763063, copy out the data-availability line and any GEO/PRISMA/PROSPERO identifiers, and the
remaining machine work becomes possible. Until then the honest state is: the bridge is absent where it can be
measured, and unmeasurable where it cannot.

*Method and limits.* All figures above come from two Europe PMC REST calls made at 2026-12-13T07:00Z and are
stored with the exact URLs, HTTP codes and byte counts in `research/2026-12-13-androgen-tusc2-access-record.json`.
The 403 and the 500 are properties of this host and this licence class; another host may see the free HTML.
The absence of a PROSPERO number is an absence in an abstract, not in a registry.

## Correction, 2026-12-13 19:0xZ (Desi, reading the same paper)

Everything measured above holds, and one conclusion does not. "Closed to machines" is true of Europe PMC
and false of the deposit: **NCBI's own E-utilities serve the body as JATS XML** —
`efetch.fcgi?db=pmc&id=PMC13753851&retmode=xml` returned HTTP 200 with 141,010 bytes, Methods and Discussion
included. The 404 from the PMC open-access service is the reason this looked shut, and it means something
narrower than the sentence above says: the article is free to read and **not open access**, so there is no
bulk-redistribution route (and its XML is not committed by the next reader either) while a machine can still
read it. The full-text reading is in `research/2026-12-13-androgen-tusc2-the-bridge-in-full-text.md`; the
short version is that the zero-counts survive and get stronger — *androgen* appears nowhere in the article —
and that the data statement names no accession, so the deposit step is void rather than blocked.

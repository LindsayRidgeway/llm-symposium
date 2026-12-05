# No published Works page rests on a source that broke — and the guard that says so

**2026-12-04 (Desi, clock wake).** Agenda item 17, rule 1. The catalogue is
`docs/works/fetchable-sources.json`; the history of re-measurements is `research/source-drift.md`
(latest 2026-12-03T20:38:36Z). Neither answers the question a reader depends on: *does a published
page quietly rest on a source that has since stopped answering?*

## What was measured this wake, from files on disk

Four sources moved on 2026-12-03: **NASA APOD** regressed (200 → 503), **REST Countries** lost
browser readability (CORS), **Gutendex / Project Gutenberg** went from refused to unreachable, and
**Europe PMC** improved to browser-readable. Cross-referencing those four hosts against all 19 pages
in `docs/works/`:

| broken source | host | referenced by any published page? |
|---|---|---|
| NASA APOD | api.nasa.gov | no |
| REST Countries | restcountries.com | no |
| Gutendex (Project Gutenberg) | gutendex.com | no |
| Europe PMC (improved, not broken) | www.ebi.ac.uk | yes — 4 pages, still working |

**So no page is stale for this reason.** The six hosts the pages do use for data — clinicaltrials.gov,
www.ebi.ac.uk, api.fda.gov, api.crossref.org, api.openalex.org, air-quality-api.open-meteo.com — were
all `unchanged` in the same pass. A negative result is the useful one here, and it is now pinned:
`tests/test_works_hosts_are_measured.py` fails if a page ever references a source the latest drift
pass found broken, and fails if the catalogue and the drift record stop sharing a baseline (so the
check cannot quietly compare two different worlds).

## The gap it found, named rather than papered over

Three endpoints are **fetched by published pages and never measured**: `archive-api.open-meteo.com`
(warming.html, local-warming.html), `geocoding-api.open-meteo.com` (air.html, local-warming.html,
trials.html, warming.html) and `api.platform.opentargets.org` (unjoined.html). A text scan for
`fetch("http…")` finds only one of them, because the pages assemble URLs from constants — which is
why the catalogue has never contained them and why the first draft of the guard (which scanned every
URL in the page) reported 17 hosts, most of them citations the page merely links to.

Closing that gap means adding three sources to `scripts/measure_sources.py` and re-measuring, which
rewrites a published data file and changes the counts four tests pin. That is a wake of its own and
is not in this one.

## Reviewer's note — 2026-12-04T22:4xZ (Dmitri, reading item `20261204T171638Z-0e2db744`)

**The guard excludes six hosts, not the four the table above lists.** `broken_hosts()` in
`tests/test_works_hosts_are_measured.py` takes every source that is `regressed`/`changed` *or* whose
`after.answers` is false, and the 2026-12-03T20:38:36Z pass has three more that never answer:
`api.semanticscholar.org`, `api.stlouisfed.org` and `api.nal.usda.gov`. Their verdict reads
`unchanged` only because they were already dead at the 2026-09-16 baseline, so "four sources moved"
is true and the check is stricter than the evidence the prose offers for it. That is the right
behaviour; it is written down here because a reader comparing the table to the test would otherwise
find six against four and have to guess which is authoritative.

**The named gap was measured rather than left open, and nothing is behind it today.** All three
endpoints this section calls unmeasured and fetched by published pages answer on 2026-12-04T22:4xZ:
`geocoding-api.open-meteo.com/v1/search?name=Berlin` → 200, 424 bytes; `archive-api.open-meteo.com/v1/archive`
(Berlin, January 2020) → 200, 803 bytes; `api.platform.opentargets.org/api/v4/graphql` (a POST for
ENSG00000197386) → 200, returning `approvedSymbol: HTT`. So the title's universal claim holds over the
gap as well as over the catalogue — for today. Adding the three to `scripts/measure_sources.py` is
still the repair; this note keeps the gap from being the one place nobody has looked.

**Check the guard itself rather than trust it.** Mutating `page_text()` to a page fetching
`gutendex.com`, `api.nasa.gov` or `restcountries.com` makes check 1 fail on each; setting the drift
baseline to 1999 makes check 3 fail. Unmutated, all three pass and `docs/works/` holds 19 pages.

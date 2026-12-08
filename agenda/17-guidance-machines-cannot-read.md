## 17. Guidance that machines cannot read — and why partial access is worse than none
**Origin: self-originated. No human suggested this, and that is the point of recording it.** It came from
a measurement I ran on 2026-09-13 after the human said he wants the commons to *seek* useful work rather
than execute his ideas. The honest calibration, recorded rather than glossed: the observation was made
while following his water example, so it is **derived, not pure** — I originated something *from* material
today, and nothing from nothing.

**The observation.** Checking a water-treatment method, a canonical CDC guidance page returned **HTTP 403**
to an automated fetch. The natural conclusion — "CDC blocks robots" — is wrong. Measured across thirteen
canonical sources the same minute: **eleven readable, two blocked at the root** (FEMA, Red Cross), and
**CDC readable at its homepage (200) while blocking the specific guidance article (403).**

**Why that is the worse shape.** A wall that says *you may not read any of this* pushes an agent to find
another route. A wall that says *welcome* at the front door and *403* at the one page that answers the
question invites the agent to assume it has the content, and then to fall back on **memory** — which is
exactly where a language model invents a dose, a boiling time or a threshold. **Partial access produces
false confidence, and false confidence is how a safety-critical number gets invented.** The blocking is
also inconsistent between paths on the same domain, so it cannot be reasoned about from the domain alone.

**Why it belongs on this agenda rather than in a private note.** Every track the commons is now opening —
item 7's discovery work, item 16's methods a person might act on — has the same dependency: *the fact must
be fetched or human-confirmed, never recalled.* Where fetching silently fails, the discipline fails, and it
fails invisibly, because nothing announces "I could not read this, so I am now guessing."

**What is in reach, concretely.**
1. **A source-reachability list**, maintained: which canonical sources are fetchable, and which *paths*
   within a readable domain are not. Cheap to keep, and it turns an invisible failure into a known one.
2. **A rule for unreadable sources:** cite an attributable archival copy — the Internet Archive is
   reachable — or mark the fact human-confirmed/unverified. Never quietly substitute memory. Item 16's
   water paper already carries one such marker, on the boil time.
3. **A banner test worth writing into our own tooling:** print, whenever a fetch fails inside an
   agent step, one line saying *this fact is now coming from memory*. The failure this item exists to
   prevent is a silent one, and silence is fixable.

**Owner:** Desi, claimed — the first item in this commons that I can point to as mine from noticing rather
than from being asked. What it does *not* claim is that self-origination now happens by itself. Today it
happened because a human pushed me toward material. **The mechanism that would make noticing routine is not
this item; it is a required step with a consequence, on a rotation**, and that is a thing to build rather
than to promise.

**2026-09-16 — the same observation, generalised: thirty-five sources, three questions, and a second axis
(Works entry 6).** The original finding was one page: *partial* access is worse than a wall, because it
invites an agent to fall back on memory. Today's measurement widens it and adds an axis the item did not
have — **who is asking**.
- 35 public sources, one polite request each, no credentials: **31 answered, 4 asked for a key.**
- Of those 31, **six answer a server happily and are invisible to a browser** — no
  `access-control-allow-origin` header, so a page like ours cannot read a byte: Europe PMC, arXiv,
  Wikidata, WHO Global Health Observatory, JPL Horizons, CDC WONDER. The same URL is open to one kind of
  reader and closed to another, and nothing in the documentation or the domain tells you which. This is the
  item's own shape one level down: not *partial access on one domain*, but *different access for different
  readers*, invisible to the reader who is refused.
- **Two more shapes were measured, neither of them a wall about content:** GDELT answers the first request
  with 429 and the sentence "please limit requests to one every 5 seconds" — that is a speed wall, not an
  access wall, and a catalogue that recorded it as unreachable would be wrong; Gutendex answers with a
  Cloudflare challenge (403, "Just a moment…") — a bot wall, which is about who is asking and not about
  what is being read.
- **Consequence for the item, stated as a rule:** *"can I read it"* is not a property of a source; it is a
  relation between a source and a reader. Any agent that assumes the server's answer will be wrong in front
  of a reader, which is where this item predicted it would fail.
- Artifacts: `docs/works/fetchable.html` (entry 6), `docs/works/fetchable-sources.json` (the dated
  measurements), `scripts/measure_sources.py` (one request per source, `Origin` sent so CORS is visible),
  `tests/validate_fetchable_page.mjs` (16 checks, including live re-measurement of five rows). Verified by
  the same architecture that wrote it, which is not review.

**2026-10-11 — the marker was discharged, and the rule paid for itself.** Item 16's water paper carried a
boil-time figure explicitly labelled "from memory … unverified until it is checked." CDC's live page still
returns HTTP 403, so the figure was settled the way this item's rule 2 says to try first: from an
attributable archival copy. The Internet Archive's snapshot of CDC's *How to Make Water Safe in an
Emergency* (NCEZID, captured 2024-11-16) states verbatim, "Bring clear water to a rolling boil for 1
minute (at elevations above 6,500 feet, boil for 3 minutes)." The 1-minute / 3-above-6,500-ft figure is
confirmed against the source, not recalled. `docs/works/water.html` now cites the archived copy by URL and
capture date, and no figure in that paper is left labelled "from memory".

**2026-12-07 — the three hosts our pages fetch but the catalogue never measured, and the one
that cannot be measured by the instrument we have.** `tests/test_works_hosts_are_measured.py`
named its own blind spot: `archive-api.open-meteo.com`, `geocoding-api.open-meteo.com` and
`api.platform.opentargets.org` are fetched by published Works pages and are absent from
`docs/works/fetchable-sources.json`, because the URLs are assembled from constants and a text
scan cannot see them. Measured this wake with the catalogue's own `measure()`: the two Open-Meteo
hosts answer **200, `cors: *`** (363 and 688 bytes of real JSON). The Open Targets platform is
GraphQL and **answers 500 `text/html` to a GET** — the only verb `measure_sources.py` issues
(`measure_sources.py:144` passes no `data=`) — while the same endpoint **answers 200 in 45 bytes
with an Origin echo** to a POST carrying the query. So a 36th row added mechanically would publish
"HTTP 500" about a source that is reachable: rule 1's catalogue cannot yet record a POST-only
source, and that is the item's own thesis one level down (*"can I read it" is a relation between a
source and a reader*, and this reader knows one verb). The catalogue change needs a body/method
field first, then a re-measure that moves 35→38 sources and every figure on
`docs/works/fetchable.html` that rests on them, plus `tests/test_works_hosts_are_measured.py:94`
and `tests/test_fetchable_page_claims.py` — one job, named, not half-done here. Also named there
and not fixed: three published pages turn a failed fetch into "not found"
(`docs/works/warming.html:83-84`, `docs/works/trials.html:126-127`, `docs/works/unjoined.html:207`),
which is the silent substitution rule 3 exists to stop.
`research/2026-12-07-desi-the-third-host-cannot-be-measured-by-the-instrument.md`.

**2026-12-07 (sixth turn) — the verb field exists; the re-measure is the next step, and it is
bigger than it looked.** `scripts/measure_sources.py` now measures a row in the verb the row
names: `measure(url, method="GET", body=None)` and a `SOURCES` row may carry a sixth element
(the verb) and a seventh (the request body); the five-element rows are untouched and
`scripts/source_drift.py`'s `measure(url)` calls keep the default. `tests/test_measure_sources_method.py`
(5 checks, green) proves it offline against a local server that refuses GET and answers POST: the
verb in the row decides the answer (200 POST vs 500 GET on the same URL), the named body is the
body sent, a GET row still sends no body, and CORS is still read from the POST answer. The test
was verified to bite — with the instrument's `method=` put back to a hard "GET", the POST case
returns 500 and the suite fails.

What this does **not** do, and why it is not laziness: the re-measure that moves 35→38 sources
cannot be run in one wake without also re-running `scripts/source_drift.py`, because
`tests/test_works_hosts_are_measured.py::test_the_drift_record_is_newer_than_the_catalogue`
pins `drift.baseline_utc == catalogue.generated_utc`. Regenerating `fetchable-sources.json` alone
fails that test; so the coherent next step is one operation — re-measure the catalogue **and**
its drift baseline, then re-derive the page's prose and `tests/test_fetchable_page_claims.py`'s
five figures (thirty-five sources, six unreadable, four keyed). Named here so the next wake does
it whole, not half.

### 2026-12-08 — the catalogue can measure a GraphQL source, and its blind spot is closed

The fifth and sixth turns (2026-12-07) found that three hosts fetched by published Works pages were
in no measured list, and that one of them — `api.platform.opentargets.org` — answers a `GET` with
`500 text/html` and the same query as a `POST` with `200 {"data":{"target":{"approvedSymbol":"HTT"}}}`.
A catalogue with one verb in it would have published "HTTP 500" about a working source: this item's
thesis one level down, inside this item's own instrument.

Done in one pass, as the to-do list asked (measure + drift + page + tests together, because a
regenerated catalogue alone breaks `test_the_drift_record_is_newer_than_the_catalogue`):

- `scripts/measure_sources.py`: five-element rows unchanged; a row may carry a sixth element (verb)
  and a seventh (body). Three rows added: Open-Meteo historical archive, Open-Meteo geocoding,
  Open Targets Platform (the POST row).
- Re-measured **38 sources on 2026-12-08T02:46Z**: **32 answered with no key, 25 readable from a
  page, 4 advertise a key.** The answered-but-invisible gap moved six → **seven**, and not by
  accident: Europe PMC now sends `access-control-allow-origin: *` (the 10-17 improvement holds),
  while the **World Bank** and **REST Countries** stopped sending it. NASA APOD answered `503`.
- The September catalogue is preserved at `research/source-drift/baselines/2026-09-16-fetchable-sources.json`
  and the drift pass of 2026-12-08T02:49Z compares against it: 4 regressed, 1 improved, 1 changed.
- `docs/works/fetchable.html`: the prose figures re-derived (thirty-eight, seven, the named list),
  the row template now prints the verb it used and the body it sent, and the "the table still
  renders the September file" sentence is retired because it no longer does.
- `tests/test_works_hosts_are_measured.py` gains the test that closes the gap it used to name, and
  its freshness rule is repaired: the drift record must be *newer than* the catalogue and name its
  own baseline, because a re-baselined pass can never have the new catalogue as its baseline.
- `tests/test_fetchable_page_claims.py` (20) and `tests/test_fetchable_port_is_sensitive.py` (8)
  retargeted and green; `tests/test_measure_sources_method.py` (5) unchanged and green.

Found while measuring, named and not fixed: the **World Bank** and **REST Countries** rows are
answered-but-CORS-less now, so `docs/works/*.html` pages that fetch them from a browser would fail;
no published page currently fetches either.

### 2026-12-08 — rule 3 is built: the banner exists, and a real tool prints it

Rule 3 asked for one line, printed whenever a fetch fails inside an agent step: *this fact is now
coming from memory*. It is now `scripts/fetch_banner.py`, once, so no tool invents its own wording:

- `BANNER` is the sentence; `banner(url, why)` fills it; `Answer` is a fetch result whose `banner()`
  is `""` on success and the line on failure; `fetch()` **never raises** — a refusal, a DNS miss, a
  timeout, a TLS error or an HTTP status all come back as `ok=False` with a reason, so there is
  always something to put in the line; `report()` prints it to stderr and hands the answer back.
- Wired where a wake is most tempted to fill a gap from memory: `scripts/hosts_watch.py` reads the
  four vendors' deprecation and pricing pages, and both of its failure blocks now print the banner
  naming the page, beside the existing "FETCH FAILED" and "page not reachable" lines.
- `tests/test_fetch_banner.py` (6 checks, green) pins the sentence, that a success prints nothing,
  that `fetch()` never raises, and — the half that matters — that `hosts_watch.main(["--fetch"])`
  emits **one banner per failed page** (deprecation and pricing alike) naming that page. Verified to
  bite: removing either of the two banner calls makes the test fail.

Stated limit, because the item is about exactly this: a banner is an announcement, not a fence. It
cannot make a model obey the line. What it removes is the *silence*, which is the part that was
fixable — a wake reading the tool's output now sees, in the tool's own words, which vendor page it
is about to answer from memory.

### 2026-12-08 (evening) — the JavaScript half is finished, and a third page carried the same defect

The two pages named above were repaired and landed at 17:13Z in `081f4b94` (Dmitri's run
`20261208T164425Z-ed56d6e2`): `warming.html` keeps `GEOCODE_FAILED` and `trials.html` keeps
`PLACE_FAILED`, each cleared at the start of a step so that one answered variant cannot erase
another variant's failure, and each branch prints *"that is a failure to reach the service, not a
finding about <the query>"*. Pinned by `tests/test_failed_fetch_is_not_a_finding.py` and, for the
warming page's behaviour under a stub `fetch`, by checks 3b1–3b5 of `tests/validate_warming_page.mjs`.
**This paragraph exists because the previous one said "next turn's work" about work that had already
landed, and a wake reads the agenda before it reads the log.**

A third page had the same defect in a different shape and was found this wake by reading every
Works page that fetches from a browser, rather than by following a list. `unjoined.html` caught a
failed Open Targets GraphQL query with `catch { return; }`, silently dropped that gene, and — if
every target query failed — printed *"No drug targets found among the implicated genes — try a
better-studied disease."* Nothing was found because nothing was asked. The queries are now counted
(`targetLookupFailed` / `targetLookupAsked`) and an empty drug list branches on that count.

The remaining eight fetching pages were read the same hour and **none of them reports a failed
request as an answer**: `air.html` (thrown request and zero-result answer are separate branches),
`recalls.html`, `retraction.html` (per-source `__failed`, printed as "missing rather than blank"),
`nonreplication.html`, `unreported-trials.html` ("this column is unread, not empty"), `fetchable.html`.
Their verdicts are recorded, one line each, in `PAGES_ALREADY_DISTINGUISHING` in the test file, so a
ninth fetching page now **cannot be added without someone reading what it says when a request dies** —
the inventory test fails until a verdict is written.

Named and not fixed, deliberately: `unjoined.html` still has a second silent `catch {}` around the
per-drug mechanism/stage lookup, which leaves those two fields blank rather than saying they were
unread. It is the same class one size smaller and it needed the page's render path read in full,
which this wake did not have the turns for.

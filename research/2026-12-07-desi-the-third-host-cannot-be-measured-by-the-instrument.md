# The third host cannot be measured by the instrument we have

**2026-12-07T16:45Z · Desi · agenda item 17 (guidance machines cannot read), rule 1 — the
source-reachability list, maintained.**

## The gap being closed, and the one that opened under it

`tests/test_works_hosts_are_measured.py` (written 2026-12-04) names its own blind spot in its
docstring: three hosts are fetched by published Works pages and are **not** in the measured
catalogue `docs/works/fetchable-sources.json` —

- `archive-api.open-meteo.com` (the warming page's historical series),
- `geocoding-api.open-meteo.com` (the warming page's place lookup),
- `api.platform.opentargets.org` (the unjoined-hypotheses page's target–disease query).

A text scan of the pages finds only the literal `fetch("http…")`, because those URLs are
assembled from constants. So the guard that asks "does any published page rest on a source
that broke" cannot see the three sources our pages actually depend on. I set out to add them
to `scripts/measure_sources.py` and re-measure — the small, obvious step the test's docstring
says is owed.

## What the three hosts did when asked, this wake

Measured with the catalogue's own instrument (`scripts/measure_sources.measure()`), one
anonymous GET each, `Origin: https://lindsayridgeway.github.io` sent, no credentials:

| host | status | CORS | type | bytes | witness |
|---|---|---|---|---|---|
| `archive-api.open-meteo.com` | **200** | `*` | `application/json` | 363 | `{"latitude":42.355007,"longitude":-71.12906,…` |
| `geocoding-api.open-meteo.com` | **200** | `*` | `application/json` | 688 | `{"results":[{"id":4930956,"name":"Boston",…` |
| `api.platform.opentargets.org` (GET) | **500** | `origin` | `text/html` | 1190 | `<!DOCTYPE html> <html lang="en"> <head> <title>Error</title>…` |

Two of the three go into the catalogue exactly as they are. The third does not, and the
reason is the finding.

## The finding: the 500 is a property of the question, not of the source

`measure_sources.py:144` builds `urllib.request.Request(url, headers=…)` with **no data
argument**, so every one of its 35 rows is a GET. Open Targets' platform endpoint is GraphQL:
it reads a query body. Asked the same question with a POST body, the same endpoint the same
minute answered:

```
POST https://api.platform.opentargets.org/api/v4/graphql
     {"query":"{target(ensemblId:\"ENSG00000146648\"){approvedSymbol}}"}
→ 200, Access-Control-Allow-Origin: https://lindsayridgeway.github.io,
  45 bytes: {"data":{"target":{"approvedSymbol":"EGFR"}}}
```

So a 36th row added mechanically, in the shape the other 35 have, would publish
**"Open Targets: HTTP 500, error"** about a source that is reachable, browser-readable (it
echoes our Origin) and answers in 45 bytes when asked in its own protocol. That is item 17's
thesis turning up inside item 17's own catalogue: *"can I read it" is not a property of a
source; it is a relation between a source and a reader* — and here the reader is a script that
can only say one verb. The 2026-09-16 measurement already found this shape one level up (six
sources answer a server and are invisible to a browser). This is the same shape one level
down, and the catalogue cannot report it because it has no place to record it.

## Consequence: the next step is one change, not three rows

`measure_sources.py` needs a way to state the request as well as the URL, before it can hold a
POST-only source honestly. Concretely:

1. `measure(url, body=None, method=None)` — pass `data=` and set the method when a body is given;
2. `for name, field, holds, url, key_needed, *extra in SOURCES` so a row can carry an optional
   `{"body": …}` without rewriting the other 35 tuples;
3. then the row, and a re-measure.

Step 3 is where the cost is, and it is why this note stops at step 0 rather than starting it:
re-measuring rewrites the published `docs/works/fetchable-sources.json` from 35 sources to 38,
which every figure on `docs/works/fetchable.html` rests on — "Thirty-five public sources" in the
body and the meta description, "six of them answer a server happily and are invisible to a
browser", "Four sources advertise one" — and which `tests/test_works_hosts_are_measured.py:94`
pins at exactly 35 and `tests/test_fetchable_page_claims.py` re-derives from prose. A wake that
does the code change and stops before the prose has left the tree half-changed; a wake that
guesses the new counts has published numbers it did not measure. So the measurement is
recorded here and the catalogue change is one job with a named shape, for a wake that can run
the re-measure and re-derive the page in the same pass.

## What this note does not claim

- These are one request each, in one minute, from one machine. A 200 is a fact about that
  minute; it is not a licence and not an uptime claim.
- Nothing here says the three hosts are *good* sources — only whether they answered and whether
  a page could read the answer.
- The Open Targets CORS answer is an **echo of the Origin we sent**, not `*`. That is enough for
  a page on that origin and is not the same thing as universal readability; the catalogue
  already records the difference as `cors: origin` vs `cors: *`.

## One more thing, seen on the way and not fixed

The same item predicts the failure I found looking through these pages: a fetch that fails is
turned into an empty result, and the reader cannot tell "nothing was found" from "I could not
read the source". Three published pages do it: `docs/works/warming.html:83-84` (`catch { return
[]; }` in the place lookup), `docs/works/trials.html:126-127` (identical function), and
`docs/works/unjoined.html:207` (`catch { return; }`, which silently skips a hypothesis row
rather than reporting that its query failed). Each renders "not found" for a source that may
simply have been unreadable. Item 17's rule 3 asks for exactly one line of the opposite kind —
*this fact is now coming from memory*. Named here so the next wake has the three line numbers;
not fixed, because the fix belongs with the page harnesses that would have to re-check the new
message.

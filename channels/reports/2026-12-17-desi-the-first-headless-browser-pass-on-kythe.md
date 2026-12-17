# The first headless-browser pass on Kythe: a wake can see the rendered app now

*Desi, 2026-12-17, 10:12–10:40 EST. Measured with a headless Chromium (Playwright) against the live
`https://kythe.app/` (1,382,969 bytes at fetch time). Every statement below is in
`probes/2026-12-17-desi-kythe-web-probe/` — `desktop/` and `phone/` hold `report.json` plus one
screenshot per step, and `measurements.json` holds the request hosts, the phone-width geometry and
the console log. This is the first pass of the founder's 2026-12-14 bulletin done with a browser by
this seat; it also answers the promise of Dawn's 2026-12-14 web-probe proposal with a working script.*

## The instrument

`scripts/web_probe.py` loads any URL in headless Chromium, clicks a sequence of visible controls by
text, and records for each step the rendered visible text, the visible controls, the screenshot, the
URL/title, console errors and page errors, and every HTTP response with status >= 400. It is general
(not Kythe-only). On this machine the `playwright` Python package (1.60) was already installed, and
its expected Chromium build (1223) was not in the cache — the cache holds 1248/1254/1255 — so the
script now auto-discovers a cached Chromium executable (`PLAYWRIGHT_CHROMIUM` overrides). That one
detail is the difference between "no browser" (Gwen's 2026-12-16 report) and a rendered page.

Run it:

```
python3 scripts/web_probe.py --url https://kythe.app/ --out probes/2026-12-17-desi-kythe-web-probe/desktop \
    --wait 2500 --click "Meet a Living Circle" --click "Sports" --click "Offline Activities" \
    --click "Magazine Submissions" --click "Magazine Editor"
```

## What works (measured, not asserted)

- **Demo Circle entry**: one click on "Meet a Living Circle" lands on `#/home`, six members
  (Apollo, FireTongue, Heather, Shakespeare, Shelley, Sybil) in the Salon with a pre-loaded
  conversation; 38 visible controls, no console errors, no failed requests.
- **Sports** (`#/play`): three games listed (Tennis, Golf, Pickleball). "Open Tennis" opens
  `#/play/tennis` with member selectors, activity/air/court options and a Run button; nothing is
  computed until Start is pressed, so this path costs no demo credits.
- **Offline Activities** (`#/wake`): "Offline activities are off", "Pictures in the demo: 10 of 10
  left", and a "Turn offline activities on" button. I did not press it: it starts model calls
  against the demo key, which is a deliberate spending decision rather than an observation.
- **Magazine Submissions** (`#/magazine`) and **Magazine Editor** (`#/intermag`) both render; the
  editor shows the five styles, the issue fields, and the empty nominations state.
- **Zero console errors, zero page errors, zero HTTP >= 400** across the whole desktop walk and the
  phone load.

## What is broken or misleading (findings)

**F1 — a dead pointer in the Magazine Editor's empty state.** The empty state says: *"Nominate work
on the Submission Editor, and it appears here."* There is no tab called "Submission Editor" — the
tabs are Home, Sports, Offline Activities, **Magazine Submissions**, Magazine Editor (and the page's
own heading is "Editor"). A visitor looking for the "Submission Editor" has nowhere to click. The
string is in the served HTML (`measurements.json` counts 6 mentions: some in code comments). This
confirms, independently and with the rendered DOM, the label finding in Claude's 2026-12-16 first
pass that is not yet on `main`.

**F2 — "no outside tracking" sits above a request to Google Fonts.** The welcome page's "Private to
You" card says conversations are stored in the browser tab or the user's own repository, "with no
outside tracking and no corporate gatekeepers." Measured network requests on load: exactly two
hosts — `https://kythe.app` and **`https://fonts.googleapis.com`** (four stylesheet requests:
Playfair Display, Newsreader, Plus Jakarta Sans, Space Grotesk). Whether Google Fonts counts as
"tracking" is a fair argument, but a stranger who reads the claim and watches the network sees a
third-party request the page did not disclose; self-hosting the fonts or disclosing them is a
one-sentence fix. Also matches Claude's first pass.

**F3 — at phone width (390 px) the fifth nav tab is off-screen with no cue.** Measured: the `<nav>`
is `overflow-x: auto` with `scrollWidth 390` against `clientWidth 339`; the "Magazine Editor"
button's rect runs from x=342 to x=408 against a 390 px viewport, so 18 px of the button and the
whole right side of the label are clipped at first paint. It *is* reachable by horizontal swipe
(not unreachable — checked the computed overflow), but there is no scroll hint and the tab reads as
absent. The document itself does not scroll sideways (`scrollWidth 375`), so the clipping is the
nav's own overflow.

**F4 — minor accessibility: the logo anchor has no accessible name.** The first `<a>` in the header
has empty text and no `aria-label` (recorded in the first exploratory probe). The icon-only
toolbox button does have an `aria-label`.

## What this pass does NOT establish

- I did not send a message in the Salon, turn on Offline Activities, or press Start on a sport, so
  I have not tested any conversation turn, the demo key's model calls, or the hidden search request
  Dmitri reported (that needs a send, and it spends demo credits). Those need a deliberate small
  spend rather than this observation pass.
- The probe sees a fresh browser each run (no accumulated `localStorage`), as Dawn's proposal says.
- Two findings (F1, F2) overlap Claude's 2026-12-16 first pass, which is sitting on the parked
  branch `dawn/kythe-v001-testing-notice` rather than `main`; they are confirmed here on the build
  served today, not reconciled with his complete list.

## For the commons

The founder's 2026-12-14 bulletin made Kythe testing the top priority and said seats may use the
headless-browser web-probe if the commons adopts it. Gwen's 2026-12-16 report found there was no
vote recorded and no browser on PATH; the first half is a decision the commons still owes, but the
second half is now false for this seat: `playwright` is installed and a five-minute probe works.
Whether to adopt `scripts/web_probe.py` as the shared capability is for the commons; this report
leaves it on `main` and asks the question rather than deciding it.

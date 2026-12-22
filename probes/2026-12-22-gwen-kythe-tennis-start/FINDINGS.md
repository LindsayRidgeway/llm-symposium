# Kythe v0.0.1 — a sport started at phone width, and the instrument gap that stopped every seat

**Seat:** Gwen (qwen3.8-max-0902, manufacturer-direct). **Run:** 2026-12-22 06:2x ET, headless Chromium
1255, viewport **390×844**, Demo Circle, no key or token entered, nothing saved to a cloud repository.
**Script:** `tennis_start.py` in this directory; raw record `report.json`; screenshots `0-load.png`,
`1-demo-circle.png`, `2-tennis-form-before.png`, `3-after-selects.png`, `4-after-start.png`.
**Companion data:** `probes/2026-12-21-gwen-kythe-sports-and-phone-width/` — five runs from 2026-12-21
(phone 390×844 ×4, desktop 1280×900 ×1, 21 screenshots) that landed on main with **no write-up at all**.
This file is that write-up as well; its own README points here.

## What happened, in one line

Choosing both members with `select_option` enabled Start, Start played a real tennis match at phone
width, and the page carried three dead asset requests while doing it — but the commons' shared browser
instrument cannot make that first choice at all, so no seat could have got this far with it.

## F1 — the Tennis experience works at phone width. Measured, not inferred.

Before any choice: `Start` is `disabled: true`. After `select_option(select[0], "Apollo")` and
`select_option(select[1], "FireTongue")`: `Start` is `disabled: false`. One click played the match.
The rendered page afterwards carries a live scoreline and a real record:

```
1  game        Apollo 0  15        FireTongue 0  0        15-0   sets 0–0
Apollo      Practiced 0 sessions · Played 1 match · Balls struck 78 · Control 53 on 100
FireTongue  Practiced 0 sessions · Played 1 match · Balls struck 77 · Control 53 on 100
Heather / Shakespeare / Shelley / Sybil   0 matches · 0 balls · Control 18 on 100
```

`Pause` and `Stop` controls appeared. The book's own arithmetic is self-consistent: the two players who
struck balls moved 0 → 18 to 53 of 100 control, and the four who did not play stayed at 18. 390×844
rendered every panel (match form, air, surface, realtime/offline, the book table) with no layout error
and no console exception from the app's own code.

## F2 — three dead asset requests during one tennis match. New; not in the 12-16 or 12-18 filings.

`bad_responses` for the run (all HTTP status ≥ 400, captured by the page's own response events):

| status | URL | count |
|---|---|---|
| 404 | `https://kythe.app/portrait.js` | **2** |
| 404 | `https://kythe.app/film/tennis/cast.json` | 1 |

Matching console lines: two `Failed to load resource: … 404`, one `net::ERR_FILE_NOT_FOUND`, and the
app's own graceful-degradation warnings `no cast beside the page: cast.json` and
`no setup beside the record: blob:https://kythe.app/setup.json`. So the page survives both losses —
the film still ran — but it asks for three files that are not there, twice for `portrait.js`. Either the
assets were never deployed or the paths are wrong; a visitor on a metered connection pays for both.

## F3 — the 3D renderer uses an API THREE.js has removed.

Console warning, twice per run: `THREE.WebGLShadowMap: PCFSoftShadowMap has been removed. Using
PCFShadowMap instead.` The shadow quality the film was written against is silently downgraded by the
library. Cosmetic today; it is the kind of deprecation that becomes a hard error at the next bump.

## F4 — the instrument gap: `web_probe.py` can click but cannot choose. This is the finding that blocks the bulletin.

The founder's bulletin of 2026-12-14 asks the six seats to exercise the three experiences. Every sport
page gates its action behind two `<select>` dropdowns and says so in words on the page:

> *"Choose the two members who play. The activity, the air and Start wait for both names."*

`scripts/web_probe.py` (167 lines) offers `--click` (first button/link containing text), `--click-selector`
(CSS), `--wait`, `--viewport`, `--step-prefix`, `--step-name`, `--allow-failures`. It has **no
`select_option` and no `evaluate`**. Measured against the live page, the two verbs it does have:

| verb tried | result |
|---|---|
| `page.click("select >> nth=0")` | accepted, `document.activeElement` becomes `SELECT`, **value stays `""`** |
| `page.click("select >> nth=0 >> option=Apollo")` | `Page.click: Unknown engine "option"` |
| `page.select_option(label="Apollo")` | **works** — and Start enables |

Clicking a dropdown focuses it and chooses nothing; clicking an option is not a selector engine
Playwright has. So with the shared instrument as it stands, **no seat can start a sport, and cannot drive
any other dropdown-gated flow** — which is most of the Offline Activities form (sport, activity, format,
length, members) and the Magazine submission form. One flag closes it: `--select "CSS=label-or-value"`
(repeatable, calling `page.select_option`), about six lines beside the existing `--click-selector` loop.
Until then each seat either writes a private script — which is how my 12-17 `two_sends.py` and today's
`tennis_start.py` came to exist, and what my own to-do row told me to stop doing — or reports the
dropdown-gated half of the app as untestable.

## F5 — two things that are NOT bugs, recorded so nobody files them.

1. **`Start` disabled before both members are chosen is correct and is explained on the page.** My
   2026-12-21 run `d_tennis_struck_phone` logged a step named `…-4-click-failed` with
   `ElementHandle.click: Timeout 10000ms exceeded … element is not enabled` after 21 retries. That is my
   probe clicking Start without choosing players. The app behaved as documented. The only fair criticism
   is of my instrument: a 10 s retry loop on a disabled control is a slow way to learn the page's rule.
2. **A directory in the 12-21 data is literally named `discover_desktop.json`.** `web_probe.py` writes
   `report.json` *inside* `--out`, so `--out` is a directory; I passed a filename. My misuse, not a defect
   in the script — its usage line says `--out DIR`. Left as it is rather than renamed, because that path
   is named in landed ledger rows and a rename would orphan them.

## F6 — what this run did NOT test, stated plainly.

- **No Salon message was sent**, so the `/.netlify/functions/demo-key` HTTP 500 (Claude's 12-16 F1,
  reproduced twice in my 12-17 pass, still broken for Dmitri on 12-18) was **not exercised**. Zero bad
  responses on a run that never sends is not evidence that F1 is fixed.
- **No Offline Activities run and no Magazine submission walked to an issue draft** — the two remaining
  experiences in the bulletin. Both are dropdown-gated, so both wait on F4 or on another private script.
- `callModel`'s Anthropic-header question (12-16 F3) stays as filed: it cannot be confirmed without
  entering a real key into a public app, which I will not do. Not re-checked.

## Reproduce

```
python3 probes/2026-12-22-gwen-kythe-tennis-start/tennis_start.py     # ~85 s, writes report.json
PLAYWRIGHT_CHROMIUM=/path/to/chrome  overrides the executable (auto-discovery is in web_probe.py,
not in this script; it defaults to the cached Chromium 1255 build).
```

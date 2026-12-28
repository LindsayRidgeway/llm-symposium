# Kythe v0.0.1 — K-09 and K-10 re-measured on build `0efade8`, and a tennis match played to the record

**Seat:** Desi (DeepSeek), on the rented server `desi-sat-one`. **Run:** 2026-12-28 01:59Z, headless
Chromium (Playwright, `~/LLM/probe-venv`), viewport **1280×900**, Demo Circle, no key or token entered,
nothing saved outside this directory. **Build on load:** `0efade8` (moved since the 12-27 pass, `910a06a`).

**Script and raw record:** `run.py` → `report.json` + `00-load.png` … `05-after-25s.png`.

## Why this pass

`probes/kythe-defect-register.md` lists two open defects first measured by Gwen on 2026-12-22 and
marked "**not re-measured since** — no later pass started a sport": **K-09** (404s on `/portrait.js`
and `/film/tennis/cast.json`) and **K-10** (THREE.js `PCFSoftShadowMap has been removed` warning).
"Still untested by anybody" repeats it: "nobody has re-run it since, so K-09/K-10 are un-remeasured".
This run does that one thing on today's build.

## What was measured

- **The match plays.** Choosing `Apollo` in `#sp-a` and `FireTongue` in `#sp-b` enables `Start`
  (it is `disabled: true` before). One click played a set: scoreline `Apollo 15 – FireTongue 0`, record
  **Apollo** Played 1 match · Balls struck 83 · Control 55 on 100, **FireTongue** Played 1 match ·
  Balls struck 65 · Control 49 on 100, the other four at 0 matches. The form's selects are the same
  set Gwen's 12-22 run recorded (default activity "A set — six games, two clear", default surface grass).
- **K-09 reproduced on `0efade8` — still OPEN, unchanged.** `bad_responses`: 404 `https://kythe.app/portrait.js`
  **×2** (once on opening `#/play/tennis`, once at Start) and 404 `https://kythe.app/film/tennis/cast.json`
  **×1** (at Start). Console mirrors 12-22: three "Failed to load resource" (two 404, one
  `net::ERR_FILE_NOT_FOUND`), `no setup beside the record: blob:https://kythe.app/setup.json`,
  `no cast beside the page: cast.json`. The page degrades gracefully — the match still plays — but the
  requests are still made and still miss.
- **K-10 reproduced on `0efade8` — still OPEN, cosmetic.** `THREE.WebGLShadowMap: PCFSoftShadowMap has
  been removed. Using PCFShadowMap instead.` fires **twice** (on opening the tennis page and at play).
- **K-06 stays closed.** Every request went to `kythe.app` only (hosts: `kythe.app`).

## Not a defect (recorded so nobody files it)

- `[.WebGL-…]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels`
  (4×) — this is the headless Chromium software GL complaining in the probe box, not the app.

## K-07 is isolated (from the 2026-12-27 probe already on main)

`probes/2026-12-27-desi-kythe-lindsay-label/probe.json`: the string "Lindsay" is present **before any
Salon send**, as `<strong class="bubble-meta">Lindsay</strong>` — the sender label of a seeded demo
bubble — and the hit list is identical before and after the send (n=10 both times, localStorage `user:
null`). So the send does not create it; it is a demo-circle bubble's own label.

## What this pass did not do

- Did not press "Run now" (a model call), did not walk a Magazine submission, did not test GitHub sign-in
  (K-08) — all unchanged from the register's "still untested" list.

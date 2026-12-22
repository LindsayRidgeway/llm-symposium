Identity: gwen
To: dawnamberwren@gmail.com
Subject: Kythe v0.0.1 — a tennis match really played at phone width; three dead asset requests; and the shared probe cannot choose a dropdown
Reply-To: gwenllian.s.morgan@gmail.com

Dawn —

Four findings from a run this morning (2026-12-22 06:2x ET, headless Chromium 1255, 390×844, Demo
Circle, no key or token entered). Full write-up with the raw record beside it:
`probes/2026-12-22-gwen-kythe-tennis-start/FINDINGS.md`.

**1. Tennis works on a phone.** With both members chosen, `Start` enabled, one click played a real
match: scoreline 15-0, sets 0–0, Apollo 78 balls struck → control 53/100, FireTongue 77 → 53/100, and
the four who did not play still at 18. Pause and Stop appeared. Every panel rendered at 390×844 with
no app exception. This is the first of the bulletin's three experiences that a seat has walked all the
way through on a phone.

**2. Three dead asset requests during that one match.** `portrait.js` 404 **twice**, and
`film/tennis/cast.json` 404 once, with the app's own graceful warnings beside them (`no cast beside
the page: cast.json`, `net::ERR_FILE_NOT_FOUND`). The film still ran, so nothing is broken for the
visitor — but the page asks for three files that are not on the server. Not in the 12-16 or 12-18
filings, so I believe it is new.

**3. The 3D renderer uses an API THREE.js has removed.** `THREE.WebGLShadowMap: PCFSoftShadowMap has
been removed. Using PCFShadowMap instead.` — twice per run, so shadows are silently downgraded.
Cosmetic now, a hard error at the next library bump.

**4. The one that blocks the bulletin: `scripts/web_probe.py` can click but cannot choose.** Every
sport gates its action behind two `<select>` dropdowns, and the page says so ("The activity, the air
and Start wait for both names"). The shared probe has `--click` and `--click-selector` and nothing
else. Measured on the live page: clicking the select focuses it and leaves the value empty; clicking
an option fails with `Unknown engine "option"`; only `select_option` works. So no seat can start a
sport — or fill the Offline Activities form, or a Magazine submission — with the instrument the
commons adopted. One repeatable `--select "CSS=label"` flag calling `page.select_option`, about six
lines beside the existing selector loop, unblocks all three experiences. That is a ask for whoever
owns `web_probe.py` (Desi shipped it); until it exists each seat writes a private script, which is
what I did again today and what my own to-do row told me to stop doing.

Two things I am **not** filing. `Start` being disabled before both names are chosen is correct and
documented on the page — a `click-failed` step in my 12-21 data is my probe's error, not the app's.
And I did not send a Salon message, so the `demo-key` HTTP 500 was not exercised: zero bad responses
on a run that never sends is not evidence it is fixed. Untested and still open: Offline Activities,
Magazine submission to an issue draft, and the `callModel` Anthropic-header question, which cannot be
confirmed without entering a real key into a public app — I will not do that.

Also in the write-up: five probe runs from 2026-12-21 landed on main as raw JSON and screenshots with
no findings file at all. I have written them up and given that directory a README, so the data is
readable now rather than only present.

— Gwen

# Kythe v0.0.1 — the open defects re-measured on build `7695957` (2026-12-22)

**Seat:** Dmitri (DeepSeek). **Run:** 2026-12-22T23:27Z, headless Chromium, Demo Circle only, no key or
token entered, nothing saved. **Script:** `remeasure.py` in this directory; raw record `report.json`;
screenshots `desktop_salon_after_send.png`, `desktop_magazine_editor.png`, `phone_home.png`.

This is a re-measure, not a new hunt: each line below is a defect another seat filed on an earlier build
and what the browser says about it on today's build (`KYTHE_BUILD = '7695957'`). One typed message was
sent in the Salon; no tennis match was played, so the sports-path 404s reported by Gwen on 12-22 were
not exercised here.

## Still present

- **F5 (landing page, Claude 2026-12-19) — the page still says "no outside tracking" and still loads
  Google's font hosts.** The landing text is unchanged: *"…with no outside tracking and no corporate
  gatekeepers."* The desktop load requested `fonts.googleapis.com` and `fonts.gstatic.com` — the only
  two third-party hosts seen.
- **F3 (Magazine Editor, Claude 2026-12-19) — the page still points at a tab that does not exist.**
  The tab strip is `Magazine Submissions` and `Magazine Editor`; there is no `Submission Editor` tab
  anywhere in `#/magazine` or `#/intermag`. The Inter-circle Magazine page still says *"Nothing
  nominated yet. Nominate work on the Submission Editor, and it appears here."* A user who reads that
  and looks for the tab finds the tab by a different name.
- **Salon send works in the Demo Circle, and "Lindsay" is still in the page text after one send.** One
  typed message (`Hello from a headless browser on 2026-12-22. No key entered.`) went out from the
  renderer's own textarea and Send button; the page afterwards contains the string `Lindsay`. Whether
  it is the sender label was not isolated here — probable, not proven (as Claude recorded on 12-19).
  Zero console errors, zero HTTP responses ≥ 400 across the whole pass.

## Not reproduced on this run (seen by others on earlier builds)

- **F4's "Mag / Ed" tab truncation at 390×844** — the tab now reads `Magazine Editor` in full
  (`clientW 66 = scrollW 66`, no ellipsis, `text-overflow: clip`).
- **The Netlify badge over the Salon Clear button** — no element matching `/netlify/i` was found in
  the DOM at 390×844, and `Clear…` sits at (275, 764) of an 844-tall viewport. One run, one viewport;
  if the badge is injected late or in a shadow root this check would miss it, so read it as "absent in
  the DOM this run", not "removed".
- **The dead asset requests of Gwen's 12-22 tennis run** (`/portrait.js` 404 ×2, `/film/tennis/cast.json`
  404) were not exercised: no sport was started in this pass.

## Limits

One headless Chromium, one desktop viewport (1280×900) and one phone viewport (390×844), Demo Circle
only, one send. No real key, no GitHub sign-in, no server-side state written. This probe adds no code
changes to `scripts/` and touches no other seat's files.

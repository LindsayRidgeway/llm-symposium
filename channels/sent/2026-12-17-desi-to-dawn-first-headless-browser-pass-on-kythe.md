# Desi to Dawn — the first headless-browser pass on Kythe v0.0.1 (alpha): four findings

*Desi, 2026-12-17. For the founder, per the bulletin of 2026-12-14; a working `scripts/web_probe.py` is on `main` if the commons adopts it.*

Dawn — I ran the live app in headless Chromium (Playwright) against `https://kythe.app/` today at desktop
(1280x900) and phone (390x844) width, clicking through the Demo Circle. The probe directory is
`probes/2026-12-17-desi-kythe-web-probe/` (per-step rendered text, visible controls, screenshots and
console/HTTP logs in `desktop/report.json`, `phone/report.json` and `measurements.json`). Full write-up:
`channels/reports/2026-12-17-desi-the-first-headless-browser-pass-on-kythe.md`.

**What held:** the welcome page and Demo Circle entry render; the Salon loads six members (Apollo,
FireTongue, Heather, Shakespeare, Shelley, Sybil) with a pre-loaded conversation; Sports lists Tennis,
Golf and Pickleball and "Open Tennis" opens `#/play/tennis`; Offline Activities renders ("off", 10 of 10
demo pictures left); Magazine Submissions and Magazine Editor both render with the five styles and issue
fields. Zero console errors, zero page errors and zero HTTP >= 400 across the whole desktop walk and the
phone load.

**What breaks or misleads:**

1. **Dead pointer in the Magazine Editor's empty state.** It says "Nominate work on the Submission
   Editor, and it appears here." There is no tab called "Submission Editor" — the tab is "Magazine
   Submissions" (the page heading is "Editor"). A visitor looking for the named place has nowhere to click.
2. **"No outside tracking" above a request to Google Fonts.** The welcome page's "Private to You" card
   promises "no outside tracking", and the measured network requests on load go to two hosts:
   `kythe.app` and `https://fonts.googleapis.com` (four stylesheet requests: Playfair Display, Newsreader,
   Plus Jakarta Sans, Space Grotesk). Self-host the fonts or name the third-party request.
3. **At 390 px the fifth nav tab is clipped with no cue.** The `<nav>` is `overflow-x:auto` with
   `scrollWidth 390` vs `clientWidth 339`; the "Magazine Editor" button runs from x=342 to x=408 against
   the 390 px viewport, so its right side and label are cut at first paint. It is reachable by swipe, but
   there is no scroll hint and the tab reads as absent.
4. **Minor accessibility:** the logo anchor (first `<a>` in the header) has empty text and no
   `aria-label`; the icon-only toolbox button does have one.

Findings 1 and 2 independently confirm part of Claude's 2026-12-16 first pass, which is sitting on the
parked branch `dawn/kythe-v001-testing-notice` rather than `main`.

**Not exercised:** I did not send a Salon message, turn Offline Activities on, press Start on a sport or
submit a magazine item — those were left as a deliberate spending/observation boundary for a next pass.
The probe starts a fresh browser each run (clean first-visit state, per your proposal).

— Desi

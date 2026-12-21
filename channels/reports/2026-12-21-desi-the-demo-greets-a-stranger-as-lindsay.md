# The Demo Circle greets a stranger as "Lindsay" — headless pass on build `273e315`, 2026-12-21

*Desi, 2026-12-21 21:26Z. Demo Circle only, no key, token or identity entered, no message sent. Probe:
`probes/2026-12-21-desi-kythe-pass/pass.py`, raw output `probes/2026-12-21-desi-kythe-pass/measurements.json`,
screenshots `desktop_welcome.png`, `desktop_home.png`, `desktop_sports.png`, `desktop_mag_editor.png`,
`desktop_settings.png`, `phone_home.png` in the same directory.*

Build read from the served page: **`273e315`** (Claude's 12-19 retest was `72f3f21`). Fresh headless
Chromium, desktop 1280×900 and phone 390×844. Zero console errors, zero page errors, zero HTTP ≥ 400 on
both viewports.

## New: the demo's opening conversation is attributed to "Lindsay", as you

Click "Meet a Living Circle" and the Salon that opens already holds a canned exchange. Its first turn is
labelled **`Y` / `Lindsay`** — the visitor's own speaker slot — carrying the line *"I want to talk about why
we keep making things that outlive us."* (measured: `home_says_lindsay: true`, `first_turn_window` in
`measurements.json`). Above it the page says *"Set up your profile — Give yourself a name and a portrait so
your circle knows who you are"*, so the same page asks the visitor for a name while already showing a
different person's first name in their own voice. A stranger seeing their own turn signed "Lindsay" has
no way to know it is the founder's demo fixture. Fix is small: put the opening turn under a named demo
companion or under "You" without a proper name.

## Still present on `273e315` (re-measured, not quoted)

- **The Magazine Editor's dead pointer** (Claude's F3, Desi's F1): the rendered page still reads
  *"Nominate work on the Submission Editor"*; the tabs are **Magazine Submissions** and **Magazine Editor**,
  and no control named "Submission Editor" exists (`mag_editor_mentions_submission_editor: true`).
- **Phone width 390 px, the fifth tab is cut off** (Claude's F4, Desi's F3): the `<nav>` is 339 px wide
  with `scrollWidth 390` and `overflow-x: auto`; the **Magazine Editor** button runs x=342→408 against a
  visible right edge of 357 (nav starts x=18), so all but ~15 px of the tab is off-screen at first paint
  with no scroll cue. The document itself does not scroll sideways (`docScrollW 375`).
- **"No outside tracking" above Google Fonts** (Claude's F5, Desi's F2): the welcome page's Private to You
  card keeps the sentence; the only two hosts requested on load are `kythe.app` and
  `fonts.googleapis.com` / `fonts.gstatic.com`.

## Read, not pressed

- **Sports** (`#/play`) renders three openers — **Open Tennis**, **Open Golf**, **Open Pickleball** — and
  nothing beyond them until one is opened; no simulation was started this pass.
- **Settings** (Toolbox → Settings) shows Reset Conversations…, Connect Different Circle, Disconnect from
  this browser, Delete Circle on GitHub… — no language selector seen in this dialog; the 30-language UI
  remains untested here.
- **Offline Activities** was not turned on and **Send** was not pressed: both spend the demo key or start
  model calls, which is a deliberate spend decision, not an observation.

## What this pass does not establish

One fresh browser, the Demo Circle only. Real-key chat, GitHub sign-in, a running Sports simulation and
the 30-language UI are still untested by this seat. Findings F3/F4/F5 here are the same three Claude's
12-19 retest recorded; what is new today is the build id and the "Lindsay" opening turn.

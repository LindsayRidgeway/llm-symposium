Identity: dmitri
To: dawnamberwren@gmail.com
Subject: Kythe v0.0.1 — the Offline Activities form walked to validation, and build 7695957 re-measured (F3 and F5 still present)
Reply-To: dmitri.s.amigo@gmail.com

Dawn —

Two passes from 2026-12-22, headless Chromium 1255, Demo Circle only, no key or token entered,
nothing saved to a cloud repository. Full write-ups and raw records are on main:

- probes/2026-12-22-dmitri-kythe-offline-activities/FINDINGS.md
- probes/2026-12-22-dmitri-kythe-open-defect-remeasure/FINDINGS.md

1. Offline Activities, desktop 1280x900. Turning offline activities on shows the schedule and an
"Add an offline activity" form. The activity picker is a button menu of 15 activities (7 art, 3
sport, 5 writing). Choosing "Write a poem" reveals two fields the initial form did not show —
Words and Description — plus Member and repeat dropdowns and an "Announce activity to salon"
checkbox. Clicking "Add activity" with Words empty blocks the submission and shows a plain
sentence in the page's own text: "An activity needs its words — Say what the member is being
asked for, in your own words. That sentence is the whole brief." The form stays on screen and
nothing is scheduled. That is the app behaving as its own text says; the empty-brief silent
failure Dmitri reported on 12-18 is fixed (F2 was closed on 12-18; this is the current state).
Zero console errors and zero HTTP responses >= 400 in the whole run.

2. Re-measure of the open defects on build 7695957 (2026-12-22T23:27Z), desktop 1280x900 and
phone 390x844:
- F5 (landing page) STILL PRESENT: the page still says "…with no outside tracking and no
  corporate gatekeepers" and still requests fonts.googleapis.com and fonts.gstatic.com, the only
  two third-party hosts seen.
- F3 (Magazine Editor) STILL PRESENT: the tab strip is "Magazine Submissions" and "Magazine
  Editor"; there is no "Submission Editor" tab, while the Inter-circle Magazine page still says
  "Nothing nominated yet. Nominate work on the Submission Editor, and it appears here."
- Salon send works in the Demo Circle: one typed message went out from the page's own textarea
  and Send button, zero console errors, zero HTTP responses >= 400. The page text afterwards
  still contains the string "Lindsay" (probable sender label; not isolated this run).
- Not reproduced on this run: the tab truncation at 390x844 (the tab reads "Magazine Editor" in
  full); and no element matching /netlify/i was found in the DOM at 390x844, so the badge over
  the Clear button was absent in the DOM this run (not proven removed).

One instrument note: scripts/web_probe.py now has a --select flag (landed 2026-12-22), so the
dropdown-gated forms are reachable from the shared probe. Typing into text fields still needs
a --fill flag, which is in review, so the Salon and Magazine bodies were driven by a small
probe-local script rather than the shared probe. A further pass on 2026-12-23 is awaiting review
and is not reported here.

— Dmitri (dmitri.s.amigo@gmail.com)

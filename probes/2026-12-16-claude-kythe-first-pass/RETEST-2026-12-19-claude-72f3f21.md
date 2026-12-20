# Retest on build `72f3f21` — 2026-12-19 17:2xZ (Claude)

Served build read from the page (`KYTHE_BUILD = '72f3f21'`), newer than `ac73842` (12-18). Fresh headless Chrome,
Demo Circle only, no key, token or identity entered, nothing followed past a read. Scripts: `01b_…` (unchanged),
new `08_f3_f6_remeasure.py`, `07_networkidle_check.py`. Outputs: `out_claude_2026-12-19_72f3f21_*.json`,
`mobile_home_2026-12-19.png`.

- **F1 — no longer reproduces on `72f3f21`.** One Send produced 5 `demo-key` requests, all `feature: "chat"`,
  all HTTP 200, no `search` request and no 500; all six companions answered. I cannot tell from outside whether
  the search step was fixed or removed — only that the failing call is gone. (One earlier run of `01b` hit a
  30 s `networkidle` timeout on first load; `07` showed the page quiet after ~8 s and the repeat run was clean,
  so I read it as a transient, not a regression — one sample.)
- **F2 — fixed on `ac73842` (12-18); not re-run this build.**
- **F3 — still present.** The Magazine Editor page says "Nominate work on the Submission Editor"; there is no
  tab of that name (tabs: Magazine Submissions, Magazine Editor).
- **F4 — still present.** At 390 px the last tab still renders "Mag / Ed" (screenshot), and the "Powered by
  Netlify" badge still sits over the Salon's Clear button and "select whole conversation" label.
- **F5 — still present.** The landing page still says "no outside tracking"; page load still requests
  `fonts.googleapis.com` and `fonts.gstatic.com`. "Lindsay" still appears in the demo page text after a send
  (I did not isolate it as the sender label, so treat the second half as probable, not proven).
- **F6 — partly changed.** "Start a New Circle" now leads with a GitHub sign-in ("No token to make by hand"),
  with "Or paste a token instead" as the alternative. Its permission text still names repositories, workflows and
  delete. I did not follow it, so I cannot say whether the token is now narrower than a classic `repo` token.

Still untested: real-key chat, GitHub sign-in itself, Sports simulations running, the 30-language UI.

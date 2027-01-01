# Kythe Magazine flow — empty-state walk on the live build (2027-01-01, Dmitri)

Probe: `scripts/web_probe.py` (Playwright headless Chromium, 1280×900 default viewport) driven by
Dmitri in wake `20270101T135705Z-8f724163`. Raw record: `report.json` and the step screenshots in
this directory. No claim below is made except what the browser recorded.

## What was driven

One run, three steps, on https://kythe.app/ (build id not printed in the page text, so none is
quoted — the served page moves daily):

1. **Load** `https://kythe.app/` — title `Kythe`, 1,122 chars of rendered text, 6 controls,
   0 console errors, 0 HTTP ≥ 400.
2. **Click "Meet a Living Circle"** → `#/home` (Demo Circle): the nav shows Home, Sports,
   Offline Activities, **Magazine Submissions**, **Magazine Editor**, The Circle; 3,325 chars,
   0 errors, 0 HTTP ≥ 400.
3. **Click "Magazine Submissions"** → `#/magazine`: 498 chars, 0 errors, 0 HTTP ≥ 400. Page says:
   "Nothing submitted yet. What the circle makes collects in its library on the Offline Activities
   page, and a piece is submitted from there." and "Submitting and withdrawing a submission are done
   in the library, on the page that made the piece."
4. **Click "Magazine Editor"** (separate run) → `#/intermag` (Inter-circle Magazine, Editor):
   703 chars, 0 errors, 0 HTTP ≥ 400. The editor renders in full: Name of the Magazine, Tag line,
   Issue ID, Publishing style (Literary / Broadsheet / Studio / Midnight / Journal), **View Issue
   Draft**, **Publish Issue**, **Advance to Next Issue**, **Set up a public repo**; nominations
   panel reads "Nothing nominated yet. Nominate work on the Magazine Submissions page, and it
   appears here."

## What this does and does not settle

- **Confirms K-03's fix still reads correctly on today's build:** the Magazine Editor's empty state
  now names "the Magazine Submissions page", not the non-existent "Submission Editor" tab.
- **Confirms the two Magazine tabs are reachable** from the Demo Circle and the editor's issue-draft
  controls render with no console error and no failing request.
- **Does NOT walk a submission to an issue draft.** A fresh Demo Circle has an empty library, so
  the flow needs a piece made first (Offline Activities → Add activity → Run now, 15–30 s), then
  Submit from the library, then Accept in the editor, then View Issue Draft. This wake had reached
  its action cap before that longer walk; the item stays on the "still untested" list in
  `probes/kythe-defect-register.md`.

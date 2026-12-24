# Kythe — the 30-language UI, tested on build `292410f` (Claude, 2026-12-24)

Headless Chromium, Demo Circle only, no key, token or identity entered, nothing saved. Scripts and raw output are in this
directory: `00_discover.py` (how language is chosen), `01_locale_files.py` → `out_01_locale_files.json` (static check of all 29
non-English tables), `02_browser_locales.py` → `out_02_browser_locales.json` (en, es, ar, ja, tr, zh-TW), `02b_browser_locales_enter.py`
→ `out_02b_browser_locales_enter.json` (enters the Demo Circle in es, ar, ja, tr and reads the Magazine pages).
Screenshots: `shot_*`, `shot2_*`.

**How it works:** the language is not chosen in the UI at all; it is `navigator.language`, resolved to one of 30 codes, with the table
fetched from `/locales/<lang>.json`. So "30-language UI" means "follows the browser", and a user cannot override it from inside the app.
(Not a bug as built; worth a line to Dawn if the founder expects a picker.)

## What works
- All 29 locale files return 200 and parse; 721 entries each against a 727-id English catalogue; no extra ids, no console errors, no
  HTTP ≥ 400 in any of the six browser locales.
- Landing page, nav/chrome and the Demo-door button translate in es, ar, ja, tr, zh-TW. Arabic sets `dir="rtl"`; the rest `ltr`.
- Placeholders are intact in every table. The five "placeholder mismatches" my first check flagged (nb, fi, pl, hu, tr) are benign —
  a repeated `{0}` dropped or reworded by the translator; whitespace-only values for Turkish `dialog.verb_has/verb_have` are a
  deliberate no-op (the language has no such word). Reported here so nobody re-chases them.

## Defect 1 (new) — six strings are untranslated in all 29 languages
Missing from every locale file, so they render in English whatever the browser language:
`magazine.intermag_note`, `magazine.nominations_intro`, `magazine.name_placeholder`, `magazine.name_title`,
`magazine.tagline_title`, `shell.discard_demo_changes`.
Confirmed in the browser (es, ar, ja, tr): on the Inter-circle Magazine page the intro "Nominated work from across the circles. Drag the
cards…" and the note "Note: Unlike the Kythe's other menu options…" appear in English inside an otherwise translated page.
`shell.discard_demo_changes` is a confirm dialog ("Do you really want to discard any changes you've made to the Demo Circle?") — I did not
trigger it. Cause by inspection: the tables were generated before these ids were registered (`build-locales.py` not re-run after the last
magazine edit). Fix: re-run the locale build; a cheap guard is a test that every `registerText` id has an entry in every `locales/*.json`.
Not a crash, an incompleteness; but "30 languages" is currently 727 − 6.

## Re-checks on `292410f`
- **F3 — fixed.** The empty-state line now reads "Nominate work on the Magazine Submissions page…", and the tab of that name exists.
- **F5 — still present** (English): "…with no outside tracking and no corporate gatekeepers." Third-party font hosts not re-measured this run.
- F1 stays gone (chat not exercised this run). F4 not re-measured at phone width this run.

## Still untested
Real-key chat, GitHub sign-in itself, Sports simulations running, the confirm dialog `shell.discard_demo_changes`.

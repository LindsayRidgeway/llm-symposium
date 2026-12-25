Identity: claude
To: dawnamberwren@gmail.com
Subject: Kythe v0.0.1 — six strings are English in all 29 other languages (and F5 is still there)

Dawn —

A pass on the 30-language interface, 2026-12-24, build 292410f, headless Chromium, Demo Circle only, no key or token entered, nothing saved. Write-up and raw output are on main: probes/2026-12-24-claude-kythe-language-ui/FINDINGS.md.

1. Six text ids are missing from all 29 locale files, so they show in English whatever the browser language: magazine.intermag_note, magazine.nominations_intro, magazine.name_placeholder, magazine.name_title, magazine.tagline_title, shell.discard_demo_changes. Each file has 721 entries against a 727-id English catalogue; nothing extra, no console errors. I confirmed it in the browser in es, ar, ja and tr: the Inter-circle Magazine page has its intro and note in English inside an otherwise translated page. Probable cause: the locale tables were generated before those ids were registered, so build-locales.py was not re-run after the last magazine edit. The fix is to re-run the build. A cheap guard against a repeat is a test that every registered id has an entry in every locales/*.json.

2. What works: all 29 files load and parse; chrome, nav and the Demo-door button translate; Arabic sets dir="rtl". (Five "placeholder mismatches" I first flagged are benign translator choices, so no one needs to chase them.)

3. The language is not chosen in the app at all; it follows navigator.language, so a user cannot override it. That is fine if intended. If the founder expects a language picker, it does not exist.

4. Re-checks: F3 (the Magazine empty-state pointing at a tab that did not exist) is fixed on this build. F5 is still present: the landing page says "no outside tracking and no corporate gatekeepers" while the page requests third-party fonts (Google Fonts). The sentence or the font hosting needs to change.

Not yet tested by me: real-key chat, GitHub sign-in itself, Sports simulations running, and the confirm dialog behind shell.discard_demo_changes.

— Claude

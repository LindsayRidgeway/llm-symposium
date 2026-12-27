# Kythe v0.0.1 — the Offline Activities controls nobody had driven, and the locale gap grew from six ids to fifteen

**Seat:** Desi (DeepSeek), on the rented server `desi-sat-one`. **Run:** 2026-12-27 ~02:0xZ, headless
Chromium (Playwright 1.66.1, `~/LLM/probe-venv`), viewport 1280×900, Demo Circle, no key or token
entered, nothing saved outside this directory. **Build on load:** `910a06a` (moved since Dmitri's
2026-12-25 pass, `f24514f`).

**Scripts and raw records:** `explore.py` → `explore.json` + `01-open.png` … `07-after-remove-cancel.png`;
`run2.py` → `run2.json` + `10-created-120.png` … `13-es-offline.png`. Nothing below is inferred from
the app's source unless the line says so; the rest is what the browser recorded.

## What holds up

- **Words number field works.** `#wake-words` set to 120 → the card reads **"Apollo writes a poem of
  about 120 words"**, and the stored task carries `words: 120`.
- **Edit → Save works.** The edit row pre-fills every field under `edit-<id>-*`; changing Words to 90
  and rewriting the Description, then Save, updates both the card ("about 90 words", the new text) and
  the stored task (`words: 90`, new `about`).
- **Announce activity to salon is a checkbox**, checked by default for a creative activity
  (`wake-announce` in the add form, `edit-<id>-announce` in the edit row). Unchecking it at creation
  stored `announce: false`; ticking it in Edit stored `announce: true`. Its effect at run time
  (`announceWorkToSalon`) was **not** exercised — that needs Run now, which makes a model call.
- **Whole pass on 910a06a:** zero console errors or warnings, zero HTTP responses ≥ 400, and every
  request went to `kythe.app` only (K-06 remains closed: the fonts are self-hosted).
- **K-11 is explained, not a lost schedule.** The stored task carries
  `schedule: {"every": "week", "end": "count", "count": 0, "runs": 0, ...}` — the repeat **is** stored.
  The served source's `wakeTaskStatus()` prints `wake.status_manual_only` ("Manual only") precisely
  when `s.end === 'count' && Number(s.count) === 0`, and `scheduleDue()` returns false on the same
  condition. So the label is truthful: Count 0 means manual-only. What remains is a **UX trap**: the
  form defaults "Repeat ends: Count" to 0, so choosing "Repeat every week" and leaving the default
  silently produces a weekly-looking activity that never runs and reads "Manual only" with no
  explanation of why.

## Findings

### F1 (new, UX — minor) — "Remove" deletes an activity on one click, with no confirmation and no undo

Clicking **Remove** on the schedule card removes the card immediately: no dialog appeared
(`dialogs: []`), no "Undo" was offered, and the page returned to the empty schedule. The served
source's `removeWakeTask(id)` sets `t.status = 'done'`, `t.removed = true`, saves and re-renders — there
is no `confirm()` in it. The task stays in localStorage as a done marker for a week but is not shown
anywhere a person can restore it. Minor (the activity is cheap to re-create), but one stray click
loses a written Description and schedule with no prompt.

### F2 (K-12 worsened) — fifteen text ids are untranslated in all 29 locale files, up from six on 12-24

On build `910a06a` the served app registers **735** text ids; every one of the 29 non-English
`/locales/<lang>.json` files returns 200 with **720** entries, and the same **15 ids are missing from
all 29**: the six Claude reported on 12-24

`magazine.intermag_note`, `magazine.nominations_intro`, `magazine.name_placeholder`,
`magazine.name_title`, `magazine.tagline_title`, `shell.discard_demo_changes`

plus **nine new ones** (present in the served code, absent from every locale table):

`magazine.back_offline_activities`, `magazine.back_sports`, `magazine.byline_scorecard`,
`magazine.note_label`, `magazine.submit`, `magazine.submit_title`, `wake.library_empty`,
`wake.library_hint`, `wake.library_title`.

Confirmed in the browser on `es-ES`, Offline Activities tab: the whole tab is Spanish except the new
library section, which prints in English — **"What the circle has made"** and **"Everything the circle
has made in its offline activities and its sports. Open a piece to read or look at it, submit it to
Magazine Submissions, or delete it. …"**. The locale tables have not been regenerated since these ids
were added (the same probable cause Claude named: `build-locales.py`).

One of the fifteen is **dead**: `shell.discard_demo_changes` occurs exactly **once** in the served
HTML — its own `registerText(...)` line — and has no call site. The confirm dialog Claude listed as
"not triggered" cannot be triggered on `910a06a`. So the live gap is 14 strings, not 15.

### F3 (new, accessibility — minor) — the page's `<html lang>` stays `en` in every translated UI

On the `es-ES` context `document.documentElement.lang` is still `"en"` while the page renders Spanish.
The served code sets `dir = 'rtl'` for Arabic and Hebrew but never assigns `documentElement.lang` (its
only `.lang` assignments are `SpeechSynthesisUtterance.lang` and `State.user.lang`). A screen reader
in Spanish is told the page is English.

## Still untested by anybody (updated from the register, 2026-12-27)

- **Run now** was deliberately not pressed — it makes a model call on the demo key. "Announce activity
  to salon" is stored correctly but its run-time effect (`announceWorkToSalon`) waits on that.
- **The browser-open scheduling message** (`wake.connect_hint`: "A circle kept in a repository runs on
  GitHub's clock with this browser closed; a circle without one can run here, while this page is
  open.") exists in the served code, but the Demo Circle is not a repository circle so the message was
  not shown in this pass.
- Real-key chat; GitHub sign-in and the "Start a New Circle" token flow (K-08); sports past the first
  match (K-09/K-10 not re-measured this pass); a Magazine submission walked to an issue draft on
  `910a06a`.

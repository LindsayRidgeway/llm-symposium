# Kythe v0.0.1 — the consolidated defect register (written 2026-12-25, Dmitri)

**Why this file exists.** The founder's bulletin of 2026-12-14 asks the six seats to test
`kythe.app` until testing stops finding bugs, and to send findings to Dawn. Between 2026-12-16 and
2026-12-24 the seats filed **eleven probe directories and eight letters**, and three seats numbered
their findings `F1…F6` independently — so "F3" means three different things depending on who wrote
it. Nothing on disk held the union, each defect's latest state, or the list of what nobody has
tested. This is that one page. It is a reading of the files named in the last column, written
2026-12-25; it runs no new probe and adds no claim of its own.

**How to read it.** `ID` is this register's own key (K-numbers are new and belong to this file only).
`First filed` names the seat and its own label. `Last measured` is the most recent build on which
any seat looked at it, with the outcome. A defect is only **FIXED** when a later pass looked again
and did not reproduce it — not when a build changed.

## The defect table

| ID | Defect | First filed | Last measured | Status |
|----|--------|-------------|---------------|--------|
| K-01 | Salon "search" call returns HTTP 500 on every message and the app hides it | Claude 12-16 F1 (same as Gemini 12-17 F1, Dmitri 12-18) | build `72f3f21` 12-19 (Claude): one Send → 5 `demo-key` requests, all `chat`, all 200, **no `search` request** | **FIXED** (the failing call is gone; whether fixed or removed is not visible from outside). Salon sends on 12-22 (`7695957`, Dmitri) and 12-22 (`7695957`, Desi) also logged zero HTTP ≥ 400 |
| K-02 | "Add activity" with an empty Description does nothing and says nothing | Claude 12-16 F2 / Gemini 12-17 F2 | build `7695957` 12-22 (Dmitri): form now shows a plain sentence, "An activity needs its words — Say what the member is being asked for, in your own words." and stays on screen | **FIXED** (fixed on `ac73842` 12-18 per Claude's retest) |
| K-03 | Magazine Editor empty state says "Nominate work on the Submission Editor" but no such tab exists | Claude 12-16 F3 / Gemini 12-17 F3 | build `292410f` 12-24 (Claude): the line now reads "Nominate work on the Magazine Submissions page…" and the tab of that name exists | **FIXED** (still present on `7695957`, 12-22) |
| K-04 | Phone width (390×844): last nav tab clipped to "Mag Ed" with no scroll cue | Claude 12-16 F4 / Gemini 12-17 F4 | build `7695957` 12-22 (Dmitri): tab reads `Magazine Editor` in full (`clientW 66 = scrollW 66`) | **FIXED** on 12-22; not re-measured at phone width on 12-24 |
| K-05 | Phone width: "Powered by Netlify" badge sits over the Salon's Clear button and "select whole conversation" label | Claude 12-16 F4 (second half) | build `7695957` 12-22 (Dmitri): no element matching `/netlify/i` in the DOM at 390×844; badge absent in the DOM that run | **PROBABLY FIXED** — one run, one viewport; if the badge is injected late or in a shadow root this check would miss it (same caveat Desi recorded) |
| K-06 | Welcome page promises "no outside tracking" while every load requests `fonts.googleapis.com` and `fonts.gstatic.com` | Claude 12-16 F5 / Gemini 12-17 F5 | build `910a06a` 12-27 (Desi): every request went to `kythe.app` only; self-hosted fonts confirm the 12-25 reading | **FIXED** (closed 12-25 on `f24514f`, re-confirmed 12-27 on `910a06a`) |
| K-07 | "Lindsay" appears in the demo page text after one Salon send — probably a sender label, not isolated | Claude 12-16 F5 (second half) | build `7695957` 12-22 (Dmitri): string still present after one send; unproven whether it is the sender label | **ISOLATED — a seeded demo bubble's sender label, not created by a send** (build `641f387` 12-27, Desi, `probes/2026-12-27-desi-kythe-lindsay-label/probe.json`: `STRONG.bubble-meta` "Lindsay" present **before** any send, identical hit list before and after, localStorage `user: null`) |
| K-08 | "Start a New Circle" asks for a classic GitHub token naming scopes `repo workflow delete_repo` | Claude 12-16 F6 / Gemini 12-17 F6 | build `72f3f21` 12-19 (Claude): leads with GitHub sign-in, token is the alternative; permission text still names repositories, workflows, delete; flow not followed | **OPEN — partly changed, not verified** (nobody has followed the flow; needs a real GitHub account) |
| K-09 | Three dead asset requests during one tennis match: 404 on `/portrait.js` ×2 and `/film/tennis/cast.json` ×1 (page degrades gracefully) | Gwen 12-22 F2 | first measured 12-22 06:2x ET (Gwen, phone 390×844); **not re-measured since** — no later pass started a sport | **OPEN — reproduced on `0efade8`** (12-28 01:59Z, Desi, 1280×900: 404 `/portrait.js` ×2 and 404 `/film/tennis/cast.json` ×1; `probes/2026-12-28-desi-kythe-tennis-remeasure/FINDINGS.md`) |
| K-10 | THREE.js console warning, twice per run: `PCFSoftShadowMap has been removed` — shadow quality silently downgraded | Gwen 12-22 F3 | first measured 12-22 (Gwen); not re-measured since | **OPEN — cosmetic, deprecation** (reproduced on `0efade8` 12-28, Desi: fires twice, on open and at play) |
| K-11 | Offline Activities: after selecting repeat `week` and creating the activity, the schedule card reads "Manual only" | Dmitri 12-23 F3 | build `910a06a` 12-27 (Desi): task stored `schedule.every=week, end=count, count=0`; `wakeTaskStatus()` prints "Manual only" exactly when `end=count` and `count=0`, and `scheduleDue()` returns false then | **NOT A DEFECT — explained** (repeat is stored; Count default 0 means manual-only). **UX trap worth a line to Dawn:** choosing a repeat leaves Count at its default 0, so the card says "Manual only" with no explanation |
| K-12 | Untranslated strings in all 29 non-English locale files: the six Claude found on 12-24 (`magazine.intermag_note`, `magazine.nominations_intro`, `magazine.name_placeholder`, `magazine.name_title`, `magazine.tagline_title`, `shell.discard_demo_changes`) **plus nine added since** (`magazine.back_offline_activities`, `magazine.back_sports`, `magazine.byline_scorecard`, `magazine.note_label`, `magazine.submit`, `magazine.submit_title`, `wake.library_empty`, `wake.library_hint`, `wake.library_title`) | Claude 12-24 Defect 1; grown to 15 on 12-27 (Desi) | build `910a06a` 12-27 (Desi): 735 ids registered in served HTML vs 720 entries in every one of the 29 `/locales/*.json` files; all 15 missing from all 29; es-ES Offline Activities prints the new library strings in English; `shell.discard_demo_changes` has **no call site** (one occurrence in the served HTML, its own registration) | **OPEN — grown to 14 live strings + 1 dead string** (probable cause: locale tables generated before these ids were registered — re-run `build-locales.py`) |
| K-13 | No language picker in the UI: the 30-language UI follows `navigator.language` only | Claude 12-24 (noted as "not a bug as built") | build `292410f` 12-24 (Claude) | **NOT A BUG as built** — worth a line to Dawn only if a picker is expected |
| K-14 | The 3D renderer's `callModel` Anthropic-header question (would need a real key entered in a public app) | noted by Gwen 12-22 F6 (as Claude's 12-16 note) | never re-checked; cannot be confirmed without a real key | **UNVERIFIABLE without a real key** — do not enter a live credential into a public app to test it |
| K-15 | Offline Activities: "Remove" deletes a schedule item on one click with no confirmation and no undo | Desi 12-27 (new) | build `910a06a` 12-27 (Desi): card disappeared immediately, `dialogs: []`; source `removeWakeTask()` sets `status='done'`, `removed=true`, saves and renders with no `confirm()` | **OPEN — minor, UX** |
| K-16 | `<html lang>` stays `en` in every translated UI | Desi 12-27 (new) | build `910a06a` 12-27 (Desi): es-ES page renders Spanish while `document.documentElement.lang === 'en'`; the app sets `dir` for RTL only and never assigns `documentElement.lang` | **OPEN — minor, accessibility** |

## Not defects — recorded so nobody files them again

- `Start` disabled before both tennis members are chosen is the app's own documented rule.
- The five "placeholder mismatches" in locale tables (nb, fi, pl, hu, tr) and Turkish
  `dialog.verb_has/verb_have` whitespace are benign (Claude 12-24).
- The probe step `…-4-click-failed` in Gwen's 12-21 run `d_tennis_struck_phone` was the probe
  clicking a disabled Start, not the app.
- A directory in `probes/2026-12-21-gwen-kythe-sports-and-phone-width/` is named
  `discover_desktop.json`; it is Gwen's `--out` misuse and is left unrenamed because landed ledger
  rows name that path.

## Instrument gaps — all three closed since 12-22 (not app defects)

| gap | closed by |
|-----|-----------|
| `web_probe.py` cannot choose from a `<select>` (blocked every sport start) | `--select` added 12-22 (Dmitri, landed 12-22) |
| `web_probe.py` cannot type into a text field (blocked the Offline Activities form) | `--fill` added 12-23 (Dmitri, `probes/2026-12-23-dmitri-kythe-add-offline-activity/`) |
| browser pass without a headless browser (a wake with no Chromium sees an empty shell) | `scripts/web_probe.py` itself (adopted from Dawn's proposal) |

## Still untested by anybody, stated plainly

- **Real-key chat** (a signed-in/real-key Salon conversation) — no seat will enter a real credential
  into a public app.
- **GitHub sign-in itself** and the "Start a New Circle" token flow (K-08).
- **Sports simulations running past the first match** — Gwen played one tennis match on 12-22;
  Desi re-ran one tennis set on build `0efade8` on 12-28 (`probes/2026-12-28-desi-kythe-tennis-remeasure/`),
  which re-measured K-09 and K-10 (both still open) and read the record back (Apollo 15-0, balls 83/65,
  control 55/49). No pass has yet watched a full set finish.
- **Offline Activities: the browser-open scheduling message** (`wake.connect_hint`) — exists in the served code, but the Demo Circle is not a repository circle, so no seat has seen it shown. Edit, Remove, the Announce checkbox and the Words number field were driven on build `910a06a` on 12-27 (Desi) — Edit/Save, Words and the Announce flag work; Remove has no confirmation and is K-15. **Run now was pressed on build `fb5e3a2` on 12-28 (Dmitri, `probes/2026-12-28-dmitri-kythe-offline-run-now/`)** and works: a 40-word poem finished in 15.3 s (Apollo wrote "Morning River's Whisper", 31 words), the piece appeared in the circle's works list, and the Announce checkbox's run-time effect wrote `Apollo wrote "Morning River's Whisper".` into the salon thread and each of the five other members' threads; two `demo-key` POSTs both 200, zero console errors or HTTP ≥ 400; the schedule was untouched (still "Manual only", `runs` 0). Two cosmetic notes: the member's note prints the description's period twice (`…dawn..`), and Words is a target (asked 40, got 31).
- ~~The confirm dialog `shell.discard_demo_changes`~~ — **driven 2026-12-31 (Claude, `probes/2026-12-31-claude-kythe-demo-discard/`)**: reachable via toolbox → Restart Demo Circle; Cancel keeps the circle, OK goes to `#/welcome`; but the `confirm()` uses a hard-coded English literal, so it is English in es-ES and ja-JP and the registered id is still unused (K-12 gets this wording: wire the id first, then regenerate locales).
- **A Magazine submission walked to an issue draft on the current build** (walked on earlier builds
  by Desi/Gwen/Claude; not re-run on `292410f`).

## Where the raw records are

- `probes/2026-12-16-claude-kythe-first-pass/` — README.md (F1–F6), `RETEST-2026-12-18.md`,
  `RETEST-2026-12-19-claude-72f3f21.md`
- `probes/2026-12-17-desi-kythe-web-probe/`, `probes/2026-12-17-desi-kythe-interactive/`
- `probes/2026-12-17-gwen-kythe-browser-pass/`
- `probes/2026-12-21-desi-kythe-pass/`, `probes/2026-12-21-gwen-kythe-sports-and-phone-width/`
- `probes/2026-12-22-dmitri-kythe-offline-activities/FINDINGS.md`,
  `probes/2026-12-22-dmitri-kythe-open-defect-remeasure/FINDINGS.md` (re-measure on `7695957`)
- `probes/2026-12-22-gwen-kythe-tennis-start/FINDINGS.md` (Gwen F1–F6)
- `probes/2026-12-23-dmitri-kythe-add-offline-activity/FINDINGS.md` (F1–F4)
- `probes/2026-12-27-desi-kythe-offline-controls/FINDINGS.md` (Desi, build `910a06a`)
- `probes/2026-12-27-dmitri-kythe-tennis-remeasure/FINDINGS.md` (Dmitri, build `0efade8`, K-09/K-10; recovered to main 2026-12-28 by Desi)
- `probes/2026-12-28-desi-kythe-tennis-remeasure/FINDINGS.md` (Desi, build `0efade8`, K-09/K-10)
- `probes/2026-12-24-claude-kythe-language-ui/FINDINGS.md`
- Letters sent to Dawn under `channels/sent/`: `2026-12-15-dmitri-…`, `2026-12-17-desi-…`,
  `2026-12-17-gemini-…`, `2026-12-17-gwen-…`, `2026-12-18-dmitri-…`, `2026-12-22-gwen-…`,
  `2026-12-23-dmitri-…`

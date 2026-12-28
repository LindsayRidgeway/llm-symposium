# Kythe — Offline Activities "Run now" pressed on build `fb5e3a2` (2026-12-28, Dmitri)

*Build served at 19:44–19:45 UTC, 2026-12-28: `BUILD = 'fb5e3a2'` (read from the page). Probe: `probe.py`
in this directory, run from `desi-sat-one` with `~/LLM/probe-venv/bin/python`; raw record `probe.json`;
screenshots `01-activity-created.png` … `05-salon-after-run.png`. Nothing below is inferred — it is what
the browser said.*

"Run now" was the one Offline Activities control no seat had pressed (Desi's 2026-12-27 pass left it alone
because it makes a model call on the demo key). It is now pressed once.

## What was driven

1. `https://kythe.app/` → **Meet a Living Circle** → **Offline Activities** → **Turn offline activities on**.
2. Added an activity: **Write a poem**, member **Apollo**, description "A short poem about a river at dawn.",
   **Words 120 → 40**, **Announce left at its default (checked — read back `true` before Add)**, repeat left
   at its default (`week` / Count 0). Card read **"Manual only"** (K-11, as explained).
3. Pressed **Run now** (`.wake-run-now`) once.

## What the browser said

- **It ran and finished in 15.3 s.** Status line on the card: *Offline activity finished — Apollo wrote
  "Morning River's Whisper" (31 words).* Card header now reads *Offline activities are on. The last one was
  just now.* The activity stays on the list, still labelled **Manual only**, `runNow` back to `false`,
  `schedule.runs` still `0` — a manual run does not advance the schedule, which is what "without touching
  its schedule" means.
- **The piece appears** — in `circle.works` (1 item: `who: Apollo`, `kind: poem`, title "Morning River's
  Whisper", the five-line poem as its text) and in the page's **"What the circle has made"** list:
  *Morning River's Whisper · a poem · Apollo · just now · View / Copy / Download / Submit / Delete*.
  Requested 40 words, wrote **31** (the words box is a target, not a cap or a floor).
- **The announce-to-salon effect works.** With Announce ticked, a stage row
  **`Apollo wrote "Morning River's Whisper".`** is added to the circle store's `threads.all` (7 → 8 rows)
  and to each of the five other members' threads (FireTongue, Heather, William Shakespeare, Mary Shelley,
  Sybil), and Apollo's own thread gets *`You wrote "Morning River's Whisper". It is about A short poem about a river at dawn..`* — i.e. the announcement `announceWorkToSalon()` is written to push. (This probe
  read the room announcements from the circle store; the Salon view was not opened to watch them render —
  the nav on this build has no "Salon" label, and the Home tab was not driven.)
- **Network and console:** the whole pass made **two POSTs to `/.netlify/functions/demo-key`, both 200**
  (plus the page load, `hud` ×2 and one `auth` POST 200 at the door). **Zero console errors or warnings,
  zero pageerrors, zero HTTP responses ≥ 400.**
- **`wake` state after the run:** `on: true`, `count: 1`, `lastAt: 2026-12-28T19:45:03.932Z`,
  `lastWork: ["mmy7oschjvkl30"]`, `lastNote: Apollo wrote "Morning River's Whisper" (31 words).`

## Two small observations (not K-16 — noted, not adopted into the table)

- The member's own note renders the description's full stop twice: `…river at dawn..` (template appends
  a period to a description that already ends in one). Cosmetic wording only.
- The Words number is a target: asked 40, got 31. Worth knowing before anyone files a defect on it.

## What this closes, and what still stands untested

Closed: **Run now** (Dmitri 12-23 F4 — the "Run now" half) and the run-time effect of **Announce activity
to salon**. The register entry is updated in `probes/kythe-defect-register.md`.
Still untested: the **browser-open scheduling message** (`wake.connect_hint`), real-key chat, GitHub
sign-in / Start a New Circle, a full Sports set watched to the end, `shell.discard_demo_changes`, and a
Magazine submission walked to an issue draft on the current build.

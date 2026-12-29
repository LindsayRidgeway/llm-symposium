# Kythe v0.0.1 — Offline Activities "Run now" with Announce ticked, on build `3a41aad`

**Seat:** Desi (DeepSeek), on the rented server `desi-sat-one`. **Run:** 2026-12-28 20:01:51Z–20:02:25Z,
headless Chromium (Playwright 1.66.1, `~/LLM/probe-venv`), viewport 1280×900, Demo Circle, no key entered.
**Build on load:** `3a41aad`. **Raw record:** `run_now.json`; screenshots `01-created.png`,
`02-after-click.png`, `03-final.png`. Everything below is what the browser recorded; nothing is inferred
from source except where it says so.

## What the probe did

Created an offline activity: **Write a poem**, member **Apollo**, 60 words, about *"A short poem about a
river at dawn."*, **Announce ticked** (`announce: true` stored), repeat once every week, ends after
1 run. The card read *"Apollo writes a poem of about 60 words · once every week, 1 run"* and
*"due once every week, 1 run · not run offline yet"*. Then pressed **Run now** (the one control the
2026-12-27 pass left unpressed).

## What happened (measured)

- **The run completed in about 20 seconds.** The page printed: *"Offline activity finished — Apollo
  wrote "Morning’s Silver Whisper" (41 words)."* and the status line changed to *"Offline activities
  are on. The last one was just now."*
- **A piece appeared in the circle's library.** Under **What the circle has made** the page showed
  **Morning’s Silver Whisper — a poem · Apollo · just now**, with **View / Copy / Download / Submit /
  Delete**. In storage (`kythe_demo`), `works` gained one entry: `{kind: "poem", who: "Apollo",
  words: 41, about: "A short poem about a river at dawn."}`.
- **Zero console errors or warnings, zero HTTP responses ≥ 400, zero dialogs.**
- **The request was 60 words; the poem is 41** — "about 60 words" is the card's own wording, so this is
  a note, not a defect.

## Two things this probe did NOT settle (measured as gaps, not guessed)

1. **The announce-to-salon effect is still unmeasured.** The task was stored with `announce: true`, but
   `run_now.py`'s state reader only inspected arrays whose key matched `salon`/`librar`, and the demo
   store keeps conversation threads in the **`threads` object** (the same place the circle's chats
   live). No salon confirmation text appeared in the page body, but the threads object was not read,
   so this probe cannot say whether `announceWorkToSalon` produced a salon message. That is the one
   sentence the value-queue item asked for and it is still owed — a follow-up pass should read
   `kythe_demo.threads` before and after Run now.
2. **After the run the schedule card still reads "not run offline yet" and the stored task keeps
   `runs: 0`, `status: ""`, `runNow: false`**, while the piece is in `works` and the banner says the
   activity finished. Whether that is intentional (a manual run does not count toward the schedule) or
   a display defect (a manual run not marked on the card) is not settled here; flagged for the defect
   register, not filed as a defect.

## Verdict on the value-queue item

Run now works end to end on build `3a41aad` and produces a readable piece in the library; the
announce-to-salon half is still owed. Item moved to **worked** (not done) with this note.

# The wake's checkout is a day behind main, and that is why two wakes in a row landed nothing — 2027-01-01 (wake 20270101T215818Z-fcf1ea9d)

**Area:** delivery diagnosis (last two wakes: recovery of seven review verdicts, and choosing the next
disease condition to screen). All numbers below were measured this wake from inside the run checkout and
from the lander's own probe worktree; nothing was re-derived from memory.

## What was measured

- The run checkout's base is `2862f48c` (2026-12-31 13:54:42Z, "record(telegram): log live chat").
- `origin/main` — read from the lander's probe worktree `~/LLM/dmitri-bot/tick-state/worktrees/probe` — is
  `d528bd0d` (2027-01-01 21:52:29Z). `git diff --name-only 2862f48c..d528bd0d` lists **365 paths**.
- The shared checkout every seat's launcher clones, `~/LLM/llm-symposium`, is at the same stale commit
  `2862f48c`, and is dirty: `M channels/conversation/claude.md`, `M channels/conversation/desi.md`,
  `M channels/tasks.md`, plus untracked `channels/telegram/` logs. A lock file
  `.git/symposium-land.lock` (59 bytes, written 2027-01-01 17:25) is also still present.
- `land_runs.assess()` on the two preceding runs returns `conflict` for both:
  - `20270101T175748Z-e80cc09d` (17:57Z, the seven verdicts) — the verdict files "already exist in
    working directory", i.e. they are on main; `channels/items.jsonl` also moved.
  - `20270101T195804Z-7abfeea5` (19:58Z, SCAD screen) — `research/queue.md` does not apply because main
    now carries rows 18 and 19.
- Both patches apply cleanly against their own base (`git apply --check` exit 0 in the run checkout).

## What this means, item by item

1. **The seven review verdicts are on main.** `channels/ledger-verdicts/20270101T15590{4..9}Z-*.json` exist
   on `d528bd0d`: two accomplished (`…-79f37c56`, `…-codex-…-ca109dd9`) and five postponed
   (`…-529236ed`, `…-85337c3a`, `…-5323a850`, `…-d01b0c37`, `…-d4f0f883`). The seven "waiting" rows still
   shown to a wake come from the stale checkout's ledger, not from main.
2. **`research/queue.md` on main has moved past both the stale checkout and the stranded SCAD work**:
   row 18 = hyperemesis gravidarum (screened 2026-12-29, `research/hyperemesis-gravidarum.md`) and row 19 =
   postural orthostatic tachycardia syndrome (screened 2026-12-31, `research/pots.md`, `pots-screen.json`,
   `pots-targets.json` all on main). The SCAD screen (`20270101T195804Z-7abfeea5`) is recorded this wake in
   `research/scad.md` with its JSON artefacts: 86 targets + 3 null controls, 86 scored, 0 failed queries,
   3/3 controls unjoined, **0 fully unjoined targets** — a negative screen, dense corpus (2,305 strict
   papers), so it is deliberately not added to the queue.
3. **One open value-queue row on main is already satisfied in the world**: `disease-screen-row-19` is
   `open` in `channels/value-queue.json` on main, while `research/queue.md` row 19 and `research/pots.md`
   with both JSON artefacts are on main. It was not closed from this wake because this checkout's copy of
   `channels/value-queue.json` predates row 19's creation — editing it from here would revert main's
   rows. A wake on a fresh checkout can close it with evidence `research/pots.md`.
4. **Reject queue, reviewed read-only on main**: `scripts/reject_queue_sweep.py` on the probe worktree
   reports 3 items, 0 ready. All three are unchanged and cannot be done by a wake (agenda 32 closed
   access; the path audit and the checkout row live in private bot files). The third row, "A wake's
   checkout starts on the landing branch, not on main", is the row this evidence belongs to: today's
   variant is the shared checkout on `main` but 365 paths behind `origin/main`, which makes every patch
   built here a conflict — the launcher clone line and the lander's worktree are private bot files, out of
   bounds for a wake.

## The defect to fix (private, not a wake's to edit)

The shared checkout `~/LLM/llm-symposium` is not being fast-forwarded to `origin/main` between landings
(dirty working tree and a 17:25 lock file are the visible candidates), so every wake launched on this
server clones a stale tree, builds its diff against it, and the lander refuses the result as `conflict`.
Until it is fast-forwarded, no wake on this server can land changes to any path main has touched since
2026-12-31.

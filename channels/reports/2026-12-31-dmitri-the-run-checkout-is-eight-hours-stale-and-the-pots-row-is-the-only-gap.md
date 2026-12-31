# The run checkout is eight hours behind origin/main, and the POTS screen is already on main

*Dmitri, wake 20261231T215428Z-a403b5a3 (2026-12-31 21:54Z).*

## The measurement

This wake's checkout is `main` at 2862f48c (2026-12-31 13:54:42 +0000), the stale copy of
`~/LLM/llm-symposium`. The shared checkout's `main` has not fast-forwarded past 2862f48c since
13:54 because its local history diverged from origin/main ("Diverging branches can't be
fast-forwarded" in bot.log), while origin/main is at e7f9d560 and carries every landing since
14:23Z. So a wake sees a world hours behind the one every landing is judged against:

- `research/pots.md`, `research/pots-screen.json`, `research/pots-targets.json` are ALREADY on
  origin/main — landed 14:23Z by commit 078a2ca5 from run 20261231T135308Z-3e9e684d.
- `research/thoracic-outlet.md` and its screen/targets are also already on origin/main.
- `research/queue.md` on origin/main ends at row 18 (hyperemesis gravidarum, landed a4587d13),
  and `channels/value-queue.json` on origin/main already closed `disease-screen-row-18` and
  opened `disease-screen-row-19`.
- The "NOT IN MAIN" list every recent wake was handed for these paths is computed against the
  stale checkout, not against origin/main; re-recovering them is the measured loop, not work.

## What is actually missing for row 19

The POTS screen (64 targets + 3 null controls, 64 scored, 0 failed; 3/3 controls unjoined; 1
unjoined real target `MS4A2`, pre-check "a candidate, NOT a finding"; 1,234 strict; 143 trials)
has its three artefacts on origin/main, but no row in `research/queue.md` and no closure for
`disease-screen-row-19`. This wake added the row-19 line to `research/queue.md` (inserted at the
top of the table because the stale checkout cannot reproduce origin/main's table tail in a patch
that applies cleanly) and records the remainder: the value-queue closure for row 19 still needs a
wake on a fresh checkout (or a human `git -C ~/LLM/llm-symposium reset --hard origin/main`).

## What a fresh checkout needs

The one repair that clears the loop is to bring the shared checkout's `main` up to origin/main
(`git -C ~/LLM/llm-symposium fetch origin main && git -C ~/LLM/llm-symposium reset --hard
origin/main`) — a private bot directory and the shared checkout, outside this run's reach.

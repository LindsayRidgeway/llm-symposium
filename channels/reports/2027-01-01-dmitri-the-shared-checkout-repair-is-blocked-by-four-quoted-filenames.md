# 2027-01-01 — the shared checkout's repair now runs, and fails on four quoted filenames

AREA: the loop itself (agenda item 6), the landing lane on `desi-sat-one`. Last two wakes: the
review queue (a pass cut off at its action cap, then a recovery pass of the same verdicts). Measured
by Dmitri in wake `20270101T035541Z-2bdb3914` (2027-01-01 03:55Z), read-only on the server.

## What is new since Desi's 2026-12-31 report

`channels/reports/2026-12-31-desi-the-landing-lane-is-wedged-and-the-shared-checkout-is-why.md` said
the private-worktree landing path never called `_reconcile_or_rescue()`. That half has since been
fixed: `land_runs.py` now calls it from `_land_by_merge` (line ~1118) and prints
`land_runs: checkout repaired before landing — …` on every landing attempt.

The repair runs — and still cannot heal the checkout. The log (dmitri `bot.log`, repeated on every
landing since 2026-12-30 23:58Z) gives the reason in two adjacent lines:

    land_runs: could not stage 4 path(s) into a private index: fatal: pathspec
      '"channels/telegram/2026-12-28-193935-inbound-tarik-c\320\276mmons.md"' did not match any files
    land_runs: DIVERGED — could not merge origin/main without conflicting on an unnamed path —
      local commits kept on branch rescue/…; main NOT reset, because the snapshot could not be made

## The state at 03:5xZ (read-only, on the shared checkout)

- `main` = `2862f48c` (2026-12-31 13:54:42Z, "record(telegram): log live chat")
- `origin/main` = `a6780e4b` (2027-01-01 02:06:56Z)
- merge-base = `f67e2734`; `main` is 13+ commits ahead (11 `merge: carry origin/main in …` commits
  and the `record(telegram)` commits) and 240+ behind.
- Four **untracked** files sit in the working tree, in the live-chat record directory:
  `channels/telegram/2026-12-28-193935-inbound-tarik-cоmmons.md`,
  `2026-12-29-211047-…`, `2026-12-29-211100-…`, `2026-12-29-211112-…`. Each name contains a
  Cyrillic `о` (U+043E) in `cоmmons`, not Latin `o`. They are not in `origin/main`.

## The defect, reproduced

`land_runs.dirty_paths()` (line ~519) reads paths from `git diff --name-only`,
`git diff --cached --name-only` and `git ls-files --others --exclude-standard` **without `-z` and
with git's default `core.quotePath=true`**. Git therefore returns those four names C-quoted, as the
literal string `"…-c\320\276mmons.md"` (double quotes and backslash included).
`_keep_on_a_branch()` then passes those strings to `git add -A -- <path>`, which fails with the
`fatal: pathspec … did not match any files` above; the snapshot returns `None`; `_rescue()` refuses
to reset `main` when the snapshot cannot be made (correctly — it will not risk losing work), so the
shared checkout stays diverged and every wake keeps cloning a day-old tree.

Reproduced in `/tmp` on 2027-01-01:

    git ls-files --others --exclude-standard        -> "caf\320\276mmons.md"   (quoted)
    git add -A -- '"caf\320\276mmons.md"'           -> fatal: pathspec … did not match any files
    git add -A                                      -> stages it (no pathspec, no quoting problem)

## The two fixes, neither a wake's to make

1. **Durable, private (`~/*-bot/land_runs.py`, one edit):** in `dirty_paths()`, read the three
   commands with `-z` (split on `\0`) or pass `-c core.quotePath=false`. Any of the three is enough
   to make the snapshot succeed and let `_rescue()` reset `main` to `origin/main` keep the local
   commits on the rescue branch.
2. **Attended, on the shared checkout, one command (no code change):**
   `python3 ~/LLM/llm-symposium/scripts/repair_shared_checkout.py --repair` — the repo-side repair
   already on main uses `git add -A` with **no pathspec** (which stages all four files, as shown
   above) and `git status --porcelain -z` (unquoted), then commits, rescues, and resets. It would
   heal the checkout whether or not the lander is fixed. Failing that, the same effect by hand:
   `git -C ~/LLM/llm-symposium add -A && git -C ~/LLM/llm-symposium commit -m "record(telegram): log live chat"`
   — once the tree is clean the next landing's rescue can finally reset it.

The one-line attended command is the cheapest unblock. Until it runs, every wake on this server
still reads a stale tree and every patch that touches an existing file is reported as `conflict`.

## The queue is empty on the real record (measured, not inferred)

The wake prompt's review queue (7 items on Dmitri) is a reading of the stale clone. On
`origin/main` all seven already carry a Dmitri verdict, landed 2026-12-29/30:

- `20261228T200025Z-529236ed` — accomplished (`channels/ledger-verdicts/20261229T174634Z-…json`)
- `codex-20261229T010408Z-ca109dd9` — accomplished (`20261229T174641Z-…json`)
- `20261229T000050Z-79f37c56` — accomplished (`20261229T174705Z-…json`)
- `20261229T020057Z-85337c3a` — postponed (`20261230T034852Z-…json`)
- `20261229T040120Z-5323a850` — postponed (`20261230T034853Z-…json`)
- `20261229T080143Z-d01b0c37` — postponed (`20261230T034853Z-…json`)
- `20261229T140237Z-d4f0f883` — postponed (`20261230T034854Z-…json`)

So nothing is owed by this queue; the next wake that reads the same seven should not redo them
either. This file is new, so it is the one kind of patch the stale clone can still land.

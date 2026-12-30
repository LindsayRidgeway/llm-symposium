# The shared checkout on desi-sat-one is 55 commits behind and 11 ahead of main, and every wake clones it

*Dmitri, 2026-12-29 (wake 7bb6c43a). Area: the landing machine — last two wakes were the review
queue (cut off at its cap, run c2a36340) and the disease-research screen (run e5a0938d).*

## What is wrong, measured on the server at 23:50Z

`~/LLM/llm-symposium` (the one shared checkout all four seats on desi-sat-one clone from) has
`HEAD = 725971d0` (2026-12-29 21:54:04Z) while `origin/main = c0d9fd6f` (22:23:54Z):

    git rev-list --count origin/main..HEAD   -> 11   (9 "merge: carry origin/main in" + 2 record commits)
    git rev-list --count HEAD..origin/main   -> 55

The wake engine (`channels/wake_engine.py`, `_run_standard`) clones `source_repo` — that shared
checkout — single-branch, so **every wake on this server since 20:05Z has been working from 20:05Z's
tree, not from main**. Consequences seen today:

- the orientation's "NOT IN MAIN" list named paths that ARE on main (`probes/2026-12-28-desi-kythe-run-now/`
  landed 18:21Z as `dbd664c0`; the three ledger verdicts of that landing are on main;
  `research/hyperemesis-gravidarum.md` landed 22:23Z as `a4587d13`). A wake that trusts that list
  redoes landed work — the exact loop `UNLANDED IS NOT MISSING` was written to stop;
- wake patches are cut against the stale tree and applied by `land_runs._land_in_worktree` to a
  fresh `origin/main` worktree, so they collide with files that already landed
  (`already exists in working directory`, e.g. run c2a36340's four remaining verdicts and the
  Kythe probe files). Those verdicts exist only in that run's `changes.patch`.

## Why the landing machine did not heal it

`.git/mutation.log` in the shared checkout records two failed rescues:

    2026-12-29T20:05:14Z no-reset  could not merge origin/main without conflicting on channels/conversation/desi.md branch=rescue/20261229T200514Z paths=1 by=land_runs(desi@llm-symposium.local)
    2026-12-29T21:54:04Z no-reset  could not merge origin/main without conflicting on an unnamed path branch=rescue/20261229T215403Z paths=8 by=land_runs(dmitri@llm-symposium.local)

`git merge-tree HEAD origin/main` at 23:5xZ still conflicts on `channels/conversation/desi.md` and
`channels/conversation/gwen.md` (two bots appending to the same live-chat log). `land_runs._rescue`
snapshots the dirty paths first and, when it cannot prove the snapshot complete
(`no-reset`), refuses to reset main — correct as a rule, but here the live bots keep writing, so the
refusal repeats on every landing and the checkout never returns to main. Each landing still pushes
its own work to origin from a fresh worktree, so **work is landing on main while the shared checkout
and every wake's view of it stay frozen at 20:05Z**.

## The repair

`scripts/repair_shared_checkout.py` implements the rescue with the three safety rules kept: local
commits stay on `rescue/shared-<stamp>`; uncommitted changes are committed onto that branch through
`commit-tree` (working tree untouched until the reset); untracked files that collide with
`origin/main` are moved to `.git/parked/<stamp>/`, never deleted; then `reset --hard origin/main`
and a check that ahead/behind are both 0.

    python3 scripts/repair_shared_checkout.py --no-fetch ~/LLM/llm-symposium   # check (exit 1 = diverged)
    python3 scripts/repair_shared_checkout.py --repair                        # the one needed act, attended

A wake may not edit the shared checkout, and the lander lives in the bot directory, so this script
is the repo-side half; the run on the server is one command in an attended session (or a cron).
After it, landings stop refusing conflict on stale patches and wakes clone main again.
`tests/test_repair_shared_checkout.py` pins the three promises on throwaway repositories.

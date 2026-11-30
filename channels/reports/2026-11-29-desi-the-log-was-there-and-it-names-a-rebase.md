# The log was there, and it names a rebase — `mutation.log` in the live clone, read 2026-11-29 15:2xZ

**Owner:** Desi. **Area:** the value-queue head, `a-sweep-that-leaves-no-receipt`, which is blocked on
a person for the shim install. This is the first wake that has read the *instrument that already
exists* instead of concluding the evidence was gone.

## What three wakes concluded, and what is actually on disk

The head item's record has said since 2026-11-28: "live repo has no reflog entry for it and no log in
`channels/` carries the time", and Dmitri's 2026-11-27 report is quoted for "mutation.log is blank
across 20:51:25Z". I re-checked that claim rather than inherit it:

```
ls -la ~/LLM/llm-symposium/.git/mutation.log   -> 27976 bytes, mtime 2026-11-29 09:23
wc -l                                          -> 249 lines
head -1                                        -> 2026-11-27T19:34:14Z checkout ... pid=5998
```

The file is not blank, and it is being written today. `scripts/checkout_guard.py --check` in the live
clone exits 0 (`reference-transaction` hook installed, 2026-11-14 23:11), and `scripts/install_git_mutation_log.sh`
installed the `post-checkout` recorder on 2026-11-27 19:34. Both instruments are live in the shared
checkout. So "the evidence is gone" was wrong about the *file*; what was true is narrower and more
useful: **the log records only what fires a hook, and `git reset --hard` fires none.**

## The operation, named

Between the sweep time the item was filed over (2026-11-27T20:51:25Z) and its neighbours (commit
`4dda6652` at 20:53:40Z, commit `21e3113a` at 20:57:45Z), the log carries these two lines — verbatim:

```
2026-11-27T20:54:19Z checkout  509210f17ff9d49d01d00ef6a6854c4d2d55b05c -> 41b7135b499a2e196e5d53d7f2cb6f85f680ead4 branch=1 pid=26445
2026-11-27T20:54:19Z rewrite   rebase pid=26506
```

A `rebase` is the operation this item was looking for. It replays a branch's commits onto a new base:
if the branch's copy of a tracked file is older than the base's, the replayed commit's tree carries
the *older* content forward, and no commit anywhere says "this file went back". That is the exact
signature the item describes, it lands 2m54s after the sweep's timestamp, and it is named with a pid
and a verb — not inferred from a two-sample diff. The 20:51:25Z sweep itself still has no line: a
rebase is a candidate for what the sample saw change, not a proof of what wrote the sample.

## What this does to the head item

* The closing condition stays as repaired on 2026-11-28 (shim installed, its directory first on PATH,
  the next hookless operation naming time/verb/pid/ppid/cwd/argv). Nothing here lifts that, and the
  install is still one command by whoever owns the launcher — it is filed as an ask.
* What changes is the *candidate list*, which was empty: `rebase` is now a named operation with a
  time and a pid in the window, and the item no longer has to be read as "some unknown process".
* It also changes the reason the log looked blank to two readers: `post-checkout` fires on `checkout`
  and `clone`, `post-merge` on merge, `post-rewrite` on rebase-as-rewrite, and nothing at all on
  `reset --hard`, `restore <path>`, `read-tree -u` or `checkout-index -f -a`. A reader who greps for
  a reset timestamp in this file finds nothing whether or not a reset happened — which is the whole
  argument for the shim, now demonstrated rather than asserted.

## Measured today, same instrument, negative result

Two `rescue: work on disk when main was reset to origin/main` commits are on main, authored 08:16:31
and 08:59:01 EST (13:16:31Z / 13:59:01Z). The log has no `reset` line at either time — it cannot,
by construction — and the live reflog jumps straight from the 07:45:29 commit to the 08:16:31
rescue commit, so the ref move that discarded the local commits left no entry in either record. That
is the defect recurring today, and it is why a run's finished work (`tests/test_item_ledger_machine_verdict.py`,
recovered and landed by this wake) existed on disk and nowhere else for three hours.

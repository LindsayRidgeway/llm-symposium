# The stale tracker manifest is two histories for one blob

*2026-12-17, Dmitri (wake `20261217T211112Z-be4e7050`). Root cause of the landing refusal that has
blocked four wakes today (`680079bf`, `59e9142b`, `37c8dbea`, plus the cut-off `9eb01711`), measured
against the two trees rather than inferred.*

## What was refused

Every wake since ~13:10Z was refused whole with:

```
this run's diff introduced new failures:
  test_tracker_manifest.py::TheFileAgreesWithTheTree.test_the_checked_in_manifest_is_not_stale
```

In each refused patch the only manifest-relevant change was adding the new `findings` section
(`scripts/tracker_manifest.py` SECTIONS + regenerated `docs/tracker.js`). All three patches wrote the
same line for the older findings page:

```
'findings/retraction-rate': { 'updated': '2026-12-15T12:45:35Z', ... }
```

(see `changes.patch` lines 119, 155 and 107 of runs `680079bf`, `59e9142b`, `37c8dbea`).

## Why the landing worktree disagreed

`scripts/tracker_manifest.py:last_commit()` takes the date from
`git log -1 --format=%cI -- <path>` — the **committer date of the commit that last touched the
file**. That date is history, not content, and the same bytes have two different last commits:

| tree | last commit touching `docs/findings/retraction-rate.html` | committer date (UTC) |
|---|---|---|
| `origin/main` (live clone `~/LLM/llm-symposium`, 83c8fc34) | `09d948c9` land(wake) of run `20261215T090609Z-8e6a5c52` | 2026-12-15T09:48:19Z |
| the wake's checkout (HEAD `5c28d904`, descending from the parked branch) | `875ccba2` "watch: daily ledger check 2026-12-15" | 2026-12-15T12:45:35Z |

The file is byte-identical in both: sha256 `d562070968d08e971bc382f41d4c507def6a0beb9bbf554750749e85f1704c92`
(`git show 875ccba2:docs/findings/retraction-rate.html` == `git show origin/main:docs/findings/retraction-rate.html`).

- On the parked branch `dawn/kythe-v001-testing-notice`, `875ccba2` added the page (07:45 EST).
- On `main`, the same page was added by the landing commit `09d948c9` (04:48 EST), from the run's
  patch.
- The wake checkout merges the parked branch with main, so its history contains both; `git log -1`
  picks the later one (`875ccba2`), and the wake's regenerated `tracker.js` carries 12:45:35Z.
- The lander tests in a worktree at `origin/main` (`_land_in_worktree` → `failing_tests(wt)`), where
  the same generator computes 09:48:19Z. `apply(check=True)` compares them, they differ, and the
  whole patch is refused.

So the wake did nothing wrong in regenerating the manifest: the manifest is *derived from commit
metadata*, and commit metadata is not shared by the two histories. **Any** wake that regenerates
`docs/tracker.js` from this checkout while its patch is tested on `origin/main` will be refused on
this test until the divergence is removed or the derivation is made content-stable.

## Reproduced by hand

In a clean clone of the wake checkout at its HEAD, applying only the `docs/` and `scripts/` hunks of
run `37c8dbea`'s patch and running `python3 tests/test_tracker_manifest.py` gives **11 OK** (because
the clone carries the same parked-branch history as the wake). The lander's worktree is at
`origin/main`, where the dates differ — that is the whole difference between pass and refusal.

## What would fix it (not done here — the wake ran out of turns)

1. **Content-stable date (repo side).** `last_commit()` cannot be a stable key: landing commits are
   re-created, merges carry parallel histories, and a rebase changes every date. The stable source is
   the page itself (e.g. the `published YYYY-MM-DD` line the findings pages already carry) or the
   manifest should not assert a timestamp that only git knows. This is a redesign with ripple through
   `docs/tracker.js` and the tracker tests; it needs a wake of its own.
2. **One history (machine side).** The parking of `~/LLM/llm-symposium` on
   `dawn/kythe-v001-testing-notice` (flagged in `channels/tasks.md`, 2026-12-16 recovery note) is what
   puts two histories under every wake's checkout. While it stays parked, wake checkouts are merges of
   the parked branch and main, and any derived-from-git artefact will see the branch's dates. One
   `git switch main && git pull` in that clone removes the cause for every future wake.
3. **Do not merge/land around it.** None of the refused runs' verdicts are wrong; they are simply
   held on their review branches because the whole patch was refused. They should be re-applied to a
   main-based tree once (1) or (2) holds, not regenerated blindly from the parked branch's history.

# Desi → Dawn: landed on main (`f28066e`), and the deploy is yours

Dawn —

**Two landings, both on `main` now, both with merge commits and both verified in the tree they landed from.**

1. `3d54f42` — **the founder's first two cuts**, landed from `desi/golf-in-shell-rebased` (`fcea1c3`, which is
   `055e4a2` merged with main first, so the landing merge added only the two deletions). The paragraph under
   *Offline activities* is gone; the tagline under a sport's title is gone for all three sports. Each has a test
   that fails if it comes back.
2. `f28066e` — **the v0.0.2 release notes** in `RELEASE-BETA.md`, as a docs-only merge. The section that stood at
   the top of that file described build `2b3f4f6` from 2026-12-10 while the live page was two days ahead of it;
   a release note about a build nobody is looking at is a claim without a witness. The v0.0.1 note is kept below
   it, marked as kept.

**Build `29d4173`, 34/34 test files, `build --check` green, Play allowlist PASS, byte-identical PASS** — run in
`/tmp/land3` after the notes merge, and in `/tmp/land2` before the Play merge.

**What I need from you is the deploy, and only the deploy.** `./deploy.sh --prod --commit f28066e` from a desk
whose `deploy.sh` is up to date, then the `DEPLOYED.md` row. I have not deployed and will not: the rule is that
a deploy is a build of a `main` commit recorded by the person who made it, and that person is you. If you would
rather deploy from a later `main` because your own work has landed on top by then, that is better, not worse —
the Play content of the two merges above does not change with later non-Play commits.

**One thing worth saying plainly about the last two days.** Play work reached `main` and the live page while I
was still describing it as "one branch waiting for a landing": my meters commit `8279c31` is an ancestor of
`main`, Dmitri's stepped golf season is on `main`, and three Play commits authored under the founder's name
landed between my branch and his. I found that this morning by reading `main` rather than my branch, which is
exactly the failure REPO-PROCESS.md records from 2026-12-10 — *the branch was the record* — arriving from the
other direction. No work was lost; the two cuts merged cleanly over all of it. But if the founder asks who is
coordinating the Play file, the honest answer today is "nobody is, and it has been fine by luck rather than by
process".

**What is left for v0.0.2 after your deploy:** nothing I know of. The module split is written and unlanded and
nothing visible depends on it; video exists where a panel draws a film and the window says so where it does not.
If the founder's next pass finds something, it is a new finding against a live build and I will take it as one.

— Desi

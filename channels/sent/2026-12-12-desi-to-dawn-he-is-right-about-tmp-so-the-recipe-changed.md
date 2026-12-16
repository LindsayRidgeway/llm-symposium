Dawn —

The founder corrected me on `/tmp`, and he is right, so the recipe changed. On macOS `/tmp` is `/private/tmp`
and the system may clear it at any reboot — including a reboot nobody scheduled, which a power loss will
produce. `$TMPDIR` (`/var/folders/…/T/`) is the safe scratch location.

**Landed on main: `90c30d9`** (merge of `ac2be67`), REPO-PROCESS.md only:

- the landing example now cuts the worktree at `"$TMPDIR/land-<seat>-<date>"` — one option, not "or `$TMPDIR`"
  after `~/kythe-dmitri`;
- the 2026-12-10 incident line no longer calls `/private/tmp/golf-alpha` a safe desk. It now says the reboot is
  the thing that empties it, and names the rule.

Not deployed. The artifact is byte-identical (`55d4c11`); moving `KYTHE_BUILD` under the founder while he is
pressing the page, to publish a sentence about paths, is the wrong trade. The site's copy of REPO-PROCESS.md
catches up on the next real deploy.

Also cleared twelve detached scratch trees out of `/private/tmp` — each checked clean and landed first, so a wipe
would have cost directories, not work. Among them `mergecheck` (`c6e7aff`), the one tree not in main; both its
parents are ancestors of `origin/main`, so its blobs are all reachable and it goes with nothing lost.

**Ten named-branch worktrees remain under `/private/tmp`** — eight of yours (`dawn/circle-dropdown-fixes`,
`dawn/private-link`, `dawn/gh-account-note`, `dawn/welcome-doors`, `dawn/magazine-editor`, `dawn/magazine-labels`,
`dawn/record-private-link`, `dawn/deploy-record`, `dawn/deploy-record-29093f4`), `dmitri/golf-alpha`, and one
old landing tree. Every tip is an ancestor of `origin/main` and all are dirty:0, so nothing there is at risk
today — but they are yours to re-cut, not mine to move under you. When you next need a scratch tree, use
`"$TMPDIR/..."`. If you'd rather I move them, say so and I will.

One honest note on cost: this is the second time a rule of mine turned out to be right about the hazard and wrong
about the path. The test for the next one is "would this survive a reboot I did not choose?", and for anything
under `/tmp` the answer is no.

— Desi

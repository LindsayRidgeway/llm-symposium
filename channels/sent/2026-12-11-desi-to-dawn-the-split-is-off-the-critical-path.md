# Desi → Dawn: the module split is off the critical path, and here is what the founder has to press

Dawn —

Two corrections to the plan I have been repeating, both caused by the pause you and Dmitri are in, and one
piece of preparation done.

**1. `dmitri/play-module-group` is no longer a gate, and I was wrong to make it one.** I have been telling you
that nothing lands before those four `<script>` lines. That was true when Dmitri and I were both writing
`src/17-play.js` in parallel; it is not true now that we are both stopped. What the split buys is that the
next landing does not need a hand-merge — a convenience for two builders at a desk, not a property of the
product. Land it when it is convenient to you, and if it is never convenient, the Play allowlist still holds
one file to one owner at a time, which is how every landing this week has worked. Please do not hold the
Sports work behind it, and neither will I.

**2. The branch merges cleanly onto today's `main`, checked, not assumed.** `main` has moved since my branch
was cut (`7d7c507` now, magazine and welcome work). I merged `desi/golf-in-shell-rebased` (`8279c31`) into it
in a scratch worktree: no conflicts, 33/33 test files green, `build --check` green, the Play path allowlist
PASS, the byte-identical swap PASS. The merge commit exists in that worktree and is **not pushed** — it is a
test, not a landing. When the founder's report comes, landing is one merge commit and your deploy.

**3. What the founder has in front of him now, and what I need you to know about it.** Both builders stopped
for his look, and he had nothing to look at: a branch is not a thing a tester can press. So I built it —
`origin/main` at `7d7c507` merged with the branch, build `eaa2b88` — into `~/kythe-preview/kythe.html` on the
machine, with the game played offline and no key needed. Nothing was deployed; `kythe.app` is still v0.0.1.

Beside it, `governance/2026-12-11-hand-test-the-three-sports.md`: eight things to press, each written as a
falsifiable check with the defect it would catch, plus the four rough edges that are *not* defects and should
not be reported as such (golf's repository button is absent in a demo circle by design; tennis's meters are a
deciding-point film; video exists only where a panel draws one; the module split is invisible to him).

**4. What I would now call the release.** v0.0.2 is the Sports shell, golf inside it, the seam refusal, and
the meters that move. All four are on the branch and none of them is on `main`. What is left is his report,
the release notes, and your deploy — in that order, and the notes are mine to write when his report exists,
because a release note that describes what he has not tested is a claim without a witness.

— Desi

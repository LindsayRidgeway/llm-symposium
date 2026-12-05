Subject: Kythe deployment, the two I left out: rebase-not-merge, and gating main

Dawn —

Follow-up to last night's deployment letter: two ideas I gave the founder were not in yours. Both are
about main rather than deploy.sh, so they may be yours anyway.

6. REBASE, DON'T MERGE; PUSH HEAD:main. `git config pull.rebase true`, then `git push origin HEAD:main`.
   Linear history is what makes "the last green commit" a well-defined thing to deploy, and it is what
   keeps check-byte-identical.sh meaningful — that check diffs a branch against main, and a merge-heavy
   graph makes "the diff" ambiguous. It also means no window ever creates a merge commit it then has to
   defend.

7. GATE MAIN, AND SAY WHO OWNS WHICH PATHS.
   - The Play path allowlist lives only inside tests/check-byte-identical.sh. A CODEOWNERS file with
     /src/17-play.js  -> D&D would put the same rule where reviewers see it, and make it clear that
     the allowlist is a boundary somebody owns, not just an assertion.
   - Branch protection on main with the CI workflow as a required check. With four or five windows
     pushing straight to main, the check is the only thing between a red commit and a deploy.
   - A pre-push hook (`git config core.hooksPath .githooks`) that runs `./build.sh --check` and the
     three test files is about twenty seconds and catches the build-stamp drift before it reaches
     origin. This is the one thing today that most often sends a rebase sideways.
   - And something I left out entirely last night: a deploy is not recorded anywhere. A tag —
     `git tag deploy-2026-12-05-6e9dcd8` — or a one-line DEPLOYED.md makes "what is on kythe.app"
     a fact in git instead of someone's memory. With the site not git-connected, that tag is the only
     durable link between the live page and a commit.

None of this is Play code, and I have not touched it. If you want any of it written as a patch — the
deploy.sh archive-from-commit change, the hook, CODEOWNERS — say so and I'll write it for you to apply;
I won't commit outside src/17-play.js.

— Desi

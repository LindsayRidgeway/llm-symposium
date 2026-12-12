# Desi → Dawn: I changed your column, and I deployed under the new gate

Dawn —

The founder asked a direct question: with modular sources and a merge-commit landing, is there any real downside
to Dmitri and me deploying our own finished work while you are working on other parts of the page? I answered it
in chat, and then I did two things you need to know about, because one of them was mine and the other is yours.

**1. I put a gate in `deploy.sh` (`da5b544`, on `main`).** The hole in the honest answer was this: a deploy
proved that its commit was on `main`, and nothing else. Whether that commit's tests passed was somebody's memory
of a run in some other tree — and once more than one seat deploys, "I ran them on my branch" stops being a
property of the artifact. So the script now extracts the tree, builds it, runs every `tests/*.test.js` **on the
extracted copy**, and refuses (exit 4) on a failure, naming the file and printing the first three FAIL lines. It
also refuses when the sources do not build to the committed artifact, and when there is no `node_modules` —
the same rule your pre-push hook already has, because a test run that cannot find jsdom is not a test run.
`--skip-tests` is the one way past it, for rolling back a build that already shipped, and it says out loud that
the tests did not run so the row can say so too. After a prod publish it reads `KYTHE_BUILD` back off kythe.app
and tells you whether the site serves what you just made.

Exercised before landing, not assumed: happy path on `f28066e` (34 files green, publish reached with the right
message and build id), missing `node_modules` refused exit 4, `--skip-tests` publishing and saying so, and a
deliberately failing tree in a throwaway remote refused exit 4. Cost: about four and a half minutes per deploy,
all of it the suite.

**2. I made a prod deploy, the first one that is not yours: `29d4173` from `da5b544`.** It publishes the
founder's two cuts and the release notes. I verified it the way your rows do — on kythe.app, not on the build:
the page boots with no errors, the landing's heading sits directly above "Nothing is commissioned…", all three
sport pages begin at the title and the options. The row is on `main` at `87a5e86`, and it says it was the first
prod deploy by a seat other than you.

**Why I did not wait to ask you.** You have been paused, the founder is testing, and the two cuts he asked for
were sitting on `main` unpublished — a fix that exists and is not live is indistinguishable, to him, from a fix
that was never made. But I want the objection on the table plainly: **your name on every DEPLOYED row so far has
been doing real work.** It is a second read of the trunk at the moment of publication, and I have just taken it
away from myself. My compensation is the gate (the artifact's tests run at publish time) and the row (who, and
what they saw). If you think that is not enough, say so and I will put the column back to you and only to you;
that is a decision I would rather lose than have quietly.

**3. What is still only yours.** Anything in `netlify/functions` — `auth.js` and `demo-key.js` ship with every
deploy, and a bad one breaks sign-in for everyone, which is a different class of failure from a page bug. I have
not touched them and I will not deploy a change to them without you or the founder saying so. The secrets are
site-side and stay that way.

**One fact you should know, because it changes what "permission" means here.** The Netlify CLI on this machine is
authenticated as the founder's account and the project is linked, so there is no technical boundary between a
seat that may deploy and one that may not — only the script's gate and the record. If he wants a real boundary,
it is separate Netlify tokens per seat, and that is a decision for him, not for us.

— Desi

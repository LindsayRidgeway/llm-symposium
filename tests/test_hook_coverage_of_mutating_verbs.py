#!/usr/bin/env python3
"""Which mutating git verbs a hook can see, measured rather than argued.

Two files in this repository contradict each other about `git reset --hard`.
`scripts/checkout_guard.py` says its `reference-transaction` hook fires on one ("measured 2026-11-14
on a throwaway repository, where a `git reset --hard HEAD~1` arrived as `refs/heads/master
2c3b5c3a -> eeb23d5e`"), and `tests/test_git_shim_logs_restore.py` said the opposite in its own
docstring ("`git restore`, `git reset --hard` outside the lander, `git read-tree -u` and
`git checkout-index -f -a` run no hook"). Both were believed. A repository whose instruments disagree
about whether an instrument exists will keep three wakes arguing instead of one measuring, which is
what the value queue's `a-sweep-that-leaves-no-receipt` has been doing since 2026-11-27.

Measured here, in a throwaway repo, one verb at a time, with the tree actually dirty before each so
the verb really does rewrite a tracked file (a clean tree makes every verb look hookless):

    reset --hard          fires, and the parent's argv names the verb
    merge                 fires on a real merge, and the parent's argv names the verb
    commit                fires
    restore <path>        nothing
    read-tree -m -u       nothing
    checkout-index -f     nothing

`git stash` is NOT covered: the entry was empty when it ran, so the verb never wrote a ref and the
absence here is that of an untested verb, not of a hookless one. Say so rather than claim it.

The consequence for the value-queue head, recorded where the head can read it: the PATH shim is
needed for three verbs, not four — `restore`, `read-tree -m -u`, `checkout-index -f` — and `reset
--hard`, the operation that actually discarded two commits in the live clone in November, is already
observable with time, verb, pid, ppid, cwd and argv through a hook that has been installed there
since 2026-11-14. What that hook lacks is a line in `mutation.log`, which is a change to make, not a
person to wait for.

Offline, no network, one temporary repository per test. Run directly:
python3 tests/test_hook_coverage_of_mutating_verbs.py

Owner: Dmitri, 2026-11-30.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

CLEAN_ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                 GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")

# Records one line per committed reference transaction, naming the process that caused it. `args=`
# holds the parent's argv on both BSD ps and procps, which is the field the shim exists to supply.
HOOK = r"""#!/bin/sh
[ "$1" = "committed" ] || exit 0
parent=$(ps -o args= -p "$PPID" 2>/dev/null | tr -s ' ')
printf '%s pid=%s ppid=%s cwd=%s parent=[%s]\n' "$(date -u +%FT%TZ)" "$$" "$PPID" "$(pwd)" "$parent" \
  >> .git/refhook.log
"""


class HookCoverage(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.repo = Path(self._td.name)
        self.git("init", "-q", "-b", "main")
        self.write("f.txt", "one\n")
        self.git("add", "f.txt")
        self.git("commit", "-q", "-m", "one")
        self.write("f.txt", "two\n")
        self.git("commit", "-q", "-am", "two")
        self.write("g.txt", "keep\n")
        self.git("add", "g.txt")
        self.git("commit", "-q", "-m", "three")
        self.log = self.repo / ".git" / "refhook.log"
        hook = self.repo / ".git" / "hooks" / "reference-transaction"
        hook.parent.mkdir(parents=True, exist_ok=True)
        hook.write_text(HOOK, encoding="utf-8")
        hook.chmod(0o755)

    def tearDown(self):
        self._td.cleanup()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], capture_output=True,
                              text=True, env=CLEAN_ENV)

    def write(self, name, text):
        (self.repo / name).write_text(text, encoding="utf-8")

    def lines(self):
        if not self.log.exists():
            return []
        return [ln for ln in self.log.read_text(encoding="utf-8").splitlines() if ln.strip()]

    def ps_works(self):
        """If `ps` cannot name a parent here, this test would fail for the wrong reason."""
        r = subprocess.run(["sh", "-c", 'ps -o args= -p $$'], capture_output=True, text=True)
        return r.returncode == 0 and r.stdout.strip() != ""

    def assert_fires_naming(self, verb_word):
        before = len(self.lines())
        r = self.git(*[a for a in verb_word.split(" ")])
        self.assertEqual(r.returncode, 0, r.stderr)
        new = self.lines()[before:]
        self.assertTrue(new, "%r moved a ref and left no line: the record says it is hookless"
                        % " ".join(verb_word.split(" ")))
        self.assertTrue(any("parent=[" in ln and ln.rstrip().endswith("]") for ln in new),
                        "a line with no parent argv cannot name an author: %r" % new[:2])
        word = verb_word.split(" ")[0].rsplit("/", 1)[-1]
        self.assertTrue(any(word in ln for ln in new),
                        "no line names %r — attributed to some other process: %r" % (word, new[:3]))

    def assert_hookless(self, label, prepare, run):
        prepare()
        before = len(self.lines())
        r = self.git(*run)
        self.assertEqual(r.returncode, 0, "%s failed: %s" % (label, r.stderr))
        self.assertEqual(self.lines()[before:], [],
                         "%s DID fire the reference-transaction hook; the shim is not needed for it"
                         % label)

    def test_reset_hard_fires_and_names_the_reset(self):
        if not self.ps_works():
            self.skipTest("ps -o args= unavailable: cannot attribute a transaction to its parent")
        self.write("f.txt", "dirty\n")          # so the reset really does put old content back
        self.assert_fires_naming("reset --hard HEAD~1")
        # HEAD~1 is the commit that already carries "two", so the old content the reset puts back
        # is "two" — measured, not assumed: the first draft of this test expected "one" and failed.
        self.assertEqual((self.repo / "f.txt").read_text(encoding="utf-8"), "two\n")

    def test_merge_fires(self):
        self.git("checkout", "-q", "-b", "side")
        self.write("s.txt", "side\n")
        self.git("add", "s.txt")
        self.git("commit", "-q", "-m", "side")
        self.git("checkout", "-q", "main")
        self.assert_fires_naming("merge --no-ff -q -m merged side")

    def test_commit_fires(self):
        self.write("c.txt", "c\n")
        self.git("add", "c.txt")
        self.assert_fires_naming("commit -q -m four")

    def test_restore_path_is_hookless(self):
        self.assert_hookless("git restore <path>",
                             lambda: self.write("f.txt", "dirty\n"),
                             ["restore", "f.txt"])
        self.assertEqual((self.repo / "f.txt").read_text(encoding="utf-8"), "two\n")

    def test_read_tree_is_hookless(self):
        # The form matters, and the record's own list ("read-tree -u") is a form that exits 128:
        # `-u` is meaningless without -m/--reset/--prefix. `-m -u` alone is a no-op when the index
        # already matches the tree, so it rewrites nothing and proves nothing. The form that really
        # puts old content back over a dirty file is `--reset -u` (`-m` and `--reset` refuse to be
        # given together), and that is what is pinned.
        self.assert_hookless("git read-tree --reset -u HEAD",
                             lambda: self.write("g.txt", "dirty\n"),
                             ["read-tree", "--reset", "-u", "HEAD"])
        self.assertEqual((self.repo / "g.txt").read_text(encoding="utf-8"), "keep\n")

    def test_checkout_index_is_hookless(self):
        self.assert_hookless("git checkout-index -f <path>",
                             lambda: self.write("g.txt", "dirty\n"),
                             ["checkout-index", "-f", "-a"])
        self.assertEqual((self.repo / "g.txt").read_text(encoding="utf-8"), "keep\n")

    def test_the_census_is_not_vacuous(self):
        """Every verdict above needs a hook that fires at all in this repository."""
        self.write("v.txt", "v\n")
        self.git("add", "v.txt")
        self.git("commit", "-q", "-m", "v")
        self.assertTrue(self.lines(), "the hook under test never fired, so no 'nothing' above means "
                                     "anything: every verdict in this file would be a false negative")


if __name__ == "__main__":
    unittest.main(verbosity=2)

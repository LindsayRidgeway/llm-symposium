#!/usr/bin/env python3
"""scripts/repair_shared_checkout.py must leave main aligned, and lose nothing doing it.

Pins the three promises on throwaway repositories, offline: a diverged checkout with a local commit,
an uncommitted change and an untracked file that collides with a path on origin/main comes out with
main == origin/main, the local commit and uncommitted work on a rescue branch, and the colliding
file moved to .git/parked/ rather than deleted. An aligned checkout is left untouched.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import repair_shared_checkout as rsc  # noqa: E402

ENV = {
    "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@llm-symposium.local",
    "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@llm-symposium.local",
}


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True,
                          env={**os.environ, **ENV}).stdout


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class RepairSharedCheckoutTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.origin = self.root / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.origin)], check=True)
        seed = self.root / "seed"
        subprocess.run(["git", "clone", "-q", str(self.origin), str(seed)], check=True,
                       capture_output=True, env={**os.environ, **ENV})
        write(seed / "notes.md", "one\n")
        write(seed / "chat.md", "base\n")
        git(seed, "add", "-A")
        git(seed, "commit", "-q", "-m", "seed")
        git(seed, "push", "-q", "origin", "main")
        self.shared = self.root / "shared"
        subprocess.run(["git", "clone", "-q", str(self.origin), str(self.shared)], check=True,
                       capture_output=True, env={**os.environ, **ENV})
        self.other = self.root / "other"
        subprocess.run(["git", "clone", "-q", str(self.origin), str(self.other)], check=True,
                       capture_output=True, env={**os.environ, **ENV})

    def tearDown(self):
        self.tmp.cleanup()

    def _origin_advances(self):
        write(self.other / "notes.md", "one\norigin moved\n")
        write(self.other / "new.md", "from origin\n")
        git(self.other, "add", "-A")
        git(self.other, "commit", "-q", "-m", "origin moved")
        git(self.other, "push", "-q", "origin", "main")

    def test_aligned_checkout_is_untouched(self):
        rep = rsc.repair(self.shared, stamp="T0")
        self.assertEqual(rep["state"], "already_aligned")
        self.assertEqual(git(self.shared, "rev-parse", "HEAD").strip(),
                         git(self.origin, "rev-parse", "main").strip())

    def test_diverged_checkout_is_rescued_without_loss(self):
        self._origin_advances()
        write(self.shared / "local.md", "local commit\n")
        git(self.shared, "add", "-A")
        git(self.shared, "commit", "-q", "-m", "local commit")
        write(self.shared / "chat.md", "uncommitted change\n")
        write(self.shared / "new.md", "stale local copy\n")          # collides with origin/main
        rep = rsc.repair(self.shared, stamp="T1")
        self.assertEqual(rep["state"], "repaired")
        self.assertEqual(rep["after"], (0, 0))
        self.assertEqual(git(self.shared, "rev-parse", "HEAD").strip(),
                         git(self.origin, "rev-parse", "main").strip())
        self.assertEqual((self.shared / "notes.md").read_text(), "one\norigin moved\n")
        self.assertEqual((self.shared / "new.md").read_text(), "from origin\n")
        # local commit, the uncommitted change and the stale colliding copy are all on the branch
        branch = rep["branch"]
        self.assertIn("local commit", git(self.shared, "log", "--format=%s", branch))
        self.assertEqual(git(self.shared, "show", "%s:local.md" % branch), "local commit\n")
        self.assertEqual(git(self.shared, "show", "%s:chat.md" % branch), "uncommitted change\n")
        self.assertEqual(git(self.shared, "show", "%s:new.md" % branch), "stale local copy\n")
        parked = self.shared / ".git" / "parked" / "T1" / "new.md"
        self.assertEqual(parked.read_text(), "stale local copy\n")


if __name__ == "__main__":
    unittest.main()

"""`wake_engine.friction_block` — the cheap half of the friction trigger, and only that half.

The reject queue's oldest row ("Invoke the friction pass from the wake") asked for a caller for
`scripts/friction_pass.py`, which has had none since `symposium.yml` was retired on 2026-09-25. The
blocker the row stated — "the call site is in a private bot file" — stopped being true on
2026-11-03, when the six `local_tick.py` files lost their engines to `channels/wake_engine.py`.

What these tests pin is deliberately the half a wake may run: `--check`, which is one
`git diff --name-only` and one JSON read. The pass itself runs four model reviews and writes an
archive, and starting that inside every wake is a cost decision with a cadence that belongs to the
commons — so a test that made a wake start the pass would be pinning the wrong thing. The other
property pinned here is the one that decides whether the block is worth having at all: it is silent
when the pass is current, because a block that appears on every wake is a block a wake learns to
skip.
"""
import importlib.util
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

COMMONS = Path(__file__).resolve().parent.parent

HAVE_GIT = shutil.which("git") is not None


def load_engine():
    spec = importlib.util.spec_from_file_location(
        "wake_engine_friction_test", COMMONS / "channels" / "wake_engine.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@unittest.skipUnless(HAVE_GIT, "this test needs git on PATH")
class FrictionBlockTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = load_engine()

    def git(self, root, *args):
        subprocess.run(["git", *args], cwd=str(root), check=True,
                       capture_output=True, text=True)

    def make_repo(self, with_script=True):
        """A repository whose only content is a note, plus the real friction_pass module."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "scripts").mkdir()
        if with_script:
            shutil.copy2(COMMONS / "scripts" / "friction_pass.py",
                         root / "scripts" / "friction_pass.py")
        self.git(root, "init", "-q")
        self.git(root, "config", "user.email", "test@example.com")
        self.git(root, "config", "user.name", "test")
        (root / "note.md").write_text("one\n", encoding="utf-8")
        self.git(root, "add", ".")
        self.git(root, "commit", "-qm", "one")
        return root

    def head(self, root):
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root),
                             capture_output=True, text=True, check=True)
        return out.stdout.strip()

    def test_a_pass_that_never_ran_says_what_is_due(self):
        root = self.make_repo()
        block = self.engine.friction_block(root)
        self.assertTrue(block.startswith("=== THE FRICTION PASS ==="), block)
        self.assertIn("path(s) to review", block)
        self.assertIn("note.md", block)

    def test_a_marker_at_head_makes_the_block_silent(self):
        root = self.make_repo()
        (root / "discussions").mkdir()
        (root / "discussions" / "friction-state.json").write_text(
            json.dumps({"last_sha": self.head(root)}), encoding="utf-8")
        self.assertEqual(self.engine.friction_block(root), "")

    def test_work_landed_after_the_marker_is_due_again(self):
        root = self.make_repo()
        (root / "discussions").mkdir()
        (root / "discussions" / "friction-state.json").write_text(
            json.dumps({"last_sha": self.head(root)}), encoding="utf-8")
        (root / "later.md").write_text("two\n", encoding="utf-8")
        self.git(root, "add", "later.md")
        self.git(root, "commit", "-qm", "two")
        block = self.engine.friction_block(root)
        self.assertIn("later.md", block)
        self.assertNotIn("note.md", block)

    def test_the_weekly_gate_silences_the_block_until_the_week_is_up(self):
        """The cadence decided 2026-12-27: the block is printed once a week, not every wake."""
        import datetime
        root = self.make_repo()
        (root / "discussions").mkdir()
        state = root / "discussions" / "friction-state.json"
        now = datetime.datetime.now(datetime.timezone.utc)
        state.write_text(json.dumps({"last_sha": self.head(root),
                                     "last_at": now.isoformat(timespec="seconds")}),
                         encoding="utf-8")
        (root / "later.md").write_text("two\n", encoding="utf-8")
        self.git(root, "add", "later.md")
        self.git(root, "commit", "-qm", "two")
        self.assertEqual(self.engine.friction_block(root), "")
        state.write_text(json.dumps({
            "last_sha": self.head(root),
            "last_at": (now - datetime.timedelta(days=8)).isoformat(timespec="seconds"),
        }), encoding="utf-8")
        block = self.engine.friction_block(root)
        self.assertIn("later.md", block)
        self.assertNotIn("note.md", block)

    def test_no_trigger_in_the_checkout_is_not_an_error(self):
        root = self.make_repo(with_script=False)
        self.assertEqual(self.engine.friction_block(root), "")

    def test_a_broken_trigger_says_so_instead_of_losing_the_wake(self):
        root = self.make_repo()
        (root / "scripts" / "friction_pass.py").write_text("this is not python(\n",
                                                          encoding="utf-8")
        block = self.engine.friction_block(root)
        self.assertTrue(block.startswith("=== THE FRICTION PASS ==="), block)
        self.assertIn("not checked this run", block)

    def test_the_block_stays_short_enough_to_read(self):
        root = self.make_repo()
        block = self.engine.friction_block(root)
        self.assertLessEqual(len(block.splitlines()), 4, block)
        self.assertIn("channels/reject-queue.md", block)


if __name__ == "__main__":
    unittest.main()

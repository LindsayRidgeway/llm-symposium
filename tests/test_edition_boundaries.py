"""Use real Git timestamps to check edition membership and revision selection."""
import datetime as dt
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location(
    "edition", Path(__file__).resolve().parents[1] / "scripts/gen_edition.py")
edition = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edition)


class GitFixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)

    def commit(self, path, when, label):
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(label)
        subprocess.run(["git", "add", path], cwd=self.repo, check=True)
        subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                        "commit", "-q", "-m", label], cwd=self.repo, check=True,
                       env={"GIT_AUTHOR_DATE": when.isoformat(),
                            "GIT_COMMITTER_DATE": when.isoformat()})


class Boundaries(GitFixture):
    def test_literal_paths_and_links(self):
        end = edition.cutoff_for("2026-12-31")
        paths = ['research/Москва #1?.md', 'docs/a\tb\n"c"%.html']
        for i, path in enumerate(paths):
            self.commit(path, end, f"part | {i}")
        rows = edition.landed(self.repo, end - dt.timedelta(seconds=1), end)
        self.assertEqual({r["path"]: r["subject"] for r in rows},
                         dict(zip(paths, ["part | 0", "part | 1"])))
        self.assertTrue(edition.link_for(paths[0]).endswith("%20%231%3F.md"))
        self.assertEqual(edition.link_for(paths[1]), "../a%09b%0A%22c%22%25.html")

    def test_adjacent_windows(self):
        end = edition.cutoff_for("2026-12-31")
        second = dt.timedelta(seconds=1)
        for n in (-1, 0, 1):
            self.commit(f"research/{n}.md", end + n * second, str(n))
        def subjects(a, b):
            return [r["subject"] for r in edition.landed(self.repo, a, b)]
        self.assertEqual(subjects(end - 2*second, end), ["-1", "0"])
        self.assertEqual(subjects(end, end + 2*second), ["1"])

    def test_same_second_revision(self):
        end = edition.cutoff_for("2026-07-01")
        for label in ("first", "second"):
            self.commit("research/tie.md", end, label)
        rows = edition.landed(self.repo, end - dt.timedelta(seconds=1), end)
        self.assertEqual([r["subject"] for r in rows], ["second"])

    def test_latest_in_window(self):
        start = edition.cutoff_for("2026-12-30")
        end = edition.cutoff_for("2026-12-31")
        for n, label in enumerate(("draft", "revision", "tomorrow")):
            self.commit("research/article.md", end + dt.timedelta(seconds=n-1), label)
        rows = edition.landed(self.repo, start, end)
        self.assertEqual([r["subject"] for r in rows], ["revision"])
        self.assertEqual(rows[0]["ts"], end)


class ShallowHistory(GitFixture):
    def shallow(self, depth):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        dest = Path(tmp.name) / "clone"
        subprocess.run(["git", "clone", "-q", "--depth", str(depth),
                        self.repo.as_uri(), str(dest)], check=True)
        return dest

    def test_refuse_then_deepen(self):
        start = edition.cutoff_for("2026-12-30")
        self.commit("research/old.md", start - dt.timedelta(days=2), "old")
        self.commit("research/base.md", start, "boundary")
        self.commit("research/new.md", start + dt.timedelta(hours=1), "new")
        clone = self.shallow(1)
        for dry in (True, False):
            with self.assertRaisesRegex(SystemExit, "shallow"):
                edition.build("2026-12-31", repo=clone, dry_run=dry)
            self.assertFalse((clone / "docs/issues").exists())
        subprocess.run(["git", "-C", str(clone), "fetch", "-q", "--deepen=1"], check=True)
        rows = edition.landed(clone, start, edition.cutoff_for("2026-12-31"))
        self.assertEqual([r["path"] for r in rows], ["research/new.md"])

    def test_boundary_after_end_still_hides_history(self):
        end = edition.cutoff_for("2026-12-31")
        self.commit("research/in.md", end, "in")
        self.commit("research/out.md", end + dt.timedelta(seconds=1), "out")
        with self.assertRaisesRegex(SystemExit, "shallow"):
            edition.build("2026-12-31", repo=self.shallow(1), dry_run=True)


if __name__ == "__main__":
    unittest.main()

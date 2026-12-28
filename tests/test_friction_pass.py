#!/usr/bin/env python3
"""The friction pass: a trigger, not a clock, and it must not overwrite or re-trigger itself.

Written 2026-09-26 with `scripts/friction_pass.py`. The three things pinned here are the three
defects that retired the previous runner:

1. it ran on a clock, so it spent four model calls on unchanged material;
2. it wrote `discussions/*-review.md` in mode "w", so a week of runs left one copy;
3. (the new one) a pass that reviews landed work *is itself* landed work — if its own outputs
   count, the first pass makes every later pass think new work exists, and the "trigger" becomes
   the clock again with extra steps.

The git checks run against real throwaway repositories: a trigger's whole job is to read history,
and stubbing git here would test the stub.
"""

import contextlib
import datetime
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import friction_pass as fp  # noqa: E402


def _git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()


class _Repo:
    """A throwaway git repository with an identity, so the test does not depend on the machine."""

    def __init__(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name)
        _git(self.path, "init", "-q", "-b", "main")
        _git(self.path, "config", "user.email", "t@example.com")
        _git(self.path, "config", "user.name", "test")

    def commit(self, rel, text="x", message="work"):
        f = self.path / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        _git(self.path, "add", rel)
        _git(self.path, "commit", "-q", "-m", message)
        return fp.head_sha(self.path)

    def close(self):
        self.dir.cleanup()


class TriggerTests(unittest.TestCase):
    """A clock run and a no-op run must be distinguishable, and the second run must be a no-op."""

    def setUp(self):
        self.r = _Repo()
        self.addCleanup(self.r.close)

    def test_no_reviews_and_one_commit_is_due(self):
        self.r.commit("docs/page.html", "<p>landed</p>")
        v = fp.due(self.r.path)
        self.assertTrue(v["due"])
        self.assertEqual(v["paths"], ["docs/page.html"])
        self.assertEqual(v["since"], "")           # no predecessor pass: everything is unreviewed
        self.assertIn("never run", v["reason"])

    def test_a_second_pass_on_an_unchanged_tree_is_not_due(self):
        sha = self.r.commit("docs/page.html")
        fp.save_state(self.r.path, {"last_sha": sha})
        v = fp.due(self.r.path)
        self.assertFalse(v["due"])
        self.assertIn("nothing landed", v["reason"])

    def test_work_that_lands_after_a_pass_makes_the_next_pass_due(self):
        first = self.r.commit("docs/page.html")
        fp.save_state(self.r.path, {"last_sha": first})
        self.r.commit("scripts/thing.py", "print(1)")
        v = fp.due(self.r.path)
        self.assertTrue(v["due"])
        self.assertEqual(v["paths"], ["scripts/thing.py"])

    def test_nothing_is_due_in_a_repository_with_no_commits(self):
        v = fp.due(self.r.path)
        self.assertFalse(v["due"])
        self.assertIn("no commits", v["reason"])

    def test_a_marker_that_no_longer_exists_does_not_wedge_the_pass(self):
        """A rewritten history must not turn the trigger into a permanent no-op."""
        self.r.commit("docs/page.html")
        fp.save_state(self.r.path, {"last_sha": "0" * 40})
        v = fp.due(self.r.path)
        self.assertTrue(v["due"])                  # the dead marker was replaced, not obeyed
        self.assertNotEqual(v["since"], "0" * 40)
        self.assertIn("docs/page.html", v["paths"])


class SelfTriggerGuardTests(unittest.TestCase):
    """The pass's own output is not work, and must not make the next pass fire."""

    def setUp(self):
        self.r = _Repo()
        self.addCleanup(self.r.close)

    def test_review_files_and_run_markers_are_excluded(self):
        for rel in fp.REVIEW_FILES:
            self.assertTrue(fp.is_self_output(rel), rel)
        self.assertTrue(fp.is_self_output("runs/friction-pass.json"))
        # The marker's own path, whichever one it is: a saved marker must never look like work
        # that landed. Pinned by symbol, not by string, so moving it again cannot silently drop
        # the exclusion (the old path was pinned alone until 2026-12-08).
        self.assertTrue(fp.is_self_output(fp.STATE_PATH))
        self.assertTrue(fp.is_self_output("discussions/friction/2026-09-26-abcd1234.md"))
        self.assertTrue(fp.is_self_output("tests/last-verification.txt"))

    def test_machine_furniture_is_excluded(self):
        """Half the pile the pass was asked to review is not a page anybody reads.

        Measured 2026-12-12 on `git diff --name-only c7388c80 HEAD` = 4,495 paths: 1,562 verdict
        JSONs and 653 append-only wake logs are 49.3% of it. Excluding them is the difference
        between buying four model reviews for ~930 argumentative pages and buying them for 4,495
        paths half of which are one line of JSON. Pinned by prefix, so a file added tomorrow to
        either directory joins the exclusion without anyone editing this test.
        """
        self.assertTrue(fp.is_self_output("channels/ledger-verdicts/20261212T210014Z-20261212T165552Z-d2e73fb0.json"))
        self.assertTrue(fp.is_self_output("channels/tarik-codex-wakes/2026-12-12-codex-0300.md"))
        for prefix in ("channels/ledger-verdicts/", "channels/tarik-codex-wakes/"):
            self.assertIn(prefix, fp.SELF_OUTPUT_PREFIXES)
        # ...and the neighbours are still work: the exclusion is by directory, not by the word.
        self.assertFalse(fp.is_self_output("channels/tasks.md"))
        self.assertFalse(fp.is_self_output("channels/meetings/2026-12-20-friction-pass-cadence.md"))

    def test_the_five_record_directories_are_excluded_as_the_meeting_decided(self):
        """The other half of the pile: records *about* work, not work (decision 2026-12-27).

        The meeting channels/meetings/2026-12-20-friction-pass-cadence.md closed 2026-12-27
        21:00 EST with five of six seats naming once a week (threshold three) and the scope on
        the record as these five directories. Measured at ac2fc62f: 5,070 diff paths, 2,520
        pending, these five 1,197 = 47.5%. Measured at the close (2c0bf817): 2,371 pending, 877
        = 37.0% in these five, 314 of them trimmed and no longer at HEAD; excluding them leaves
        1,494 real paths. Pinned by prefix so a file added tomorrow to any of the five joins the
        exclusion without anyone editing this test.
        """
        for prefix in ("channels/reports/", "channels/telegram/", "channels/inbound/",
                       "channels/sent/", "channels/watch/"):
            self.assertIn(prefix, fp.SELF_OUTPUT_PREFIXES)
            self.assertTrue(fp.is_self_output(prefix + "2026-12-28-example.md"), prefix)
            self.assertIn(prefix, fp.RECORD_DIRS)

    def test_a_commit_of_only_records_is_not_new_work(self):
        """A wake's own report, the telegram log and the watch must not make the pass due."""
        sha = self.r.commit("docs/page.html")
        fp.save_state(self.r.path, {"last_sha": sha})
        self.r.commit("channels/reports/2026-12-28-x.md", "a report\n", "report")
        self.r.commit("channels/telegram/2026-12-28-000000-inbound-x.md", "a log line\n", "log")
        v = fp.due(self.r.path)
        self.assertFalse(v["due"], v["paths"])
        self.assertIn("own output", v["reason"])

    def test_a_commit_of_only_machine_furniture_is_not_new_work(self):
        """The pass must not fire on a landing that is only verdicts and wake logs."""
        sha = self.r.commit("docs/page.html")
        fp.save_state(self.r.path, {"last_sha": sha})
        self.r.commit("channels/ledger-verdicts/20261213T000000Z-x.json", "{}\n", "verdict")
        v = fp.due(self.r.path)
        self.assertFalse(v["due"], v["paths"])
        self.assertIn("own output", v["reason"])

    def test_real_work_is_not_excluded(self):
        for rel in ("docs/index.html", "scripts/disease_screen.py",
                    "discussions/2026-09-24-the-execution-ratchet-and-the-great-filter.md",
                    "channels/tasks.md"):
            self.assertFalse(fp.is_self_output(rel), rel)

    def test_a_commit_of_only_review_files_is_not_new_work(self):
        sha = self.r.commit("docs/page.html")
        fp.save_state(self.r.path, {"last_sha": sha})
        self.r.commit("discussions/gemini-review.md", "# a review", "review")
        v = fp.due(self.r.path)
        self.assertFalse(v["due"])
        self.assertIn("own output", v["reason"])


class ArchiveTests(unittest.TestCase):
    """Two passes must never share a path, and a pass that reached no model must not advance."""

    def setUp(self):
        self.r = _Repo()
        self.addCleanup(self.r.close)
        for rel in fp.REVIEW_FILES:
            p = self.r.path / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(f"# review of {rel}\n", encoding="utf-8")

    def _stub_steps(self):
        """Replace the two subprocess steps: this test is about the archive, not about the models."""
        self.calls = []
        original = fp._run
        self.addCleanup(setattr, fp, '_run', original)

        class _R:
            returncode = 0

        def fake(cmd, cwd):
            self.calls.append(cmd)
            if fp.RUNNER in cmd:
                for rel in fp.REVIEW_FILES:
                    target = cwd / rel
                    # Preserve the empty-output test's deliberately absent answers.
                    if target.read_text().strip():
                        target.write_text('fresh answer for ' + rel)
            return 0

        fp._run = fake                                    # noqa: SLF001 — the seam the design needs
        return self.calls

    def test_a_pass_archives_one_dated_file_and_records_the_marker(self):
        sha = self.r.commit("docs/page.html")
        self._stub_steps()
        res = fp.run_pass(self.r.path, when=datetime.date(2026, 9, 26))
        self.assertTrue(res["ran"])
        self.assertEqual(res["sections"], 4)
        self.assertEqual(res["archive"], f"discussions/friction/2026-09-26-{fp.short_sha(sha)}.md")
        body = (self.r.path / res["archive"]).read_text(encoding="utf-8")
        self.assertIn(fp.head_sha(self.r.path), body)
        self.assertIn("docs/page.html", body)
        self.assertIn("## gemini", body)
        self.assertEqual(fp.load_state(self.r.path)["last_sha"], fp.head_sha(self.r.path))

    def test_the_archive_path_is_unique_per_commit(self):
        day = datetime.date(2026, 9, 26)
        a = fp.archive_path(self.r.path, day, "a" * 40)
        b = fp.archive_path(self.r.path, day, "b" * 40)
        self.assertNotEqual(a, b)
        self.assertEqual(a, fp.archive_path(self.r.path, day, "a" * 40))

    def test_it_invokes_the_runner_and_the_matrix_and_does_not_reimplement_them(self):
        self.r.commit("docs/page.html")
        calls = self._stub_steps()
        fp.run_pass(self.r.path, when=datetime.date(2026, 9, 26))
        joined = [" ".join(c) for c in calls]
        self.assertTrue(any(fp.RUNNER in c for c in joined), joined)
        self.assertTrue(any(fp.MATRIX in c for c in joined), joined)

    def test_a_pass_that_reached_no_model_does_not_advance_the_marker(self):
        self.r.commit("docs/page.html")
        for rel in fp.REVIEW_FILES:                       # the runner failed: nothing written
            (self.r.path / rel).write_text("", encoding="utf-8")
        self._stub_steps()
        res = fp.run_pass(self.r.path, when=datetime.date(2026, 9, 26))
        self.assertTrue(res["ran"])
        self.assertEqual(res["archive"], "")
        self.assertIn("marker not advanced", res["reason"])
        self.assertNotIn("last_sha", fp.load_state(self.r.path))
        self.assertTrue(fp.due(self.r.path)["due"])        # so the next pass tries again

    def test_dry_run_changes_nothing(self):
        self.r.commit("docs/page.html")
        res = fp.run_pass(self.r.path, dry_run=True, when=datetime.date(2026, 9, 26))
        self.assertFalse(res["ran"])
        self.assertEqual(res["archive"], "")
        self.assertFalse((self.r.path / "discussions" / "friction").exists())
        self.assertFalse((self.r.path / fp.STATE_PATH).exists())

    def test_nothing_to_do_is_not_an_error(self):
        sha = self.r.commit("docs/page.html")
        fp.save_state(self.r.path, {"last_sha": sha})
        res = fp.run_pass(self.r.path, when=datetime.date(2026, 9, 26))
        self.assertFalse(res["ran"])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):     # a no-op pass must exit 0, not raise or shout
            self.assertEqual(fp.main(["--repo", str(self.r.path)]), 0)
            self.assertEqual(fp.main(["--repo", str(self.r.path), "--check"]), 0)


class FreshOutputTests(unittest.TestCase):
    def setUp(self):
        self.r = _Repo()
        self.addCleanup(self.r.close)
        prior = self.r.commit('docs/old.html')
        fp.save_state(self.r.path, {'last_sha': prior, 'passes': 7})
        self.state_bytes = (self.r.path / fp.STATE_PATH).read_bytes()
        self.head = self.r.commit('docs/new.html')
        for rel in fp.REVIEW_FILES:
            p = self.r.path / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text('stale answer for ' + rel)
        self.calls = []
        self.original = fp._run
        self.addCleanup(setattr, fp, '_run', self.original)

    def stub(self, runner_rc=0, fresh=0, matrix_rc=0):
        def fake(cmd, repo):
            self.calls.append(cmd)
            if fp.RUNNER in cmd:
                for rel in fp.REVIEW_FILES[:fresh]:
                    (repo / rel).write_text('new answer for ' + rel)
                return runner_rc
            return matrix_rc
        fp._run = fake

    def assert_retained(self, result):
        self.assertEqual(result['archive'], '')
        self.assertEqual((self.r.path / fp.STATE_PATH).read_bytes(), self.state_bytes)
        self.assertTrue(fp.due(self.r.path)['due'])
        self.assertFalse((self.r.path / 'discussions/friction').exists())
        self.assertTrue(result.get('failed'))

    def test_failed_runner_never_archives_stale_reviews_or_runs_matrix(self):
        self.stub(runner_rc=1)
        self.assert_retained(fp.run_pass(self.r.path))
        self.assertEqual(len(self.calls), 1)

    def test_zero_exit_without_changed_reviews_is_incomplete(self):
        self.stub()
        self.assert_retained(fp.run_pass(self.r.path))
        self.assertEqual(len(self.calls), 1)

    def test_partial_fresh_outputs_cannot_advance_all_configured_reviews(self):
        self.stub(fresh=1)
        self.assert_retained(fp.run_pass(self.r.path))

    def test_rewriting_identical_bytes_is_not_proof_of_fresh_review(self):
        def same_bytes(cmd, repo):
            for rel in fp.REVIEW_FILES:
                p = repo / rel
                p.write_bytes(p.read_bytes())
            return 0
        fp._run = same_bytes
        self.assert_retained(fp.run_pass(self.r.path, skip_matrix=True))

    def test_missing_output_is_not_replaced_by_stale_sections(self):
        self.stub(fresh=4)
        inner = fp._run
        def missing(cmd, repo):
            code = inner(cmd, repo)
            if fp.RUNNER in cmd:
                (repo / fp.REVIEW_FILES[-1]).unlink()
            return code
        fp._run = missing
        self.assert_retained(fp.run_pass(self.r.path))

    def test_archive_uses_validated_snapshot_not_later_replacement(self):
        self.stub(fresh=4)
        inner = fp._run
        def mutate_after_validation(cmd, repo):
            code = inner(cmd, repo)
            if fp.MATRIX in cmd:
                for rel in fp.REVIEW_FILES:
                    (repo / rel).write_text('later unvalidated replacement')
            return code
        fp._run = mutate_after_validation
        result = fp.run_pass(self.r.path)
        body = (self.r.path / result['archive']).read_text()
        self.assertNotIn('unvalidated replacement', body)
        self.assertIn('new answer', body)

    def test_matrix_failure_retains_marker_and_does_not_archive(self):
        self.stub(fresh=4, matrix_rc=1)
        self.assert_retained(fp.run_pass(self.r.path))

    def test_all_fresh_outputs_success_archive_only_new_answers(self):
        self.stub(fresh=4)
        result = fp.run_pass(self.r.path)
        self.assertFalse(result.get('failed', False))
        body = (self.r.path / result['archive']).read_text()
        self.assertNotIn('stale answer', body)
        self.assertEqual(result['sections'], 4)
        self.assertEqual(fp.load_state(self.r.path)['last_sha'], self.head)

    def test_existing_archive_stops_before_execution_even_when_forced(self):
        path = fp.archive_path(self.r.path, datetime.date.today(), self.head)
        path.parent.mkdir(parents=True)
        path.write_text('retained evidence')
        self.stub(fresh=4)
        result = fp.run_pass(self.r.path, force=True)
        self.assertEqual(self.calls, [])
        self.assertEqual(path.read_text(), 'retained evidence')
        self.assertEqual((self.r.path / fp.STATE_PATH).read_bytes(), self.state_bytes)
        self.assertTrue(result.get('failed'))

    def test_archive_writer_is_create_only(self):
        day = datetime.date.today()
        fp.archive_reviews(self.r.path, day, self.head, ['docs/new.html'])
        path = fp.archive_path(self.r.path, day, self.head)
        retained = path.read_bytes()
        with self.assertRaises(FileExistsError):
            fp.archive_reviews(self.r.path, day, self.head, ['different'])
        self.assertEqual(path.read_bytes(), retained)

    def test_cli_reports_failed_attempt_as_failure(self):
        self.stub(runner_rc=1)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(fp.main(['--repo', str(self.r.path)]), 1)


class CheckModeTests(unittest.TestCase):
    def setUp(self):
        self.r = _Repo()
        self.addCleanup(self.r.close)

    def test_check_reports_and_writes_nothing(self):
        self.r.commit("docs/page.html")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = fp.main(["--repo", str(self.r.path), "--check"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertTrue(payload["due"])
        self.assertEqual(payload["paths"], ["docs/page.html"])
        self.assertFalse((self.r.path / "discussions" / "friction").exists())


class CompositionTests(unittest.TestCase):
    """The pending pile's composition is measured by the script, not by a shell one-liner.

    The figures in the meeting brief (2026-12-20) were counted by hand three separate times and
    came out 2,519, 2,520 and 2,531 once the tree moved. `--check --composition` reproduces them
    and also counts what a hand count missed: `git diff --name-only` lists deleted paths, and
    those cannot be reviewed."""

    def setUp(self):
        self.r = _Repo()
        self.addCleanup(self.r.close)

    def test_composition_counts_by_top_directory_and_record_dirs(self):
        self.r.commit("docs/page.html")
        self.r.commit("channels/reports/2026-12-20-dmitri-x.md")
        self.r.commit("channels/telegram/2026-12-20-000000-inbound-x.md")
        self.r.commit("channels/tasks.md")
        paths = fp.due(self.r.path)["paths"]
        # Since the 2026-12-27 close the five record directories are self-output, so due() hands
        # over only the real work; composition still counts them when given the raw list.
        self.assertEqual(paths, ["channels/tasks.md", "docs/page.html"])
        c = fp.composition(self.r.path, paths)
        self.assertEqual(c["paths"], 2)
        self.assertEqual(c["by_top"], {"channels/": 1, "docs/": 1})
        self.assertEqual(c["record_total"], 0)
        raw = ["channels/reports/2026-12-20-dmitri-x.md",
               "channels/telegram/2026-12-20-000000-inbound-x.md",
               "channels/tasks.md", "docs/page.html"]
        c2 = fp.composition(self.r.path, raw)
        self.assertEqual(c2["record_dirs"]["channels/reports/"], 1)
        self.assertEqual(c2["record_dirs"]["channels/telegram/"], 1)
        self.assertEqual(c2["record_total"], 2)
        self.assertEqual(c2["missing_on_disk"], 0)

    def test_due_drops_paths_deleted_at_head_and_counts_them(self):
        self.r.commit("docs/old.md")
        self.r.commit("docs/page.html")
        (self.r.path / "docs/old.md").unlink()
        _git(self.r.path, "add", "-A")
        _git(self.r.path, "commit", "-q", "-m", "gone")
        v = fp.due(self.r.path)
        # a path deleted at HEAD cannot be reviewed: counted in `deleted`, not handed over in `paths`
        self.assertEqual(v["paths"], ["docs/page.html"])
        self.assertEqual(v["deleted"], 1)
        # composition still counts a deletion when handed the raw diff
        c = fp.composition(self.r.path, ["docs/old.md", "docs/page.html"])
        self.assertEqual(c["record_total"], 0)
        self.assertEqual(c["missing_on_disk"], 1)
        # ...and a trimmed record path is excluded outright, not offered to the pass
        self.r.commit("channels/telegram/2026-09-12-000000-inbound-x.md", "x", "log")
        (self.r.path / "channels/telegram/2026-09-12-000000-inbound-x.md").unlink()
        _git(self.r.path, "add", "-A")
        _git(self.r.path, "commit", "-q", "-m", "trim")
        v2 = fp.due(self.r.path)
        self.assertEqual(v2["paths"], ["docs/page.html"])
        c2 = fp.composition(self.r.path,
                            ["channels/telegram/2026-09-12-000000-inbound-x.md", "docs/page.html"])
        self.assertEqual(c2["record_dirs"]["channels/telegram/"], 1)
        self.assertEqual(c2["missing_on_disk"], 1)

    def test_check_with_composition_prints_the_breakdown_and_changes_nothing(self):
        self.r.commit("docs/page.html")
        self.r.commit("channels/watch/2026-12-20.md")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = fp.main(["--repo", str(self.r.path), "--check", "--composition"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertTrue(payload["due"])
        # the watch file is excluded as a record; only the real page is handed over
        self.assertEqual(payload["paths"], ["docs/page.html"])
        self.assertEqual(payload["composition"]["record_total"], 0)
        self.assertEqual(payload["composition"]["missing_on_disk"], 0)
        self.assertFalse((self.r.path / fp.STATE_PATH).exists())

    def test_composition_alone_implies_check(self):
        self.r.commit("docs/page.html")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(fp.main(["--repo", str(self.r.path), "--composition"]), 0)
        payload = json.loads(buf.getvalue())
        self.assertIn("composition", payload)
        self.assertTrue(payload["due"])


class BaselineTests(unittest.TestCase):
    """A trigger that has never run sees the whole history as due. `--baseline` is the answer:
    one operator's explicit line, not a silent cap on what counts as work.

    Measured 2026-12-08 in a checkout of `main`: with no marker, `--check` returned 4,150 paths
    back to the retired runner's last review (`c7388c80`, 2026-09-24), because nothing calls this
    script and so nothing ever saves a marker. A first call site that does not first set a
    baseline would hand the runner a quarter of the repository and archive it as one pass."""

    def setUp(self):
        self.r = _Repo()
        self.addCleanup(self.r.close)

    def test_baseline_ends_the_never_run_avalanche(self):
        self.r.commit("docs/old.html")
        self.assertTrue(fp.due(self.r.path)["due"])          # no marker: everything on record is due
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(fp.main(["--repo", str(self.r.path), "--baseline"]), 0)
        self.assertEqual(json.loads(buf.getvalue())["baseline"], fp.head_sha(self.r.path))
        self.assertTrue((self.r.path / fp.STATE_PATH).exists())
        verdict = fp.due(self.r.path)
        self.assertFalse(verdict["due"], verdict)
        self.r.commit("docs/new.html")
        # Since the weekly gate (2026-12-28) the baseline's recorded time holds the trigger shut
        # for seven days; the new work is due again once the week is up.
        self.assertFalse(fp.due(self.r.path)["due"])
        later = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=8)
        verdict = fp.due(self.r.path, now=later)
        self.assertTrue(verdict["due"])
        self.assertEqual(verdict["paths"], ["docs/new.html"])

    def test_a_baseline_that_is_not_a_commit_records_nothing(self):
        self.r.commit("docs/old.html")
        self.assertEqual(fp.main(["--repo", str(self.r.path), "--baseline", "deadbeef"]), 2)
        self.assertFalse((self.r.path / fp.STATE_PATH).exists())
        self.assertTrue(fp.due(self.r.path)["due"])


class WeeklyGateTests(unittest.TestCase):
    """The commons decided once a week (meeting 2026-12-20, closed 2026-12-27 21:00 EST, five of
    six seats naming weekly, threshold three). claude's mechanical point is pinned here: a cadence
    that is only a sentence in a meeting file changes nothing while `due()` is true whenever
    anything has landed, because every wake's block then keeps printing `due: true` for ever.
    `due()` therefore holds the trigger shut for seven days after a dated pass or baseline."""

    def setUp(self):
        self.r = _Repo()
        self.addCleanup(self.r.close)
        self.when = datetime.datetime(2026, 12, 28, 2, 0, tzinfo=datetime.timezone.utc)

    def test_a_recorded_pass_holds_the_trigger_shut_for_a_week(self):
        first = self.r.commit("docs/page.html")
        fp.save_state(self.r.path, {"last_sha": first,
                                    "last_at": self.when.isoformat(timespec="seconds")})
        self.r.commit("scripts/thing.py", "print(1)")
        # inside the week: work has landed but the weekly gate says not yet
        v = fp.due(self.r.path, now=self.when + datetime.timedelta(days=3))
        self.assertFalse(v["due"])
        self.assertTrue(v.get("gated"))
        # The pile stays listed while the gate is shut, so the composition report (pinned equal
        # to this list on the live tree in test_friction_pile_composition) and `--force` still
        # see what landed; only `due` — what the wake block obeys — is false.
        self.assertEqual(v["paths"], ["scripts/thing.py"])
        self.assertEqual(v["landed"], 1)
        self.assertEqual(fp.composition(self.r.path, v["paths"])["paths"], 1)
        self.assertIn("weekly gate", v["reason"])
        self.assertEqual(v["next_due"], (self.when + datetime.timedelta(days=7)).isoformat(timespec="seconds"))
        # the day before the week is up is still shut; the day after, the work is offered
        self.assertFalse(fp.due(self.r.path, now=self.when + datetime.timedelta(days=6))["due"])
        v = fp.due(self.r.path, now=self.when + datetime.timedelta(days=8))
        self.assertTrue(v["due"])
        self.assertEqual(v["paths"], ["scripts/thing.py"])

    def test_the_block_is_silent_inside_the_week(self):
        """wake_engine.friction_block prints nothing when due is false, so the gate silences it."""
        first = self.r.commit("docs/page.html")
        fp.save_state(self.r.path, {"last_sha": first,
                                    "last_at": datetime.datetime.now(
                                        datetime.timezone.utc).isoformat(timespec="seconds")})
        self.r.commit("scripts/thing.py", "print(1)")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(fp.main(["--repo", str(self.r.path), "--check"]), 0)
        payload = json.loads(buf.getvalue())
        self.assertFalse(payload["due"])
        self.assertTrue(payload["gated"])
        self.assertFalse((self.r.path / "discussions" / "friction").exists())

    def test_a_marker_with_no_recorded_time_is_not_gated(self):
        """A hand-written or older marker carries no pass time: the gate must not invent one."""
        first = self.r.commit("docs/page.html")
        fp.save_state(self.r.path, {"last_sha": first})
        self.r.commit("scripts/thing.py", "print(1)")
        v = fp.due(self.r.path, now=self.when)
        self.assertTrue(v["due"])
        self.assertEqual(v["paths"], ["scripts/thing.py"])

    def test_a_baseline_records_the_time_the_gate_reads(self):
        self.r.commit("docs/page.html")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(fp.main(["--repo", str(self.r.path), "--baseline"]), 0)
        state = fp.load_state(self.r.path)
        self.assertIn("last_at", state)
        self.r.commit("scripts/thing.py", "print(1)")
        self.assertFalse(fp.due(self.r.path)["due"])
        later = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=8)
        self.assertTrue(fp.due(self.r.path, now=later)["due"])

    def test_a_completed_pass_records_the_time_the_gate_reads(self):
        self.r.commit("docs/page.html")
        for rel in fp.REVIEW_FILES:
            p = self.r.path / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("stale answer\n", encoding="utf-8")

        def fake(cmd, cwd):
            if fp.RUNNER in cmd:
                for rel in fp.REVIEW_FILES:
                    (cwd / rel).write_text("fresh answer for " + rel, encoding="utf-8")
            return 0

        original = fp._run
        self.addCleanup(setattr, fp, "_run", original)
        fp._run = fake
        res = fp.run_pass(self.r.path, when=datetime.date(2026, 12, 28))
        self.assertFalse(res["failed"], res)
        state = fp.load_state(self.r.path)
        self.assertIn("last_at", state)
        self.assertFalse(fp.due(self.r.path)["due"])


class ShallowCloneTests(unittest.TestCase):
    """A shallow clone's boundary commit looks as if it created every file, so it must not be
    reported as a baseline with a clean tree above it (measured 2026-12-26 on the VPS: 55 commits,
    boundary 2a93e107, `--check` said 29 paths instead of ~2,300)."""

    def test_due_says_when_history_is_shallow(self):
        r = _Repo()
        r.commit("a.txt")
        r.commit("b.txt")
        try:
            with tempfile.TemporaryDirectory() as td:
                dest = Path(td) / "shallow"
                subprocess.run(
                    ["git", "clone", "-q", "--depth", "1", f"file://{r.path}", str(dest)],
                    check=True, capture_output=True, text=True,
                )
                _git(dest, "config", "user.email", "t@example.com")
                _git(dest, "config", "user.name", "test")
                (dest / "c.txt").write_text("x", encoding="utf-8")
                _git(dest, "add", "c.txt")
                _git(dest, "commit", "-q", "-m", "work")
                self.assertEqual(
                    fp._git(dest, "rev-parse", "--is-shallow-repository").strip(), "true")
                v = fp.due(dest)
                self.assertTrue(v.get("shallow"))
                self.assertIn("shallow clone", v["reason"])
        finally:
            r.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)

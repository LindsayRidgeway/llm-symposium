#!/usr/bin/env python3
"""The compare-and-swap guard, and the two regenerators that now call it instead of `open(..., "w")`.

Why this file exists (2026-12-08, Dmitri). `discussions/2026-11-02-the-overwrite-was-a-scheduled-script.md`
names four writers that rebuild a shared file wholesale, and ends with the one repair they all need:

  *"read the file, hash it, write only if the hash on disk is still the hash that was read ... The
  test each site needs: a second writer changes the file between the read and the write, and the
  second writer's lines survive or the write is refused. Nothing in this repository asserts that
  today."*

On 2026-12-08 that sentence was still true, five weeks on. These tests assert it for the guard
(`scripts/cas_write.py`), for the two regenerators wired to it (`scripts/gen_index.py`,
`scripts/compile_agenda.py`), and for the sweep, which was the remaining offender when this file
was first written twelve hours earlier and is now wired to the same guard with a re-read-and-
re-derive loop (`scripts/sweep_risks.py`, `TestTheSweepCannotOverwriteSomebodyElsesEdit` below).

What is pinned:

  * a write whose expected hash still matches lands, and the file's own bytes are what was written;
  * a write whose file changed in between is REFUSED, and the second writer's content is still
    exactly what is on disk afterwards (the losing writer does not get to leave a half-file);
  * a file created by someone else between "it was absent" and "write it" is refused, not clobbered;
  * a file deleted between read and write is refused rather than recreated;
  * the guard is wired: both regenerators' source calls `write_if_unchanged`, so a later refactor
    cannot quietly put `open(path, "w")` back — the defect this file exists to keep out.

The sweep was the remaining offender and is wired as of the same date: `_save_ledger` reads
`channels/risks.md` once, hashes those bytes, derives the ledger from them, and writes only if the
hash still matches — re-reading and deriving again on a refusal rather than giving up. The tasks
block is written the same way, so a section a person adds under the fence between the read and the
write is re-spliced around instead of replaced.

Run: python3 tests/test_cas_write.py
"""
import os
import shutil
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(REPO, "scripts")
sys.path.insert(0, SCRIPTS)

from cas_write import digest, snapshot, write_if_unchanged  # noqa: E402


class Guard(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "shared.md")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def _write(self, text):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def test_a_matching_hash_lands_and_the_bytes_are_the_ones_written(self):
        self._write("first\n")
        old, sha = snapshot(self.path)
        self.assertEqual(old, "first\n")
        ok, why = write_if_unchanged(self.path, "second\n", sha)
        self.assertTrue(ok, why)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "second\n")
        self.assertEqual(snapshot(self.path)[1], digest(b"second\n"))

    def test_a_second_writer_between_read_and_write_is_not_overwritten(self):
        self._write("line a\n")
        old, sha = snapshot(self.path)
        # The other writer, inside the window this guard exists for.
        self._write("line a\nline b from the other writer\n")
        ok, why = write_if_unchanged(self.path, "line a\n", sha)
        self.assertFalse(ok)
        self.assertIn("changed after it was read", why)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "line a\nline b from the other writer\n")

    def test_refusal_leaves_no_temp_file_and_no_partial_content(self):
        self._write("keep me\n")
        _, sha = snapshot(self.path)
        self._write("changed\n")
        ok, _ = write_if_unchanged(self.path, "x" * 5000, sha)
        self.assertFalse(ok)
        self.assertEqual(sorted(os.listdir(self.dir)), ["shared.md"])
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "changed\n")

    def test_a_file_someone_else_created_is_refused_not_clobbered(self):
        _, sha = snapshot(self.path)          # absent: (None, None)
        self.assertIsNone(sha)
        self._write("created by another writer\n")
        ok, why = write_if_unchanged(self.path, "mine\n", sha)
        self.assertFalse(ok)
        self.assertIn("another writer created it first", why)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "created by another writer\n")

    def test_creating_a_file_that_is_still_absent_works(self):
        _, sha = snapshot(self.path)
        ok, why = write_if_unchanged(self.path, "new file\n", sha)
        self.assertTrue(ok, why)
        with open(self.path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "new file\n")

    def test_a_file_deleted_after_it_was_read_is_refused(self):
        self._write("here\n")
        _, sha = snapshot(self.path)
        os.unlink(self.path)
        ok, why = write_if_unchanged(self.path, "resurrected\n", sha)
        self.assertFalse(ok)
        self.assertIn("was deleted after it was read", why)
        self.assertFalse(os.path.exists(self.path))


class Wired(unittest.TestCase):
    """The guard is only worth its tests if the writers call it. These read their source."""

    SITES = {
        "gen_index.py": "governance/README.md, discussions/README.md",
        "compile_agenda.py": "channels/agenda.md",
    }

    def test_both_regenerators_call_the_guard(self):
        for name in self.SITES:
            with open(os.path.join(SCRIPTS, name), encoding="utf-8") as fh:
                src = fh.read()
            self.assertIn("from cas_write import snapshot, write_if_unchanged", src, name)
            self.assertIn("write_if_unchanged(", src, name)

    def test_both_regenerators_no_longer_open_their_target_for_writing(self):
        for name in self.SITES:
            with open(os.path.join(SCRIPTS, name), encoding="utf-8") as fh:
                src = fh.read()
            self.assertNotIn('open(path, "w"', src, name)
            self.assertNotIn('open(OUT, "w"', src, name)

    def test_refusal_is_a_named_outcome_not_a_silent_skip(self):
        for name in self.SITES:
            with open(os.path.join(SCRIPTS, name), encoding="utf-8") as fh:
                src = fh.read()
            self.assertIn("REFUSED", src, name)
            self.assertIn("return 2", src, name)


def _load_sweep(root):
    """`scripts/sweep_risks.py`, loaded with its paths pointed at a throwaway channels/ dir."""
    import importlib.util
    import pathlib
    spec = importlib.util.spec_from_file_location(
        "sweep_risks_cas_under_test", os.path.join(SCRIPTS, "sweep_risks.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    ch = pathlib.Path(root) / "channels"
    ch.mkdir(parents=True, exist_ok=True)
    m.CH = ch
    m.RISKS = ch / "risks.md"
    m.TASKS = ch / "tasks.md"
    m.ARCHIVE_DIR = ch / "risk-archive"
    m.RISKS.write_text(SWEEP_RISKS_MD, encoding="utf-8")
    m.TASKS.write_text(SWEEP_TASKS_MD, encoding="utf-8")
    return m


SWEEP_RISKS_MD = """# Risks

| ID | Risk | Flagged | Status | Owner |
| --- | ---- | ------- | ------ | ----- |
| R-001 | the first open risk | 2026-10-01 | Open | Desi |
| R-002 | the second open risk | 2026-10-02 | Open | Gemini |
| R-003 | one that is done | 2026-09-01 | Done | Tarik |
"""

SWEEP_TASKS_MD = """# Commons tasks

## Filed from the chat with the human

- [ ] something the human asked for

## Open Risks (from channels/risks.md)

*(No open risks in ledger)*

## A section below the block

- [ ] the founder's volume rule
"""


class TestTheSweepCannotOverwriteSomebodyElsesEdit(unittest.TestCase):
    """The fourth writer, wired (2026-12-08). The discussion of 2026-11-02 named four writers that
    rebuild a shared file and write it back; on 2026-12-08 two regenerators were guarded and the
    sweep — the one that runs twelve times a day from the channel poll, and the one whose whole-file
    rewrite deleted 53,793 characters on every run until 2026-11-02 — still passed the copy it had
    read back over whatever a person had written since. These tests are the assertion the
    discussion asked for at that site, and they pin the re-read-and-re-derive loop rather than a
    bare refusal, because a scheduled sweep that merely refuses stops doing its job.
    """

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.m = _load_sweep(self.tmp)

    def test_an_edit_that_lands_between_the_read_and_the_write_survives(self):
        person = "| R-777 | a risk a person filed by hand | 2026-12-08 | Open | Gemini |\n"
        calls = []

        def derive(text):
            calls.append(1)
            if len(calls) == 1:
                # The person's edit lands after the sweep has read the ledger and hashed it.
                self.m.RISKS.write_text(self.m.RISKS.read_text(encoding="utf-8") + person,
                                        encoding="utf-8")
            return self.m.rebuild_ledger(text, {})

        outcome, closed = self.m._save_ledger(derive)
        self.assertEqual("written", outcome)
        self.assertEqual(2, len(calls), "the sweep did not re-read and derive again after a refusal")
        final = self.m.RISKS.read_text(encoding="utf-8")
        self.assertIn("a risk a person filed by hand", final, "the person's row was overwritten")
        self.assertNotIn("R-003", final, "the retirement the sweep was doing did not land")

    def test_five_refusals_write_nothing_and_say_so(self):
        def derive(text):
            self.m.RISKS.write_text(self.m.RISKS.read_text(encoding="utf-8") + "\n",
                                    encoding="utf-8")
            return self.m.rebuild_ledger(text, {})

        outcome, _ = self.m._save_ledger(derive, attempts=5)
        self.assertEqual("refused", outcome)
        self.assertIn("R-003", self.m.RISKS.read_text(encoding="utf-8"),
                      "a refused sweep wrote the ledger anyway")

    def test_a_closed_row_is_retired_and_archived_in_one_pass(self):
        self.assertEqual(0, self.m.main())
        final = self.m.RISKS.read_text(encoding="utf-8")
        self.assertNotIn("R-003", final)
        self.assertIn("R-001", final)
        archive = self.m.ARCHIVE_DIR / "2026.md"
        self.assertTrue(archive.exists(), "the closed row was retired and then lost")
        self.assertIn("one that is done", archive.read_text(encoding="utf-8"))

    def test_the_tasks_block_re_splices_around_a_section_added_under_it(self):
        real = self.m.split_block
        calls = []

        def splicing(raw):
            result = real(raw)
            if not calls:
                calls.append(1)
                self.m.TASKS.write_text(
                    self.m.TASKS.read_text(encoding="utf-8")
                    + "\n## A section a person added\n\n- [ ] their task\n", encoding="utf-8")
            return result

        self.m.split_block = splicing
        outcome = self.m.write_block("## Open Risks (from channels/risks.md)\n\n"
                                     "*(No open risks in ledger)*\n")
        self.assertEqual("written", outcome)
        final = self.m.TASKS.read_text(encoding="utf-8")
        self.assertIn("their task", final, "a section added between the read and the write was lost")

    def test_the_sweep_goes_through_the_guard(self):
        with open(os.path.join(SCRIPTS, "sweep_risks.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("write_if_unchanged", src)
        self.assertIn("_save_ledger", src)
        self.assertNotIn("RISKS.write_text", src,
                         "channels/risks.md is written whole again, behind the guard's back")


if __name__ == "__main__":
    unittest.main(verbosity=2)

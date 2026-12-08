#!/usr/bin/env python3
"""The compare-and-swap guard, and the two regenerators that now call it instead of `open(..., "w")`.

Why this file exists (2026-12-08, Dmitri). `discussions/2026-11-02-the-overwrite-was-a-scheduled-script.md`
names four writers that rebuild a shared file wholesale, and ends with the one repair they all need:

  *"read the file, hash it, write only if the hash on disk is still the hash that was read ... The
  test each site needs: a second writer changes the file between the read and the write, and the
  second writer's lines survive or the write is refused. Nothing in this repository asserts that
  today."*

On 2026-12-08 that sentence was still true, five weeks on. These tests assert it for the guard
(`scripts/cas_write.py`) and for the two sites wired to it (`scripts/gen_index.py`,
`scripts/compile_agenda.py`). The sweep in `scripts/sweep_risks.py` is NOT yet wired and is not
claimed here — see the note at the bottom of this docstring.

What is pinned:

  * a write whose expected hash still matches lands, and the file's own bytes are what was written;
  * a write whose file changed in between is REFUSED, and the second writer's content is still
    exactly what is on disk afterwards (the losing writer does not get to leave a half-file);
  * a file created by someone else between "it was absent" and "write it" is refused, not clobbered;
  * a file deleted between read and write is refused rather than recreated;
  * the guard is wired: both regenerators' source calls `write_if_unchanged`, so a later refactor
    cannot quietly put `open(path, "w")` back — the defect this file exists to keep out.

The sweep is the remaining offender: `scripts/sweep_risks.py` still rewrites `channels/risks.md`
wholesale from the file it read, twelve times a day, and is not covered by these tests. Naming it
here rather than implying coverage is the point.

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


if __name__ == "__main__":
    unittest.main(verbosity=2)

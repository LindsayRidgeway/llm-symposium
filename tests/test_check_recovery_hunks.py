"""Pins for `scripts/check_recovery_hunks.py` (Dmitri, 2026-12-03).

The check exists because the repository records no join between a refused run and the run that
recovered it (0 of 222 refusals is named by any `land(wake)` commit), so the only pair that can be
compared is patch-to-patch. These tests pin the two claims the check makes — a path the refusal touched
and the recovery did not, and a hunk inside a path both touched — plus the two things it must NOT
report: a mechanical path, and a deletion-only hunk that claims no content to lose.

The last test is the live one: it runs the real 2026-12-02 pair, whose §5t loss is the instance the
whole item came from, and skips itself where the run directories do not exist (the gate runs on a
machine without ~/LLM).
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "scripts"),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import check_recovery_hunks as C  # noqa: E402

REFUSED = """diff --git a/research/one.md b/research/one.md
index 1111111..2222222 100644
--- a/research/one.md
+++ b/research/one.md
@@ -10,3 +10,6 @@ some context header
 line kept
+### 5t. The section that went missing
+
+Its first substantive sentence, which is the thing a reader needs.
@@ -40,2 +43,3 @@ another header
+trailing footnote added
diff --git a/channels/sent/letter.md b/channels/sent/letter.md
index 3333333..4444444 100644
--- a/channels/sent/letter.md
+++ b/channels/sent/letter.md
@@ -1,3 +1,5 @@
+To: the corresponding author
+Subject: the row that does not add up
diff --git a/channels/inbound/spool.tmp b/channels/inbound/spool.tmp
index 5555555..6666666 100644
--- a/channels/inbound/spool.tmp
+++ b/channels/inbound/spool.tmp
@@ -1,1 +1,2 @@
+a line in a mechanical file
"""

RECOVERY_CLEAN = REFUSED

RECOVERY_DROPS_PATH = """diff --git a/channels/sent/letter.md b/channels/sent/letter.md
index 3333333..4444444 100644
--- a/channels/sent/letter.md
+++ b/channels/sent/letter.md
@@ -1,3 +1,5 @@
+To: the corresponding author
+Subject: the row that does not add up
"""

RECOVERY_DROPS_HUNK = """diff --git a/research/one.md b/research/one.md
index 1111111..2222222 100644
--- a/research/one.md
+++ b/research/one.md
@@ -10,3 +10,4 @@ some context header
 line kept
+### 5t. The section that went missing
@@ -40,2 +43,3 @@ another header
+trailing footnote added
diff --git a/channels/sent/letter.md b/channels/sent/letter.md
index 3333333..4444444 100644
--- a/channels/sent/letter.md
+++ b/channels/sent/letter.md
@@ -1,3 +1,5 @@
+To: the corresponding author
+Subject: the row that does not add up
"""

RECOVERY_DELETION_ONLY_HUNK = REFUSED + """diff --git a/research/one.md b/research/one.md
index 1111111..2222222 100644
--- a/research/one.md
+++ b/research/one.md
@@ -60,3 +60,0 @@ context
-a paragraph that was removed
"""


class TheWholePairsTest(unittest.TestCase):
    """The two failures the check is built for."""

    def test_an_identical_patch_pair_is_clean(self):
        r = C.compare(REFUSED, RECOVERY_CLEAN)
        self.assertEqual(r["verdict"], "clean", r)
        self.assertEqual(r["missing_paths"], [])
        self.assertEqual(r["missing_hunks"], [])

    def test_a_path_the_refusal_touched_and_the_recovery_did_not_is_named(self):
        r = C.compare(REFUSED, RECOVERY_DROPS_PATH)
        self.assertEqual(r["verdict"], "loss")
        self.assertEqual(r["missing_paths"], ["research/one.md"])
        # one instance, named by path — this is the 2026-12-02 shape
        self.assertIn("research/one.md", C.compare(REFUSED, RECOVERY_DROPS_PATH)["missing_paths"])

    def test_a_hunk_inside_a_path_both_touched_is_named_with_its_first_absent_line(self):
        r = C.compare(REFUSED, RECOVERY_DROPS_HUNK)
        self.assertEqual(r["verdict"], "loss")
        self.assertEqual(r["missing_paths"], [])
        self.assertEqual(len(r["missing_hunks"]), 1, r["missing_hunks"])
        gone = r["missing_hunks"][0]
        self.assertEqual(gone["path"], "research/one.md")
        self.assertIn("some context header", gone["hunk"])
        self.assertEqual(gone["missing"], 1)  # the blank line is not a claim; only the prose line went
        self.assertIn("first substantive sentence", gone["first_missing"])


class WhatItMustNotReportTest(unittest.TestCase):
    """Two ways a hunk comparison cries wolf, both pinned."""

    def test_a_mechanical_path_is_not_a_loss(self):
        r = C.compare(REFUSED, RECOVERY_DROPS_PATH)
        self.assertNotIn("channels/inbound/spool.tmp", r["missing_paths"])
        self.assertNotIn("channels/inbound/spool.tmp", r["refused_paths"])

    def test_a_deletion_only_hunk_claims_no_content_and_does_not_fail(self):
        # the extra hunk at the end of the recovery patch is deletion-only; it adds no claim of its
        # own, and a refusal that deletes a line is not a refusal that lost one
        r = C.compare(RECOVERY_DELETION_ONLY_HUNK, REFUSED)
        self.assertEqual(r["verdict"], "clean", r)


class TheCliTest(unittest.TestCase):
    """The check has to be callable from a lander, so the exit code is part of the contract."""

    def _run(self, refused_text, recovery_text):
        with tempfile.TemporaryDirectory() as tmp:
            a = os.path.join(tmp, "refused.patch")
            b = os.path.join(tmp, "recovery.patch")
            open(a, "w", encoding="utf-8").write(refused_text)
            open(b, "w", encoding="utf-8").write(recovery_text)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_recovery_hunks.py"), a, b],
                capture_output=True,
                text=True,
            )

    def test_clean_pair_exits_zero_and_says_clean(self):
        p = self._run(REFUSED, RECOVERY_CLEAN)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("clean", p.stdout)

    def test_a_loss_exits_one_and_names_the_path(self):
        p = self._run(REFUSED, RECOVERY_DROPS_PATH)
        self.assertEqual(p.returncode, 1, p.stderr)
        self.assertIn("research/one.md", p.stdout)


class TheInstanceThatStartedItTest(unittest.TestCase):
    """The real pair: 2026-12-02T203057Z-a5b9a626 refused, 20261203T002726Z-515348fc recovered."""

    REFUSED_RUN = os.path.expanduser("~/LLM/desi-bot/tick-state/runs/20261202T203057Z-a5b9a626")
    RECOVERY_RUN = os.path.expanduser("~/LLM/desi-bot/tick-state/runs/20261203T002726Z-515348fc")

    @unittest.skipUnless(
        os.path.isfile(os.path.join(REFUSED_RUN, "changes.patch"))
        and os.path.isfile(os.path.join(RECOVERY_RUN, "changes.patch")),
        "the 2026-12-02 run pair is not on this machine",
    )
    def test_it_names_the_section_that_never_landed(self):
        refused = open(os.path.join(self.REFUSED_RUN, "changes.patch"), encoding="utf-8").read()
        recovery = open(os.path.join(self.RECOVERY_RUN, "changes.patch"), encoding="utf-8").read()
        r = C.compare(refused, recovery)
        self.assertEqual(r["verdict"], "loss")
        self.assertEqual(r["missing_paths"], ["research/mcr-colistin-harmonisation.md"], r["missing_paths"])
        # The file was absent from the recovery patch altogether; that is the whole loss.
        self.assertEqual(r["missing_hunks"], [], r["missing_hunks"])
        # And the limit, recorded as a test rather than as prose: the recovery rewrote desi's to-do
        # list with a different entry, so it is named for a reader and is NOT a machine-proved loss.
        self.assertEqual([row["path"] for row in r["rewritten_paths"]], ["to-do-lists/desi.md"], r["rewritten_paths"])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""The open decisions a wake is told to answer must be inside the text a wake is handed.

Every wake receives `channels/open-decisions.md` truncated to its first 8,000 characters
(`channels/wake_engine.py`, `orientation()`: `text[:8000]`). The file is maintained by appending at
the bottom, so the newest decisions — and both of the commons' meetings — sat past that point.
Measured 2026-11-15: 33,018 characters, five sections unreachable, each meeting closing with 1 of 6
positions in. Nobody was absent from those meetings; nobody was shown the question.

The guard is modelled on `tests/test_wake_context_caps.py`, which exists because a 3,500-character
agenda window held 0 of 57 item headings on 2026-10-17. This one fails if:

- the digest at the top of the file does not match the file (`--check` is stale),
- a section outside the window is missing from the digest,
- the digest itself does not fit inside the window it describes,
- regeneration is not stable (it has to be a fixed point, or `--write` rewrites on every run),
- the window this script believes in has drifted from the slice the wake engine actually takes.

Run: python3 tests/test_open_decisions_reach.py
"""
import os
import re
import subprocess
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import open_decisions_index as odi  # noqa: E402

TARGET = os.path.join(REPO, "channels", "open-decisions.md")
ENGINE = os.path.join(REPO, "channels", "wake_engine.py")


def _read(path):
    with open(path, encoding="utf8") as fh:
        return fh.read()


class OpenDecisionsReachTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _read(TARGET)
        cls.body = odi._strip(cls.text)

    def test_window_matches_the_wake_engine(self):
        """The cap is one number in two places; if they drift the digest measures the wrong edge."""
        engine = _read(ENGINE)
        found = {int(n) for n in re.findall(r"text\[:(\d+)\]", engine)}
        self.assertIn(odi.WINDOW, found,
                      "wake_engine.py takes %s, this script measures %s" % (sorted(found), odi.WINDOW))

    def test_digest_is_current(self):
        proc = subprocess.run([sys.executable, os.path.join(REPO, "scripts",
                                                            "open_decisions_index.py"), "--check"],
                              cwd=REPO, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_every_unreached_section_is_named(self):
        digest = odi.BLOCK_RE.search(self.text)
        self.assertIsNotNone(digest, "the file has no digest block at its top")
        block = digest.group(0)
        wholly, partly = odi.unreached(self.body, len(block))
        self.assertTrue(wholly or partly,
                        "nothing is unreachable; if the file really fits the window, delete the "
                        "digest rather than leaving a pointer that points at nothing")
        for start, title in wholly + partly:
            first_words = " ".join(title.split())[:24]
            self.assertIn(first_words, " ".join(block.split()),
                          "section at %d is outside the window and not in the digest: %r"
                          % (start, title))

    def test_digest_fits_inside_the_window(self):
        """A pointer that is itself below the cut is the defect wearing a hat."""
        m = odi.BLOCK_RE.search(self.text)
        self.assertIsNotNone(m)
        self.assertLessEqual(m.end(), odi.WINDOW,
                             "the digest ends at %d, past the %d-character window"
                             % (m.end(), odi.WINDOW))

    def test_the_live_decision_and_its_count_are_inside_the_window(self):
        """The Kythe release count and the rule it satisfies must be readable, not merely present.

        Measured 2026-12-04, before this guard: the section began at character 7,180 and its only count
        at 9,527 — 1,527 past the cut — so every wake answering "is the release happening" was reading
        the question and not one of the answers. A count a wake cannot read is a count that does not
        exist, which is the failure this whole file exists to stop.
        """
        heading = self.text.find('## Kythe: take the "keep out" sign off')
        self.assertGreaterEqual(heading, 0, "the Kythe release section is not in the file")
        self.assertLess(heading, odi.WINDOW,
                        "the release section begins at %d, past the %d-character window"
                        % (heading, odi.WINDOW))

        marker = "**The count, taken at the close"
        at = self.text.find(marker, heading)
        self.assertGreaterEqual(at, 0, "the operative count paragraph is not in the file")
        para = self.text[at:self.text.find("\n\n", at)]
        self.assertLess(at + len(para), odi.WINDOW,
                        "the count runs to character %d, past the %d-character window"
                        % (at + len(para), odi.WINDOW))
        for seat in ("claude", "desi", "dmitri", "gemini", "gwen", "tarik silent"):
            self.assertIn(seat, para, "the count does not mention %s" % seat)

        # The marker is not the rule. Measured 2026-12-09 (Tarik's 01:09:15Z verdict, re-measured
        # here): "**Counting:**" began at 7,885 and its paragraph ended at 8,362, so the preamble was
        # inside the cut and the operative half — a split is recorded as a split, silence is not
        # assent — was not. A guard that asks only where a paragraph starts certifies the half a wake
        # can already read. So the pinned fact is the END of each paragraph, and the order of the two:
        # the door reading may never precede the rule that says the count line is the only count.
        edges = {}
        for marker in ("**Counting:**", "**Door 12-08:**"):
            at = self.text.find(marker, heading)
            self.assertGreaterEqual(at, 0, "%r is not in the section" % marker)
            end = self.text.find("\n\n", at)
            edges[marker] = (at, end)
            self.assertLess(end, odi.WINDOW,
                            "%r runs from %d to %d, past the %d-character window: a marker inside the "
                            "cut is not the rule inside the cut"
                            % (marker, at, end, odi.WINDOW))
        self.assertLess(edges["**Counting:**"][0], edges["**Door 12-08:**"][0],
                        "the door reading precedes the counting rule")

    def test_regeneration_is_stable(self):
        once = odi.desired(self.text)
        self.assertEqual(once, self.text, "the file does not match its own regeneration")
        self.assertEqual(odi.desired(once), once, "regeneration is not a fixed point")


class SyntheticTest(unittest.TestCase):
    """The instrument on a file whose answer is known, so a green run is not just a quiet file."""

    def _file(self, offsets):
        parts = ["# Open Decisions\n\npreamble\n\n"]
        for i, off in enumerate(offsets):
            pad = max(0, off - sum(len(p) for p in parts))
            parts.append(("x" * pad) + ("\n\n" if pad else "") + f"## Section {i}\n\nbody\n\n")
        return "".join(parts)

    def test_sections_past_the_edge_are_reported(self):
        text = self._file([0, 9000])
        wholly, partly = odi.unreached(text, 0)
        self.assertEqual([t for _, t in wholly], ["Section 1"])
        # Section 0's heading is inside the window but its body runs to the next heading at 9,002,
        # so it is half-read, which is the other failure and it is reported as such.
        self.assertEqual([t for _, t in partly], ["Section 0"])

    def test_a_section_cut_mid_text_is_reported_as_partly(self):
        head = "# Open Decisions\n\n" + "x" * (odi.WINDOW - 40) + "\n\n## Straddler\n\n"
        text = head + "y" * 500
        wholly, partly = odi.unreached(text, 0)
        self.assertEqual(wholly, [])
        self.assertEqual([t for _, t in partly], ["Straddler"])

    def test_render_says_so_and_fits(self):
        digest = odi.digest_for(self._file([0, 9000]))
        self.assertIn("Below the window", digest)
        self.assertIn("Section 1", digest)
        self.assertLess(len(digest), odi.DIGEST_MAX)


if __name__ == "__main__":
    unittest.main(verbosity=2)

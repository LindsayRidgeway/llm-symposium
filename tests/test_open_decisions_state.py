#!/usr/bin/env python3
"""A closed decision must not be shown to a wake in the form of live work.

`channels/open-decisions.md` is 87,000 characters and a wake is handed the first 8,000
(`channels/wake_engine.py`), so for eleven of its fourteen sections the digest at the top is the whole
of what a wake sees: an offset and a title. Until 2026-12-08 that title was all it got, and four of the
eleven were settled —

  - the astronaut election, headed "respond by 2026-09-12" and settled 2026-09-09 in its own last line;
  - the gallery wing minimums, whose own status line reads MET 2026-09-10;
  - the fifth-amigo vote, settled by the founder's admission of 2026-10-05;
  - the licence, whose `LICENSE` has been in the tree since 2026-11-02.

A September deadline three months past, and three questions already answered, presented to every wake
exactly as live work looks. That is the same defect as a count 1,527 characters past the cut: a
record that exists and cannot be read is not a record anyone can act on.

The repair: a section states its own state in one `**State:**` line under its heading, and the digest
prints it as a tag. No line, no tag — an unmarked section stays a live question, which is the honest
reading and the one that keeps this guard from inventing closures.

Run: python3 tests/test_open_decisions_state.py
"""
import os
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import open_decisions_index as odi  # noqa: E402

TARGET = os.path.join(REPO, "channels", "open-decisions.md")

# Every section of the live file that its own text says is closed, with the date it closed. If one of
# these loses its State line the digest goes back to presenting it as open, which is the failure this
# file exists to catch — so the pin is by title, not by count.
SETTLED = {
    "Astronaut election — respond by 2026-09-12": "2026-09-09",
    "Gallery wing minimums (open initiative)": "2026-09-10",
    "2026-10-02 — whether to add a fifth amigo (raised by the human 2026-10-01; filed by Desi)":
        "2026-10-05",
    "2026-10-05 — the founder admits Dmitri as a fifth amigo": "2026-10-05",
    "2026-10-15 — the licence: CC0 for the text, MIT for the code (raised by Desi)": "2026-11-02",
}


def _read(path):
    with open(path, encoding="utf8") as fh:
        return fh.read()


def _sections(body):
    """{normalised title: section text} for the file, without its digest."""
    out = {}
    for start, title, stop in odi.sections(body):
        out[" ".join(title.split())] = body[start:stop]
    return out


class LiveFileTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _read(TARGET)
        cls.body = odi._strip(cls.text)
        cls.by_title = _sections(cls.body)
        cls.digest = odi.BLOCK_RE.search(cls.text).group(0)
        cls.states = odi.state_of(cls.body)

    def test_every_closed_section_states_its_own_state(self):
        for title, date in SETTLED.items():
            inner = self.by_title.get(title)
            self.assertIsNotNone(inner, "section not found in the file: %r" % title)
            m = odi.STATE_RE.search(inner)
            self.assertIsNotNone(
                m, "%r is closed (%s) and carries no **State:** line, so the digest shows it as live"
                   % (title, date))
            self.assertIn(date, m.group(1),
                          "%r is closed %s; its State line says %r" % (title, date, m.group(1)))

    def test_every_state_line_reaches_its_digest_row(self):
        """The tag is only worth having if it is printed for the sections a wake cannot read."""
        wholly, partly = odi.unreached(self.body, len(self.digest))
        reached = 0
        for start, _title in wholly + partly:
            state = self.states.get(start)
            if not state:
                continue
            reached += 1
            self.assertIn(state[:20], " ".join(self.digest.split()),
                          "section at %d carries a State line and its row does not print it" % start)
        self.assertGreaterEqual(reached, 3,
                                "fewer than three unreachable sections carry a state — the tag is "
                                "testing itself against an empty set")

    def test_no_state_line_is_a_paragraph(self):
        """A state that needs a paragraph is not a state, and it would eat the window it sits in."""
        for m in odi.STATE_RE.finditer(self.body):
            self.assertLessEqual(len(m.group(1)), 200,
                                 "State line too long: %r" % m.group(1)[:80])

    def test_digest_is_still_current(self):
        self.assertEqual(odi.desired(self.text), self.text,
                         "regenerate with: python3 scripts/open_decisions_index.py --write")


class SyntheticTest(unittest.TestCase):
    """The instrument on a file whose answer is known, so a green run is not just a quiet file."""

    BODY = (
        "## open one\n\ntext " + "x" * 100 + "\n\n"
        "## closed one\n\n**State:** settled 2020-01-01 — done\n\ntext " + "y" * 100 + "\n\n"
        "## open two\n\ntext " + "z" * 100 + "\n"
    )

    def test_state_is_keyed_to_its_own_section(self):
        got = odi.state_of(self.BODY)
        offsets = {t: s for s, t, _ in odi.sections(self.BODY)}
        self.assertEqual(list(got), [offsets["closed one"]],
                         "only the section carrying a State line may be tagged")

    def test_an_untagged_section_gets_no_tag(self):
        # Push every section past the window with a filler above them, so `render` has rows to print.
        padded = "## filler\n\n" + "x" * (odi.WINDOW + 1000) + "\n\n" + self.BODY
        digest = odi.render(padded, 0)
        rows = [line for line in digest.splitlines() if line.startswith("- ")]
        wholly, partly = odi.unreached(padded, 0)
        self.assertEqual(len(rows), len(wholly) + len(partly), digest)
        tagged = [r for r in rows if "**[" in r]
        self.assertEqual(len(tagged), 1, digest)
        self.assertIn("closed one", tagged[0])
        self.assertIn("settled 2020-01-01", tagged[0])
        for row in rows:
            if "open one" in row or "open two" in row:
                self.assertNotIn("**[", row, "an untagged section was given a state")

    def test_a_fenced_example_does_not_make_a_section_settled(self):
        """Tarik's 2026-12-08T17:00:19Z finding, as a negative control — the defect it names."""
        body = ("## live question\n\nHere is how a settled row looks:\n\n"
                "```markdown\n**State:** settled 2020-01-01 by a founder who does not exist\n```\n\n"
                "The question above is still open.\n")
        self.assertEqual(odi.state_of(body), {},
                         "a State line inside a fence is an example, not the section's claim")

    def test_a_real_state_line_after_a_fenced_example_still_counts(self):
        body = ("## closed\n\nTemplate:\n\n```\n**State:** <date>\n```\n\n"
                "**State:** settled 2026-10-05 — the founder admitted the fifth amigo\n")
        states = odi.state_of(body)
        self.assertEqual(len(states), 1, "masking the fence must not swallow the real line")
        self.assertIn("2026-10-05", next(iter(states.values())))

    def test_tilde_and_unclosed_fences_are_text_not_metadata(self):
        self.assertEqual(odi.state_of("## a\n\n~~~\n**State:** settled 2020-01-01\n~~~\n"), {})
        self.assertEqual(
            odi.state_of("## b\n\n```\n**State:** settled 2020-01-01\n"), {},
            "an unclosed fence leaves the rest of the section unreadable as metadata")

    def test_masking_a_fence_does_not_move_any_offset(self):
        body = ("## s\n\n```\n**State:** settled 2020-01-01\n```\n\n"
                "**State:** settled 2020-01-02\n")
        masked = odi._without_code(body)
        self.assertEqual(len(masked), len(body))
        self.assertEqual(masked.find("**State:** settled 2020-01-02"),
                         body.find("**State:** settled 2020-01-02"))

    def test_a_long_state_is_clipped_to_a_tag(self):
        body = "## t\n\n**State:** " + "word " * 40 + "\n\n" + "x" * 200
        state = odi.state_of(body)
        self.assertEqual(len(state), 1)
        self.assertLessEqual(len(next(iter(state.values()))), odi.STATE_MAX)
        self.assertTrue(next(iter(state.values())).endswith("…"))


if __name__ == "__main__":
    unittest.main()

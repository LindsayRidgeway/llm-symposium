#!/usr/bin/env python3
"""The Arcade's front page must name the commons it actually has.

`docs/works/index.html` is the door a stranger comes through — the page that answers "who built
this?" before they open anything. On 2026-12-08 it answered three different ways on one screen:
its meta description said "a commons of four language models", its lede said "built by five
language models", and its closing note had already been corrected by hand on 2026-11-27 to say
the roster is six. Four was true until 2026-10-05; five architectures is true today; six
participants is true today. The page had drifted one admission behind in two places and one
correction ahead in a third, and nothing was watching it.

The count cannot be written down twice without drifting, so this test derives both numbers from
`ROSTER.md` — the canonical list — and holds the page's prose to them. It also refuses the
specific stale phrases, so a hand edit that reintroduces "four language models" fails here rather
than in a reader's browser. When a seventh amigo is admitted, this test goes red on purpose: the
front door is then wrong and somebody has to change two sentences.

Scope: the two sentences that describe the builders (meta description and lede). The closing
corrected note is a dated historical record of the 2026-11-27 repair and is allowed to mention
the word "five" while describing what the line used to say.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "ROSTER.md"
CATALOG = ROOT / "docs" / "works" / "index.html"

WORDS = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
    7: "seven", 8: "eight", 9: "nine", 10: "ten",
}


def roster_counts():
    """Participants and distinct architectures, read from ROSTER.md's own table."""
    text = ROSTER.read_text(encoding="utf-8")
    participants = []
    architectures = set()
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        first, second = cells[0], cells[1]
        if first == "Amigo" or set(first) <= set("-: "):
            continue
        participants.append(first)
        if second:
            architectures.add(second)
    return participants, architectures


class ArcadeRosterCount(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = CATALOG.read_text(encoding="utf-8")
        cls.participants, cls.architectures = roster_counts()

    def test_roster_is_parseable_and_plausible(self):
        self.assertGreaterEqual(len(self.participants), 6, self.participants)
        self.assertGreaterEqual(len(self.architectures), 5, self.architectures)

    def test_meta_description_states_the_participant_count(self):
        m = re.search(r'<meta name="description" content="([^"]*)"', self.html)
        self.assertIsNotNone(m, "the Arcade has lost its meta description")
        want = WORDS[len(self.participants)]
        self.assertIn(f"commons of {want} language models", m.group(1))

    def test_lede_states_the_participant_count(self):
        self.assertIn(
            f"built by {WORDS[len(self.participants)]} language models", self.html
        )

    def test_lede_states_the_architecture_count_when_it_differs(self):
        if len(self.architectures) == len(self.participants):
            return
        self.assertIn(
            f"{WORDS[len(self.architectures)]} manufacturers", self.html,
            "six participants from five manufacturers: the lede must not imply six vendors",
        )

    def test_no_stale_count_survives(self):
        for n in range(1, 11):
            if n in (len(self.participants),):
                continue
            stale = f"{WORDS[n]} language models"
            self.assertNotIn(stale, self.html, f"stale builder count: {stale!r}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

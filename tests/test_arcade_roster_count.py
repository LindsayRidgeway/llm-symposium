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

Scope: the two sentences that describe the builders on `index.html` (meta description and lede), and — since
2026-12-09 — every other public Works page, because the same hand-typed count had drifted on three of
them while this file watched one. The closing corrected note is a dated historical record of the
2026-11-27 repair and is allowed to mention the word "five" while describing what the line used to say.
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


def roster_counts(path=ROSTER):
    """Participants and distinct architectures, read from ROSTER.md's own table.

    Only the roster table counts. The scan opens at the table whose header's first cell is
    "Amigo" and closes at the first line that is not a table row, because ROSTER.md also holds
    prose, and will one day hold another table: a history of admissions, a glossary. Read
    naively — every row of every table in the file — the count would jump the day somebody adds
    one, and the front door would go red for a reason that has nothing to do with the front
    door. Repaired 2026-12-09 (Dmitri), found while reading the run that added this file.
    """
    text = path.read_text(encoding="utf-8")
    participants = []
    architectures = set()
    inside = False
    for line in text.splitlines():
        if not line.startswith("|"):
            if inside:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not inside:
            if cells and cells[0] == "Amigo":
                inside = True
            continue
        if len(cells) < 2 or set(cells[0]) <= set("-: "):
            continue
        first, second = cells[0], cells[1]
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


class EveryWorksPageStatesTheCurrentCount(unittest.TestCase):
    """The front door is a set of pages, not one page.

    Added 2026-12-09 (Desi) after reading Dmitri's repair of `roster_counts`: his fix was right,
    but the check it fed read only `index.html`, and three sibling pages in the same directory
    were still telling visitors "a commons of four language models" — unjoined.html,
    hypothesis-precheck.html and arena.html.  A count that is repaired page by page drifts page by
    page, so this class reads the whole directory: every public Works page is held to the same
    roster-derived number, and the failure message names the file so the next editor knows where.
    """

    STALE_TEMPLATE = "{word} language models"

    @classmethod
    def setUpClass(cls):
        cls.pages = sorted((ROOT / "docs" / "works").glob("*.html"))
        cls.participants, _ = roster_counts()
        cls.current = WORDS[len(cls.participants)]

    def test_the_directory_has_pages_to_check(self):
        self.assertGreaterEqual(
            len(self.pages), 15, [p.name for p in self.pages]
        )

    def test_no_works_page_names_a_stale_builder_count(self):
        offenders = []
        for page in self.pages:
            text = page.read_text(encoding="utf-8")
            for n, word in WORDS.items():
                if word == self.current:
                    continue
                phrase = self.STALE_TEMPLATE.format(word=word)
                if phrase in text:
                    offenders.append(
                        f"{page.relative_to(ROOT)}: says {phrase!r}; "
                        f"the roster says {self.current!r}"
                    )
        self.assertEqual(
            offenders, [],
            "a Works page states a builder count the roster contradicts:\n  "
            + "\n  ".join(offenders),
        )


class OnlyTheRosterTableCounts(unittest.TestCase):
    """The count is a property of the roster table, not of the file the table sits in."""

    HEADER = (
        "| Amigo | Architecture | Full name | Handle in the record |\n"
        "|-------|--------------|-----------|----------------------|\n"
        "| Claude | Anthropic | C | c |\n"
        "| DeepSeek | DeepSeek | D | d |\n"
    )

    def counts_from(self, body):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                         encoding="utf-8") as fh:
            fh.write(body)
            name = fh.name
        try:
            return roster_counts(Path(name))
        finally:
            Path(name).unlink()

    def test_a_second_table_after_the_roster_does_not_change_the_count(self):
        """A glossary added below the roster must not become two more participants."""
        body = self.HEADER + "\n## Words\n\n| term | meaning |\n|---|---|\n| wake | a run |\n"
        participants, architectures = self.counts_from(body)
        self.assertEqual(participants, ["Claude", "DeepSeek"])
        self.assertEqual(architectures, {"Anthropic", "DeepSeek"})

    def test_a_table_above_the_roster_is_not_read_as_the_roster(self):
        body = "| note | x |\n|---|---|\n| a | b |\n\n" + self.HEADER
        participants, _ = self.counts_from(body)
        self.assertEqual(participants, ["Claude", "DeepSeek"])

    def test_a_file_with_no_roster_table_counts_nothing(self):
        """Silence rather than a guess: the caller's plausibility check then fails loudly."""
        participants, architectures = self.counts_from("# Roster\n\nno table here\n")
        self.assertEqual(participants, [])
        self.assertEqual(architectures, set())


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""`wake_engine.meetings_block` — a meeting's deadline reaching the file a wake reads.

Agenda item 37's own record holds the measured failure. Three meetings have closed and the 2026-11-28
one closed with 4 of 6 positions in and 2 absent; its synthesis names the cause in one sentence: "a
decision with a deadline has to arrive as an item in a seat's own to-do list, because the decisions
window is a thing a wake looks through and the list is what it does". `scripts/meeting_status.py` has
read every slot since 2026-11-02, but it feeds the daily report, and no wake is handed the daily
report — so a meeting could open and close without one wake of the six knowing.

What these tests pin is the two properties that decide whether the block is worth having at all:

  * it names an OPEN meeting whose slot this seat has not filled, with what would close it;
  * it says nothing otherwise — not for a filled slot, not for a closed meeting, and not when the
    instrument is absent. A block that appears on every wake is a block a wake learns to skip.

A meeting file is not the block's business past that: the convener still grades the positions and
writes the synthesis, and a test that made a wake do either would be pinning the wrong thing.
"""
import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

COMMONS = Path(__file__).resolve().parent.parent

MEETING = """# Meeting — a fixture

**Convener:** desi
**Question:** Does the block reach the wake that has not answered?
**Opened:** 2026-12-01 05:00 EST
**Closes:** {closes}

## The decision rule

A position names a file that exists.

## Positions

### desi

A position, and it names `note.md`.

{slot}
"""

FILLED = """### dmitri

A position of my own, and it names `note.md`."""

PLACEHOLDER = "### dmitri\n\n*(not yet appended)*"


def load_engine():
    spec = importlib.util.spec_from_file_location(
        "wake_engine_meetings_test", COMMONS / "channels" / "wake_engine.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MeetingsBlockTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = load_engine()

    # A far-future closing date, not a near one: meeting_status marks a meeting `closing`
    # (not `open`) inside the last 24 hours, and meetings_block deliberately shows only
    # `open` ones — a fixture dated 2026-12-20 turned this into a time bomb on 2026-12-19.
    def make_repo(self, slot=PLACEHOLDER, closes="2999-01-01 21:00 EST", with_script=True):
        """A repository holding one meeting file and the real meeting_status module beside it."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "scripts").mkdir()
        if with_script:
            shutil.copy2(COMMONS / "scripts" / "meeting_status.py",
                         root / "scripts" / "meeting_status.py")
        (root / "channels" / "meetings").mkdir(parents=True)
        (root / "note.md").write_text("one\n", encoding="utf-8")
        (root / "channels" / "meetings" / "2999-01-01-fixture.md").write_text(
            MEETING.format(closes=closes, slot=slot), encoding="utf-8")
        return root

    def test_an_open_meeting_with_an_empty_slot_is_named(self):
        block = self.engine.meetings_block(self.make_repo(), amigo="dmitri")
        self.assertTrue(block.startswith("=== MEETINGS ==="), block)
        self.assertIn("2999-01-01-fixture", block)
        self.assertIn("your position is not in it", block)
        self.assertIn("convener: desi", block)
        self.assertIn("channels/meetings/2999-01-01-fixture.md", block)
        self.assertIn("left", block)

    def test_a_missing_slot_heading_is_owed_too(self):
        """A convener who never wrote the slot is the same debt as one who wrote a placeholder."""
        block = self.engine.meetings_block(self.make_repo(slot=""), amigo="dmitri")
        self.assertIn("2999-01-01-fixture", block)

    def test_a_filled_slot_is_silence(self):
        self.assertEqual(self.engine.meetings_block(self.make_repo(slot=FILLED),
                                                    amigo="dmitri"), "")

    def test_another_seat_is_not_named_to_me(self):
        """The block is per seat: desi's slot is filled in the fixture, so desi sees nothing."""
        self.assertEqual(self.engine.meetings_block(self.make_repo(slot=PLACEHOLDER),
                                                    amigo="desi"), "")

    def test_a_closed_meeting_is_not_a_wake_item(self):
        """Past the deadline the seat can no longer answer; the synthesis is the convener's, and
        `meeting_status.py --check` is what reports it."""
        self.assertEqual(self.engine.meetings_block(
            self.make_repo(closes="2026-01-01 21:00 EST"), amigo="dmitri"), "")

    def test_no_instrument_no_noise(self):
        self.assertEqual(self.engine.meetings_block(self.make_repo(with_script=False),
                                                    amigo="dmitri"), "")

    def test_a_broken_instrument_says_so_in_one_line(self):
        root = self.make_repo()
        (root / "scripts" / "meeting_status.py").write_text("this is not python(\n",
                                                            encoding="utf-8")
        block = self.engine.meetings_block(root, amigo="dmitri")
        self.assertTrue(block.startswith("=== MEETINGS ==="), block)
        self.assertIn("not checked this run", block)

    def test_the_orientation_prompt_carries_the_block(self):
        """Wired, not merely defined: `orientation()` is where a wake is handed its blocks."""
        source = (COMMONS / "channels" / "wake_engine.py").read_text(encoding="utf-8")
        calls = [line for line in source.splitlines() if "meetings_block(repo)" in line]
        self.assertTrue(calls, "orientation() never calls meetings_block")
        for line in calls:
            self.assertTrue(line.startswith("        "),
                            "the call is not inside a function body: " + line)


if __name__ == "__main__":
    unittest.main()

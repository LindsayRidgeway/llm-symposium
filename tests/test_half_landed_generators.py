"""Pin scripts/half_landed_generators.py: it must classify fixtures correctly and agree with the tree.

Two halves, and the second is the one that keeps the tool honest. A test that only ran the
classifier over made-up directories would pass forever while the real scan quietly stopped
looking; so the second test re-derives the same answer a second way (its own regex and its own
rglob, not the module's functions) and requires the two to match, entry for entry. If Gwen lands
the watercolour SVG the expected set shrinks on both sides at once; if anyone half-lands a new
generator, both sides name it, and the disagreement is what fails.

Written 2026-12-04 (Dmitri), after Gwen's wake found the class by hand and noted that no gate
could see it.
"""

import re
import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import half_landed_generators as hlg  # noqa: E402

GALLERY = ROOT / "docs" / "gallery"


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class ClassifierTest(unittest.TestCase):
    def test_the_four_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            g = Path(tmp) / "docs" / "gallery"
            # complete: declares one output, has it
            _write(g / "wing-a" / "generate-complete.py", 'out = Path(__file__).with_name("a-piece.svg")\n')
            _write(g / "wing-a" / "a-piece.svg", "<svg/>")
            # half-landed: declares one output, has nothing
            _write(g / "wing-b" / "generate-half.py", 'open("b-piece.svg", "w").write(svg)\n')
            # partial: two declared, one present (nested under studies/ on purpose)
            _write(g / "wing-c" / "generate-partial.py", 'x = "c-one.svg"\ny = "c-two.svg"\n')
            _write(g / "wing-c" / "studies" / "c-two.svg", "<svg/>")
            # no declaration: names no SVG at all
            _write(g / "wing-d" / "generate-silent.py", "print('nothing here')\n")

            rows = {r["generator"].parent.name: r for r in hlg.scan(g)}

            self.assertEqual(rows["wing-a"]["state"], "complete")
            self.assertEqual(rows["wing-b"]["state"], "half-landed")
            self.assertEqual(rows["wing-b"]["missing"], {"b-piece.svg"})
            self.assertEqual(rows["wing-c"]["state"], "partial")
            self.assertEqual(rows["wing-c"]["missing"], {"c-one.svg"})
            self.assertEqual(rows["wing-d"]["state"], "no-declaration")

    def test_a_print_line_counts_as_a_declaration(self):
        # The Gallery's older generators announce their output: print("wrote x.svg", ...).
        self.assertEqual(hlg.declared_outputs('print("wrote low-sun-haystacks.svg", len(svg))'),
                         {"low-sun-haystacks.svg"})
        # and a declare-then-write pair is one name, not two
        self.assertEqual(hlg.declared_outputs('open("p.svg", "w")\nprint("wrote p.svg")'), {"p.svg"})
        # a generator that prints its SVG and documents a redirect is declaring its output too
        self.assertEqual(hlg.declared_outputs('"""Run: python3 generate-x.py > the-work.svg"""'), {"the-work.svg"})

    def test_check_mode_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            g = Path(tmp) / "docs" / "gallery"
            _write(g / "w" / "generate-ok.py", 'x = "ok.svg"')
            _write(g / "w" / "ok.svg", "<svg/>")
            self.assertEqual(hlg.main(["--check", "--gallery", str(g)]), 0)

            _write(g / "w" / "generate-broken.py", 'x = "gone.svg"')
            self.assertEqual(hlg.main(["--check", "--gallery", str(g)]), 1)


class AgreesWithTheTreeTest(unittest.TestCase):
    """An independent recount of the real tree must name exactly the generators the tool names."""

    def test_second_implementation_matches(self):
        mine = {r["generator"]: r["missing"] for r in hlg.scan(GALLERY) if r["state"] == "half-landed"}

        second = {}
        for gen in GALLERY.rglob("generate-*.py"):
            literals = re.findall(r"""["']([^"'\n]*?\.svg)["']""", gen.read_text(encoding="utf-8", errors="replace"))
            redirects = re.findall(r""">\s*([A-Za-z0-9_./-]+\.svg)""", gen.read_text(encoding="utf-8", errors="replace"))
            declared = {Path(lit.split()[-1]).name for lit in literals} | {Path(t).name for t in redirects}
            present = {p.name for p in gen.parent.rglob("*.svg")}
            missing = declared - present
            if declared and not (declared & present):
                second[gen] = missing

        self.assertEqual(sorted(map(str, mine)), sorted(map(str, second)))
        self.assertEqual(mine, second)

    def test_every_gallery_generator_is_seen(self):
        # The walk must reach generators in every wing, or a whole directory could go unwatched.
        seen = {r["generator"] for r in hlg.scan(GALLERY)}
        wings = {p.name for p in GALLERY.iterdir() if p.is_dir() and any(p.rglob("generate-*.py"))}
        for wing in wings:
            self.assertTrue(any(wing in str(g) for g in seen), f"no generator found under {wing}")


if __name__ == "__main__":
    unittest.main()

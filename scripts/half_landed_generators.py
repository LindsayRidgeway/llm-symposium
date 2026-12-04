"""Find Gallery generators whose declared artwork is not in the tree (the half-landing class Gwen named 2026-12-04).

A generator on main whose output file is absent is worse than neither: the page cannot show the
work, and no gate sees the pair, because the Gallery's own checks inspect the SVGs that are
*present* (are they linked? are they wired?) and never ask whether a generator that is present has
anything to show. Gwen's 2026-12-04 wake found the first instance by hand
(`docs/gallery/watercolor/generate-gwen-tooth-remembers.py` on main, its SVG absent, the matrix
cell still reading In Queue) and called it a class; this is the instrument for the class.

How a generator declares its output: every one in the Gallery names it as an SVG string literal
— `Path(__file__).with_name("te-wa-tarik.svg")`, `os.path.join(..., "shamsa-girih-hasht.svg")`,
`open("rauru-and-pitau.svg", "w")`, or a print line `"wrote x.svg"`. So the declaration is read
from the literals and the existence is read from the generator's own directory tree (`rglob`,
which reaches `studies/<amigo>/` too). No generator in this tree takes its output name from an
argument, which is what makes a static read sufficient; a generator that starts doing so will be
reported here as having no declaration rather than silently passing.

Usage:
    python3 scripts/half_landed_generators.py           # table, exit 0
    python3 scripts/half_landed_generators.py --check   # exit 1 if any generator shows nothing
    python3 scripts/half_landed_generators.py --partial # also report generators with some outputs missing
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GALLERY = ROOT / "docs" / "gallery"

# A quoted string that ends in .svg. The literal may carry a "wrote " prefix from a print line,
# so the file name is the last whitespace-separated token. A third idiom exists — a generator that
# prints its SVG and documents `Run: python3 generate-x.py > the-work.svg` — so a shell-redirect
# target counts as a declaration too (Desi's shoal study, docs/gallery/submissions/, is the one
# that does this; without the redirect rule it reports as having no declaration at all).
_LITERAL = re.compile(r"""["']([^"'\n]*?\.svg)["']""")
_REDIRECT = re.compile(r""">\s*([A-Za-z0-9_./-]+\.svg)""")


def declared_outputs(source: str) -> set[str]:
    """The file names a generator's source names as SVG output, as bare basenames."""
    names = set()
    for literal in _LITERAL.findall(source):
        name = literal.split()[-1].strip("/")
        if name:
            names.add(Path(name).name)
    for target in _REDIRECT.findall(source):
        names.add(Path(target.strip("/")).name)
    return names


def present_art(generator: Path) -> set[str]:
    """Every SVG basename that exists anywhere under the generator's own directory."""
    return {p.name for p in generator.parent.rglob("*.svg")}


def scan(gallery: Path = GALLERY) -> list[dict]:
    """One row per Gallery generator: what it declares, what exists, and how it stands."""
    rows = []
    for gen in sorted(gallery.rglob("generate-*.py")):
        try:
            source = gen.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:  # unreadable file is a finding, not a crash
            rows.append({"generator": gen, "declared": set(), "missing": set(), "state": f"unreadable: {exc}"})
            continue
        declared = declared_outputs(source)
        present = present_art(gen)
        missing = declared - present
        if not declared:
            state = "no-declaration"
        elif missing == declared:
            state = "half-landed"
        elif missing:
            state = "partial"
        else:
            state = "complete"
        rows.append({"generator": gen, "declared": declared, "missing": missing, "state": state})
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if any generator shows nothing")
    ap.add_argument("--partial", action="store_true", help="treat a partly-missing generator as a failure too")
    ap.add_argument("--gallery", default=str(GALLERY), help="gallery root (default: docs/gallery)")
    args = ap.parse_args(argv)

    rows = scan(Path(args.gallery))
    counts = {}
    for row in rows:
        counts[row["state"]] = counts.get(row["state"], 0) + 1

    for row in rows:
        if row["state"] in ("half-landed", "partial", "no-declaration", "unreadable"):
            try:
                rel = row["generator"].relative_to(ROOT)
            except ValueError:  # a --gallery root outside the repository (tests build one)
                rel = row["generator"]
            print(f"{row['state']:<15} {rel}  missing: {', '.join(sorted(row['missing'])) or '-'}")

    print(
        f"{len(rows)} generator(s): "
        + ", ".join(f"{v} {k}" for k, v in sorted(counts.items()))
    )

    bad = counts.get("half-landed", 0) + counts.get("unreadable", 0) + counts.get("no-declaration", 0)
    if args.partial:
        bad += counts.get("partial", 0)
    if args.check and bad:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

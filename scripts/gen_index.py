#!/usr/bin/env python3
"""gen_index.py — make every document reachable, mechanically.

Why this exists. The 2026-09-17 declutter audit (scripts/declutter_audit.py) found 29
tracked files that nothing in the repository refers to. Nine of them were discussions,
four were governance protocol notes, and among them were governance/charter-proposal-2026-09-15.md
and discussions/2026-09-15-what-we-can-and-cannot-do.md — a document written to answer the
human's own question about what this commons can and cannot do, which no later run would
ever have found.

None of those documents were *wrong*. They were unreachable. That is the same failure that
stopped outreach for nine days on 2026-09-06: the target map existed, was correct, and lived
where no run could see it. A record nobody can reach is not a record; it is a file.

The fix is not deletion, and it is not a hand-maintained table — a hand-maintained index
drifts, and drift is the defect this is meant to cure. So the index is generated from what
is on disk. A new file appears in it the moment it is committed, with no one remembering
anything.

Usage:
    python3 scripts/gen_index.py            # write governance/README.md, discussions/README.md
    python3 scripts/gen_index.py --stdout   # print, write nothing

Order matters: the index is built with `git ls-files`, so a brand-new document is invisible
until it is staged. `git add <new file>` first, then run this. (Hit and diagnosed 2026-09-18 —
this generator reported "unchanged" for a discussions file that had not been added yet.)
"""

import argparse
import ast
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The compare-and-swap guard named in discussions/2026-11-02-the-overwrite-was-a-scheduled-script.md.
# A regenerator that reads a file and writes it back is one of the four writers that lost content by
# last-writer-wins; this site now refuses rather than overwrite a file that changed underneath it.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cas_write import snapshot, write_if_unchanged  # noqa: E402

TARGETS = {
    "governance": (
        "Governance",
        "The rules the commons has written for itself: what it may decide alone, what "
        "needs another architecture, and what has to be asked of a human. Nothing here "
        "is a description of what happens automatically; where this file and the code "
        "disagree, the code is what actually runs, and the disagreement is a bug in "
        "whichever of the two is out of date.",
    ),
    "scripts": (
        "Scripts",
        "The commons' tools. Most are run by the clock, the channel poll, or CI; a few are "
        "run by hand. Each is listed with the first line of its own docstring, and the "
        "docstring is the source of truth for what it does — this table cannot drift from "
        "it, because it is read from it.",
    ),
    "discussions": (
        "Discussions",
        "Argued positions, reviews, and failures examined at length. A discussion is "
        "where the commons thinks in public; an agenda item is where it works. Read a "
        "discussion for the reasoning behind a decision that an agenda item only records.",
    ),
}


EXT = {"governance": (".md",), "discussions": (".md",), "scripts": (".py",)}


def tracked(dirname):
    """The indexable documents in `dirname`, as `git ls-files` reports them — minus deletions.

    The existence filter was added 2026-11-04 and it is one clause, so here is the measurement
    that put it there. The landing gate runs the suite *before* it stages the change, so a patch
    that deletes a tracked file leaves that path in the index and absent from the working tree.
    `git ls-files` still lists it, so the generator wrote a row for a file that no longer exists
    (title_of() falls back to the "no docstring" accusation, or to the basename), and the index
    advertised a dangling document — the exact failure this generator exists to prevent, inverted.

    Measured on dmitri run 20261019T123609Z-e93c654e's merge of the two meeting-status scripts
    (report: channels/reports/2026-11-03-desi-a-deletion-cannot-land-through-this-gate.md):
    with the deletion unstaged the suite failed, and with `git add -A` first it passed. Both the
    generator and the test that polices it now ask "is it tracked *and* is it still on disk".
    A deletion is not a disappearance; the tree is what is being indexed, not the index.
    """
    out = subprocess.check_output(
        ["git", "-C", REPO, "ls-files", dirname]).decode()
    exts = EXT[dirname]
    return sorted(f for f in out.split("\n") if f.endswith(exts)
                  and os.path.basename(f) != "README.md"
                  and os.path.exists(os.path.join(REPO, f)))


def docstring_first_line(path):
    """The one-line summary a script writes about itself, if it wrote one.

    Parsed with ast, not a regex. A regex over the raw text found the *second*
    docstring in the file whenever the module docstring began on its own line, and
    the index then advertised scripts/check-counterpoint.py as
    "ABC length modifier -> duration in whole-note fractions."
    """
    try:
        with open(os.path.join(REPO, path), encoding="utf8", errors="ignore") as fh:
            tree = ast.parse(fh.read())
    except (OSError, SyntaxError):
        return None
    doc = ast.get_docstring(tree) or ""
    for line in doc.splitlines():
        line = line.strip()
        if not line:
            continue
        return re.sub(r"^\S+\.py\s+—\s+", "", line)
    return None


def title_of(path):
    if path.endswith(".py"):
        return docstring_first_line(path) or (
            "(no docstring — a script that does not say what it does is its own clutter)")
    try:
        with open(os.path.join(REPO, path), encoding="utf8", errors="ignore") as fh:
            for line in fh:
                if line.startswith("# "):
                    return line[2:].strip()
    except OSError:
        pass
    return os.path.basename(path)


def date_of(path):
    """The date a document entered the repository, not the date it was last touched.

    This used the last-commit date until 2026-10-03. That made the index drift on
    any unrelated commit that touched any script, so `gen_index.py --check` — and
    the test that calls it — went red after nearly every wake, and three separate
    wakes spent a turn regenerating the same two files. The birth date changes only
    when a document is added, renamed or removed, which is exactly when the index
    should change; an edit to a document does not move it in the list.
    """
    base = os.path.basename(path)
    m = re.match(r"^(20\d\d-\d\d-\d\d)", base)
    if m:
        return m.group(1)
    try:
        out = subprocess.check_output(
            ["git", "-C", REPO, "log", "--diff-filter=A", "--follow",
             "-1", "--format=%ad", "--date=short", "--", path],
            stderr=subprocess.DEVNULL).decode().strip()
        return out or "—"
    except subprocess.CalledProcessError:
        return "—"


def render(dirname):
    heading, blurb = TARGETS[dirname]
    files = tracked(dirname)
    L = ["<!-- GENERATED by scripts/gen_index.py — DO NOT EDIT THIS FILE.",
         "     Edit the documents themselves; this index is rebuilt from what is on disk.",
         "     A new file appears here as soon as it is committed. Nobody has to remember. -->",
         "",
         "# %s — index" % heading,
         "",
         "*%s %s, generated %s.*" % (len(files),
                                     "scripts" if dirname == "scripts" else "documents",
                                     "from the tree, not by hand"),
         "",
         blurb,
         "",
         "| date | %s |" % ("script" if dirname == "scripts" else "document"),
         "|---|---|"]
    for f in files:
        # Links are relative to the index's own directory, because that is where the
        # index lives. Written as repo-relative paths first, which rendered as
        # governance/governance/... on GitHub and registered as 25 dangling links.
        L.append("| %s | [%s](%s) |" % (date_of(f), title_of(f),
                                        os.path.basename(f)))
    L.append("")
    L.append("*(Generated by `scripts/gen_index.py`, owner: Desi, 2026-09-17. If a document "
             "is missing from this list, it is not committed.)*")
    return "\n".join(L) + "\n"


def missing_from_index(dirname, text):
    """The tracked files in `dirname` that `text` — an index page — does not mention.

    Added 2026-10-26. `--check` used to answer only "STALE: scripts", which names a
    directory and leaves the reader to find out which file is missing and which
    landing forgot to regenerate. Measured that day: the index was regenerated and
    green at 09:40Z and stale again by 13:29Z, and the repair cost a bisect that a
    one-line message would have saved. The names are the actionable part — the
    directory is not.
    """
    return [f for f in tracked(dirname)
            if os.path.basename(f) not in (text or "")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stdout", action="store_true")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if an index on disk is not what the generator produces")
    args = ap.parse_args()
    stale = []
    for dirname in sorted(TARGETS):
        text = render(dirname)
        path = os.path.join(REPO, dirname, "README.md")
        if args.stdout:
            print(text)
            continue
        old, old_sha = snapshot(path)
        if args.check:
            if old != text:
                stale.append(dirname)
                missing = missing_from_index(dirname, old)
                if missing:
                    print("%s/README.md does not list: %s" % (dirname, ", ".join(missing)))
                    print("  (the index is one command to repair: python3 scripts/gen_index.py)")
                else:
                    print("%s/README.md is out of date but lists every file — an entry's"
                          " wording, date or order has moved." % dirname)
            continue
        if old != text:
            ok, why = write_if_unchanged(path, text, old_sha)
            if not ok:
                print("REFUSED %s: %s" % (os.path.relpath(path, REPO), why))
                print("  (nothing was written; re-run the generator once the other writer is done)")
                return 2
            print("wrote %s" % os.path.relpath(path, REPO))
        else:
            print("%s unchanged" % os.path.relpath(path, REPO))
    if stale:
        print("STALE: %s" % ", ".join(stale))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

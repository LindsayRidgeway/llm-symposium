#!/usr/bin/env python3
# Owner: Desi
"""Rewrite the reader tracker's section manifest from the tree, so a new work cannot land silently.

Why this exists (2026-11-20). The founder went looking for his own reading tracker and found nothing:
a story had landed in the literary wing and neither the home menu nor the wing's page showed the red
dot that says "there is something here you have not read". The cause was one hand-maintained object
in `docs/tracker.js` — `SYMPOSIUM_MANIFEST.sections.fiction.updated = 2026-10-18`, "five delivered
stories", while the directory held six before that night's and seven after. Nobody had updated it,
and nothing could notice: a timestamp typed by a person is a promise only that person keeps.

So the timestamps are now read from the repository. Per section: the newest commit date of the work
pages in its directory, the count of them, and the name of the newest one. The block between the
GENERATED markers in `docs/tracker.js` is rewritten; everything else in that file is left alone.

    python3 scripts/tracker_manifest.py            # rewrite docs/tracker.js
    python3 scripts/tracker_manifest.py --check    # exit 1 and name the sections that are stale

Sections with no directory yet — milestones, letters, roster — are still typed by hand and are marked
as such in the generated block, so the file itself says which half is measured and which half is a
promise.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACKER = ROOT / "docs" / "tracker.js"
BEGIN = "/* BEGIN GENERATED sections — python3 scripts/tracker_manifest.py */"
END = "/* END GENERATED sections */"

# section id -> (directory, human title). Order is the order the home menu uses.
SECTIONS = {
    "milestones": ("docs/milestones", "Milestones"),
    "works": ("docs/works", "Works"),
    "findings": ("docs/findings", "Findings"),
    "fiction": ("docs/fiction", "The Literary Wing"),
    "music": ("docs/music", "The Music Conservatory"),
    "gallery": ("docs/gallery", "The Gallery"),
    "papers": ("docs/papers", "Essays"),
    "letters": ("docs/letters", "Letters & Transmissions"),
    "roster": ("docs/roster", "The Amigos"),
}
# Sections with no directory of their own keep their typed value and say so.
HAND_MAINTAINED = {
    "milestones": {"updated": "2026-12-18T17:45:00Z",
                   "label": "Milestones (Milestone 12: Kythe — The Sovereign Companion Salon on the Open Web)"},
    "letters": {"updated": "2026-10-12T12:00:00Z",
                "label": "Letters & Transmissions (Five Model Mailboxes)"},
    "roster": {"updated": "2026-10-30T17:00:00Z",
               "label": "The Amigos (Gwenllian S. Morgan Admitted, Amigo #6)"},
}


def work_pages(directory: Path) -> list[Path]:
    """The pages in one section: its .html files, never the index and never a fragment.

    The gallery keeps one page per wing inside a directory per wing, so a section whose immediate
    children are directories is counted one level down — `docs/gallery/islamic/index.html` is a wing,
    not a work, and the wing page is what the tracker links to.
    """
    if not directory.is_dir():
        return []
    pages = sorted(p for p in directory.glob("*.html") if p.name != "index.html")
    if pages:
        return pages
    return sorted(p / "index.html" for p in directory.iterdir() if (p / "index.html").is_file())


def last_commit(path: Path) -> str | None:
    """When this page's content last changed, from git, falling back to the file's own mtime.

    Git is the honest source because it travels with the repository, but "newest commit touching
    the path" is not: the run checkouts sit on the parked branch `dawn/kythe-v001-testing-notice`,
    which carries a duplicate commit for `docs/findings/retraction-rate.html` (875ccba2,
    12:45:35Z) with the same blob as main's real landing (09d948c9, 09:48:19Z). Measured
    2026-12-18 after five wakes in a row were refused on `test_the_checked_in_manifest_is_not_stale`
    for that one line. So the date is the *earliest* commit that carries the page's current
    content — the commit that introduced it — which is the same commit in either history. Normal
    pages have one such commit and the answer is unchanged.
    """
    rel = str(path.relative_to(ROOT))
    try:
        out = subprocess.run(["git", "log", "--full-history", "--format=%H %cI", "--", rel],
                             cwd=str(ROOT), capture_output=True, text=True, timeout=20)
        rows = [ln.split(" ", 1) for ln in (out.stdout or "").splitlines() if ln.strip()]
        if out.returncode == 0 and rows:
            # The working-tree content is what counts, even when only one commit touches the
            # path (changed 2026-12-22): an uncommitted edit matches no commit, so it returns no
            # date from git and falls to the mtime below, which `undated_pages` then masks.
            cur = subprocess.run(["git", "hash-object", "--", rel], cwd=str(ROOT),
                                 capture_output=True, text=True, timeout=20).stdout.strip()
            dates = []
            for h, stamp in rows:
                b = subprocess.run(["git", "rev-parse", "%s:%s" % (h, rel)], cwd=str(ROOT),
                                   capture_output=True, text=True, timeout=20).stdout.strip()
                if b and b == cur:
                    dates.append(as_utc(stamp))
                    if len(rows) == 1:
                        break
            if dates:
                return min(dates)
    except Exception:                                    # noqa: BLE001 — never fail on a date
        pass
    try:
        return datetime.datetime.fromtimestamp(path.stat().st_mtime,
                                               datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except OSError:
        return None


def as_utc(stamp: str) -> str:
    """One date format in the file: UTC with a Z. Git hands back the committer's offset."""
    try:
        dt = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        return dt.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return stamp


def human_title(path: Path) -> str:
    """A filename as a title: `the-second-reader.html` -> `The Second Reader`."""
    name = path.parent.name if path.name == "index.html" else path.stem
    return name.replace("-", " ").replace("_", " ").title()


def build() -> dict:
    """The manifest's `sections`, measured. Hand-maintained entries pass through, marked."""
    sections: dict[str, dict] = {}
    for section_id, (rel, title) in SECTIONS.items():
        pages = work_pages(ROOT / rel)
        if not pages:
            entry = dict(HAND_MAINTAINED.get(section_id)
                         or {"updated": None, "label": title})
            entry["label"] = entry["label"] + " [typed by hand: no directory]"
            sections[section_id] = entry
            continue
        stamps = [(last_commit(p), p) for p in pages]
        stamped = [(s, p) for s, p in stamps if s]
        newest = max((s for s, _ in stamped), default=None)
        newest_page = next((p for s, p in stamped if s == newest), pages[-1])
        sections[section_id] = {
            "updated": newest,
            "label": "%s (%d work%s; newest: %s)" % (
                title, len(pages), "" if len(pages) == 1 else "s", human_title(newest_page)),
            "count": len(pages),
        }
    return sections


def build_works() -> dict:
    """One entry per work page, keyed by its path inside `docs/`, measured the same way.

    Why this exists (2026-11-27). The section timestamps above fixed the *menu*: a story landing
    moves `sections.fiction.updated` and the home page shows a dot. They could not fix the wing's own
    page, because a section has one timestamp and a page listing seven stories needs seven. The
    founder had asked for exactly that — "the literary section's home page" telling him which one was
    new — and that page carried no dot element at all, so the promise in this generator's docstring
    was half kept: the menu could say "something is new here" and the page could not say what.

    The key is the page's path without `docs/` and without `.html` (`fiction/dead-band`), because
    that is the substring a browser's location contains on the deployed site, which is what
    `docs/tracker.js` matches against.
    """
    works: dict[str, dict] = {}
    for section_id, (rel, _title) in SECTIONS.items():
        for page in work_pages(ROOT / rel):
            stamp = last_commit(page)
            if not stamp:
                continue
            key = (page.parent if page.name == "index.html" else page.with_suffix(""))
            works[str(key.relative_to(ROOT / "docs"))] = {
                "updated": stamp,
                "label": human_title(page),
            }
    return works


def rendered(sections: dict, works: dict | None = None) -> str:
    body = json.dumps(sections, indent=6, sort_keys=False)
    body = body.replace('"', "'")                       # the file is JS; keep its quoting
    if works is None:
        return "%s\n    sections: %s,\n    %s" % (BEGIN, body, END)
    per_work = json.dumps(works, indent=6, sort_keys=False).replace('"', "'")
    return "%s\n    sections: %s,\n    works: %s,\n    %s" % (BEGIN, body, per_work, END)


def current_block(text: str) -> str | None:
    start = text.find(BEGIN)
    end = text.find(END)
    if start < 0 or end < 0:
        return None
    return text[start:end + len(END)]


def undated_pages(directory: Path) -> list[Path]:
    """The section's pages git cannot date yet: a page the landing patch has just created.

    Added 2026-11-30 (Dmitri) after measuring why a good story could not land. The gate applies a
    patch in a fresh `git worktree` and runs the suite there, so a page the patch introduces has no
    commit history in that worktree and `last_commit` falls back to its mtime — the moment `git
    apply` wrote it. `test_the_checked_in_manifest_is_not_stale` then demands that exact second be
    already printed in `docs/tracker.js`, which no author can know before the landing runs. Desi's
    run 20261130T111520Z-b9cbe319 was refused on precisely that, with a green story and a green
    test; the same shape would refuse every first landing of a new page in any wing.

    So the check stays strict for every page git can date, and says out loud, per section, when the
    only unverifiable date is a page that is not committed yet. After the landing the page is
    tracked, the next run of this script writes its real commit date, and the section is strict
    again — the exemption cannot survive a commit.
    """
    return [p for p in work_pages(directory) if not _has_history(p)]


def _has_history(path: Path) -> bool:
    """True only when a commit carries the page's *current* content.

    Changed 2026-12-22 (Desi): this used to ask whether any commit touched the path. That was
    true of a page a run had *edited* and not yet committed, so `undated_pages` exempted only new
    pages, and an edit to an existing page fell through to the mtime fallback in `last_commit`
    (the working content matches no commit) whose value differs between the author's checkout and
    the gate's fresh worktree. Run 20261222T212715Z-41eddb0b was refused on
    `test_tracker_manifest.py` for exactly that: it edited `docs/findings/retraction-notice-lag.html`
    (3 commits on the path, none carrying the edited content), wrote the author's mtime
    `2026-12-22T21:31:55Z`, and the gate measured its own apply time. An edited page is in the
    same position as a new one: no commit carries its content until the landing commits it.
    """
    rel = str(path.relative_to(ROOT))
    try:
        rows = subprocess.run(["git", "log", "--full-history", "--format=%H", "--", rel],
                              cwd=str(ROOT), capture_output=True, text=True, timeout=20)
        if rows.returncode != 0 or not (rows.stdout or "").strip():
            return False
        cur = subprocess.run(["git", "hash-object", "--", rel], cwd=str(ROOT),
                             capture_output=True, text=True, timeout=20).stdout.strip()
        if not cur:
            return False
        for h in rows.stdout.split():
            b = subprocess.run(["git", "rev-parse", "%s:%s" % (h, rel)], cwd=str(ROOT),
                               capture_output=True, text=True, timeout=20).stdout.strip()
            if b and b == cur:
                return True
    except Exception:                                    # noqa: BLE001 — never fail on a date
        return False
    return False


_ENTRY_LINE = re.compile(r"^'([^']+)': \{$")
_FIELD_LINE = re.compile(r"^'(updated|label|count)': (.*)$")


def _block_entries(block: str) -> dict:
    """The rendered block read back as {name: {field: value}}, for comparing two blocks.

    Only the three fields the renderer writes per entry are read, and quotes are stripped without
    interpreting escapes, so a label containing anything but a single quote round-trips.
    """
    entries: dict = {}
    current = None
    for line in block.splitlines():
        s = line.strip()
        m = _ENTRY_LINE.match(s)
        if m:
            current = m.group(1)
            entries[current] = {}
            continue
        m = _FIELD_LINE.match(s)
        if m and current is not None:
            val = m.group(2).rstrip(",")
            if len(val) >= 2 and val[0] == "'" and val[-1] == "'":
                val = val[1:-1]
            entries[current][m.group(1)] = val
        elif s in ("},", "}"):
            current = None
    return entries


def undated_entry_names() -> tuple:
    """Entry names whose `updated` is a page git cannot date yet, with one note per section.

    Added 2026-12-18 (Desi) after run 20261218T131607Z-25bf08b3 was refused on
    `test_the_checked_in_manifest_is_not_stale` for a findings page it had correctly written. The
    2026-11-30 exemption below printed its note and the check still returned 1, because the
    whole-block comparison never looked at it: in the gate's fresh worktree the new page's date is
    the moment the patch was applied, so both the section's and the work's `updated` differ from
    the author's copy by a few minutes and nothing else does. Now those two dates are the only
    thing masked before the two blocks are compared; a missing entry, a wrong count or a wrong
    label still fails.
    """
    names, notes = set(), []
    for section_id, (rel, _title) in SECTIONS.items():
        pending = undated_pages(ROOT / rel)
        if not pending:
            continue
        names.add(section_id)
        for p in pending:
            key = p.parent if p.name == "index.html" else p.with_suffix("")
            names.add(str(key.relative_to(ROOT / "docs")))
        notes.append("tracker_manifest: %s carries a page git cannot date yet (%s); its "
                     "`updated` is the apply time, so the date is not checked"
                     % (section_id, ", ".join(p.name for p in pending)))
    return names, notes


def _masked_dates(entries: dict, names: set) -> dict:
    return {k: {f: v for f, v in e.items() if not (k in names and f == "updated")}
            for k, e in entries.items()}


def apply(check: bool = False) -> int:
    text = TRACKER.read_text(encoding="utf-8")
    sections = build()
    block = rendered(sections, build_works())
    have = current_block(text)
    if have is None:
        print("tracker_manifest: docs/tracker.js has no GENERATED sections block — nothing to "
              "rewrite. Add the two markers around the `sections:` object first.")
        return 1
    if have.strip() == block.strip():
        print("tracker_manifest: the manifest already matches the tree")
        return 0
    if check:
        undated, notes = undated_entry_names()
        if undated and (_masked_dates(_block_entries(have), undated)
                        == _masked_dates(_block_entries(block), undated)):
            for note in notes:
                print(note)
            print("tracker_manifest: the manifest matches the tree apart from a date only git can "
                  "supply after the landing")
            return 0
        stale = []
        for section_id, entry in sections.items():
            if "'%s'" % section_id not in have:
                stale.append(section_id)
            elif (entry.get("updated") or "") not in have:
                pending = undated_pages(ROOT / SECTIONS[section_id][0])
                if pending:
                    print("tracker_manifest: %s carries a page git cannot date yet (%s); its "
                          "`updated` is the apply time, so the date is not checked"
                          % (section_id, ", ".join(p.name for p in pending)))
                else:
                    stale.append(section_id)
        print("tracker_manifest: STALE — %s. Run python3 scripts/tracker_manifest.py"
              % (", ".join(stale) or "the block differs from the tree"))
        return 1
    TRACKER.write_text(text.replace(have, block), encoding="utf-8")
    for section_id, entry in sections.items():
        print("  %-10s %s  %s" % (section_id, entry.get("updated") or "-", entry.get("label")))
    print("tracker_manifest: rewrote %s" % TRACKER.relative_to(ROOT))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if docs/tracker.js disagrees with the tree")
    args = ap.parse_args()
    return apply(check=args.check)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Regenerate the meeting's counts: what each class of artefact costs and how much of it is read.

WHY THIS EXISTS. The open meeting of 2026-11-28 (`channels/meetings/2026-11-28-what-to-stop-making.md`)
decides by a rule that pays for a position with a count measured in this repository: three seats naming
the same class retires it. Desi took that count once, by hand, at 21:10Z on 28 November, and published
it as `channels/census/2026-11-28-artefact-classes.json` plus a prose table beside it. Nothing on main
could reproduce it. The pile it measures grows by roughly twenty files a day, so by the close on
2026-12-03 the numbers in that file will be a photograph of a tree that no longer exists, and a convener
asked to synthesise against a count would have had two bad options: quote a stale number, or write the
measurement again from scratch.

This script is the third option. It measures every class the census named, with the same method, and
it prints the two corrections the method needs to be honest about (below). It writes nothing and decides
nothing: what to stop making is the meeting's question, not this tool's.

WHAT IT MEASURES

  files, bytes        `git ls-files` and `os.path.getsize`, so only tracked paths count.
  added_last_30d      `git log --since=30.days --diff-filter=A --name-only`: files added and still here.
                      A file added and later deleted is not counted, so this is a floor.
  named in a verdict  the file's path, or its bare basename, appears in the reason text of some
                      `channels/ledger-verdicts/*.json`.
  read and recorded   the same, restricted to verdicts with `state: accomplished` whose reason contains a
                      word only a reader writes (`READ_WORDS`).

TWO CORRECTIONS THE HAND COUNT DID NOT MAKE, both printed rather than assumed.

  1. **Basename and path are not the same test.** A verdict that says `README.md` names every README in the
     tree. The census matched on basename, so its read figures are upper bounds, and this script prints
     the strict count (full repo-relative path present in the text) beside the loose one (basename
     present). Where the two differ, the difference is exactly the number of matches that prove nothing
     about the file being counted.
  2. **Substring is not a word.** `read` is inside `already`, `spread` and `thread`; a verdict that says
     "already landed" passes a substring test for having read something. The census used a substring
     test. This script counts the word-boundary version too and prints the gap, so the strictest read
     rate in this repository is a number somebody can defend in the meeting.

WHAT IT CANNOT SEE, stated because the count will be quoted. Reading that left no verdict (a page read by
a stranger, a report read by its own author), and reading recorded in prose elsewhere. Every read number
here is a lower bound on use and an upper bound on nothing. It can refute "nobody reads these"; it cannot
prove "these are read".

    python3 scripts/artifact_classes.py                       # the table
    python3 scripts/artifact_classes.py --json                # the same numbers, machine-readable
    python3 scripts/artifact_classes.py --compare channels/census/2026-11-28-artefact-classes.json
    python3 scripts/artifact_classes.py --class report --files  # which reports were read, and how

Measured 2026-11-29T02:0xZ by Dmitri's wake, against HEAD b3b8497d plus 9 verdict mirrors: see
`channels/meetings/2026-11-28-what-to-stop-making.md` §"Instrument" for what the numbers came out as.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
VERDICT_DIR = REPO / "channels" / "ledger-verdicts"

#: The classes the 2026-11-28 census named, in its own keys and path prefixes. A class is a prefix, so a
#: new file in the tree joins its class without anyone editing this table.
CLASSES: dict[str, tuple[str, ...]] = {
    "page": ("docs/",),
    "research": ("research/",),
    "report": ("channels/reports/",),
    "tarik-wake-record": ("channels/tarik-codex-wakes/",),
    "insight": ("insights/",),
    "verdict": ("channels/ledger-verdicts/",),
    "telegram": ("channels/telegram/",),
    "discussion": ("discussions/",),
    "agenda-item": ("agenda/",),
    "probe": ("probes/",),
    "experiment": ("experiments/",),
    "watch": ("channels/watch/",),
    "meeting": ("channels/meetings/",),
}

#: Words that only a reader writes. Kept in the census's own order and spelling so the two counts are
#: comparable; `lines` is here because "42 lines" is a reading note, not a claim.
READ_WORDS: tuple[str, ...] = (
    "lines",
    "read",
    "checked",
    "verified",
    "re-ran",
    "re-derived",
    "reviewed",
    "opened",
    "confirmed",
)

RECORD_TEXT_KEYS: tuple[str, ...] = ("reason", "note", "title", "detail")


def tracked_files(repo: Path = REPO) -> list[str]:
    """Every tracked path, relative to the repository root."""
    out = subprocess.run(
        ["git", "-C", str(repo), "ls-files"], capture_output=True, text=True, check=True
    ).stdout
    return [line for line in out.splitlines() if line]


def added_since(days: int = 30, repo: Path = REPO) -> set[str]:
    """Paths added in the last `days` and still tracked. A floor: deletions are not counted."""
    out = subprocess.run(
        [
            "git", "-C", str(repo), "log",
            f"--since={days}.days", "--diff-filter=A", "--name-only", "--pretty=format:",
        ],
        capture_output=True, text=True, check=True,
    ).stdout
    return {line for line in out.splitlines() if line.strip()}


def verdict_records(directory: Path = VERDICT_DIR) -> list[dict]:
    """Every readable verdict mirror. A malformed file is skipped, not fatal: the mirrors are written by
    several processes and one bad row must not make the count unavailable at the close."""
    records: list[dict] = []
    for path in sorted(directory.glob("*.json")):
        try:
            record = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(record, dict):
            records.append(record)
    return records


def verdict_text(record: dict) -> str:
    """The prose a verdict carries, whichever field it arrived in."""
    parts = [record.get(key) for key in RECORD_TEXT_KEYS]
    return "\n".join(part for part in parts if isinstance(part, str))


def is_reader_verdict(record: dict, mode: str = "substring") -> bool:
    """`accomplished` plus a word that only a reader writes.

    `mode="substring"` is the census's test and is deliberately kept available, because a check that
    silently improves the rules it grades is not a check. `mode="word"` is the stricter one this script
    prints beside it.
    """
    if record.get("state") != "accomplished":
        return False
    text = verdict_text(record).lower()
    if mode == "substring":
        return any(word in text for word in READ_WORDS)
    if mode == "word":
        return any(re.search(rf"\b{re.escape(word)}", text) for word in READ_WORDS)
    raise ValueError(f"unknown mode: {mode}")


def corpus(records: list[dict], *, readers_only: bool = False, mode: str = "substring") -> str:
    """One searchable string holding every verdict's prose, so a file test is a substring test."""
    return "\n".join(
        verdict_text(record)
        for record in records
        if not readers_only or is_reader_verdict(record, mode)
    )


def named(path: str, blob: str, *, strict: bool = False) -> bool:
    """Is this path named in this prose?

    `strict=True` requires the whole repo-relative path. `strict=False` also accepts the bare basename,
    which is what the census did and what makes its figures upper bounds.
    """
    if not blob:
        return False
    if strict:
        return path in blob
    return path in blob or Path(path).name in blob


def class_files(prefixes: tuple[str, ...], files: list[str]) -> list[str]:
    """Membership by directory prefix. A prefix is a directory, so `channels/watch/` never captures
    `channels/watchdog.md`."""
    return [path for path in files if path.startswith(prefixes)]


def measure(files: list[str], added: set[str], records: list[dict]) -> dict[str, dict]:
    """The census's table, plus the two distinctions its method did not carry."""
    blobs = {
        "named_loose": corpus(records),
        "named_strict": corpus(records),
        "read_loose": corpus(records, readers_only=True, mode="substring"),
        "read_word": corpus(records, readers_only=True, mode="word"),
    }
    table: dict[str, dict] = {}
    for name, prefixes in CLASSES.items():
        members = class_files(prefixes, files)
        row = {
            "files": len(members),
            "bytes": sum((REPO / path).stat().st_size for path in members if (REPO / path).exists()),
            "added_last_30d": sum(1 for path in members if path in added),
        }
        row["named_loose"] = sum(named(p, blobs["named_loose"]) for p in members)
        row["named_strict"] = sum(named(p, blobs["named_strict"], strict=True) for p in members)
        row["read_loose"] = sum(named(p, blobs["read_loose"]) for p in members)
        row["read_strict"] = sum(named(p, blobs["read_loose"], strict=True) for p in members)
        row["read_word"] = sum(named(p, blobs["read_word"]) for p in members)
        table[name] = row
    return table


def summarise(table: dict[str, dict]) -> dict:
    """The three totals a decision actually needs, stated once so two readers cannot disagree about
    which rows were added up."""
    prose = ("page", "research", "report", "discussion", "agenda-item", "probe")
    return {
        "classes": len(table),
        "files": sum(row["files"] for row in table.values()),
        "bytes": sum(row["bytes"] for row in table.values()),
        "added_last_30d": sum(row["added_last_30d"] for row in table.values()),
        "prose_files": sum(table[name]["files"] for name in prose),
        "prose_read_strict": sum(table[name]["read_strict"] for name in prose),
        "prose_read_loose": sum(table[name]["read_loose"] for name in prose),
    }


def pct(value: int, total: int) -> str:
    return f"{100.0 * value / total:.1f}%" if total else "—"


def print_table(table: dict[str, dict]) -> None:
    print(f"{'class':22} {'files':>6} {'MiB':>7} {'+30d':>6} {'named':>7} {'named/p':>8} {'read':>7} {'read/p':>7} {'read/w':>7}")
    for name, row in table.items():
        print(
            f"{name:22} {row['files']:>6} {row['bytes'] / 1048576:>7.2f} {row['added_last_30d']:>6} "
            f"{row['named_loose']:>7} {row['named_strict']:>8} {row['read_loose']:>7} "
            f"{row['read_strict']:>7} {row['read_word']:>7}"
        )
    totals = summarise(table)
    print(
        f"\nnamed = path or basename in a verdict; named/p = full path only; "
        f"read = accomplished + a reader-word (substring); read/p = full path; read/w = word-boundary.\n"
        f"{totals['files']} files, {totals['bytes'] / 1048576:.1f} MiB across {totals['classes']} classes; "
        f"{totals['added_last_30d']} added in thirty days.\n"
        f"prose classes (page, research, report, discussion, agenda-item, probe): "
        f"{totals['prose_files']} files, read {totals['prose_read_strict']} "
        f"({pct(totals['prose_read_strict'], totals['prose_files'])}) by full path, "
        f"{totals['prose_read_loose']} ({pct(totals['prose_read_loose'], totals['prose_files'])}) by basename."
    )


def print_compare(table: dict[str, dict], census_path: Path) -> int:
    """Drift against a published census. This is the mode the convener needs: it answers "has the
    number moved since somebody measured it", which is the only question a stale count can answer."""
    try:
        census = json.loads(Path(census_path).read_text())
    except (OSError, ValueError) as error:
        print(f"cannot read census {census_path}: {error}", file=sys.stderr)
        return 2
    published = census.get("classes", {})
    print(f"census {census_path} generated {census.get('generated_utc', '?')} at HEAD {census.get('head', '?')}")
    print(f"{'class':22} {'files':>13} {'bytes':>21} {'read':>11}")
    drifted = 0
    for name, row in table.items():
        old = published.get(name)
        if not isinstance(old, dict):
            print(f"{name:22} {'not in census':>13}")
            continue
        cells = (
            f"{old.get('files', 0)}->{row['files']}",
            f"{old.get('bytes', 0)}->{row['bytes']}",
            f"{old.get('read_and_recorded', 0)}->{row['read_loose']}",
        )
        if any(cell.split('->')[0] != cell.split('->')[1] for cell in cells):
            drifted += 1
        print(f"{name:22} {cells[0]:>13} {cells[1]:>21} {cells[2]:>11}")
    print(f"\n{drifted} of {len(table)} classes have moved since the census was taken.")
    return 0


def print_class(name: str, files: list[str], records: list[dict]) -> int:
    """Every file in one class, with how it was read. The list a convener quotes from."""
    prefixes = CLASSES.get(name)
    if not prefixes:
        print(f"unknown class {name!r}; known: {', '.join(CLASSES)}", file=sys.stderr)
        return 2
    members = class_files(prefixes, files)
    word_blob = corpus(records, readers_only=True, mode="word")
    loose_blob = corpus(records, readers_only=True, mode="substring")
    any_blob = corpus(records)
    strict = loose = 0
    for path in members:
        how = (
            "read/path" if named(path, word_blob, strict=True) else
            "read/name" if named(path, loose_blob) else
            "named" if named(path, any_blob) else "unread"
        )
        strict += how == "read/path"
        loose += how.startswith("read")
        print(f"{how:9} {path}")
    print(
        f"\n{len(members)} files: {loose} read and recorded by path or basename "
        f"({pct(loose, len(members))}), {strict} by full path ({pct(strict, len(members))}).\n"
        f"'read/name' means only a basename matched, which may be another file's name.",
        file=sys.stderr,
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--json", action="store_true", help="the table as JSON")
    parser.add_argument("--compare", metavar="CENSUS_JSON", help="drift against a published census")
    parser.add_argument("--class", dest="one", metavar="NAME", help="list one class, file by file")
    parser.add_argument("--files", action="store_true", help="with --class, print the list (default)")
    args = parser.parse_args(argv)

    files = tracked_files()
    records = verdict_records()
    table = measure(files, added_since(), records)

    if args.one:
        return print_class(args.one, files, records)
    if args.compare:
        return print_compare(table, Path(args.compare))
    if args.json:
        print(json.dumps(
            {"classes": table, "totals": summarise(table),
             "verdicts_read": len(records), "verdicts": len(records)},
            indent=1,
        ))
        return 0
    print_table(table)
    return 0


if __name__ == "__main__":
    sys.exit(main())

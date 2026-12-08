#!/usr/bin/env python3
"""sweep_risks.py — turn OPEN risks into daily work, so they actually get fixed.

The ledger makes risks visible but doesn't force action. This sweep, run each
cycle, reads OPEN risks and turns them into actionable tasks for their owner.
It is self-healing AND bounded, so it can run for a thousand years without the
live ledger growing without end:

1. RETIRES closed risks. Any risk marked Done/Closed is moved OUT of the live
   ledger (channels/risks.md) into the append-only archive, filed per year
   (channels/risk-archive/<year>.md). The live ledger therefore holds only OPEN
   risks (plus the rule preamble) and stays small no matter how much history
   accrues; the archive is the permanent institutional memory, filed by year so
   it stays navigable and is never discarded.
2. Reassigns stale risks (open > STALE_DAYS, owner not acting) to the master
   repair-amigo IN THE LEDGER, so nothing is orphaned waiting on a non-acting
   owner.
3. Regenerates channels/tasks.md from exactly the currently-OPEN risks, so the
   task list stays in sync with the ledger.

4. Never guesses at a row it cannot parse. A risk row is five cells, and a literal
   pipe inside prose must be written `\|`; a row that does not yield five cells is
   reported by id and cell count, left OPEN (never archived on a guess) and labelled
   MALFORMED in the task list. Until 2026-12-08 it was split positionally, so one
   stray pipe moved a status cell and two CLOSED risks were re-published as open work
   on every sweep.

Writes to the task list and ledger (channels/*.md), NOT the email outbox, so
this never emails anyone and can't rearm a loop.
"""
from __future__ import annotations

import datetime
import os
import pathlib
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cas_write import snapshot, write_if_unchanged  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parent.parent
CH = REPO / "channels"
RISKS = CH / "risks.md"
ARCHIVE_DIR = CH / "risk-archive"   # per-year append-only files inside this dir
TASKS = CH / "tasks.md"   # a task list the amigos read in context, NOT the email outbox

MASTER_REPAIR = "Desi (master repair-amigo)"
STALE_DAYS = 3            # a risk open past this, owner not acting -> reassign
# 2026-12-08 — how many times a whole-file rewrite re-reads and re-derives after the guard
# refuses it because another writer got there first. Both writes here (risks.md and the block of
# tasks.md) are last-writer-wins and run ~12 times a day from the channel poll, so a refusal is
# normal; five is enough that a refusal at the end means the file is being written continuously,
# and the run then says so instead of writing over whatever landed.
CAS_ATTEMPTS = 5

# 2026-11-02 — THE SWEEP OWNS ONE BLOCK OF channels/tasks.md, NOT THE FILE.
#
# The old body rebuilt the whole file as `everything-before-"## Open Risks" + generated block`,
# which deletes every section below that heading on every run. Sections are exactly what the
# amigos and the human add there: the founder's "it is a numbers game" rule, the tribe-outreach
# plan, and three sections filed on 2026-11-02 all lived below it. And this script is not rare:
# `.github/scripts/poll_channels.py` runs it on every channel poll, ~12 times a day, and
# `channel-poll.yml` then stages all of `channels/`, commits "feat(channels): frequent poll" and, on
# a rejected push, rebases and retries — so the deletion arrived as an ordinary-looking commit with
# no conflict and no name against the act. Measured: 53,793 characters of the file (from character
# 75,739 to the end) were inside the region the sweep regenerated away.
#
# So it splices now, between the heading and the next level-2 heading, and never writes anything
# outside that span. `tests/test_sweep_risks_block.py` fails if a section after the block is ever
# lost again.
BLOCK_HEADING = "## Open Risks"
BEGIN_MARK = "<!-- sweep-risks:begin -->"
END_MARK = "<!-- sweep-risks:end -->"
HEADING = re.compile(r"^## Open Risks\b.*$", re.MULTILINE)
# What this script itself writes, so a migration can recognise where its own output ends.
GENERATED_ROW = re.compile(r"^- \[\d{4}-\d{2}-\d{2}\] \*\*R-[0-9]+\*\*")
GENERATED_NOTE = re.compile(r"^  (Fix, then mark Done in channels/risks\.md\.|OVERDUE — reassigned to you\.)")
PLACEHOLDER = "*(No open risks in ledger)*"


def split_block(raw: str) -> tuple[str, str, str]:
    """(before, block, after) around the region this script owns.

    The region is between BEGIN_MARK and END_MARK, on their own lines. `after` is everything the
    script has no business rewriting, which is the point: see the 2026-11-02 note above.

    A file with no markers is migrated by recognising the shape of this script's own output: the
    heading, then blank lines, the placeholder, and rows of the form `- [YYYY-MM-DD] **R-n** …`
    with their one-line note. The first line that is none of those ends the span — which is how a
    migration stops at the first task item somebody wrote underneath, instead of eating it.
    """
    # Anchored to the start of a line on purpose: the markers are quoted in prose all over the
    # record (this report included), and a substring search would pick the quotation instead of the
    # fence the first time somebody wrote the words above it.
    b = re.search(r"^" + re.escape(BEGIN_MARK) + r"[ \t]*$", raw, re.MULTILINE)
    e = re.search(r"^" + re.escape(END_MARK) + r"[ \t]*$", raw, re.MULTILINE) if b else None
    if b and e and e.start() > b.start():
        end = e.end()
        if raw[end:end + 1] == "\n":
            end += 1
        return raw[:b.start()], raw[b.start():end], raw[end:]
    m = HEADING.search(raw)
    if not m:
        return raw, "", ""
    keep = [raw[m.start():m.end()]]
    for line in raw[m.end():].splitlines(keepends=True):
        s = line.strip()
        if not s or s == PLACEHOLDER or GENERATED_ROW.match(line) or GENERATED_NOTE.match(line):
            keep.append(line)
        else:
            break
    span = "".join(keep)
    return raw[:m.start()], span, raw[m.start() + len(span):]


def _with_markers(before: str, body: str, after: str) -> str:
    """Assemble the file: the owned region fenced, everything else verbatim."""
    if before and not before.endswith("\n\n"):
        before = before.rstrip("\n") + "\n\n"
    if not body.endswith("\n"):
        body += "\n"
    if after and not after.startswith("\n"):
        after = "\n" + after
    return before + BEGIN_MARK + "\n" + body + END_MARK + "\n" + after


def _notice_displaced(old_block: str) -> None:
    """Say what is about to be replaced inside the fence, instead of dropping it quietly.

    The fence makes the sweep the owner of its region, which is the fix. It does not make the
    *loss* of something a person put there acceptable — so the loss is named, with a count and the
    first line, on the same principle as every other refusal in this repository: a silent deletion
    reads exactly like a deletion nobody minded.
    """
    keep = {PLACEHOLDER, BEGIN_MARK, END_MARK, ""}
    displaced = [l for l in (old_block or "").splitlines()
                 if l.strip() not in keep and not HEADING.match(l)
                 and not GENERATED_ROW.match(l) and not GENERATED_NOTE.match(l)]
    if displaced:
        print("NOTICE: %d line(s) inside the sweep fence are not this script's output and are about "
              "to be replaced: %r" % (len(displaced), displaced[0][:120]))


def write_block(block: str) -> str:
    """Splice the generated block into tasks.md. Returns written | unchanged | refused: why.

    Reads immediately before writing, re-splices, and writes through the compare-and-swap guard
    (`cas_write.write_if_unchanged`: hash what was read, temp file, `os.replace` only if the hash
    still matches), so a reader never sees a half-written ledger and a section a person added
    between the read and the write is never silently replaced by the copy this run read. If the
    file changed underneath it, the loop re-reads and re-splices rather than giving up on the
    first refusal — a refusal here is a normal outcome, not a failure. The span it writes is the
    span it owns, so a concurrent writer's section cannot be deleted by it — which is what
    happened twelve times a day until 2026-11-02.
    """
    body = block if block.lstrip().startswith("## ") else BLOCK_HEADING + "\n\n" + block
    body = body.rstrip("\n") + "\n"
    for attempt in range(1, CAS_ATTEMPTS + 1):
        current, sha = snapshot(TASKS)
        if current is None:
            current = "# Commons tasks\n"
        before, old, after = split_block(current)
        _notice_displaced(old)
        new = _with_markers(before, body, after)
        if new == current:
            return "unchanged"
        try:
            ok, why = write_if_unchanged(TASKS, new, sha)
        except OSError as exc:
            return "refused: %s: %s" % (type(exc).__name__, exc)
        if ok:
            return "written"
        print("NOTICE: tasks.md changed between the read and the write (%s); re-reading and "
              "re-splicing (%d/%d)" % (why, attempt, CAS_ATTEMPTS))
    return "refused: the file kept changing under the write (%d attempts)" % CAS_ATTEMPTS


N_CELLS = 5   # ID | Risk / need | Flags (finder) | Status | Owner

# A cell boundary is a pipe that is not escaped. GFM's rule for a table cell is that a literal
# pipe inside prose is written `\|`, so honouring the escape is the one way a cell can be located
# without guessing — see `_rows_from` for what happened while this script did not.
_CELL_BOUNDARY = re.compile(r"(?<!\\)\|")


def _split_cells(line: str) -> list[str]:
    """The cells of a markdown table row, with `\\|` read as a literal pipe inside a cell."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    return [c.strip().replace("\\|", "|") for c in _CELL_BOUNDARY.split(body)]


def _rows_from(lines: list[str]) -> list[dict]:
    """The data rows of a ledger, parsed. Pure: takes lines, reads nothing.

    A row is five cells. Until 2026-12-08 this split on every pipe and took the first five, and a
    row carrying an unescaped pipe in its prose therefore had its status land in the flags cell and
    its owner out of reach: R-011 (`grep -rln 'retirement_watch\\ | hosts_watch…'`) and R-013 (`|| echo
    "push failed"`) were closed and parsed as open, so neither was ever archived and both were
    re-published into channels/tasks.md as OVERDUE work on every sweep
    (channels/reports/2026-12-08-desi-the-overwrite-guard-is-right-and-the-row-parser-under-it-is-not.md).

    A row that does not yield five cells is now returned with `malformed` set to the count it did
    yield, its id and its owner kept, and its status left EMPTY — which means OPEN, because
    archiving a live risk is the worse error of the two. `main()` prints one NOTICE per such row
    instead of reading a cell that is not the cell.
    """
    rows = []
    for line in lines:
        if not line.startswith("| R-"):
            continue
        cells = _split_cells(line)
        if len(cells) == N_CELLS:
            rows.append({
                "id": cells[0],
                "risk": cells[1],
                "flagged": cells[2],
                "status": cells[3],
                "owner": cells[4],
                "_line": line,   # exact source row, for in-place archive
                "malformed": 0,
            })
        else:
            rows.append({
                "id": cells[0] if cells else "",
                "risk": " | ".join(cells[1:N_CELLS - 2]),
                "flagged": "",
                "status": "",           # unknown -> open, the safe direction
                "owner": cells[-1] if len(cells) > 1 else "",
                "_line": line,
                "malformed": len(cells),
            })
    return rows


def parse_risks(text: str | None = None) -> list[dict]:
    """Parse ledger data rows into dicts, preserving the full source row.

    Only lines that START a data row ('| R-') are treated as risks. Header,
    separator, purpose prose, and working-rule notes are returned separately so
    the live ledger can be rebuilt cleanly around just the OPEN rows.

    `text` lets a caller parse the bytes it already read and hashed (the
    compare-and-swap in `_save_ledger` does exactly that); with no argument this
    reads channels/risks.md, which is how every other caller has always used it.
    """
    if text is None:
        if not RISKS.exists():
            return []
        text = RISKS.read_text(encoding="utf-8")
    return _rows_from(text.splitlines(keepends=False))


def find_header(lines: list[str]) -> int:
    """Index of the table header line ('| ID |'), -1 if absent."""
    for i, line in enumerate(lines):
        if line.startswith("| ID") or line.startswith("| ID "):
            return i
    return -1


# The status cell is free prose written by six authors in markdown, so a closure arrives bolded,
# capitalised, struck through or plain: "**CLOSED 2026-11-20 (Desi).**", "closed 2026-11-19",
# "RESOLVED — see the discussion", "Done — fixed by hand". The test below used to be a
# case-sensitive substring match for the two title-case spellings only, so R-011 — closed in
# capitals on 2026-11-20 — was printed into channels/tasks.md as an OPEN, OVERDUE, reassigned risk
# for five days, and the amigo who filed it kept an item on her own to-do list to "keep it warm".
# Measured 2026-11-25 (Gwen): discussions/2026-11-20-whole-repo-review.md §1.
#
# The repair reads only the FIRST WORD of the cell, case-insensitively, with leading markdown
# stripped, and it is deliberately not a case-fold of the whole cell. Prose contains "done" and
# "closed" in sentences that mean the opposite ("nothing is done yet", "this cannot be closed from
# a wake"), and a broad fold would retire live risks — a worse failure than a stale nag, because
# retiring moves the row out of the file every amigo reads. This only ever narrows the open set,
# and only on a row whose status *begins* with a closure word. Pinned by
# tests/test_sweep_risks_block.py::TestAClosureWrittenInCapitalsIsSeen.
_STATUS_LEAD = re.compile(r"^[\s*>_~`]*([A-Za-z]+)")
_CLOSURE_WORDS = frozenset({"done", "closed", "resolved", "fixed"})


def _is_open(r: dict) -> bool:
    status = r["status"] or ""
    lead = _STATUS_LEAD.match(status)
    if lead and lead.group(1).lower() in _CLOSURE_WORDS:
        return False
    return "Done" not in status and "Closed" not in status


def _apply_owner_map(lines: list[str], owner_map: dict[str, str]) -> list[str]:
    """Rewrite the Owner cell of the given risk ids. Pure: lines in, lines out.

    Rows that do not parse as five cells are left exactly as they are: rewriting cell 4 of a row
    whose cells have shifted would write the owner into somebody else's column.
    """
    if not owner_map:
        return lines
    out = []
    for line in lines:
        if line.startswith("| R-"):
            cells = _split_cells(line)
            if len(cells) == N_CELLS and cells[0] in owner_map and cells[4] != owner_map[cells[0]]:
                cells[4] = owner_map[cells[0]]
                line = "| " + " | ".join(cells) + " |"
        out.append(line)
    return out


def rebuild_ledger(text: str, owner_map: dict[str, str] | None = None) -> tuple[str, list[dict]]:
    """(the ledger with its closed rows removed, those rows). Pure: reads nothing, writes nothing.

    This used to be `retire_closed`, which read channels/risks.md, rebuilt it and wrote it inside
    one function — so an edit somebody made to a risk row in between was replaced by the copy the
    sweep had read, twelve times a day. Derivation is now separate from the write: `_save_ledger`
    reads once, hashes, calls this on those bytes, and writes only if the file still hashes to what
    it read. The stale-owner reassignment is folded into the same pass, so one file is derived once
    and written once instead of being rewritten and re-read.
    """
    lines = _apply_owner_map(text.splitlines(keepends=False), owner_map or {})
    rows = _rows_from(lines)
    header_idx = find_header(lines)
    # preamble = everything before the table header (purpose, title).
    # table_header = the header + separator lines.
    if header_idx >= 0:
        preamble = lines[:header_idx]
        table_header = lines[header_idx:header_idx + 2]  # header + separator
        rest = lines[header_idx + 2:]
    else:
        preamble = []
        table_header = []
        rest = lines

    # trailing prose = anything after the table that is NOT a data row
    # (the working-rule notes and closing line).
    trailing = [line for line in rest if not line.startswith("| R-")]

    open_rows = [r for r in rows if _is_open(r)]
    closed_rows = [r for r in rows if not _is_open(r)]

    # Rebuild the live ledger: preamble + table header + OPEN rows + trailing.
    # This keeps the live ledger bounded to what is actionable.
    rebuilt = list(preamble)
    if table_header:
        rebuilt.extend(table_header)
    for r in open_rows:
        rebuilt.append(r["_line"])
    rebuilt.extend(trailing)
    # Collapse any run of blank lines to a single blank for readability.
    clean = []
    prev_blank = False
    for line in rebuilt:
        blank = line.strip() == ""
        if blank and prev_blank:
            continue
        clean.append(line)
        prev_blank = blank
    return "\n".join(clean).rstrip("\n") + "\n", closed_rows


def archive_rows(closed_rows: list[dict]) -> list[str]:
    """Append retired rows to the per-year archive; return the ids actually filed.

    Idempotent and never duplicating, which is what makes it safe to call after a write that a
    later run will derive again: a row already in the archive is not filed twice. Keyed on
    (id, need), not id alone, because a recycled id is a different risk: on 2026-09-25 the live
    R-006 ("actuator diff-path parser fails open on quoted paths") collided with an archived R-006
    from 2026-09-05 and vanished on retire.

    Filed, never time-discarded: the archive is the institutional memory, kept indefinitely but
    organized so old entries stay navigable (one readable file per year).
    """
    if not closed_rows:
        return []
    arch_rows = set()
    if ARCHIVE_DIR.exists():
        for p in ARCHIVE_DIR.glob("*.md"):
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.startswith("| R-"):
                    cells = _split_cells(line)
                    if cells:
                        arch_rows.add((cells[0], cells[1] if len(cells) > 1 else ""))
    new_arch = [r for r in closed_rows if (r["id"], r["risk"]) not in arch_rows]
    if not new_arch:
        return []
    today = datetime.date.today()
    by_year: dict[int, list[dict]] = {}
    for r in new_arch:
        m = re.search(r"(\d{4}-\d{2}-\d{2})", r["status"])
        yr = int(m.group(1)[:4]) if m else today.year
        by_year.setdefault(yr, []).append(r)
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    for yr, rows_in_year in sorted(by_year.items()):
        path = ARCHIVE_DIR / f"{yr}.md"
        fresh = not path.exists()
        with open(path, "a", encoding="utf-8") as f:
            if fresh:
                f.write(f"# Risk archive — {yr}\n\n")
                f.write(f"> Retired (Done/Closed) risks from the LLM Symposium risk ledger, filed "
                        f"here each year by sweep_risks.py so the live ledger stays bounded. "
                        f"Appended; kept indefinitely as institutional memory.\n\n")
            f.write(f"\n## Retired {today.isoformat()}\n\n")
            f.write("| ID | Risk / need | Flags (finder) | Status | Owner |\n")
            f.write("|----|-------------|-----------|--------|-------|\n")
            for r in rows_in_year:
                f.write(r["_line"] + "\n")
    return [r["id"] for r in new_arch]


def _save_ledger(derive, attempts: int = CAS_ATTEMPTS) -> tuple[str, list[dict]]:
    """Read risks.md once, derive from those bytes, write only if they are still on disk.

    Returns `(outcome, closed_rows)` where outcome is `written`, `unchanged`, `absent` or
    `refused`. On a refusal the loop RE-READS AND DERIVES AGAIN rather than giving up: the guard
    exists to stop the sweep overwriting a person's edit, not to make the sweep stop working. A
    refusal at the last attempt returns `refused` with nothing written, so the next poll retries
    and this run says so in its own output.
    """
    for attempt in range(1, attempts + 1):
        text, sha = snapshot(RISKS)
        if text is None:
            return "absent", []
        new, closed = derive(text)
        if new == text:
            return "unchanged", []
        try:
            ok, why = write_if_unchanged(RISKS, new, sha)
        except OSError as exc:
            print("REFUSED: risks.md could not be written: %s: %s" % (type(exc).__name__, exc))
            return "refused", []
        if ok:
            return "written", closed
        print("NOTICE: risks.md changed between the read and the write (%s); re-reading and "
              "deriving again (%d/%d)" % (why, attempt, attempts))
    print("REFUSED: risks.md changed under every one of %d attempts; nothing was written this "
          "run and the next poll will retry" % attempts)
    return "refused", []


def _first_seen(r: dict, existing_tasks: str, today: str) -> str:
    """The earliest date this risk appeared in the task list, if we have it.

    Task lines are written as '- [YYYY-MM-DD] **R-xxx** (...)', and the file
    accumulates lines over runs, so we take the earliest date across matches.
    """
    id_ = re.escape(r["id"])
    dates = []
    for m in re.finditer(r"\[(\d{4}-\d{2}-\d{2})\][^\n]*" + id_, existing_tasks):
        dates.append(m.group(1))
    for m in re.finditer(id_ + r"[^\n]*\[(\d{4}-\d{2}-\d{2})\]", existing_tasks):
        dates.append(m.group(1))
    return min(dates) if dates else today


def _days_open(first: str, today: str) -> int:
    try:
        return (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(first)).days
    except ValueError:
        return 0



def main() -> int:
    rows = parse_risks()
    today = datetime.date.today().isoformat()
    existing = TASKS.read_text(encoding="utf-8") if TASKS.exists() else ""

    # A row this script cannot parse is a defect in the ledger, not a risk to reassign: say so by
    # id, and take nothing else from it (see `_rows_from`).
    for r in rows:
        if r["malformed"]:
            print("NOTICE: %s has %d cells, not %d — a literal pipe inside prose splits the row; "
                  "write it as \\| . Left open and not archived this run; the task list says so."
                  % (r["id"], r["malformed"], N_CELLS))

    # Reassign stale risks to the master repair-amigo in the ledger.
    reassign = {}
    for r in rows:
        if r["malformed"] or not _is_open(r):
            continue
        first = _first_seen(r, existing, today)
        if _days_open(first, today) >= STALE_DAYS and "master repair-amigo" not in r["owner"]:
            reassign[r["id"]] = MASTER_REPAIR
    # One derivation, one guarded write: the stale-owner reassignment and the removal of closed
    # rows happen in the same pass over the same bytes, so a person editing a risk row between
    # the sweep's read and its write is not overwritten by the copy the sweep read.
    outcome, closed = _save_ledger(lambda text: rebuild_ledger(text, reassign))
    if outcome == "written":
        for rid in sorted(reassign):
            print(f"STALE: {rid} reassigned -> {reassign[rid]}")
        retired = archive_rows(closed)
        if retired:
            print(f"Retired {len(retired)} closed risk(s) -> channels/risk-archive.md")
    elif outcome == "refused":
        return 1

    # Refresh rows from the (now rebuilt) live ledger for the task list.
    rows = parse_risks()
    open_rows = [r for r in rows if _is_open(r)]

    if open_rows:
        print(f"{len(open_rows)} OPEN risk(s):")
        for r in open_rows:
            print(f"- {r['id']} ({r['owner']}): {r['risk'][:70]}")
    else:
        print("no open risks")

    # Regenerate the Open Risks BLOCK, and only that block (2026-11-02). The rest of tasks.md —
    # every section the amigos and the human have placed there — is not this script's to rewrite,
    # and rewriting it was deleting 53,793 characters of the file on every poll.
    block = ["## Open Risks (from channels/risks.md)\n"]
    if not open_rows:
        block.append("\n*(No open risks in ledger)*\n")
    else:
        for r in open_rows:
            first = _first_seen(r, existing, today)
            if r["malformed"]:
                block.append(
                    f"\n- [{first}] **{r['id']}** ({r['owner']}) MALFORMED: the ledger row has "
                    f"{r['malformed']} cells and reads as neither open nor closed — a literal pipe "
                    f"inside prose must be written `\\|`. The sweep will not guess until it is "
                    f"repaired in channels/risks.md.\n")
                continue
            overdue = _days_open(first, today) >= STALE_DAYS
            tag = " OVERDUE" if overdue else ""
            note = "  OVERDUE — reassigned to you. Fix, then mark Done in channels/risks.md." if (overdue and "master repair-amigo" in r["owner"]) else "  Fix, then mark Done in channels/risks.md."
            block.append(f"\n- [{first}] **{r['id']}** ({r['owner']}){tag}: {r['risk'][:90]}\n{note}\n")
    outcome = write_block("".join(block))
    print(f"tasks.md: {outcome}")
    if outcome.startswith("refused"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

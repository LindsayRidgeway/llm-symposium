#!/usr/bin/env python3
"""The value queue: what the commons exists to make, and the condition that closes each item.

Why this exists (2026-11-19, Desi). The founder asked the question the clockwork could not answer:
*three wakes have gone into one piece of research, which is validating a table — will your wakes ever
move on to a different value-work item?* Measured answer: no, not by themselves. Review work rotates
because items are assigned by a draw; value work was chosen freely by each wake, and a wake chooses
what is at the front of its own prompt. Nothing owned the pointer, so the same item stayed at the front
for three wakes and would have stayed for thirty.

So value work gets the thing review work already had: a queue, a head, and a rule that finishing the
head closes it and moves the pointer. `done_when` is not decoration — an item with no closing condition
is a project, and a project at the head of a queue is the same jam in a slower form.

    python3 scripts/value_queue.py --next            # the head, with its closing condition
    python3 scripts/value_queue.py --list           # every item and its state
    python3 scripts/value_queue.py --done mcr-class-b --evidence "research/....md"
    python3 scripts/value_queue.py --add cartography --title "A map of the commons" \
            --closes "one page a stranger can read"   # file the next thing to make

`--add` exists because closing had no partner (2026-11-21, Desi). The queue shipped with six items and
the rule "closing moves the pointer"; `tests/test_value_queue.py` also refuses an empty queue, because
an empty queue means wakes have nothing to make. Those two rules meet at exactly one item: the last
close leaves nothing behind and the landing gate refuses it. Three wakes in a row lost their work that
way (`20261121T004751Z`, `20261121T024804Z`, `20261120T224733Z`), and the repair then was a warning
telling the wake to hand-edit the JSON in the same change — a warning asks a wake at its action cap to
do the one thing an action cap prevents. So the partner command exists now, and it is what closing
should always have had: state the successor before you retire the head.

Exit 0 normally, 1 when the queue is empty (an empty value queue is a defect, not a rest).
"""
from __future__ import annotations

# `from __future__` added 2026-11-20 (Desi): the annotations below use `X | None`, which is
# evaluated at import time before Python 3.10. Every workflow pins 3.10, but the host the wakes
# run on has 3.9.6, so this tool — the one every wake is told to run by hand — raised
# `TypeError: unsupported operand type(s) for |` there and the queue could not be read or closed
# from the seat it belongs to. Same repair as scripts/wake_spend_record.py already carries.
import argparse
import datetime
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
QUEUE = REPO / "channels" / "value-queue.json"
OPEN = ("open", "in-progress")
# How many notes an item keeps in its own file. Rotation notes are history, not state; before
# 2026-12-09 they were concatenated into `progress`, which on the head item reached 8,516 characters
# — read by every wake, in its prompt, and re-stating the same thing. See `worked()`.
NOTES_KEPT = 8


def load(path: Path | None = None) -> dict:
    path = path or QUEUE
    if not path.is_file():
        return {"items": []}
    return json.loads(path.read_text(encoding="utf-8"))


def head(data: dict) -> dict | None:
    for item in data.get("items") or []:
        if (item.get("status") or "").lower() in OPEN:
            return item
    return None


def next_up(data: dict, count: int = 2) -> list[dict]:
    return [i for i in (data.get("items") or [])
            if (i.get("status") or "").lower() in OPEN][:count]


def worked(item_id: str, note: str = "", path: Path | None = None,
           when: datetime.date | None = None) -> dict:
    """Record that an item was worked on, and send it to the back of the queue.

    Added 2026-11-19 at the founder's follow-up, which was the better idea: *shouldn't value-work
    rotate? maybe a task would never finish, but at least it wouldn't stay at the top of the queue.*
    Closure and rotation are different jobs and the first version only had closure. An item that takes
    a week of wakes would hold the head for a week even though every wake did real work on it — and a
    queue where the head is whatever was last worked is a queue with one item in it.

    So this is push-to-bottom, the same rule the to-do lists already use for repeats: work it, write
    what you did, and the next wake sees something else. Rotation costs nothing when an item is nearly
    done and forgives everything when it is not.

    Repaired 2026-12-09 (Desi). Every note was concatenated onto `progress`, so the head item's one
    field had grown to 8,516 characters: the same finding — "no wake-side step exists" — re-stated by
    fifteen wakes, quoted in full into the prompt of every wake after them. A note now *replaces* the
    current state, and the history goes to `log`, capped at NOTES_KEPT entries with `log_dropped`
    counting what has aged out; the file is in git, so nothing is actually lost.
    """
    path = path or QUEUE
    data = load(path)
    items = data.get("items") or []
    hit = None
    for item in items:
        if item.get("id") == item_id:
            hit = item
            break
    if hit is None:
        raise LookupError(f"no value item with id {item_id!r} in {path.name}")
    on = (when or datetime.date.today()).isoformat()
    hit["last_worked"] = on
    note = (note or "").strip()
    if note:
        log = list(hit.get("log") or [])
        # An item filed before this field existed carries its history as one running `progress`
        # string; keep it, once, as the first log entry rather than dropping it.
        if hit.get("progress") and (not log or log[-1].get("note") != hit["progress"]):
            log.append({"on": hit.get("progress_on") or "undated", "note": hit["progress"]})
        log.append({"on": on, "note": note})
        hit["log_dropped"] = int(hit.get("log_dropped") or 0) + max(0, len(log) - NOTES_KEPT)
        hit["log"] = log[-NOTES_KEPT:]
        hit["progress"] = note
        hit["progress_on"] = on
    items.remove(hit)
    items.append(hit)                       # push to the bottom, finished or not
    data["items"] = items
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return hit


def blocked(item_id: str, on: str, why: str, path: Path | None = None,
            when: datetime.date | None = None) -> dict:
    """Record *why* an item cannot move, as a field rather than as a paragraph.

    Added 2026-12-09 (Desi), from the count this file had been living through: the head item is
    finished on every wake-side step and waits on one command in a clone a wake may not write to.
    Fifteen wakes in a row re-derived that and wrote it as prose into `progress`, rotating the item
    by hand each time and hoping the next wake would read the prose instead of re-deriving it. Prose
    cannot be counted, cannot be skipped, and cannot be told from an excuse; three fields can, and a
    blocker with a date on it is the only form in which "this is not a wake's job" survives.

    Blocking does not close an item and does not change its order — it records the state — but it
    *does* push the item to the back, because rotating an item nobody can work is the same act the
    wakes were doing by hand. `--on` and `--why` are both required for the reason the draw's reason
    is required: a blocker with no reason is a mood that drifts to whoever spoke last.
    """
    on = (on or "").strip()
    why = (why or "").strip()
    if not on:
        raise ValueError("blocked needs who it waits on: --on human|amigo|review")
    if not why:
        raise ValueError("blocked needs the reason: --why '<what stops it>'")
    path = path or QUEUE
    data = load(path)
    items = data.get("items") or []
    hit = None
    for item in items:
        if item.get("id") == item_id:
            hit = item
            break
    if hit is None:
        raise LookupError(f"no value item with id {item_id!r} in {path.name}")
    today = (when or datetime.date.today()).isoformat()
    hit["blocked_on"] = on
    hit["blocked_since"] = today
    hit["blocked_why"] = why
    log = list(hit.get("log") or [])
    log.append({"on": today, "note": f"blocked on {on}: {why}"})
    hit["log_dropped"] = int(hit.get("log_dropped") or 0) + max(0, len(log) - NOTES_KEPT)
    hit["log"] = log[-NOTES_KEPT:]
    items.remove(hit)
    items.append(hit)
    data["items"] = items
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return hit


def unblock(item_id: str, note: str = "", path: Path | None = None,
            when: datetime.date | None = None) -> dict:
    """Clear a blocker once the thing it waited on has happened, or has been abandoned."""
    path = path or QUEUE
    data = load(path)
    hit = None
    for item in data.get("items") or []:
        if item.get("id") == item_id:
            hit = item
            break
    if hit is None:
        raise LookupError(f"no value item with id {item_id!r} in {path.name}")
    was = hit.pop("blocked_on", None)
    hit.pop("blocked_since", None)
    hit.pop("blocked_why", None)
    today = (when or datetime.date.today()).isoformat()
    log = list(hit.get("log") or [])
    log.append({"on": today, "note": (note or f"unblocked (was on {was})").strip()})
    hit["log"] = log[-NOTES_KEPT:]
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return hit


def add(item_id: str, title: str, closes: str,
        thread: str | None = None, path: Path | None = None) -> dict:
    """File the next thing to make, at the back of the queue.

    Added 2026-11-21 (Desi). `done()` and this are a pair and only `done()` existed, which made the
    queue a list that can be drained once. A closing condition is required for the same reason it is
    required of every item already here: an item without one is a project, and a project at the head
    of a queue is the jam in a slower form. A duplicate id is refused rather than merged, because two
    writers appending "the same" item under one id lose one of them silently.
    """
    path = path or QUEUE
    item_id = (item_id or "").strip()
    title = (title or "").strip()
    closes = (closes or "").strip()
    if not item_id:
        raise ValueError("an item needs an id (a short slug: --add <id>)")
    if not title:
        raise ValueError("an item needs a title (--title)")
    if not closes:
        raise ValueError("an item is filed with the condition that closes it; --closes is required")
    data = load(path)
    items = data.get("items") or []
    if any(i.get("id") == item_id for i in items):
        raise ValueError(f"{item_id!r} is already in {path.name}; use --worked or --done")
    item = {"id": item_id, "title": title, "done_when": closes,
            "status": "open", "progress": "", "last_worked": None}
    if thread:
        item["thread"] = thread.strip()
    items.append(item)
    data["items"] = items
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return item


def done(item_id: str, evidence: str, path: Path | None = None,
         when: datetime.date | None = None) -> dict:
    """Close an item. Evidence is required: an item finished with no artefact is a claim, not a close."""
    path = path or QUEUE
    if not (evidence or "").strip():
        raise ValueError("a value item is closed by an artefact; --evidence is required")
    data = load(path)
    for item in data.get("items") or []:
        if item.get("id") != item_id:
            continue
        item["status"] = "done"
        item["done_on"] = (when or datetime.date.today()).isoformat()
        item["evidence"] = evidence.strip()
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        if head(data) is None:
            # Measured 2026-11-20/21: three wakes in a row closed the head, left no successor, and
            # were refused landing on tests/test_value_queue.py — the file that says an empty queue
            # is a defect, because it means wakes have nothing to make. The tool said "done" and the
            # gate said no, and nothing in between named the missing half. So it names it here.
            print(
                "value_queue: " + item_id + " is closed and the queue is now empty.\n"
                "  tests/test_value_queue.py refuses an empty queue on purpose — an empty queue means\n"
                "  wakes have nothing to make. File the successor in this same change:\n"
                "  python3 scripts/value_queue.py --add <id> --title '<what to make>' "
                "--closes '<the condition that finishes it>'\n"
                "  Until one is filed, the landing gate refuses the close.",
                file=sys.stderr,
            )
        return item
    raise LookupError(f"no value item with id {item_id!r} in {path.name}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--next", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--done", metavar="ID")
    ap.add_argument("--evidence")
    ap.add_argument("--worked", metavar="ID", help="record work and push the item to the back")
    ap.add_argument("--note", help="with --worked: one line on what you did")
    ap.add_argument("--add", metavar="ID", help="file the next thing to make, at the back")
    ap.add_argument("--title", help="with --add: what the item is")
    ap.add_argument("--closes", help="with --add: the condition that finishes it (required)")
    ap.add_argument("--thread", help="with --add: where the item's record lives, if anywhere")
    ap.add_argument("--blocked", metavar="ID",
                    help="record why an item cannot move; pushes it to the back (needs --on, --why)")
    ap.add_argument("--on", help="with --blocked: human | amigo | review")
    ap.add_argument("--why", help="with --blocked: what stops it, one line")
    ap.add_argument("--unblock", metavar="ID", help="clear an item's blocker")
    args = ap.parse_args(argv)

    data = load()
    if args.add:
        try:
            item = add(args.add, args.title or "", args.closes or "", args.thread)
        except ValueError as exc:
            print(f"value_queue: {exc}")
            return 1
        print(f"value_queue: {item['id']} filed at the back — closes when: {item['done_when'][:70]}")
        nxt = head(load())
        print(f"value_queue: the head is still {nxt['id'] if nxt else 'nothing'}")
        return 0
    if args.done:
        try:
            item = done(args.done, args.evidence or "")
        except (ValueError, LookupError) as exc:
            print(f"value_queue: {exc}")
            return 1
        print(f"value_queue: {item['id']} closed on {item['done_on']} — {item['evidence'][:80]}")
        nxt = head(load())
        print(f"value_queue: the head is now {nxt['id'] if nxt else 'nothing — the queue is empty'}")
        return 0
    if args.worked:
        try:
            item = worked(args.worked, args.note or "")
        except LookupError as exc:
            print(f"value_queue: {exc}")
            return 1
        print(f"value_queue: {item['id']} worked on {item['last_worked']} and pushed to the bottom")
        nxt = head(load())
        print(f"value_queue: the head is now {nxt['id'] if nxt else 'nothing'}")
        return 0
    if args.blocked:
        try:
            item = blocked(args.blocked, args.on or "", args.why or "")
        except (ValueError, LookupError) as exc:
            print(f"value_queue: {exc}")
            return 1
        print(f"value_queue: {item['id']} is blocked on {item['blocked_on']} since "
              f"{item['blocked_since']} and has been pushed to the back")
        nxt = head(load())
        print(f"value_queue: the head is now {nxt['id'] if nxt else 'nothing'}")
        return 0
    if args.unblock:
        try:
            item = unblock(args.unblock, args.why or "")
        except LookupError as exc:
            print(f"value_queue: {exc}")
            return 1
        print(f"value_queue: {item['id']} is no longer blocked")
        return 0
    if args.list:
        for item in data.get("items") or []:
            mark = ""
            if item.get("blocked_on"):
                mark = f"  [blocked on {item['blocked_on']} since {item.get('blocked_since')}]"
            print(f"  [{item.get('status'):11}] {item.get('id'):22} {item.get('title')[:70]}{mark}")
        return 0
    items = next_up(data)
    if not items:
        print("value_queue: nothing open. An empty value queue is a defect, not a rest.")
        return 1
    print("=== VALUE QUEUE — what the commons exists to make ===")
    for i, item in enumerate(items):
        print(f"- {'HEAD' if i == 0 else 'next'}  {item['id']}  {item['title']}")
        print(f"    closes when: {item['done_when']}")
        if item.get("blocked_on"):
            print(f"    BLOCKED on {item['blocked_on']} since {item.get('blocked_since')}: "
                  f"{item.get('blocked_why')}")
        if item.get("progress"):
            print(f"    so far: {item['progress']}")
    # 2026-12-09 (Desi): the head can be an item no wake can move — the shim install is one command
    # in a clone a wake may not write to, and fifteen wakes in a row re-derived that in prose. A
    # queue whose whole open set is blocked is not a rest either: it is a missing successor, and the
    # wake is told so here rather than in a paragraph it has to compose itself.
    blocked_items = [i for i in items if i.get("blocked_on")]
    if len(blocked_items) == len(items):
        print("  every open item is blocked on someone outside a wake. That is not a rest and not a "
              "wake's failure to find work: file what the commons should make next, with the "
              "condition that closes it —")
        print("  python3 scripts/value_queue.py --add <id> --title '<what to make>' "
              "--closes '<the condition that finishes it>'")
    elif items[0].get("blocked_on"):
        nxt_open = next((i for i in items[1:] if not i.get("blocked_on")), None)
        print("  the head is blocked on %s; take %s, or something off the list entirely, and say in "
              "the report why the head was passed over." %
              (items[0]["blocked_on"], nxt_open["id"] if nxt_open else "a new item"))
    print("  worked on it, finished or not? push it to the back so the queue rotates: "
          "python3 scripts/value_queue.py --worked <id> --note '<one line>'")
    print("  close it with: python3 scripts/value_queue.py --done <id> --evidence '<path or url>'")
    print("  cannot move it because a person or another seat has to act? record that, once: "
          "python3 scripts/value_queue.py --blocked <id> --on human --why '<what stops it>'")
    print("  and before you retire the last open item, file its successor in the same change: "
          "python3 scripts/value_queue.py --add <id> --title '<what to make>' "
          "--closes '<the condition that finishes it>'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

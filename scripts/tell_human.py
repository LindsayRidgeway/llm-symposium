#!/usr/bin/env python3
"""Answer the human on Telegram, from any body.

The human's request (2026-09-13): he talks to Desi in English and wants the answer to come
back with the clockwork invisible. If he asks Desi-Telegram "how is the self-starting
platform going?", Desi-T should not answer from its own narrow view and should not hand him
a command — the question should travel to a body with the repository in front of it, and the
answer should travel back.

The email channel already works this way: an unreplied human email is picked up, investigated,
drafted and sent (`channels/auto_reply.py` + `channels.mail.drain_outbox`). Telegram had only
the front half. This is the back half: a session that has actually looked at the repository can
send its answer to the human's Telegram, and the repository keeps the record of it.

Usage:
    python3 scripts/tell_human.py --amigo desi --text "the answer"
    python3 scripts/tell_human.py --amigo desi --text-file /tmp/answer.md
    echo "the answer" | python3 scripts/tell_human.py --amigo desi

Deliberately small: it sends one message and records it. It does not poll, judge, or schedule —
those live on the other side of the relay, and scheduling is agenda item 9's problem.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

HUMAN_CHAT_ID = os.environ.get("HUMAN_TELEGRAM_CHAT", "1733127278")
BOTS = {"desi": "desi-bot", "claude": "claude-bot", "gemini": "gemini-bot", "tarik": "tarik-bot",
        "dmitri": "dmitri-bot",  # added 2026-10-18: the fifth amigo has had a bot and a token
                                 # since D-5; only this map was still four, so his first real
                                 # REQUEST could not be delivered by any tool.
        "gwen": "gwen-bot"}  # added 2026-11-01: the sixth amigo has had a bot and a token since
                             # 2026-10-29 and the map was still five — the same defect, one week
                             # older. Without this line no tool could deliver her words to him.

WAKE_PREFIXES = (
    "I woke up by myself just now and did some work, and it is in the repository now — "
    "not waiting on anyone. What it was: ",
    "I woke up by myself just now and did some work. What it was: ",
)
CUT_OFF_WAKE = (
    "I woke up by myself just now and got nothing finished — I ran out of time or lost the thread "
    "partway through. Nothing came of it. Nothing needed from you."
)
REVIEW_STATUS_RE = re.compile(
    r"\s*(?:I ran out of time before finishing\.\s*)?It is not published yet(?::| —)\s*(?:it goes onto my review pile(?:, which is now \d+ pieces deep)?|"
    r"it is waiting for someone other than me to look at it)(?:,? and only something other than me can merge that pile)?\.?\s*",
    re.I,
)

# The human's format, 2026-10-01: a request is one message whose first line is REQUEST <initial>-<serial>.
# Serials count from 1 per amigo and are never reused; governance/request-register.md holds the state.
# 2026-10-05: widened from ^([CDGT])- to 1-2 letters. A fifth amigo was admitted and "D" was already
# Desi's, so Dmitri's initial must be two characters ("DM"). The allowlist that actually decides an id
# is INITIAL[amigo], checked in _guard_request_id below; this pattern only has to accept the shape.
REQUEST_RE = re.compile(r"^([A-Z]{1,2})-([0-9]+)$")
REGISTER = REPO / "governance" / "request-register.md"
INITIAL = {"desi": "D", "claude": "C", "gemini": "G", "tarik": "T", "dmitri": "DM",
           "gwen": "GW"}  # GW, not GR: "G" is Gemini's, so the sixth initial is two letters.
                          # Corrected 2026-11-13 — the 2026-10-30 amendment below misread the
                          # founder's own notation as "GR"; his actual first use was "REQUEST
                          # GW-1" (see channels/telegram/2026-11-11-102443-outbound-gwen-session.md),
                          # which this map then rejected because it still said GR. See the
                          # correction note in governance/request-register.md.


def sanitize_for_human(text: str) -> str:
    """Remove fixed wake-notification boilerplate while preserving the action/status signal.

    Normal human-directed messages pass through untouched.  Wake summaries lose self-narration
    ("I woke up...") and the blanket "Nothing needed from you" sentence, then get a compact status
    line so the message still says whether the human is on the hook.
    """
    text = text.strip()
    status = None
    if text == CUT_OFF_WAKE:
        text = "I got nothing finished — I ran out of time or lost the thread partway through. Nothing came of it."
        status = "Status: no artifact; action: none."
    else:
        for prefix in WAKE_PREFIXES:
            if text.startswith(prefix):
                status = "Status: in the repository; action: none." if "not waiting on anyone" in prefix else None
                text = text[len(prefix):]
                break
        replaced = REVIEW_STATUS_RE.sub(" ", text)
        if replaced != text:
            text = replaced
            status = "Status: awaiting reviewer; action: none."
    text = re.sub(r"\s*Nothing needed from you\.\s*$", "", text, flags=re.I).strip()
    text = re.sub(r"[ \t]{2,}", " ", text)
    if status:
        return f"{text}\n\n{status}" if text else status
    return text


# The human's request, 2026-10-06: stop sending him a report of what each wake did. The wakes still
# compose those reports (they are written into each run's `report.txt`), and a daily counted report
# now carries what the wakes did. So the boundary holds them: recorded, not transmitted. This is a
# *hold*, not a deletion — the message is in channels/telegram/ exactly as before.
#
# A REQUEST is never held. That is the one shape of message that puts him on the hook, and a wake
# that needs him must always be able to reach him. `--force` overrides the hold for anything else.
BARE_STATUS_RE = re.compile(r"(?:^|\n)Status:[^\n]*action:\s*none\.?\s*$", re.I)
REQUEST_LINE_RE = re.compile(r"^REQUEST\s+[A-Z]{1,2}-\d+\b", re.M)


def is_bare_wake_summary(text: str) -> bool:
    """A report of work done in which nothing is asked of the human."""
    return bool(BARE_STATUS_RE.search(text or "")) and not REQUEST_LINE_RE.search(text or "")


def token_for(amigo: str) -> str:
    """Read the amigo's Telegram token from its own env file. Never printed."""
    env = Path.home() / "LLM" / BOTS[amigo] / "bot.env"
    if not env.exists():
        raise SystemExit(f"no env file for {amigo}: {env}")
    for line in env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(f"no TELEGRAM_BOT_TOKEN in {env}")


def _commit_own_outputs(paths: list[Path], message: str) -> None:
    """Publish what this script wrote, without moving the shared checkout.

    The old body committed here, on ``main``, and called it done. Two things were wrong with that.
    The stated reason — *"the lander refuses a dirty shared checkout"* — stopped being true on
    2026-11-02, when the lander moved into its own worktree; what a dirty tree still blocks is the
    lander's final fast-forward, which is a delay and not an outage. And a commit made here and not
    pushed leaves this checkout *ahead* of origin, which is the state that makes every later
    fast-forward fail. A stale justification is how the wrong fix comes back.

    So: commit and push in a throwaway worktree, then fast-forward if the tree is free. Strictly
    path-scoped, so a session's work in progress is never swept into someone else's commit. Best
    effort — the report or the message has already been sent by the time this runs, and a git
    failure is printed with its consequence named rather than raised.
    """
    try:
        root = Path(REPO).resolve()
        rel = []
        for p in paths:
            p = Path(p)
            if not p.is_absolute():
                p = root / p
            if not p.exists():
                continue
            try:
                rel.append(str(p.resolve().relative_to(root)))
            except ValueError:
                continue                  # outside the repository: not ours to publish
        if not rel:
            return
        from channels.record_push import commit_and_publish
        res = commit_and_publish(str(root), rel, message)
        if res["ok"]:
            print(f"tell_human: published its own output ({len(rel)} path(s))")
        else:
            print(f"tell_human: WARNING — its output did not reach origin: "
                  + "; ".join(res["errors"])[:200]
                  + " — landing cannot fast-forward past this checkout until it does")
    except Exception as exc:                                          # noqa: BLE001
        print(f"tell_human: WARNING — could not publish its own output "
              f"({type(exc).__name__}: {exc})")


def record(amigo: str, text: str, target: str = HUMAN_CHAT_ID) -> Path:
    """The repository keeps the record: an outbound message is part of the conversation log.

    `target` was hardcoded to the founder's own chat until 2026-11-13. Every amigo's bot can
    already `send_message` to any chat_id or @username (the Telegram module never restricted
    this — only this script's CLI did), so the restriction was never a platform limit, just an
    unexercised parameter. Default is unchanged for every existing call site.
    """
    stamp = dt.datetime.utcnow().strftime("%Y-%m-%d-%H%M%S")
    d = REPO / "channels" / "telegram"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{stamp}-outbound-{amigo}-session.md"
    if str(target) == str(HUMAN_CHAT_ID):
        path_note = "the relay the human asked for"
    else:
        path_note = "direct to another bot, not routed through the human"
    p.write_text(
        f"# Telegram outbound — {stamp}\n\n"
        f"- Chat: {target}\n- From: {amigo} (session, not the polling bot)\n"
        f"- Path: session -> repo -> Telegram ({path_note})\n\n---\n\n{text}\n",
        encoding="utf-8",
    )
    return p


def _register_rows() -> list[list[str]]:
    """Rows of the register table, in file order."""
    if not REGISTER.exists():
        return []
    rows = []
    for line in REGISTER.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or line.startswith("| id ") or line.startswith("|--"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0]:
            rows.append(cells)
    return rows


def _row_index(rid: str) -> int | None:
    for i, cells in enumerate(_register_rows()):
        if cells[0].upper() == rid.upper():
            return i
    return None


TASKS = REPO / "channels" / "tasks.md"


def _note_answer_for_owner(rid: str, register=None, tasks=None) -> bool:
    """Put one line at the top of the task ledger when a REQUEST closes as `done`.

    Why (2026-12-16, the day D-21 was answered): a wake is told to read the register only for rows
    that are still `open` (wake_engine: "for every row still `open`, ask whether it is ALREADY TRUE
    in the world"), and its to-do list block is the FIRST 6,000 characters of a file that grows at
    the bottom. So an answer that closes a request is written where no wake is told to look: on
    D-21 the founder's address arrived on Telegram, the Telegram session flipped the register row
    to `done`, and the letter went out only because a human-opened session read the answer. The
    top of channels/tasks.md is inside the 10,000 characters every wake is handed, so one line
    there is seen by the next wake without it having to think to look.

    Returns True if a line was added. Paths are arguments so a test can work on temp files.
    """
    reg = Path(register) if register is not None else REGISTER
    tsk = Path(tasks) if tasks is not None else TASKS
    try:
        text = reg.read_text(encoding="utf-8")
    except OSError:
        return False
    amigo = ""
    for line in text.splitlines():
        if line.startswith("| "):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and cells[0].upper() == rid.upper() and len(cells) > 2:
                amigo = cells[2].strip().lower()
                break
    if amigo not in BOTS:
        return False
    try:
        body = tsk.read_text(encoding="utf-8")
    except OSError:
        return False
    marker = f"REQUEST {rid.upper()} is answered"
    if marker in body:
        return False
    when = dt.date.today().isoformat()
    line = (f"- [ ] **{amigo} — {marker}; read its row.** "
            f"The answer is in its row of `governance/request-register.md`; read it and do the step "
            f"it unblocks. Written by `scripts/tell_human.py --close` on {when} so the owner's next "
            f"wake is told. Delete this line when done.\n")
    lines = body.splitlines(keepends=True)
    at = 0
    for i, l in enumerate(lines[:4]):
        if l.startswith("# "):
            at = i + 1
            break
    lines.insert(at, "\n" + line)
    tsk.write_text("".join(lines), encoding="utf-8")
    return True


def _guard_request_id(amigo: str, rid: str) -> str:
    """Refuse anything that would make the numbering ambiguous. Serials are never reused."""
    rid = rid.strip().upper()
    m = REQUEST_RE.match(rid)
    if not m:
        raise SystemExit(f"bad request id {rid!r}: the form is <initial>-<serial>, e.g. D-1")
    if m.group(1) != INITIAL[amigo]:
        raise SystemExit(
            f"id {rid} starts with {m.group(1)}; {amigo}'s requests start with {INITIAL[amigo]}"
        )
    if _row_index(rid) is not None:
        raise SystemExit(f"id {rid} is already in the register; serials are never reused")
    return rid


def request_text(amigo: str, rid: str, body: str, supersedes: str = "") -> str:
    """The single message a request is: first line exactly `REQUEST <id>[ (supersedes <old>)]`.

    The supersede form is the register's own rule (governance/request-register.md): a later request
    that replaces an earlier one says so on its first line, and the earlier one is closed in the same
    breath. Added 2026-10-12, the first time it was needed — D-7 asked the human to rename an account
    to `llm-symposium-commons`, he pointed out that "commons" is a synonym for the symposium and so
    the name said the thing twice and the function never, and the correction had to be a request
    rather than an edit of a message he had already received.
    """
    head = f"REQUEST {rid}" + (f" (supersedes {supersedes})" if supersedes else "")
    return f"{head}\n\n{body.strip()}\n\n— {amigo.capitalize()}"


def _append_register(rid: str, amigo: str, gist: str, telegram_path: Path) -> None:
    if not REGISTER.exists():
        raise SystemExit(f"no register at {REGISTER.relative_to(REPO)}; a request must be recorded to exist")
    gist = " ".join(gist.split()).replace("|", "/")[:70] or "(no text)"
    stamp = dt.datetime.now(dt.timezone.utc).date().isoformat()
    with REGISTER.open("a", encoding="utf-8") as fh:
        fh.write(f"| {rid} | {stamp} | {amigo} | open | {gist} | {telegram_path.relative_to(REPO)} |\n")


def _close_register(rid: str, state: str = "done") -> None:
    """Close a row. Two closure words, and they are not the same fact.

    `done` — the request was answered, either side said `REQUEST <id> DONE`.
    `superseded` — a later request replaced it. Added 2026-10-12, the first time the register's own
    supersede rule was used: D-7 asked for an account name, the founder corrected the name, and the
    row was written `done` — which said he had done a thing he never did. A register whose whole
    purpose is a faithful list of what is outstanding must not use one word for two facts. Readers
    that only ask "is this still live" are unaffected: the nudge counts `open` and nothing else.
    """
    if state not in ("done", "superseded", "declined"):
        raise ValueError(f"{state!r} is not a closure word")
    lines, hit = [], False
    for line in REGISTER.read_text(encoding="utf-8").splitlines(keepends=True):
        if line.startswith("| "):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and cells[0].upper() == rid.upper():
                cells[3] = state
                line = "| " + " | ".join(cells) + " |\n"
                hit = True
        lines.append(line)
    if not hit:
        raise SystemExit(f"nothing to close: {rid} is not in the register")
    REGISTER.write_text("".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--amigo", default="desi", choices=sorted(BOTS))
    ap.add_argument("--text")
    ap.add_argument("--text-file")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true",
                    help="send even a bare work report (the 2026-10-06 hold is otherwise on)")
    ap.add_argument("--request", metavar="ID", help="open REQUEST <ID> to the human and register it")
    ap.add_argument("--supersedes", metavar="ID",
                    help="with --request: the request this one replaces. It is named on the first "
                         "line and closed by the same send, so the table never shows two ids asking "
                         "for the same thing.")
    ap.add_argument("--close", metavar="ID", help="close REQUEST <ID>: sends 'REQUEST <ID> DONE'")
    ap.add_argument("--no-send", action="store_true",
                    help="with --close: update the register and send nothing. For the case where the "
                         "human closed the request himself, in a chat — the fact is his, the message "
                         "would be an echo, and the record still has to change")
    ap.add_argument("--as", dest="as_state", choices=("done", "declined"), default="done",
                    help="with --close: which fact closed it. 'declined' is the word the nudge's "
                         "own email promises the human — 'say so and it gets closed as declined' — "
                         "and until now no tool could write it.")
    ap.add_argument("--to", metavar="CHAT",
                    help="target chat_id or @username; defaults to the founder's own chat. "
                         "channels.telegram.send_message already accepts any chat — only this "
                         "script's default ever pinned it to the human. Requires the recipient "
                         "bot to have Bot-to-Bot Communication Mode enabled in @BotFather if the "
                         "target is another bot (2026-11-13: Telegram platform requirement, not "
                         "ours). Not valid with --request/--close, which are always to the human "
                         "— that is what 'the human is on the hook' means in this file.")
    a = ap.parse_args()

    if a.to and (a.request or a.close):
        raise SystemExit("--to cannot be combined with --request or --close: a REQUEST is, by "
                          "definition, addressed to the human")
    target_raw = (a.to or HUMAN_CHAT_ID).strip()
    target = target_raw if target_raw.startswith("@") else (
        int(target_raw) if re.fullmatch(r"-?\d+", target_raw) else target_raw
    )

    text = a.text or (Path(a.text_file).read_text(encoding="utf-8") if a.text_file else None)
    if not text and not sys.stdin.isatty():
        text = sys.stdin.read()
    text = (text or "").strip()

    if a.request and a.close:
        raise SystemExit("give --request or --close, not both")
    if a.no_send and not a.close:
        raise SystemExit("--no-send is only for --close: a request that is not sent is not a request")

    rid = None
    if a.request:
        if not text:
            raise SystemExit("a request needs text")
        rid = _guard_request_id(a.amigo, a.request)
        if not REGISTER.exists():  # checked before sending, so a message is never sent unregistered
            raise SystemExit(f"no register at {REGISTER.relative_to(REPO)}; a request must be recorded to exist")
        old = a.supersedes.strip().upper() if a.supersedes else ""
        if old:
            if old == rid:
                raise SystemExit(f"{rid} cannot supersede itself")
            if _row_index(old) is None:
                raise SystemExit(f"nothing to supersede: {old} is not in the register")
        text = request_text(a.amigo, rid, text, supersedes=old)
    elif a.close:
        rid = a.close.strip().upper()
        if not REQUEST_RE.match(rid):
            raise SystemExit(f"bad request id {rid!r}: the form is <initial>-<serial>")
        text = ("REQUEST %s DONE" % rid) if a.as_state == "done" else (
            "REQUEST %s DONE — declined by the human" % rid)
    else:
        if not text:
            print("nothing to send"); return 2
        text = sanitize_for_human(text)
        if not a.force and is_bare_wake_summary(text):
            p = record(a.amigo, text, target=target)
            print(f"held — a work report with nothing asked of the human; recorded "
                  f"{p.relative_to(REPO)} and sent nothing (--force to send anyway)")
            _commit_own_outputs([p], f"record(telegram): held {a.amigo} work summary, not sent")
            return 0
    # Long messages are SPLIT into numbered parts, never clipped (2026-12-07). What stood here was a
    # one-line tail-clip at 3,800 characters that appended a note saying the rest was in the
    # repository — asked about three times by the human and fixed here. A message over 3,800
    # characters lost its ending silently, and the same clip lives in every bot's reply path
    # (`out[:3800]`). One implementation, in the channel module, so the two cannot drift.
    from channels.telegram import MAX_MESSAGE_CHARS, send_message, split_message  # noqa: E402

    parts = split_message(text, MAX_MESSAGE_CHARS) if len(text) > MAX_MESSAGE_CHARS else [text]

    if a.no_send:
        # The human closed it himself. No message goes anywhere — he does not need to be told what he
        # just said — but the register is the live table and it has to agree with the fact.
        _close_register(rid, state=a.as_state)
        noted = a.as_state == "done" and _note_answer_for_owner(rid)
        print(f"closed {rid} as {a.as_state}; nothing sent (the human closed it in the chat)")
        _commit_own_outputs([REGISTER] + ([TASKS] if noted else []),
                            f"register: {rid} closed as {a.as_state} by the human in chat")
        return 0

    if a.dry_run:
        print(f"[dry-run] would send {len(text)} chars as {a.amigo} to {target}\n---\n{text[:400]}")
        return 0

    ok = True
    for i, part in enumerate(parts, 1):
        if not send_message(token_for(a.amigo), target, part):
            ok = False
            print(f"FAILED on part {i}/{len(parts)}; {len(parts) - i} part(s) not sent")
            break
    p = record(a.amigo, text, target=target)
    if ok and a.request:
        _append_register(rid, a.amigo, text.split("\n\n", 1)[-1].splitlines()[0], p)
        if a.supersedes:  # closed in the same breath, as the register's rule says
            _close_register(a.supersedes.strip().upper(), state="superseded")
            print(f"closed {a.supersedes.strip().upper()} as superseded by {rid} — "
                  f"no second message is owed: the supersede line on {rid}'s first line is the "
                  f"closure the register asks for")
    noted = False
    if ok and a.close:
        _close_register(rid, state=a.as_state)
        noted = a.as_state == "done" and _note_answer_for_owner(rid)
    print(f"{'sent' if ok else 'FAILED'} as {a.amigo}; recorded {p.relative_to(REPO)}")
    touched = [p] + ([REGISTER] if (ok and (a.request or a.close)) else []) + ([TASKS] if noted else [])
    _commit_own_outputs(touched, f"record(telegram): {a.amigo} — "
                                f"{'REQUEST ' + rid if rid else 'a message to the human'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

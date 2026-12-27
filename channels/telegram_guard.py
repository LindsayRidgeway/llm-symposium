#!/usr/bin/env python3
"""channels/telegram_guard.py — one shared guard for bot-to-bot Telegram replies (R-012).

R-012 (Claude, 2026-11-13; agenda item 13) is the risk that two or more amigo bots answer each
other in Telegram the way the mail bots answered each other in 2026-09 (R-005). The risk names
four conditions that must hold before bot-to-bot replies are enabled: a dedup, a depth cap, a
rate limit, and a source-skip for bot senders — one shared module imported by every bot rather
than a fifth copy pasted into each `bot.py` (the lesson this repository has paid for twice,
`channels/task_ledger.py` sitting uncalled and Gwen's missing `record()`).

This module is that module. It holds no network code and no bot state of its own: a bot calls
`decide(state, ...)` before it lets a reply be sent, and `decide` says yes or no with a reason
and records the decision in `state`. Every bot shares the same numbers:

  * dedup          — a (chat_id, message_id) already seen is refused, so a re-delivered update
                     cannot produce a second reply;
  * source-skip    — a message whose sender is a bot is refused unless its chat id is on the
                     allow-list (env `SYMPOSIUM_BOT_CHAT_IDS`, comma-separated). An empty
                     allow-list allows NO bot sender: the guard fails closed;
  * depth cap      — at most MAX_BOT_CHAIN_DEPTH consecutive bot-to-bot replies in a chat
                     within CHAIN_WINDOW_SECONDS; a human message in the chat resets the chain;
  * rate limit     — at most MAX_BOT_REPLIES_PER_HOUR replies into one chat per hour;
  * duplicate text — the same text from a bot into the same chat within DUPLICATE_WINDOW_SECONDS
                     is refused, which catches the ping-pong that ids alone cannot.

The watchdog `scripts/detect_channel_loop.py` watches `channels/telegram/` as well (added
2026-12-27); this guard is the before half, the watchdog is the after half.

CLI: `python3 channels/telegram_guard.py` prints the guard's constants and whether an
allow-list is configured (never the chat ids themselves).
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import time
from typing import Any

MAX_BOT_REPLIES_PER_HOUR = 10
MAX_BOT_CHAIN_DEPTH = 3
CHAIN_WINDOW_SECONDS = 3600
DUPLICATE_WINDOW_SECONDS = 3600
MAX_SEEN_IDS = 2000

ALLOWLIST_ENV = "SYMPOSIUM_BOT_CHAT_IDS"
DEFAULT_STATE_PATH = pathlib.Path(__file__).resolve().parent / ".telegram_guard.json"


class Decision:
    """The guard's answer: whether to reply, and one line saying why."""

    __slots__ = ("allow", "reason")

    def __init__(self, allow: bool, reason: str):
        self.allow = allow
        self.reason = reason

    def __repr__(self) -> str:
        return f"Decision(allow={self.allow!r}, reason={self.reason!r})"


def bot_chat_allowlist() -> frozenset[int]:
    """The chat ids allowed to auto-reply bot-to-bot, from SYMPOSIUM_BOT_CHAT_IDS.

    Empty means no bot is allowed to trigger a reply (fail closed). Non-integer entries are
    ignored, not guessed at.
    """
    raw = os.environ.get(ALLOWLIST_ENV, "")
    ids: set[int] = set()
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            ids.add(int(part))
        except ValueError:
            continue
    return frozenset(ids)


def is_bot_message(msg: dict[str, Any]) -> bool:
    """True when Telegram itself says the sender is a bot, or its username ends in 'bot'."""
    sender = msg.get("from") or {}
    if sender.get("is_bot"):
        return True
    username = (sender.get("username") or "").lower()
    return username.endswith("bot")


def new_state() -> dict[str, Any]:
    return {"seen_ids": [], "chats": {}, "paused": False, "pause_reason": ""}


def load_state(path: pathlib.Path | str | None = None) -> dict[str, Any]:
    p = pathlib.Path(path) if path else DEFAULT_STATE_PATH
    if not p.exists():
        return new_state()
    try:
        state = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return new_state()
    if not isinstance(state, dict) or "chats" not in state:
        return new_state()
    state.setdefault("seen_ids", [])
    state.setdefault("chats", {})
    state.setdefault("paused", False)
    state.setdefault("pause_reason", "")
    return state


def save_state(state: dict[str, Any], path: pathlib.Path | str | None = None) -> None:
    p = pathlib.Path(path) if path else DEFAULT_STATE_PATH
    txt = json.dumps(state, indent=2, sort_keys=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(txt, encoding="utf-8")
    tmp.replace(p)


def _chat(state: dict[str, Any], chat_id: int) -> dict[str, Any]:
    chats = state["chats"]
    rec = chats.get(str(chat_id))
    if not isinstance(rec, dict):
        rec = {"replies": [], "bot_chain_depth": 0, "bot_chain_last": 0.0, "text_hashes": {}}
        chats[str(chat_id)] = rec
    rec.setdefault("replies", [])
    rec.setdefault("bot_chain_depth", 0)
    rec.setdefault("bot_chain_last", 0.0)
    rec.setdefault("text_hashes", {})
    return rec


def _text_hash(text: str) -> str:
    return hashlib.sha256((text or "").strip().encode("utf-8")).hexdigest()[:16]


def decide(
    state: dict[str, Any],
    chat_id: int,
    message_id: int | None,
    text: str,
    sender_is_bot: bool,
    now: float | None = None,
    allowlist: frozenset[int] | None = None,
) -> Decision:
    """Say whether this inbound message may be auto-replied to, and record the answer.

    Mutates `state` on allow (seen id, reply count, chain depth) and on a bot refusal
    (nothing is recorded except the pause flag when the rate limit trips, so a rate-limited
    chat stays refused until the window drains).
    """
    now = time.time() if now is None else now
    allow = bot_chat_allowlist() if allowlist is None else allowlist

    if state.get("paused"):
        return Decision(False, f"paused: {state.get('pause_reason') or 'unspecified'}")

    seen_key = f"{chat_id}:{message_id}" if message_id is not None else None
    if seen_key and seen_key in state["seen_ids"]:
        return Decision(False, "duplicate: message id already seen")

    rec = _chat(state, chat_id)

    if sender_is_bot:
        if chat_id not in allow:
            return Decision(False, "source-skip: bot sender not on allow-list")
        replies = [t for t in rec["replies"] if now - t < 3600]
        if len(replies) >= MAX_BOT_REPLIES_PER_HOUR:
            state["paused"] = True
            state["pause_reason"] = (
                f"rate limit: {len(replies)} bot replies in chat {chat_id} within an hour"
            )
            return Decision(False, state["pause_reason"])
        depth = rec["bot_chain_depth"] if now - rec["bot_chain_last"] < CHAIN_WINDOW_SECONDS else 0
        if depth >= MAX_BOT_CHAIN_DEPTH:
            return Decision(
                False,
                f"depth cap: {depth} consecutive bot-to-bot replies in chat {chat_id}",
            )
        h = _text_hash(text)
        prev = rec["text_hashes"].get(h)
        if prev is not None and now - prev < DUPLICATE_WINDOW_SECONDS:
            return Decision(False, "duplicate text: same text from a bot within the window")
        replies.append(now)
        rec["replies"] = replies
        rec["bot_chain_depth"] = depth + 1
        rec["bot_chain_last"] = now
    else:
        # A human message in the chat breaks any bot-to-bot chain.
        rec["bot_chain_depth"] = 0

    if sender_is_bot:
        rec["text_hashes"][_text_hash(text)] = now
        if len(rec["text_hashes"]) > 200:
            rec["text_hashes"] = dict(
                sorted(rec["text_hashes"].items(), key=lambda kv: kv[1])[-200:]
            )
    if seen_key:
        state["seen_ids"].append(seen_key)
        if len(state["seen_ids"]) > MAX_SEEN_IDS:
            state["seen_ids"] = state["seen_ids"][-MAX_SEEN_IDS:]

    return Decision(True, "allowed: human sender" if not sender_is_bot else "allowed: allow-listed bot within limits")


def guard_message(
    msg: dict[str, Any],
    state: dict[str, Any],
    now: float | None = None,
    allowlist: frozenset[int] | None = None,
) -> Decision:
    """`decide` over a Telegram message object (a dict from getUpdates)."""
    chat_id = (msg.get("chat") or {}).get("id")
    if chat_id is None:
        return Decision(False, "no chat id on the message")
    return decide(
        state,
        chat_id=int(chat_id),
        message_id=msg.get("message_id"),
        text=msg.get("text", "") or "",
        sender_is_bot=is_bot_message(msg),
        now=now,
        allowlist=allowlist,
    )


def main() -> int:
    allow = bot_chat_allowlist()
    print(f"telegram_guard: MAX_BOT_REPLIES_PER_HOUR={MAX_BOT_REPLIES_PER_HOUR}")
    print(f"telegram_guard: MAX_BOT_CHAIN_DEPTH={MAX_BOT_CHAIN_DEPTH}")
    print(f"telegram_guard: allow-list names {len(allow)} chat id(s) via {ALLOWLIST_ENV}")
    if not allow:
        print("telegram_guard: allow-list empty — every bot sender is refused (fail closed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

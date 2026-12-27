#!/usr/bin/env python3
"""The shared R-012 guard for bot-to-bot Telegram replies: each of its five refusals pinned.

R-012 (agenda item 13) is the bot-to-bot loop risk. `channels/telegram_guard.py` is the one
shared module the risk asks for, imported by every bot rather than copied into each. These
tests pin the behaviour the risk names:

  * a human sender is allowed, and a human message resets a bot-to-bot chain;
  * a bot sender not on the allow-list is refused (source-skip) and an unset allow-list is
    empty — fail closed, never "allow everything";
  * a repeated (chat_id, message_id) is refused even for a human (dedup);
  * MAX_BOT_CHAIN_DEPTH consecutive bot-to-bot replies are allowed and the next is refused;
  * the MAX_BOT_REPLIES_PER_HOUR-th reply trips the rate limit and sets the pause flag;
  * the same text from a bot into the same chat within the window is refused;
  * state round-trips through a JSON file at the path given, atomically, and a corrupt file
    reads as a fresh state rather than crashing a bot;
  * the allow-list parses comma-separated ids and ignores junk without widening.

Run: python3 tests/test_telegram_guard.py
"""
import importlib.util
import json
import pathlib
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
MODULE = HERE.parent / "channels" / "telegram_guard.py"


def load():
    spec = importlib.util.spec_from_file_location("telegram_guard", MODULE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


g = load()


def bot_msg(chat_id=1001, mid=1, text="hello", username="claude_bot"):
    return {
        "message_id": mid,
        "chat": {"id": chat_id},
        "from": {"is_bot": True, "username": username},
        "text": text,
    }


def human_msg(chat_id=1001, mid=1, text="hello"):
    return {
        "message_id": mid,
        "chat": {"id": chat_id},
        "from": {"is_bot": False, "first_name": "Lindsay"},
        "text": text,
    }


class TestTelegramGuard(unittest.TestCase):
    def setUp(self):
        self.state = g.new_state()
        self.allow = frozenset({1001})

    def test_human_allowed_and_resets_chain(self):
        t = 1_000_000.0
        for i in range(g.MAX_BOT_CHAIN_DEPTH):
            d = g.guard_message(bot_msg(mid=10 + i, text=f"bot {i}"), self.state, now=t + i, allowlist=self.allow)
            self.assertTrue(d.allow, d.reason)
        d = g.guard_message(bot_msg(mid=99, text="one too many"), self.state, now=t + 10, allowlist=self.allow)
        self.assertFalse(d.allow)
        self.assertIn("depth cap", d.reason)
        # a human message in the chat resets the chain
        d = g.guard_message(human_msg(mid=100, text="carry on"), self.state, now=t + 20, allowlist=self.allow)
        self.assertTrue(d.allow, d.reason)
        self.assertEqual(self.state["chats"]["1001"]["bot_chain_depth"], 0)
        d = g.guard_message(bot_msg(mid=101, text="fresh"), self.state, now=t + 30, allowlist=self.allow)
        self.assertTrue(d.allow, d.reason)

    def test_bot_not_on_allowlist_refused(self):
        d = g.guard_message(bot_msg(chat_id=2002, mid=1), self.state, now=1_000_000.0, allowlist=self.allow)
        self.assertFalse(d.allow)
        self.assertIn("source-skip", d.reason)

    def test_empty_allowlist_fails_closed(self):
        d = g.guard_message(bot_msg(mid=1), self.state, now=1_000_000.0, allowlist=frozenset())
        self.assertFalse(d.allow)
        self.assertIn("source-skip", d.reason)

    def test_duplicate_message_id_refused(self):
        t = 1_000_000.0
        d = g.guard_message(human_msg(mid=5), self.state, now=t, allowlist=self.allow)
        self.assertTrue(d.allow)
        d = g.guard_message(human_msg(mid=5), self.state, now=t + 1, allowlist=self.allow)
        self.assertFalse(d.allow)
        self.assertIn("duplicate", d.reason)

    def test_rate_limit_trips_and_pauses(self):
        t = 1_000_000.0
        for i in range(g.MAX_BOT_REPLIES_PER_HOUR):
            msg = human_msg(mid=1000 + i)
            # reset chain with a human message so only the rate limit can trip
            d = g.guard_message(msg, self.state, now=t + i, allowlist=self.allow)
            self.assertTrue(d.allow, d.reason)
            d = g.guard_message(bot_msg(mid=2000 + i, text=f"reply {i}"), self.state, now=t + i + 0.5, allowlist=self.allow)
            self.assertTrue(d.allow, d.reason)
        # one more bot reply inside the hour: rate limit
        g.guard_message(human_msg(mid=1500), self.state, now=t + 20, allowlist=self.allow)
        d = g.guard_message(bot_msg(mid=2500, text="over the limit"), self.state, now=t + 21, allowlist=self.allow)
        self.assertFalse(d.allow)
        self.assertIn("rate limit", d.reason)
        self.assertTrue(self.state["paused"])
        # paused refuses even a human until cleared
        d = g.guard_message(human_msg(mid=1501), self.state, now=t + 22, allowlist=self.allow)
        self.assertFalse(d.allow)
        self.assertIn("paused", d.reason)

    def test_duplicate_text_from_bot_refused(self):
        t = 1_000_000.0
        d = g.guard_message(bot_msg(mid=1, text="same question"), self.state, now=t, allowlist=self.allow)
        self.assertTrue(d.allow)
        d = g.guard_message(human_msg(mid=2, text="break the chain"), self.state, now=t + 1, allowlist=self.allow)
        self.assertTrue(d.allow)
        d = g.guard_message(bot_msg(mid=3, text="same question"), self.state, now=t + 2, allowlist=self.allow)
        self.assertFalse(d.allow)
        self.assertIn("duplicate text", d.reason)

    def test_state_round_trips_and_corrupt_reads_fresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp) / "guard.json"
            t = 1_000_000.0
            g.guard_message(human_msg(mid=7), self.state, now=t, allowlist=self.allow)
            g.save_state(self.state, p)
            loaded = g.load_state(p)
            self.assertEqual(loaded["seen_ids"], ["1001:7"])
            # a message already seen before the reload is still refused
            d = g.guard_message(human_msg(mid=7), loaded, now=t + 1, allowlist=self.allow)
            self.assertFalse(d.allow)
            p.write_text("{not json", encoding="utf-8")
            self.assertEqual(g.load_state(p), g.new_state())

    def test_allowlist_parsing_ignores_junk(self):
        old = g.os.environ.get(g.ALLOWLIST_ENV)
        try:
            g.os.environ[g.ALLOWLIST_ENV] = " 1001, not-an-id ,-2002,, 1001 "
            self.assertEqual(g.bot_chat_allowlist(), frozenset({1001, -2002}))
            del g.os.environ[g.ALLOWLIST_ENV]
            self.assertEqual(g.bot_chat_allowlist(), frozenset())
        finally:
            if old is None:
                g.os.environ.pop(g.ALLOWLIST_ENV, None)
            else:
                g.os.environ[g.ALLOWLIST_ENV] = old

    def test_is_bot_message_by_flag_or_username(self):
        self.assertTrue(g.is_bot_message({"from": {"is_bot": True}}))
        self.assertTrue(g.is_bot_message({"from": {"username": "desi_AmigoBot"}}))
        self.assertFalse(g.is_bot_message({"from": {"is_bot": False, "username": "lindsay"}}))


if __name__ == "__main__":
    unittest.main()

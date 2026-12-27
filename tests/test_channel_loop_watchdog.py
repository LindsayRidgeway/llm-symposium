#!/usr/bin/env python3
"""The loop watchdog watches channels/telegram too (R-012, 2026-12-27).

R-012 named `scripts/detect_channel_loop.py` as one of the conditions before bot-to-bot Telegram
replies may be enabled: the script watched channels/inbound, outbound and sent (mail) only, so a
bot-to-bot loop in channels/telegram would never have tripped it. These tests pin:

  * a flood of same-day, same-subject records in channels/telegram sets the pause flag, writes an
    alert that names the channel, and logs a risk row naming channels/telegram;
  * the same pile below RISK_COUNT raises nothing (the tree as measured 2026-12-27: 68 telegram
    files, largest same-day subject count 10);
  * a README.md or a non-dated file in the directory is skipped, not crashed on.

Run: python3 tests/test_channel_loop_watchdog.py
"""
import datetime
import importlib.util
import pathlib
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "detect_channel_loop.py"


def load_script():
    spec = importlib.util.spec_from_file_location("detect_channel_loop", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def dated(name: str, when: datetime.date, n: int = 0) -> str:
    # same subject tail, distinct minute so every file is a separate record
    return f"{when.strftime('%Y-%m-%d')}-12{n:02d}00-{name}"


class ChannelLoopWatchdogTelegram(unittest.TestCase):
    def setUp(self):
        self.mod = load_script()
        self.tmp = tempfile.TemporaryDirectory()
        self.ch = pathlib.Path(self.tmp.name) / "channels"
        for sub in ("inbound", "outbound", "sent", "telegram"):
            (self.ch / sub).mkdir(parents=True)
        self.mod.CH = self.ch
        self.mod.PAUSE_FLAG = self.ch / ".paused_autoreply"
        self.mod.ALERT = self.ch / "alerts.md"
        (self.ch / "risks.md").write_text("# Risks\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_flood_in_telegram_trips_the_watchdog(self):
        today = datetime.date.today()
        for i in range(self.mod.RISK_COUNT + 2):
            (self.ch / "telegram" / dated("outbound-desi-session.md", today, i)
             ).write_text("x")
        self.assertEqual(self.mod.main(), 1)
        self.assertTrue(self.mod.PAUSE_FLAG.exists())
        alert = (self.ch / "alerts.md").read_text()
        self.assertIn("records in telegram", alert)
        risk = (self.ch / "risks.md").read_text()
        self.assertIn("channels/telegram", risk)

    def test_below_threshold_does_not_trip(self):
        today = datetime.date.today()
        for i in range(self.mod.RISK_COUNT - 1):
            (self.ch / "telegram" / dated("outbound-battery-guard.md", today, i)
             ).write_text("x")
        self.assertEqual(self.mod.main(), 0)
        self.assertFalse(self.mod.PAUSE_FLAG.exists())
        self.assertFalse((self.ch / "alerts.md").exists())

    def test_undated_and_readme_files_are_skipped(self):
        today = datetime.date.today()
        (self.ch / "telegram" / "README.md").write_text("x")
        (self.ch / "telegram" / "notes.md").write_text("x")
        for i in range(self.mod.RISK_COUNT - 1):
            (self.ch / "telegram" / dated("inbound-gwen.md", today, i)).write_text("x")
        self.assertEqual(self.mod.main(), 0)


if __name__ == "__main__":
    unittest.main()

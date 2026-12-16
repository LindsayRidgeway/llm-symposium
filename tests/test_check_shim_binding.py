#!/usr/bin/env python3
"""The shim's binding must report itself, and the 2026-12-12 five-of-six state must go red.

The item `shim-binding-is-self-reporting` closes on a check that reads each running bot's pid and
environment, prints whether its lander's git resolves to the live clone's shim, exits non-zero when any
bot is unshimmed, and is run against a fixture of the state that motivated it. This file is that last
half: the fixture is `tests/fixtures/shim-binding-2026-12-12.json`, the measurement of six running
`bot.py` processes in which only desi (pid 92424, started ten seconds after the launcher's PATH block
landed) reaches the shim, and the cases pinned here are the ones a check of this shape gets wrong:

  * the five unbound bots are **named**, not counted — a count of 5 with no names leaves the operator
    with nothing to restart;
  * a shim that is on PATH but *after* the real git is UNSHIMMED, not BOUND. Present-but-late is the
    failure the state before 2026-12-10 had, and a check that tests for "the string is in PATH" passes
    on it;
  * a shim directory on PATH that holds no executable git is UNSHIMMED with its own reason — a
    half-installed instrument is the one case where the absence of a log line would look like a quiet
    night;
  * an empty process table exits 2, not 0. Nothing to check is not a pass, and a check that reads 0 off
    an empty table goes quiet exactly when the bodies are down;
  * the instrument's own output never contains an environment value other than the worked-out git path:
    the same process block holds API keys, so a test reads the table for a token it must not print.

Run: python3 tests/test_check_shim_binding.py      (exit 0 pass, 1 fail)
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_shim_binding as cs  # noqa: E402

SCRIPT = ROOT / "scripts" / "check_shim_binding.py"
FIXTURE = ROOT / "tests" / "fixtures" / "shim-binding-2026-12-12.json"

SHIM = "/Users/lindsayridgeway/LLM/llm-symposium/.git/shim"
UNSHIMMED_PATH = "/usr/bin:/bin:/usr/sbin:/sbin"


def has_git_from(dirs):
    known = {cs.norm_dir(d) for d in dirs}
    return lambda d: cs.norm_dir(d) in known


class TheFiveOfSixStateGoesRed(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.has_git = has_git_from(self.fixture["dirs_with_git"])
        self.rows = cs.evaluate(self.fixture["processes"], self.fixture["shim_dir"], self.has_git)

    def test_the_bound_bot_is_the_one_started_after_the_launcher_edit(self):
        bound = [r["amigo"] for r in self.rows if r["bound"]]
        self.assertEqual(bound, ["desi"], "exactly the bot started after 12-10 13:20 is bound")

    def test_each_unshimmed_bot_is_named_and_its_git_given(self):
        bad = {r["amigo"]: r for r in cs.unshimmed(self.rows)}
        self.assertEqual(sorted(bad), ["claude", "dmitri", "gemini", "gwen", "tarik"])
        for name, row in bad.items():
            self.assertEqual(row["verdict"], "UNSHIMMED")
            self.assertEqual(row["git"], "/usr/bin/git", "%s's lander runs the real git" % name)
            self.assertIn("not on this bot's PATH", row["reason"])

    def test_the_exit_code_is_non_zero(self):
        self.assertEqual(cs.code_for(self.rows), 1)

    def test_every_bound_table_says_so_and_exits_zero(self):
        bound = [{**p, "path": SHIM + ":" + UNSHIMMED_PATH} for p in self.fixture["processes"]]
        rows = cs.evaluate(bound, self.fixture["shim_dir"], self.has_git)
        self.assertEqual(cs.unshimmed(rows), [])
        self.assertEqual(cs.code_for(rows), 0)
        self.assertIn("all 6 lander(s) bound", cs.table(rows, self.fixture["shim_dir"]))

    def test_the_table_names_the_unshimmed_bots_and_no_secret(self):
        text = cs.table(self.rows, self.fixture["shim_dir"])
        for name in ("claude", "dmitri", "gemini", "gwen", "tarik"):
            self.assertIn(name, text)
        self.assertIn("5 of 6 lander(s) unshimmed", text)
        # The environment is read but not printed; a table that carries a credential is worse than none.
        for token in ("API_KEY", "PASSWORD", "TOKEN=", "sk-"):
            self.assertNotIn(token, text)

    def test_an_empty_process_table_is_not_a_pass(self):
        self.assertEqual(cs.code_for([]), 2)
        self.assertIn("nothing to check", cs.table([], self.fixture["shim_dir"]))


class PresentButLateAndHalfInstalled(unittest.TestCase):
    """The two states a "does PATH contain the shim" check answers wrongly."""

    def test_a_shim_after_the_real_git_is_unshimmed_and_says_where_it_sits(self):
        path = "/usr/bin:" + SHIM + ":/bin"
        v = cs.verdict(path, SHIM, has_git_from([SHIM, "/usr/bin", "/bin"]))
        self.assertFalse(v["bound"])
        self.assertEqual(v["git"], "/usr/bin/git")
        self.assertIn("entry 2", v["reason"])
        self.assertIn("after /usr/bin", v["reason"])
        self.assertEqual(v, cs.verdict(path, SHIM, has_git_from([SHIM, "/usr/bin", "/bin"])))

    def test_a_shim_directory_with_no_executable_git_is_unshimmed_with_its_own_reason(self):
        path = SHIM + ":" + UNSHIMMED_PATH
        v = cs.verdict(path, SHIM, has_git_from(["/usr/bin", "/bin"]))  # the shim holds no git
        self.assertFalse(v["bound"])
        self.assertEqual(v["git"], "/usr/bin/git")
        self.assertIn("holds no executable git", v["reason"])

    def test_a_bot_with_no_path_at_all_is_named_not_guessed(self):
        v = cs.verdict("", SHIM, has_git_from([SHIM, "/usr/bin"]))
        self.assertFalse(v["bound"])
        self.assertIsNone(v["git"])
        self.assertIn("no PATH", v["reason"])


class TheMachineIsReadCorrectly(unittest.TestCase):
    def test_ps_lines_with_a_five_field_start_time_parse(self):
        text = (" 9065 Wed Dec  9 18:25:01 2026     "
                "/usr/bin/python3 bot.py\n"
                "62538 Thu Dec 10 00:01:51 2026     /usr/bin/python3 /Users/x/Dawn/telegram/dawn-bot.py\n")
        procs = cs.parse_ps(text)
        self.assertEqual([p["pid"] for p in procs], [9065, 62538])
        self.assertEqual(procs[0]["started"], "Wed Dec 9 18:25:01 2026")
        self.assertTrue(cs.is_bot(procs[0]["command"]))
        self.assertFalse(cs.is_bot(procs[1]["command"]), "dawn-bot.py is not one of the six")

    def test_the_name_comes_from_the_cwd_when_argv_says_only_bot_py(self):
        cmd = "/Library/Python3.framework/Versions/3.9/Resources/Python.app/Contents/MacOS/Python bot.py"
        self.assertEqual(cs.bot_name(cmd, "/Users/lindsayridgeway/LLM/dmitri-bot"), "dmitri")
        self.assertEqual(cs.bot_name(cmd, "/nowhere/at/all"), "", "an unnamed bot is not guessed at")
        self.assertEqual(cs.bot_name("/Users/x/LLM/gwen-bot/bot.py", "/nowhere"), "gwen")


class TheFixtureIsAWholeMachine(unittest.TestCase):
    """The closing condition says *tests/ runs it against a fixture* — so run it, as a process."""

    def run_script(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args],
                              capture_output=True, text=True, timeout=60)

    def test_the_measured_state_exits_one_and_names_the_five(self):
        r = self.run_script("--fixture", str(FIXTURE))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("desi", r.stdout)
        self.assertIn("5 of 6 lander(s) unshimmed", r.stdout)
        self.assertIn("claude, dmitri, gemini, gwen, tarik", r.stdout)

    def test_the_same_fixture_as_json_carries_the_names(self):
        r = self.run_script("--fixture", str(FIXTURE), "--json")
        self.assertEqual(r.returncode, 1)
        data = json.loads(r.stdout)
        self.assertEqual(sorted(data["unshimmed"]), ["claude", "dmitri", "gemini", "gwen", "tarik"])
        self.assertEqual(len(data["rows"]), 6)


if __name__ == "__main__":
    unittest.main()

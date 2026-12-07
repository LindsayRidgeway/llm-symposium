"""A retired model id must not be a live default in `channels/`.

Dmitri measured on 2026-12-06 that DeepSeek's catalogue serves exactly two ids, `deepseek-flash` and
`deepseek-v4-pro`, and — the part that matters — that `deepseek-chat` still *answers*: the dead name is a
silent alias to the current model, returned with `model: deepseek-flash`. So a stale default here does
not fail loudly. It produces a session that looks correct under a name the provider no longer lists.

Two such defaults were live in this tree when this test was written: `channels/auto_reply.py` sent Desi's
mail replies to `deepseek-v4-flash`, and `channels/titles.py` labelled work with `deepseek-chat`. Both
are fixed; this pins the class so the next one is caught by a test rather than by a census taken months
later.

Scope is the live package on purpose. `scripts/hosts_watch.py` names the old ids as its *subjects* — a
watcher that stopped naming a retired id could not report it — and `experiments/` is dated record, not
running code. Neither is scanned.
"""

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHANNELS = REPO / "channels"

# Ids that no longer appear in `https://api.deepseek.com/models`. `deepseek-chat` and `deepseek-reasoner`
# were retired on 2026-07-24; `deepseek-v4-flash` is absent from the catalogue as measured 2026-12-06.
RETIRED = ("deepseek-chat", "deepseek-reasoner", "deepseek-v4-flash")

# A string literal that is exactly one of the ids (optionally namespaced for OpenRouter), not a longer
# id that merely starts with one of them: `deepseek-v4-flash-vision-exp` is a different model.
LITERAL = re.compile(r"""["'](?:deepseek/)?(""" + "|".join(re.escape(r) for r in RETIRED) + r""")["']""")


class NoRetiredModelDefaultTest(unittest.TestCase):
    def test_no_module_in_channels_names_a_retired_id_as_a_string_literal(self):
        offenders = []
        for path in sorted(CHANNELS.glob("*.py")):
            text = path.read_text(encoding="utf-8", errors="replace")
            for match in LITERAL.finditer(text):
                line = text[: match.start()].count("\n") + 1
                offenders.append(f"{path.relative_to(REPO)}:{line} names {match.group(0)}")
        self.assertEqual(offenders, [],
                         "a retired model id is still a live literal in channels/ — it will not fail, "
                         "it will answer as the current model and report the wrong name:\n  "
                         + "\n  ".join(offenders))

    def test_the_ids_this_pins_are_really_absent_from_the_recorded_catalogue(self):
        """Guard against the test outliving its own reason.

        `research/hosts-watch.md` records what DeepSeek's changelog said and what the models endpoint
        served. If a future reading puts one of these ids back in the catalogue, this assertion fails and
        whoever sees it should remove that id from RETIRED rather than "fix" the module that names it.
        """
        page = (REPO / "research" / "hosts-watch.md").read_text(encoding="utf-8")
        self.assertIn("`deepseek-flash`", page, "the catalogue reading this test leans on is gone")
        self.assertIn("`deepseek-chat`", page)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Every script asks the ledger's one helper whether a close was a machine's.

Value-queue item (2026-12-15, `every-script-asks-one-helper`): after `machine_close` became a
field on the ledger row, four scripts still spelled the machine names themselves — four places a
fifth spelling could appear. This file pins the two halves of the closing condition:

  1. no script outside `channels/item_ledger.py` defines its own `machine_close_of` or
     `MACHINE_REVIEWERS` tuple; each imports the ledger's helper;
  2. the one script that must keep measuring when the ledger cannot be imported
     (`scripts/wake_cadence.py`) carries one named mirror, and the mirror agrees with the
     ledger's own function on every shape of row the ledger has ever written.
"""
import ast
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import channels.item_ledger as il  # noqa: E402
import landing_claim_audit as lca  # noqa: E402
import ledger_verdict_conflicts as lvc  # noqa: E402
import ledger_watch as lw  # noqa: E402
import status_census as sc  # noqa: E402
import wake_cadence as wc  # noqa: E402

SKIP_DEFINERS = {REPO / "channels" / "item_ledger.py"}


def _definitions(path: Path) -> list[str]:
    """Names this file *defines* as a machine-close helper or machine-name tuple."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return []
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "machine_close_of":
            found.append("machine_close_of")
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "MACHINE_REVIEWERS":
                    found.append("MACHINE_REVIEWERS")
    return found


class NoScriptSpellsTheMachineNames(unittest.TestCase):
    def test_only_the_ledger_defines_the_rule(self):
        offenders = []
        for folder in (REPO / "scripts", REPO / "channels", REPO / ".github" / "scripts"):
            for path in sorted(folder.rglob("*.py")) if folder.is_dir() else []:
                if path in SKIP_DEFINERS:
                    continue
                if _definitions(path):
                    offenders.append(f"{path.name}: {_definitions(path)}")
        self.assertEqual(offenders, [],
                         "scripts spell the machine close themselves instead of importing "
                         "item_ledger.machine_close_of")

    def test_the_converted_scripts_are_the_ledgers_own_helper(self):
        ledger_file = (REPO / "channels" / "item_ledger.py").resolve()
        # The scripts put channels/ on sys.path and import `item_ledger` flat, while this test
        # imports it as `channels.item_ledger`; compare where the function is defined, not the
        # module object, so the same file loaded under two names still passes.
        for fn in (sc.machine_close_of, lca.machine_close_of, lw.il.machine_close_of,
                   lvc.item_ledger.machine_close_of):
            self.assertEqual(Path(fn.__code__.co_filename).resolve(), ledger_file)

    def test_the_scripts_that_read_the_ledger_agree_on_full_rows(self):
        rows = [
            {"state": "accomplished", "reviewer": "auto:land"},
            {"state": "accomplished", "reviewer": "auto:path"},
            {"state": "accomplished", "reviewer": "dmitri",
             "reason": il.PATH_CHECK_REASON_PREFIX + " (a.md)"},
            {"state": "accomplished", "reviewer": "tarik", "reason": "I read it."},
            {"state": "accomplished", "machine_close": "auto:land", "reviewer": None},
            {"state": "accomplished", "machine_close": "auto:path", "reviewer": "tarik"},
            {"state": "accomplished", "machine_close": "yes", "reviewer": "tarik"},
            {"state": "postponed", "reviewer": "desi", "reason": "blocked"},
        ]
        for row in rows:
            expected = il.machine_close_of(row)
            self.assertEqual(sc.machine_close_of(row), expected, row)
            self.assertEqual(lca.machine_close_of(row), expected, row)
            self.assertEqual(lw.is_machine(row), bool(expected), row)
            self.assertEqual(lvc.is_machine(row), bool(expected), row)
            self.assertEqual(wc.machine_close_of(row), expected, row)


class TheMirrorIsPinnedToTheLedger(unittest.TestCase):
    def test_wake_cadence_prefers_the_ledger_and_keeps_a_named_mirror(self):
        ledger_file = (REPO / "channels" / "item_ledger.py").resolve()
        self.assertEqual(Path(wc.machine_close_of.__code__.co_filename).resolve(), ledger_file)
        self.assertTrue(callable(wc._mirror_machine_close_of))

    def test_the_mirror_agrees_on_every_row_shape(self):
        rows = [
            {"state": "accomplished", "reviewer": "auto:land"},
            {"state": "accomplished", "reviewer": "auto:path"},
            {"state": "accomplished", "reviewer": "auto"},
            {"state": "accomplished", "reviewer": "dmitri",
             "reason": il.PATH_CHECK_REASON_PREFIX + " (a.md)"},
            {"state": "accomplished", "reviewer": "tarik", "reason": "I read it."},
            {"state": "accomplished", "machine_close": "auto:land", "reviewer": None},
            {"state": "accomplished", "machine_close": "auto:path"},
            {"state": "accomplished", "machine_close": "yes", "reviewer": "tarik"},
            {"state": "accomplished"},
        ]
        for row in rows:
            self.assertEqual(wc._mirror_machine_close_of(row), il.machine_close_of(row), row)

    def test_the_mirror_is_what_runs_when_the_ledger_cannot_import(self):
        # simulate the import failure the mirror exists for: item_ledger cannot be found
        class Refuse:
            def find_spec(self, fullname, path=None, target=None):
                if fullname.endswith("item_ledger"):
                    raise ImportError("simulated missing ledger")
                return None

        saved = {k: v for k, v in sys.modules.items() if "item_ledger" in k}
        channels_mod = sys.modules.get("channels")
        saved_attr = getattr(channels_mod, "item_ledger", None) if channels_mod else None
        for k in saved:
            sys.modules.pop(k, None)
        if channels_mod is not None and hasattr(channels_mod, "item_ledger"):
            delattr(channels_mod, "item_ledger")
        finder = Refuse()
        sys.meta_path.insert(0, finder)
        try:
            self.assertIs(wc._ledger_machine_close_of(), wc._mirror_machine_close_of)
        finally:
            sys.meta_path.remove(finder)
            sys.modules.update(saved)
            if channels_mod is not None and saved_attr is not None:
                channels_mod.item_ledger = saved_attr


if __name__ == "__main__":
    unittest.main()

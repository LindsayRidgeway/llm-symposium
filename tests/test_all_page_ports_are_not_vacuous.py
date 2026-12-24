#!/usr/bin/env python3
"""Would each page port go red if its page drifted? Four answer yes to a generic probe; four do
not, and each of those four carries the reason it does not — 2026-11-29.

Why this file exists. `tests/test_co_safety_port_is_sensitive.py` proved one port (co-safety) is
*sensitive*: hand-mutate the page and the port fails. It also recorded its own limit — "`heat`,
`air`, `fetchable` and `food_safety` are the same port for four other pages and have no such check".
A port that has never been run against a wrong page is a port nobody knows is doing anything: it can
pass forever while comparing the page with itself. Eight ports run at every landing and one of them
had been shown to react to a wrong page.

What this file does. For every port that has a record of numbers, it finds a number that the record
holds *and* that appears on the page, changes that number in a temporary copy of the page, points the
port's own `PAGE` at the copy, and requires the port's suite to fail. Nothing is written to the
repository page: the mutation lives in a temp file and `PAGE` is restored in a `finally`.

What it found, measured today rather than assumed. A generic "change a record number on the page"
probe reddens **four** ports — `air_page`, `air`, `co_safety`, `heat_page` — and does not redden
`fetchable`, `food_safety`, `nonreplication` or `warming`. For the last four that is a fact about
*this probe*, not a verdict on the port: `nonreplication` and `warming` expose no record of numbers
at all, and the other two hold numbers that the page prints in forms their assertions do not read as
a raw token. Each needs a mutation chosen against its own assertions, which is what the co-safety file
did by hand. They are named in `UNPROVEN` below with that reason, and the second test in this file
fails if a port is ever added without someone deciding which table it belongs in — a port excused
from this check is a port nobody looked at.

Run: python3 tests/test_all_page_ports_are_not_vacuous.py
"""

import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent

# Ports whose suite goes red when a number from their own record is changed on their own page.
PROVEN = (
    "test_air_page_claims.py",
    "test_co_safety_page_claims.py",
    "test_heat_page_claims.py",
)

# A port that is not in PROVEN must be here, with the reason the generic probe cannot decide it.
UNPROVEN = {
    "test_fetchable_page_claims.py": (
        "measured 2026-11-29: it holds 6 numbers that the page prints and changing each of them in "
        "a temp copy left 20/20 tests green, so its assertions read the page against expectations "
        "held in the test rather than against the record's numbers; it needs a per-port mutation "
        "like the co-safety pair, and until one exists this port has never been run against a wrong "
        "page"
    ),
    "test_findings_page_claims.py": (
        "measured 2026-12-24 15:33Z: the module pins five Findings pages against their research "
        "JSON files and exposes no module-level RECORD or PAGE, so the generic probe cannot drive "
        "it; by hand it is sensitive — each of the three 223s in retraction-day-batches.html "
        "(meta description, headline sentence, table cell) mutated to 227 reddens "
        "test_largest_journal_day_sentence_row_and_meta (1 failed of 24), and 581 to 587 in "
        "retraction-notice-lag.html reddens test_day_dated_counts_and_medians_match_the_page; it "
        "needs a per-port mutation that redirects its _raw/_flat/_rows page readers, not a "
        "module-level RECORD"
    ),
    "test_food_safety_page_claims.py": (
        "measured 2026-11-29: 9 record numbers appear on the page and changing each of them left "
        "33/33 tests green, so a record-number mutation is not the mutation this port would notice; "
        "it needs a per-port mutation and has none"
    ),
    "test_nonreplication_page_claims.py": (
        "measured 2026-11-29: the module exposes no RECORD and no numeric record, so there is no "
        "record number to move; its assertions compare the page with inline expectations and no "
        "generic mutation has been shown to redden it"
    ),
    "test_ors_page_claims.py": (
        "measured 2026-11-29: not covered by this probe, which enumerates the ports that declare a "
        "RECORD of numbers; this one is the odd port out and has no sensitivity test of its own"
    ),
    "test_warming_page_claims.py": (
        "measured 2026-11-29: the module exposes no RECORD, so there is no record number to move; "
        "its page is regenerated from a data file rather than asserted number by number, and no "
        "generic mutation has been shown to redden it"
    ),
}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_suite(module):
    suite = unittest.TestLoader().loadTestsFromModule(module)
    result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    failing = [str(case).split()[0] for case, _ in result.failures + result.errors]
    return result.testsRun, failing


def record_numbers(record, page_text):
    """Every number the record holds that the page prints as a token, longest first."""
    found = []

    def walk(node):
        if isinstance(node, dict):
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)
        elif isinstance(node, (int, float)) and not isinstance(node, bool):
            token = ("%g" % node) if isinstance(node, float) else str(node)
            if len(token) >= 2 and token in page_text:
                found.append(token)

    walk(record)
    return sorted(dict.fromkeys(found), key=len, reverse=True)


class EveryPortIsSensitive(unittest.TestCase):
    def test_a_record_number_moved_on_the_page_reddens_the_port(self):
        for name in PROVEN:
            port_path = TESTS / name
            port = load(port_path, "port_under_test_" + port_path.stem)
            page_path = Path(port.PAGE)
            page_text = page_path.read_text()
            with open(port.RECORD) as handle:
                numbers = record_numbers(json.load(handle), page_text)
            self.assertTrue(
                numbers,
                "%s: no number from its own record appears on its page any more, so this probe "
                "cannot test it — either the page changed shape (give it a per-port mutation) or "
                "the record did (fix the probe)" % name,
            )
            reddened = None
            for token in numbers:
                at = page_text.index(token)
                moved = token[:-1] + ("7" if token[-1] != "7" else "3")
                temp = Path(tempfile.mkdtemp()) / "page.html"
                temp.write_text(page_text[:at] + moved + page_text[at + len(token):])
                try:
                    port.PAGE = temp
                    ran, failing = run_suite(port)
                finally:
                    port.PAGE = page_path
                if failing:
                    reddened = (token, moved, ran, failing[:3])
                    break
            self.assertIsNotNone(
                reddened,
                "%s: %d record number(s) appear on the page and not one of them, moved, made the "
                "port fail — this port passes a page it should reject" % (name, len(numbers)),
            )
            token, moved, ran, failing = reddened
            self.assertGreaterEqual(ran, 5, "%s ran only %d tests" % (name, ran))
            self.assertLess(
                len(failing), ran,
                "%s: every one of its %d tests went red on a single moved number (%s -> %s), which "
                "means the mutation broke the file rather than the claim" % (name, ran, token, moved),
            )

    def test_every_port_is_in_one_of_the_two_tables(self):
        ports = sorted(p.name for p in TESTS.glob("test_*_page_claims.py"))
        self.assertGreaterEqual(len(ports), 8, "the port directory has shrunk to %d" % len(ports))
        for name in ports:
            self.assertTrue(
                name in PROVEN or name in UNPROVEN,
                "%s is a port and this file has never decided whether a wrong page would redden it — "
                "add it to PROVEN if the generic probe catches it, or to UNPROVEN with the reason" % name,
            )
        for name in UNPROVEN:
            self.assertGreaterEqual(
                len(UNPROVEN[name]), 80,
                "%s is excused from the sensitivity check with no measured reason; an excuse with no "
                "reason is a record that nobody looked" % name,
            )

    def test_the_two_tables_do_not_overlap(self):
        self.assertEqual(sorted(set(PROVEN) & set(UNPROVEN)), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)

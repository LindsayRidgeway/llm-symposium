import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


inbox = load('decision_inbox', ROOT / 'scripts/decision_inbox.py')
engine = load('wake_engine', ROOT / 'channels/wake_engine.py')
NOW = datetime(2026, 12, 12, 20, tzinfo=timezone.utc)


def marker(marker_type, **row):
    return f'<!-- decision-{marker_type}: {json.dumps(row)} -->\n'


def brief(**changes):
    row = dict(id='deep-decision', revision=2, state='open',
               deadline='2026-12-12T21:00:00Z', seats=['tarik', 'desi'],
               brief=['Question?', 'Options: yes or no.', 'Rule: two votes.'],
               link='governance/example.md')
    return marker('brief', **dict(row, **changes))


class DecisionInboxTests(unittest.TestCase):
    def test_past_old_cutoff_and_exact_response(self):
        source = 'x' * 92000 + '\n' + brief()
        source += marker('response', id='deep-decision', revision=1, seat='tarik', kind='abstain')
        source += marker('response', id='deep-decision', revision=2, seat='desi', kind='vote')
        text, rows = inbox.derive(source, 'tarik', NOW)
        self.assertIn('Rule: two votes.', text)
        self.assertEqual(rows[0]['status'], 'due within 24 hours')
        self.assertEqual(inbox.derive(source, 'desi', NOW), ('', []))
        self.assertEqual(inbox.derive(source, 'gwen', NOW), ('', []))
        source += marker('response', id='deep-decision', revision=2, seat='tarik', kind='abstain')
        self.assertEqual(inbox.derive(source, 'tarik', NOW), ('', []))

    def test_missed_wake_not_abstention(self):
        text, rows = inbox.derive(brief(deadline='2026-12-11T21:00:00Z'), 'tarik', NOW)
        self.assertIn('deadline passed; no recorded response', text)
        self.assertEqual(len(rows), 1)

    def test_closure_suppresses_brief_even_when_seat_never_responded(self):
        for now in (NOW, datetime(2026, 12, 16, tzinfo=timezone.utc)):
            with self.subTest(now=now):
                self.assertEqual(inbox.derive(brief(state='closed'), 'tarik', now), ('', []))
                self.assertEqual(inbox.derive(brief(state='closed'), 'desi', now), ('', []))

    def test_fences_and_invalid_duplicate(self):
        self.assertEqual(inbox.derive('```\n' + brief() + '```\n', 'tarik', NOW), ('', []))
        with self.assertRaises(ValueError):
            inbox.derive(brief() + brief(), 'tarik', NOW)

    def test_engine_persists_brief_before_work_and_receipt(self):
        import hashlib
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            instruction = root / 'instructions.md'
            receipt = root / 'decision-inbox.json'
            instruction.write_text('ordinary work', encoding='utf-8')
            text, rows = inbox.derive('x' * 92000 + '\n' + brief(), 'tarik', NOW)
            engine.finish_wake_prompt(instruction, 'ordinary orientation', text, receipt,
                                      {'included': rows, 'status': 'assembled'})
            self.assertTrue(instruction.read_text().startswith(text + '\n\nordinary work'))
            stored = json.loads(receipt.read_text())
            self.assertEqual(stored['stage'], 'prompt_assembled')
            self.assertEqual(stored['included'][0]['brief_sha256'], hashlib.sha256(text.encode()).hexdigest())

    def test_engine_adapter_and_failure_are_distinct(self):
        text, receipt = engine.prepare_decision_inbox(ROOT, 'tarik')
        self.assertIn('No pending structured entries', text)
        self.assertEqual(receipt, {'status': 'assembled', 'included': []})
        with tempfile.TemporaryDirectory() as d:
            text, receipt = engine.prepare_decision_inbox(d, 'tarik')
        self.assertIn('UNAVAILABLE', text)
        self.assertEqual(receipt['status'], 'unavailable')


if __name__ == '__main__':
    unittest.main()

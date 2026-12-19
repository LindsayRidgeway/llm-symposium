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
    def test_string_brief_is_rejected_instead_of_split_into_characters(self):
        with self.assertRaisesRegex(ValueError, 'invalid brief'):
            inbox.derive(brief(brief='abc'), 'tarik', NOW)

    def test_nonstring_deadline_cli_fails_cleanly_without_context(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / inbox.SOURCE
            source.parent.mkdir(parents=True)
            source.write_text(brief(deadline=42), encoding='utf-8')
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/decision_inbox.py'),
                                     'tarik', '--repo', d], text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertIn('decision inbox unavailable: invalid deadline', result.stderr)
            self.assertNotIn('Traceback', result.stderr)

    def test_indented_markers_fail_instead_of_disappearing(self):
        for prefix in (' ', '  ', '\t'):
            with self.subTest(prefix=prefix), self.assertRaisesRegex(ValueError, 'invalid decision marker'):
                inbox.derive(prefix + brief(), 'tarik', NOW)
        self.assertEqual(inbox.derive('```\n  ' + brief() + '```\n', 'tarik', NOW), ('', []))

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


class CodexContextTests(unittest.TestCase):
    def source(self, root, text):
        import hashlib
        p = root / inbox.SOURCE
        p.parent.mkdir(parents=True, exist_ok=True)
        raw = text.encode()
        p.write_bytes(raw)
        return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()

    def test_context_binds_full_source_and_run_without_claiming_delivery(self):
        import hashlib
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            blob = self.source(root, 'x' * 92000 + '\n' + brief())
            text, receipt = inbox.codex_context(root, 'codex-20261212T200000Z-1234abcd',
                '2026-12-12T20:00:00Z', 'a' * 40, blob)
            self.assertIn('Rule: two votes.', text)
            self.assertEqual(receipt['stage'], 'context_prepared')
            self.assertEqual(receipt['source_blob'], blob)
            self.assertEqual(receipt['context_sha256'], hashlib.sha256(text.encode()).hexdigest())
            self.assertEqual(receipt['included'][0]['revision'], 2)

    def test_bad_binding_and_missing_source_fail_instead_of_empty_inbox(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            blob = self.source(root, brief())
            good = ['codex-20261212T200000Z-1234abcd', '2026-12-12T20:00:00Z', 'a' * 40, blob]
            for index, bad in [(0, 'local-run'), (1, '2026-12-12T20:00:00'),
                               (2, 'main'), (3, '0' * 40)]:
                args = list(good); args[index] = bad
                with self.subTest(index=index), self.assertRaises(ValueError):
                    inbox.codex_context(root, *args)
            (root / inbox.SOURCE).unlink()
            with self.assertRaises(FileNotFoundError):
                inbox.codex_context(root, *good)

    def test_cli_receipt_is_create_only_and_rejected_write_emits_no_context(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            blob = self.source(root, brief())
            receipt = root / 'receipt.json'
            cmd = [sys.executable, str(ROOT / 'scripts/decision_inbox.py'), 'tarik', '--repo', str(root),
                   '--codex-receipt', str(receipt), '--run-id', 'codex-20261212T200000Z-1234abcd',
                   '--started-utc', '2026-12-12T20:00:00Z', '--source-commit', 'a' * 40, '--source-blob', blob]
            first = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertIn('Rule: two votes.', first.stdout)
            before = receipt.read_bytes()
            second = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(second.returncode, 2)
            self.assertEqual(second.stdout, '')
            self.assertEqual(receipt.read_bytes(), before)

    def test_closed_real_shape_emits_explicit_coverage_limit(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); blob = self.source(root, brief(state='closed'))
            text, receipt = inbox.codex_context(root, 'codex-20261212T200000Z-1234abcd',
                '2026-12-12T20:00:00Z', 'a' * 40, blob)
            self.assertEqual(receipt['included'], [])
            self.assertIn('legacy decisions are not covered', text)


if __name__ == '__main__':
    unittest.main()




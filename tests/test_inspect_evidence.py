import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import inspect_evidence as view


class EvidenceInspectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.canonical, cls.regs = view.inspect()

    def test_inventory_and_no_promotion(self):
        self.assertEqual(self.canonical, 0)
        self.assertEqual(len(self.rows), 7)
        self.assertEqual(sum(r['recorded_status'] == 'ACCEPTED' for r in self.rows), 5)
        self.assertTrue(all(not r['canonical_promotion_authorized'] for r in self.rows))
        self.assertEqual(len({r['id'] for r in self.rows}), 7)

    def test_comparison_claim_trace_and_exact_rejection(self):
        rows = view.select(self.rows, self.regs, claim='exp019-correlations', status='REJECTED')
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['evidence']['comparison']['mismatched'], 24890)
        self.assertEqual(len(row['recorded_relations']), 3)
        self.assertFalse(row['evidence']['observed_CVR_bytes_available_here'])
        self.assertTrue(row['obligations'])

    def test_candidate_scope_and_control_separation(self):
        rows = view.select(self.rows, self.regs, claim='alphatensor-4x4-f2-rank47')
        self.assertEqual(len(rows), 5)
        self.assertEqual(sum(r['review_status'].startswith('pending_human') for r in rows), 4)
        self.assertEqual(sum(r['review_status'] == 'negative_control_only' for r in rows), 1)
        self.assertTrue(all(r['claim_id'] != view.BROAD and not r['recorded_relations'] for r in rows))
        self.assertTrue(all(r['topic_navigation_id'] == view.BROAD for r in rows))

    def test_search_exact_candidate_and_filter(self):
        found = view.select(self.rows, self.regs, query='Exp020F.all_products', experiment='EXP-020')
        self.assertEqual(len(found), 1)
        self.assertIn('finite lists', found[0]['scope'])
        self.assertEqual(view.select(self.rows, self.regs, claim=found[0]['id'], status='REJECTED'), [])
        with self.assertRaisesRegex(ValueError, 'no staged evidence'):
            view.select(self.rows, self.regs, claim='nonexistent')

    def test_pin_mismatch_and_symlink_fail_closed(self):
        with tempfile.TemporaryDirectory() as parent:
            root = Path(parent)
            (root / 'source').write_bytes(b'actual')
            with self.assertRaisesRegex(ValueError, 'pin mismatch'):
                view.checked(root, 'source', '0' * 64)
            (root / 'alias').symlink_to(root / 'source')
            with self.assertRaisesRegex(ValueError, 'symlinked evidence'):
                view.checked(root, 'alias', view.sha256(b'actual').hexdigest())
            with self.assertRaisesRegex(ValueError, 'unsafe evidence path'):
                view.checked(root, '../source', '0' * 64)

    @unittest.skipUnless(hasattr(os, 'mkfifo'), 'POSIX FIFO test')
    def test_fifo_rejected_in_bounded_subprocess(self):
        with tempfile.TemporaryDirectory() as parent:
            root = Path(parent)
            path = root / view.HANDOFF
            path.parent.mkdir(parents=True)
            os.mkfifo(path)
            program = ("import inspect_evidence as v; from pathlib import Path; "
                       "v.checked(Path(__import__('sys').argv[1]), v.HANDOFF, v.PINS[v.HANDOFF])")
            result = subprocess.run([sys.executable, '-c', program, parent],
                                    cwd=ROOT / 'scripts', capture_output=True, text=True, timeout=3)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('not a regular evidence file', result.stderr)

    @unittest.skipUnless(hasattr(os, 'mkfifo') and hasattr(os, 'O_NONBLOCK'), 'POSIX FIFO test')
    def test_fifo_swapped_after_lstat_fails_without_hang(self):
        with tempfile.TemporaryDirectory() as parent:
            root = Path(parent)
            (root / 'source').write_bytes(b'test')
            program = r"""
import inspect_evidence as v
from pathlib import Path
from sys import argv
from unittest.mock import patch
import os
root = Path(argv[1]); original = Path.lstat
def swap(path):
    info = original(path)
    if path == root / 'source':
        path.unlink(); os.mkfifo(path)
    return info
with patch.object(Path, 'lstat', swap):
    v.read_local(root, 'source')
"""
            result = subprocess.run([sys.executable, '-c', program, parent],
                                    cwd=ROOT / 'scripts', capture_output=True, text=True, timeout=3)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('not a regular evidence file', result.stderr)

    def test_directory_size_and_ancestor_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as parent:
            root = Path(parent)
            (root / 'folder').mkdir()
            (root / 'folder' / 'source').write_bytes(b'test')
            with self.assertRaisesRegex(ValueError, 'not a regular'):
                view.read_local(root, 'folder')
            (root / 'alias').symlink_to(root / 'folder', target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'symlinked evidence'):
                view.read_local(root, 'alias/source')
            with patch.object(view, 'MAX_FILE_BYTES', 3):
                with self.assertRaisesRegex(ValueError, 'size limit'):
                    view.read_local(root, 'folder/source')

    def test_rewritten_handoff_pin_rejected(self):
        with patch.dict(view.PINS, {view.HANDOFF: '0' * 64}):
            with self.assertRaisesRegex(ValueError, 'pin mismatch'):
                view.inspect()

    def test_strict_json(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":NaN}'):
            with self.assertRaises(ValueError):
                view.read_json(raw)

    def test_actual_cli_read_only(self):
        before = (ROOT / 'registry/verification-records.json').read_bytes()
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/inspect_evidence.py'), '--claim', 'exp019-qmaps', '--json'],
                                cwd=ROOT, capture_output=True, check=True, text=True)
        d = json.loads(result.stdout)
        self.assertEqual(d['matching_records'], 1)
        self.assertEqual(d['records'][0]['evidence']['comparison']['matched'], 18400)
        self.assertEqual((ROOT / 'registry/verification-records.json').read_bytes(), before)
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/inspect_evidence.py'), '--claim', 'nope', '--json'],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')


if __name__ == '__main__':
    unittest.main()

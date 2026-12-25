import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from jsonschema import ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import stage_exp020_review as intake
from exp020_review_packet import candidate, canonical

ID = 'claim-exp020-f-bilinear-f2'


def synthetic(disposition='supports_exact_scope', rationale='Synthetic regression only.'):
    doc = candidate(ID)
    doc['decision'] = {'reviewer_designation': 'synthetic-test-reviewer', 'reviewer_kind': 'human',
                       'disposition': disposition, 'rationale': rationale,
                       'cited_source_refs': ['scoped_ledger', 'adapter.json'], 'limitations_acknowledged': True}
    return doc


class LocalReviewIntakeTests(unittest.TestCase):
    def test_pending_template_does_not_create_store(self):
        with tempfile.TemporaryDirectory() as work:
            store = Path(work).resolve() / 'staging'
            before = intake.summary(intake.load_staged(intake.staging_path(store)))
            self.assertEqual(before['received_submission_count'], 0)
            self.assertTrue(all(r['receipt_status'] == 'pending_no_received_decision' for r in before['candidates']))
            with self.assertRaisesRegex(ValueError, 'pending template'):
                intake.stage(candidate(ID), store)
            self.assertFalse(store.exists())

    def test_duplicate_equivalent_packet_preserves_original(self):
        with tempfile.TemporaryDirectory() as work:
            store = Path(work).resolve() / 'staging'
            doc = synthetic()
            first = intake.stage(doc, store)
            self.assertEqual(first['receipt']['action'], 'received')
            path = store / first['receipt']['staged_filename']
            before = path.read_bytes(); stamp = path.stat().st_mtime_ns
            second = intake.stage(json.loads(json.dumps(doc, sort_keys=True, indent=4)), store)
            self.assertEqual(second['receipt']['action'], 'duplicate_retained_original')
            self.assertEqual(second['received_submission_count'], 1)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(path.stat().st_mtime_ns, stamp)
            self.assertEqual(len(list(store.iterdir())), 1)
            saved = json.loads(before)
            self.assertEqual(saved['document'], doc)
            self.assertFalse(saved['reviewer_authenticated'])
            self.assertFalse(saved['canonical_promotion_authorized'])

    def test_conflicting_unsigned_dispositions_are_retained(self):
        with tempfile.TemporaryDirectory() as work:
            store = Path(work).resolve() / 'staging'
            first = intake.stage(synthetic(), store)
            same = intake.stage(synthetic(rationale='Different synthetic rationale.'), store)
            different = intake.stage(synthetic('requests_changes'), store)
            self.assertEqual(same['received_submission_count'], 2)
            self.assertEqual(different['received_submission_count'], 3)
            row = next(r for r in different['candidates'] if r['candidate_claim_id'] == ID)
            self.assertEqual(row['receipt_status'], 'conflicting_unsigned_dispositions')
            self.assertEqual(row['submitted_dispositions'], ['requests_changes', 'supports_exact_scope'])
            self.assertEqual(len(set(row['submission_sha256s'])), 3)
            self.assertEqual(len(list(store.iterdir())), 3)
            self.assertTrue((store / first['receipt']['staged_filename']).exists())
            self.assertFalse(row['independent_review_established'])
            self.assertFalse(row['canonical_promotion_authorized'])
            self.assertEqual(row['remaining_obligations'], candidate(ID)['packet']['remaining_obligations'])
            self.assertNotIn('reviewer_designation', json.dumps(different))

    def test_forged_and_self_rehashed_packet_rejected_without_writes(self):
        with tempfile.TemporaryDirectory() as work:
            store = Path(work).resolve() / 'staging'
            doc = synthetic(); doc['packet']['statement_sha256'] = '0'*64
            doc['packet_sha256'] = intake.hashlib.sha256(canonical(doc['packet'])).hexdigest()
            with self.assertRaisesRegex(ValueError, 'differs from pinned candidate scope'):
                intake.stage(doc, store)
            forged = synthetic(); forged['canonical_promotion_authorized'] = True
            with self.assertRaises(ValidationError):
                intake.stage(forged, store)
            self.assertFalse(store.exists())

    def test_tampered_staged_record_and_unknown_file_fail_closed(self):
        with tempfile.TemporaryDirectory() as work:
            store = Path(work).resolve() / 'staging'
            first = intake.stage(synthetic(), store)
            file = store / first['receipt']['staged_filename']
            raw = file.read_bytes(); bad = json.loads(raw)
            bad['document']['decision']['rationale'] = 'changed after receipt'
            file.write_bytes(canonical(bad))
            with self.assertRaisesRegex(ValueError, 'staged record differs'):
                intake.load_staged(store)
            with self.assertRaises(ValueError):
                intake.stage(synthetic('inconclusive'), store)
            self.assertEqual(len(list(store.iterdir())), 1)
            file.write_bytes(raw)
            (store / 'unknown.json').write_text('{}')
            with self.assertRaisesRegex(ValueError, 'unexpected staging entry'):
                intake.load_staged(store)

    def test_exclusive_create_and_repository_path_denial(self):
        with tempfile.TemporaryDirectory() as work:
            store = Path(work).resolve()
            intake.write_once(store, 'file', b'first')
            with self.assertRaises(FileExistsError):
                intake.write_once(store, 'file', b'second')
            self.assertEqual((store/'file').read_bytes(), b'first')
            with self.assertRaisesRegex(ValueError, 'outside the Library'):
                intake.staging_path(ROOT/'private-reviews')
            (store/'alias').symlink_to(store, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'symlinks'):
                intake.staging_path(store/'alias')

    def test_self_referential_staging_symlink_fails_without_traceback_or_writes(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve(); loop = root/'loop'; source = root/'packet.json'
            loop.symlink_to(loop, target_is_directory=True)
            source.write_bytes(canonical(synthetic()))
            script = ROOT/'scripts/stage_exp020_review.py'
            before = {p.name for p in root.iterdir()}
            original = source.read_bytes()
            for command in (('status',), ('stage', str(source))):
                result = subprocess.run([sys.executable, str(script), *command, '--staging-dir', str(loop)],
                                        cwd=ROOT, capture_output=True, timeout=3)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, b'')
                self.assertNotIn(b'Traceback', result.stderr)
                self.assertIn(b'symlinks', result.stderr)
                self.assertEqual({p.name for p in root.iterdir()}, before)
                self.assertEqual(source.read_bytes(), original)
                self.assertTrue(loop.is_symlink())

    def test_cli_completed_packet_and_status_never_modify_canonical(self):
        before = (ROOT / 'registry/verification-records.json').read_bytes()
        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve(); store = root/'staging'; source = root/'packet.json'
            source.write_bytes(canonical(synthetic()))
            script = ROOT/'scripts/stage_exp020_review.py'
            args = ['--staging-dir', str(store)]
            result = json.loads(subprocess.check_output([sys.executable, str(script), 'stage', str(source), *args], cwd=ROOT))
            self.assertEqual(result['receipt']['action'], 'received')
            status = json.loads(subprocess.check_output([sys.executable, str(script), 'status', *args], cwd=ROOT))
            self.assertEqual(status['received_submission_count'], 1)
            self.assertEqual(status['canonical_verification_records'], 0)
            self.assertIsNone(status.get('receipt'))
        self.assertEqual((ROOT/'registry/verification-records.json').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()

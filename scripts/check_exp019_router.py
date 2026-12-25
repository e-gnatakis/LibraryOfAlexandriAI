#!/usr/bin/env python3
"""Connect actual local AXIOM replay envelopes to pinned Library EXP019 evidence."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

from jsonschema import Draft202012Validator, ValidationError
from inspect_evidence import ROOT, HANDOFF, PINS, checked, read_local, read_json, require

AXIOM_COMMIT = 'ea9a58cff56d5130671f39d5b104ec7cc1a06cb8'
AXIOM_TREE = '22360dd0599ed56020762cbacbcba16c03b78905'
FILES = {'reference': 'reference.json', 'candidate': 'candidate.json', 'statement': 'statement.txt',
         'expected_keys': 'expected-keys.json', 'record': 'replay/record.json', 'report': 'replay/report.json'}


def digest(raw):
    return sha256(raw).hexdigest()


def validate_link(envelope, schema, pins, target, report, record, inspected, mode):
    """Strict schema plus independent artifact/claim/graph cross-binding."""
    Draft202012Validator(schema).validate(envelope)
    require(envelope['format'] == 'AXIOM-LOCAL-CHECK/0.1' and envelope['method'] == 'replay-exact'
            and envelope['status'] == 'CONSISTENT', 'wrong router method/status')
    require(envelope['claim_outcome'] is None and all(envelope[k] is False for k in
            ('proofs_executed', 'truth_established', 'producer_authenticated', 'canonical_promotion_authorized')),
            'unsafe router claim flags')
    require(envelope['provenance']['inputs'] == [{'role': k, 'sha256': v} for k, v in pins.items()], 'router provenance mismatch')
    result = envelope['result']
    claim = 'claim-exp019-' + mode
    require(result['record_id'] == record['record_id'] and result['claim_id'] == claim
            and result['recorded_status'] == target['status'] and result['expected_keys_sha256'] == target['expected_keys_sha256']
            and all(result[k] is True for k in ('consistent', 'comparison_recomputed', 'expected_keyset_checked',
                                                 'external_report_digest_checked', 'source_commit_field_checked'))
            and all(result[k] is False for k in ('proofs_executed', 'truth_established', 'producer_authenticated')),
            'router record or claim binding mismatch')
    require(all(report[a] == target[b] for a, b in [('expected_count', 'expected'), ('matched', 'matched'),
                  ('mismatched', 'mismatched'), ('first_difference', 'first_difference'), ('status', 'status')]), 'report counters differ from pinned handoff')
    require(inspected['matching_records'] == 1 and len(inspected['records']) == 1, 'expected one experimental comparison')
    row = inspected['records'][0]
    require(row['claim_id'] == claim and row['recorded_status'] == target['status']
            and row['evidence']['comparison'] == target and row['canonical_promotion_authorized'] is False
            and inspected['canonical_promotion_authorized'] is False, 'Library inspection differs from pinned handoff')
    require(all(claim in (edge['relation']['subject'], edge['relation']['object']) for edge in row['recorded_relations'])
            and bool(row['recorded_relations']), 'missing or unrelated recorded evidence links')
    return {'claim_id': claim, 'recorded_status': result['recorded_status'], 'router_status': envelope['status'],
            'expected': target['expected'], 'matched': target['matched'], 'mismatched': target['mismatched'],
            'record_id': result['record_id'], 'record_sha256': pins['record'], 'report_sha256': pins['report'],
            'expected_keys_sha256': pins['expected_keys'], 'historical_observed_record_bytes_match': pins['record'] == target['observed_record_sha256'],
            'source_relations': row['recorded_relations'], 'canonical_verification_records': inspected['canonical_verification_records'],
            'canonical_promotion_authorized': False, 'proofs_executed': False, 'truth_established': False, 'producer_authenticated': False}


def run(axiom_source, replay_dir):
    axiom_source, replay_dir = axiom_source.resolve(), replay_dir.resolve()
    def git(*args):
        return subprocess.check_output(['git', '-C', str(axiom_source), *args], text=True, timeout=30).strip()
    require(git('rev-parse', 'HEAD') == AXIOM_COMMIT and git('rev-parse', 'HEAD^{tree}') == AXIOM_TREE
            and not git('status', '--porcelain'), 'expected clean pinned merged AXIOM checkout')
    schema = read_json(read_local(axiom_source, 'src/axiom/schemas/local-check-0.1.schema.json'))
    index = read_json(checked(ROOT, HANDOFF, PINS[HANDOFF]))
    env = dict(os.environ, PYTHONPATH=str(axiom_source / 'src'), PYTHONDONTWRITEBYTECODE='1')
    comparisons = {}
    for mode, target in index['comparisons'].items():
        folder = replay_dir / mode
        pins = {k: (digest(read_local(folder, path)) if k == 'record' else target['report_sha256'] if k == 'report'
                    else index['projected_artifact_sha256'][f'{mode}/{path}']) for k, path in FILES.items()}
        raw = {k: checked(folder, path, pins[k]) for k, path in FILES.items()}
        report, record = read_json(raw['report']), read_json(raw['record'])
        args = [str(folder / FILES['reference']), str(folder / FILES['candidate']), '--statement', str(folder / FILES['statement']),
                '--expected-keys', str(folder / FILES['expected_keys']), '--record', str(folder / FILES['record']),
                '--report', str(folder / FILES['report']), '--claim-kind', 'library_entity', '--claim-id', 'claim-exp019-' + mode,
                '--expected-count', str(target['expected']), '--source-commit', index['producer']['commit'],
                '--report-sha256', target['report_sha256'], '--expect-status', target['status']]
        output = subprocess.check_output([sys.executable, '-m', 'axiom.local_check', 'replay-exact', *args],
                                         cwd=axiom_source, env=env, timeout=60)
        library = subprocess.check_output([sys.executable, str(ROOT / 'scripts/inspect_evidence.py'), '--claim', 'claim-exp019-' + mode, '--json'],
                                          cwd=ROOT, timeout=60, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        comparisons[mode] = validate_link(read_json(output), schema, pins, target, report, record, read_json(library), mode)
        comparisons[mode]['router_stdout_sha256'] = digest(output)
        for k, path in FILES.items():
            checked(folder, path, pins[k])
    return {'format': 'LIBRARY-EXP019-ROUTER-INSPECTION/0.1', 'scope': 'local experimental evidence linkage; no scientific adjudication or canonical admission',
            'axiom_router_commit': AXIOM_COMMIT, 'library_handoff_sha256': PINS[HANDOFF], 'comparisons': comparisons,
            'canonical_promotion_authorized': False, 'truth_established': False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--axiom-source', type=Path, required=True)
    parser.add_argument('--replay-dir', type=Path, required=True, help='existing EXP019 bound-key wrapper output directory')
    args = parser.parse_args(argv)
    try:
        print(json.dumps(run(args.axiom_source, args.replay_dir), indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, ValidationError, subprocess.SubprocessError) as exc:
        parser.exit(1, f'EXP019 router link failed: {exc}\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())

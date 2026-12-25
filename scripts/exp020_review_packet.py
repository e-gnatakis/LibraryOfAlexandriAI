#!/usr/bin/env python3
"""Export and validate unsigned reviewer decisions on exact EXP020 candidate scope."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, ValidationError
from inspect_evidence import ROOT, PINS, LEDGER, inspect, read_local, read_json, require

FORMAT = 'LIBRARY-SCOPED-REVIEW-PACKET/0.1'
SCHEMA = ROOT / 'registry/scoped-review-packet.schema.json'
PENDING = 'pending_human_or_external_independent_scoped_claim_review'


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def template(row):
    require(row['experiment'] == 'EXP-020' and row['review_status'] == PENDING, 'not a pending scoped claim candidate')
    c = row['evidence']['candidate']
    packet = {k: c[k] for k in ('candidate_claim_id', 'theorem', 'proposed_exact_scope', 'local_claim_proposal',
              'recorded_status', 'scope_exclusion', 'statement_sha256', 'solution_sha256', 'configuration_sha256',
              'record_id', 'record_sha256', 'adapter_sha256', 'source_run', 'artifact_id', 'zip_sha256',
              'original_zip_challenge_path', 'original_zip_dependency_report_path', 'original_lean_axioms_report',
              'remaining_obligations')}
    packet['ledger_sha256'] = PINS[LEDGER]
    packet['limitations'] = row['limitations']
    packet['source_refs'] = {'scoped_ledger': LEDGER, 'archive_manifest': row['evidence']['manifest'],
                             **row['evidence']['local_files'], 'original_workflow': c['source_run']}
    return {'format': FORMAT, 'packet': packet, 'packet_sha256': hashlib.sha256(canonical(packet)).hexdigest(),
            'decision': {'reviewer_designation': None, 'reviewer_kind': None, 'disposition': 'pending',
                         'rationale': '', 'cited_source_refs': [], 'limitations_acknowledged': False},
            'reviewer_authenticated': False, 'scientific_truth_established': False, 'canonical_promotion_authorized': False}


def candidate(candidate_id):
    rows, _, _ = inspect()
    require(any(r['id'] == candidate_id and r['review_status'] == PENDING for r in rows), 'unknown pending EXP020 candidate')
    return template(next(r for r in rows if r['id'] == candidate_id))


def validate(document):
    schema = read_json(SCHEMA.read_bytes())
    Draft202012Validator(schema).validate(document)
    expected = candidate(document['packet']['candidate_claim_id'])
    # Never trust a submitted digest, even if the altered packet self-hashes.
    require(canonical(document['packet']) == canonical(expected['packet']) and
            document['packet_sha256'] == expected['packet_sha256'], 'packet differs from pinned candidate scope')
    decision = document['decision']
    require(set(decision['cited_source_refs']) <= set(expected['packet']['source_refs']), 'unknown cited source reference')
    if decision['disposition'] != 'pending':
        require(bool(decision['reviewer_designation'].strip()) and bool(decision['rationale'].strip()), 'reviewer designation and rationale must not be blank')
    return {'format': FORMAT, 'candidate_claim_id': expected['packet']['candidate_claim_id'],
            'packet_sha256': expected['packet_sha256'], 'packet_matches_pinned_scope': True,
            'submitted_disposition': decision['disposition'], 'reviewer_designation_self_reported': decision['reviewer_designation'],
            'submission_state': 'pending_template' if decision['disposition'] == 'pending' else 'unsigned_self_reported_decision',
            'reviewer_authenticated': False, 'independent_review_established': False,
            'scientific_truth_established': False, 'canonical_promotion_authorized': False,
            'remaining_obligations': expected['packet']['remaining_obligations']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    export = sub.add_parser('export', help='emit pending candidate-specific decision template')
    export.add_argument('candidate_id')
    check = sub.add_parser('validate', help='check an unsigned report against exact pinned evidence scope')
    check.add_argument('file', type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == 'export':
            result = candidate(args.candidate_id)
        else:
            path = args.file.absolute()
            result = validate(read_json(read_local(path.parent, path.name)))
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, ValidationError, RecursionError) as exc:
        parser.exit(1, f'Review packet validation failed: {exc}\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())

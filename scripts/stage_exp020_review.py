#!/usr/bin/env python3
"""Opt-in local receipt of completed, unsigned EXP020 reviewer packets."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

from jsonschema import ValidationError
from exp020_review_packet import canonical, validate, PENDING
from inspect_evidence import ROOT, inspect, read_local, read_json, require

FORMAT = 'LIBRARY-STAGED-UNSIGNED-REVIEW/0.1'
NAME = re.compile(r'[a-f0-9]{64}\.json')


def stage_record(document):
    report = validate(document)
    require(report['submission_state'] == 'unsigned_self_reported_decision', 'pending template is not a completed decision')
    return {'format': FORMAT, 'submission_sha256': hashlib.sha256(canonical(document)).hexdigest(),
            'candidate_claim_id': report['candidate_claim_id'], 'packet_sha256': report['packet_sha256'],
            'submission_state': 'unsigned_self_reported_decision', 'document': document,
            'reviewer_authenticated': False, 'independent_review_established': False,
            'scientific_truth_established': False, 'canonical_promotion_authorized': False}


def staging_path(path):
    path = path.absolute()
    require(not path.is_symlink(), 'staging directory must not traverse symlinks or parent aliases')
    try:
        resolved = path.resolve()
    except RuntimeError as exc:
        # Older pathlib versions raise RuntimeError for a symlink loop.
        raise ValueError('staging directory must not traverse symlinks or parent aliases') from exc
    require(resolved == path, 'staging directory must not traverse symlinks or parent aliases')
    require(not path.is_relative_to(ROOT.resolve()) and not ROOT.resolve().is_relative_to(path),
            'choose a dedicated staging directory outside the Library repository')
    require(not any((p / '.git').exists() for p in (path, *path.parents)), 'do not stage reviewer data inside a Git worktree')
    require(not path.exists() or path.is_dir(), 'staging path must be a directory')
    return path


def load_staged(directory):
    """Revalidate all records; refuse unknown, malformed or misnamed entries."""
    records = []
    if not directory.exists():
        return records
    for path in sorted(directory.iterdir()):
        require(NAME.fullmatch(path.name), f'unexpected staging entry: {path.name}')
        raw = read_local(directory, path.name)
        submitted = read_json(raw)
        expected = stage_record(submitted['document'])
        require(path.name == expected['submission_sha256'] + '.json' and canonical(submitted) == canonical(expected),
                f'staged record differs from its document or filename: {path.name}')
        records.append(expected)
    return records


def write_once(directory, name, raw):
    """O_EXCL prohibits replacement; a crash/incomplete file fails later revalidation."""
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0)
    if os.open in os.supports_dir_fd and hasattr(os, 'O_NOFOLLOW') and hasattr(os, 'O_DIRECTORY'):
        parent = os.open(directory, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY)
        try:
            fd = os.open(name, flags, 0o600, dir_fd=parent)
        finally:
            os.close(parent)
    else:
        fd = os.open(directory / name, flags, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def summary(records):
    rows, canonical_count, _ = inspect()
    pending = [row for row in rows if row['review_status'] == PENDING]
    result = []
    for row in pending:
        responses = [r for r in records if r['candidate_claim_id'] == row['id']]
        dispositions = sorted({r['document']['decision']['disposition'] for r in responses})
        status = ('conflicting_unsigned_dispositions' if len(dispositions) > 1 else 'received_unsigned_decisions' if responses else 'pending_no_received_decision')
        result.append({'candidate_claim_id': row['id'], 'receipt_status': status, 'received_submission_count': len(responses),
                       'submitted_dispositions': dispositions, 'submission_sha256s': [r['submission_sha256'] for r in responses],
                       'remaining_obligations': row['obligations'], 'independent_review_established': False,
                       'canonical_promotion_authorized': False})
    return {'format': 'LIBRARY-LOCAL-REVIEW-INTAKE/0.1', 'scope': 'local unsigned submission receipt; not authenticated or adjudicated',
            'received_submission_count': len(records), 'canonical_verification_records': canonical_count,
            'reviewer_authenticated': False, 'independent_review_established': False,
            'scientific_truth_established': False, 'canonical_promotion_authorized': False, 'candidates': result}


def stage(document, directory):
    record = stage_record(document)
    directory = staging_path(directory)
    directory.mkdir(mode=0o700, exist_ok=True)
    records = load_staged(directory)
    name = record['submission_sha256'] + '.json'
    action = 'received'
    if any(r['submission_sha256'] == record['submission_sha256'] for r in records):
        action = 'duplicate_retained_original'
    else:
        try:
            write_once(directory, name, canonical(record) + b'\n')
        except FileExistsError:
            action = 'duplicate_retained_original'
    updated = load_staged(directory)
    require(any(r['submission_sha256'] == record['submission_sha256'] and canonical(r) == canonical(record) for r in updated),
            'submission was not preserved exactly')
    report = summary(updated)
    report['receipt'] = {'action': action, 'candidate_claim_id': record['candidate_claim_id'],
                         'submission_sha256': record['submission_sha256'], 'staged_filename': name}
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    receive = sub.add_parser('stage', help='explicitly preserve a completed unsigned packet locally')
    receive.add_argument('packet_file', type=Path)
    receive.add_argument('--staging-dir', required=True, type=Path)
    view = sub.add_parser('status', help='read-only validated candidate receipt summary')
    view.add_argument('--staging-dir', required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == 'stage':
            path = args.packet_file.absolute()
            report = stage(read_json(read_local(path.parent, path.name)), args.staging_dir)
        else:
            report = summary(load_staged(staging_path(args.staging_dir)))
        print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, ValidationError, RecursionError) as exc:
        parser.exit(1, f'Local review intake failed: {exc}\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())

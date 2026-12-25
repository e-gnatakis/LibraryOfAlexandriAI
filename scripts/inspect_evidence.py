#!/usr/bin/env python3
"""Read-only inspection of the pinned experimental evidence, not canonical admission."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
import stat
from pathlib import Path
import sys

from search_registry import related_records, searchable_text

ROOT = Path(__file__).resolve().parents[1]
HANDOFF = 'experiments/exp019-replay/bound-key-handoff.json'
LEDGER = 'experiments/exp020-lean/review/scoped-claim-review.json'
ARCHIVE = 'experiments/exp019-replay/audit.json'
PINS = {HANDOFF: 'fb746af710494beecc8504c5020b032d11c30bb83ed63d0b67e7639f1f2d6640',
        LEDGER: '61a9bafb9abae014b9435b76acb532c64aabadf9de513983521e5c9b146901dd'}
MANIFESTS = {'50598855042': '0cc638bc64a23686d44248cfcf4dcf86a7b958666194905d7e9fc22080efb594',
             '50606046735': '553ed4638135653843a5296f7ddd395bbdd8820c87d38a2c3d6c6e214a0191a0',
             '50685170744': '42d659946611c6282f19262ab99daf7576731b11089366dfb3b21a1aeeb8ea61'}
BROAD = 'claim-alphatensor-4x4-f2-rank47'
MAX_FILE_BYTES = 16 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate JSON member')
    return result


def read_json(raw):
    value = json.loads(raw, object_pairs_hook=unique)
    json.dumps(value, allow_nan=False)
    return value


def read_local(root, path):
    """Reject non-regular input and read at most MAX_FILE_BYTES from one descriptor."""
    rel = Path(path)
    require(rel.parts and not rel.is_absolute() and '..' not in rel.parts, 'unsafe evidence path')
    root = root.resolve()
    file = root / rel
    require(file.resolve() == file.absolute(), f'symlinked evidence: {path}')
    initial = file.lstat()
    require(stat.S_ISREG(initial.st_mode), f'not a regular evidence file: {path}')
    flags = os.O_RDONLY | getattr(os, 'O_BINARY', 0) | getattr(os, 'O_NONBLOCK', 0) | getattr(os, 'O_NOFOLLOW', 0)
    if os.open in os.supports_dir_fd and hasattr(os, 'O_NOFOLLOW') and hasattr(os, 'O_DIRECTORY'):
        # POSIX: walk from the trusted root by descriptor, refusing a symlink
        # at every hop. O_NONBLOCK prevents a swapped FIFO from hanging open.
        dirflags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        parent = os.open(root, dirflags)
        try:
            for part in rel.parts[:-1]:
                child = os.open(part, dirflags, dir_fd=parent)
                os.close(parent)
                parent = child
            fd = os.open(rel.parts[-1], flags, dir_fd=parent)
        finally:
            os.close(parent)
    else:
        # Platforms without descriptor-relative open: require the resolved path
        # and initial regular-file identity to match the opened descriptor.
        fd = os.open(file, flags)
    with os.fdopen(fd, 'rb') as stream:
        opened = os.fstat(stream.fileno())
        require(stat.S_ISREG(opened.st_mode), f'not a regular evidence file: {path}')
        require((initial.st_dev, initial.st_ino) == (opened.st_dev, opened.st_ino), f'evidence file changed during open: {path}')
        require(opened.st_size <= MAX_FILE_BYTES, f'evidence file exceeds size limit: {path}')
        raw = stream.read(MAX_FILE_BYTES + 1)
        require(len(raw) <= MAX_FILE_BYTES, f'evidence file exceeds size limit: {path}')
        return raw


def checked(root, path, digest):
    raw = read_local(root, path)
    require(sha256(raw).hexdigest() == digest, f'evidence pin mismatch: {path}')
    return raw


def inspect(root=ROOT):
    """Validate displayed source bytes, then build only a derived read-only view."""
    root = root.resolve()
    handoff, ledger = [read_json(checked(root, file, PINS[file])) for file in (HANDOFF, LEDGER)]
    for path, digest in handoff['source_file_sha256'].items():
        checked(root, path, digest)
    archive = read_json(checked(root, ARCHIVE, handoff['source_file_sha256'][ARCHIVE]))
    regs = {name: read_json(read_local(root, f'registry/{name}.json'))[name]
            for name in ('repositories', 'entities', 'relations', 'discoveries')}
    canonical = read_json(read_local(root, 'registry/verification-records.json'))['verification_records']
    canonical_ids = {row['record_id'] for row in canonical}
    rows = []
    for mode, comparison in handoff['comparisons'].items():
        historic = archive['checks'][mode]
        report_bytes = json.dumps(historic['report'], sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        require(sha256(report_bytes).hexdigest() == comparison['report_sha256'], 'prior report digest mismatch')
        require(all(historic['report'][k] == comparison[k] for k in ('matched', 'mismatched', 'status')), 'comparison mismatch')
        claim = 'claim-exp019-' + mode
        require(historic['record']['claim']['reference']['value'] == claim, 'comparison claim mismatch')
        rows.append(dict(id=claim, experiment='EXP-019', recorded_status=comparison['status'],
                         review_status='experimental_comparison_pending_review',
                         claim_id=claim, claim_relation='recorded comparison target; not canonical CVR',
                         scope=('Equality of 18,400 recorded detector Q-map digest strings' if mode == 'qmaps'
                                else 'Exact binary64 equality of 27,600 recorded zero-lag correlations'),
                         evidence={'handoff': HANDOFF, 'historical_report': ARCHIVE, 'comparison': comparison,
                                   'historical_record': historic['record'], 'source': handoff['source'],
                                   'source_file_sha256': handoff['source_file_sha256'],
                                   'observed_CVR_bytes_available_here': False},
                         limitations=handoff['limitations'],
                         obligations=['Independent scientific and numerical review remains outstanding.',
                                      'Reviewed exact statement/design/report binding and separate canonical admission decision required.'],
                         recorded_relations=related_records(regs, claim),
                         canonical_promotion_authorized=False))
    for candidate in ledger['candidates']:
        run = candidate['source_run'].rsplit('/', 1)[-1]
        folder = candidate['original_zip_dependency_report_path'].split('/')[0]
        base = f'experiments/exp020-lean/evidence/{run}'
        manifest_path = base + '/manifest.json'
        manifest = read_json(checked(root, manifest_path, MANIFESTS[run]))
        require(manifest['original_zip_sha256'] == candidate['zip_sha256'], 'original ZIP pin mismatch')
        paths = {name: f'{folder}/{name}' for name in ('record.json', 'adapter.json', 'proof-axioms.txt')}
        local = {name: checked(root, base + '/' + rel, manifest['member_sha256'][rel]) for name, rel in paths.items()}
        require(sha256(local['record.json']).hexdigest() == candidate['record_sha256'] and
                sha256(local['adapter.json']).hexdigest() == candidate['adapter_sha256'], 'candidate artifact mismatch')
        record = read_json(local['record.json'])
        require(record['record_id'] == candidate['record_id'] and record['verification']['status'] == candidate['recorded_status'], 'candidate CVR mismatch')
        rows.append(dict(id=candidate['candidate_claim_id'], experiment='EXP-020',
                         recorded_status=candidate['recorded_status'], review_status=candidate['review_disposition'],
                         claim_id=candidate['candidate_claim_id'], claim_relation='proposed distinct claim, not admitted',
                         topic_navigation_id=BROAD, scope=candidate['proposed_exact_scope'],
                         evidence={'ledger': LEDGER, 'manifest': manifest_path,
                                   'local_files': {name: base + '/' + rel for name, rel in paths.items()},
                                   'candidate': candidate, 'historical_record': record,
                                   'original_zip_available_here': False},
                         limitations=[candidate['scope_exclusion'], *ledger['limitations']],
                         obligations=candidate['remaining_obligations'],
                         recorded_relations=[], canonical_promotion_authorized=False))
    base = 'experiments/exp020-lean/evidence/50598855042'
    manifest_path = base + '/manifest.json'
    manifest = read_json(checked(root, manifest_path, MANIFESTS['50598855042']))
    control_paths = ['control/record.json', 'control/adapter.json', 'control/proof-axioms.txt']
    raw = {name: checked(root, base + '/' + name, manifest['member_sha256'][name]) for name in control_paths}
    control = read_json(raw[control_paths[0]])
    require(control['verification']['status'] == 'REJECTED', 'negative control disposition mismatch')
    rows.append(dict(id='exp020-negative-control', experiment='EXP-020', recorded_status='REJECTED',
                     review_status='negative_control_only', claim_id=None, topic_navigation_id=BROAD,
                     claim_relation='deliberately modified control, not contradictory evidence against original',
                     scope=ledger['control_disposition'],
                     evidence={'manifest': manifest_path, 'local_files': [base + '/' + name for name in control_paths],
                               'historical_record': control}, limitations=ledger['limitations'],
                     obligations=['Exclude from positive candidate admission.'], recorded_relations=[],
                     canonical_promotion_authorized=False))
    # Admission is never inferred from verdicts. If a staged record later appears
    # in the canonical registry, require a new reviewed view, not stale labels.
    exposed_ids = {row['evidence'].get('historical_record', {}).get('record_id') for row in rows}
    exposed_ids.update(c['observed_record_id'] for c in handoff['comparisons'].values())
    require(not (exposed_ids & canonical_ids), 'canonical status changed; review inspection view')
    return rows, len(canonical), regs


def select(rows, regs, query='', claim=None, status=None, experiment=None):
    aliases = {node['discovery_id']: node['id'] for node in regs['entities'] if node.get('discovery_id')}
    claim = aliases.get(claim, claim)
    if claim is not None:
        require(any(claim in (r['id'], r['claim_id'], r.get('topic_navigation_id')) for r in rows), 'no staged evidence for this claim or ID')
    return [r for r in rows if (not claim or claim in (r['id'], r['claim_id'], r.get('topic_navigation_id')))
            and (not status or r['recorded_status'] == status)
            and (not experiment or r['experiment'] == experiment)
            and (not query or any(query.casefold() in value.casefold() for _, value in searchable_text(r)))]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query', nargs='?', default='', help='search evidence text, IDs, report digest or theorem')
    parser.add_argument('--claim', help='exact claim/discovery ID or staged record ID')
    parser.add_argument('--status', choices=['ACCEPTED', 'REJECTED'], help='recorded comparator verdict only')
    parser.add_argument('--experiment', choices=['EXP-019', 'EXP-020'])
    parser.add_argument('--json', action='store_true', help='full machine-readable report')
    args = parser.parse_args(argv)
    try:
        rows, canonical, regs = inspect()
        found = select(rows, regs, args.query, args.claim, args.status, args.experiment)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f'Evidence inspection failed: {exc}\n')
    summary = {'canonical_verification_records': canonical, 'staged_records': len(rows),
               'recorded_status_counts': dict(Counter(r['recorded_status'] for r in rows)),
               'matching_records': len(found), 'scope': 'pinned evidence inspection; no fresh proof/replay or scientific adjudication',
               'canonical_promotion_authorized': False, 'records': found}
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(f"{canonical} canonical CVRs | {len(rows)} staged experimental records | {len(found)} matches")
        print(summary['scope'])
        for row in found:
            print(f"\n{row['id']}  [{row['recorded_status']} | {row['review_status']}]\n  {row['scope']}\n  {row['claim_relation']}")
            if row.get('topic_navigation_id'):
                print(f"  Topic navigation (not a binding): {row['topic_navigation_id']}")
            for path in ('handoff', 'historical_report', 'ledger', 'manifest'):
                if path in row['evidence']:
                    print(f"  {path}: {row['evidence'][path]}")
            for edge in row['recorded_relations']:
                relation = edge['relation']
                print(f"  Graph: {relation['subject']} --{relation['predicate']}--> {relation['object']}")
                for source in relation['source_urls']:
                    print('    Source:', source)
            proof = row['evidence'].get('candidate')
            if proof:
                print(f"  Theorem: {proof['theorem']}\n  Source: {proof['source_run']}\n  Report SHA-256: {proof['adapter_sha256']}")
            comparison = row['evidence'].get('comparison')
            if comparison:
                print(f"  {comparison['matched']}/{comparison['expected']} matched; {comparison['mismatched']} mismatched\n  Report SHA-256: {comparison['report_sha256']}")
            for obligation in row['obligations']:
                print('  Pending:', obligation)
            for limit in row['limitations']:
                print('  Limit:', limit)
    return 0


if __name__ == '__main__':
    sys.exit(main())

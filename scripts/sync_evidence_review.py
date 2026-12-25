#!/usr/bin/env python3
"""Derive a small static Evidence Review view from the pinned evidence inspector."""
import argparse
import json
from inspect_evidence import ROOT, PINS, inspect, read_local, read_json
from exp020_review_packet import template

OUTPUT = ROOT / 'web/evidence-review.json'


def snapshot():
    rows, canonical, registry = inspect()
    entities = {e['id']: e for e in registry['entities']}
    records = []
    for row in rows:
        evidence = row['evidence']
        candidate = evidence.get('candidate')
        comparison = evidence.get('comparison')
        record = evidence['historical_record']
        links = []
        for field in ('handoff', 'historical_report', 'ledger', 'manifest'):
            if field in evidence:
                links.append({'label': field.replace('_', ' ').capitalize(), 'href': '../' + evidence[field]})
        local_paths = evidence.get('local_files', {})
        for path in (local_paths.values() if isinstance(local_paths, dict) else local_paths):
            links.append({'label': path.rsplit('/', 1)[-1], 'href': '../' + path})
        if comparison:
            title = entities[row['claim_id']]['title']
            counts = {k: comparison[k] for k in ('expected', 'matched', 'mismatched')}
            report_digest = comparison['report_sha256']
            record_id = comparison['observed_record_id']
            for run in ('baseline_run', 'independent_run'):
                links.append({'label': run.replace('_', ' ').capitalize(), 'href': evidence['source']['library_repository'] + '/actions/runs/' + evidence['source'][run]})
            digest_note = 'Recorded bound-key replay report digest; its observed CVR bytes are not bundled in the Library.'
        else:
            manifest = read_json(read_local(ROOT, evidence['manifest']))
            title = candidate['local_claim_proposal'] if candidate else 'Intentional negative control (altered theorem)'
            counts = None
            report_digest = record['verification']['report']['sha256']
            record_id = record['record_id']
            links.append({'label': 'Original workflow run', 'href': manifest['run']})
            digest_note = 'Digest of the archived Lean comparator report (adapter.json); original ZIP is not bundled.'
        records.append(dict(id=row['id'], title=title, experiment=row['experiment'], recorded_status=row['recorded_status'],
                            review_status=row['review_status'], claim_id=row['claim_id'], scope=row['scope'], counts=counts,
                            claim_relation=row['claim_relation'], topic_navigation_id=row.get('topic_navigation_id'),
                            theorem=candidate['theorem'] if candidate else None,
                            report_sha256=report_digest, record_id=record_id, digest_note=digest_note,
                            obligations=row['obligations'], limitations=row['limitations'], sources=links,
                            graph_links=[{'subject': edge['relation']['subject'], 'predicate': edge['relation']['predicate'],
                                          'object': edge['relation']['object'], 'sources': edge['relation']['source_urls']}
                                         for edge in row['recorded_relations']], canonical_promotion_authorized=False))
        if candidate:
            records[-1]['review_packet'] = template(row)
    return {'format': 'LIBRARY-EVIDENCE-REVIEW/0.1', 'scope': 'Pinned experimental evidence inspection, not proof replay or adjudication',
            'source_pins': PINS, 'canonical_verification_records': canonical,
            'canonical_promotion_authorized': False, 'records': records}


def rendered():
    return (json.dumps(snapshot(), ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail if generated snapshot is stale')
    args = parser.parse_args()
    raw = rendered()
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_bytes() != raw:
            parser.exit(1, 'Evidence review snapshot is stale; run python scripts/sync_evidence_review.py\n')
    else:
        OUTPUT.write_bytes(raw)
    print('Evidence review snapshot matches pinned inspector data.')


if __name__ == '__main__':
    main()

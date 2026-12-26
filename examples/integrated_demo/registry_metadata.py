#!/usr/bin/env python3
"""One current-version AXIOM–Library–NOEMA metadata consistency handoff."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
from demo import ROOT, load_codec
from inspect_evidence import checked, read_local, read_json, require
from validate_registry import check_canonical_admission, verification_record_errors
from jsonschema import ValidationError

LIBRARY_COMMIT = '16a06c384ba00ed540a53e887404e52b17d42f11'
AXIOM_COMMIT = 'e7c28670a71136b3a86d9448c7e7154790060cda'
AXIOM_TREE = 'b9ecd1eadfe93ce6568b280aa6cce7d9f0bf02c1'
NOEMA_COMMIT = '5396667dfac21fa31629523bf61d1c6bb1dee374'
NOEMA_TREE = '1e01cfdf2937aa139c7256f6863dc192a943ebb4'
SOURCE_PINS = {'registry/discoveries.json': 'dcea35b68dcff11d671cf8a19a6af664eff7660f311dcb4116abfb07b0943515',
               'registry/entities.json': 'f3eed5d353e0fb81f17e8dadbd6a4b6e72ed46a3be11d8deaffe16327574ad3d',
               'registry/verification-record.schema.json': '2f85bb8e9fa5c19d5e32d321fdbfcf9490c0d943179a864d7da857a5d0dba705',
               'registry/verification-records.json': 'c6fb299ba3b5878911cf6e6bea01a9425db286b48a47547e8467c4a979383f0a'}
CLAIM = 'library-registry-metadata-discovery-links-16a06c3'
STATEMENT = b'For this pinned Library metadata snapshot, every discovery ID has exactly one typed claim entity with the same discovery_id, and no entity discovery_id falls outside the discovery list. This is metadata consistency only.'


def source_bytes(path, pin):
    """Read the exact immutable input, not a mutable live registry."""
    return checked(ROOT, 'examples/integrated_demo/frozen-registry/' + Path(path).name, pin)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(raw):
    return sha256(raw).hexdigest()


def project(discoveries, entities):
    """Independent design from discoveries; counts from claim entities only."""
    keys = sorted(d['id'] for d in discoveries)
    require(keys and all(isinstance(k, str) and k.strip() for k in keys) and len(keys) == len(set(keys)), 'invalid independent discovery keys')
    links = [e for e in entities if 'discovery_id' in e]
    require(all(e['type'] == 'claim' and e['discovery_id'] in keys for e in links), 'unexpected/non-claim discovery reference')
    require(len({e['id'] for e in links}) == len(links), 'duplicate claim entity ID')
    counts = Counter(e['discovery_id'] for e in links)
    left = {key: b'1'.hex() for key in keys}
    right = {key: str(counts[key]).encode('ascii').hex() for key in keys}
    mismatch = [key for key in keys if left[key] != right[key]]
    report = {'format': 'AXIOM-EXACT-PAIRS/0.1', 'expected_count': len(keys),
              'matched': len(keys)-len(mismatch), 'mismatched': len(mismatch), 'first_difference': mismatch[0] if mismatch else None,
              'projection_sha256': {'reference': digest(canonical(left)), 'candidate': digest(canonical(right))},
              'status': 'REJECTED' if mismatch else 'ACCEPTED'}
    artifacts = {'reference.json': canonical({'format': 'AXIOM-KEYED-BYTES/0.1', 'rows': [{'key': k, 'hex': v} for k,v in left.items()]}),
                 'candidate.json': canonical({'format': 'AXIOM-KEYED-BYTES/0.1', 'rows': [{'key': k, 'hex': v} for k,v in right.items()]}),
                 'expected-keys.json': canonical({'format': 'AXIOM-EXPECTED-KEYS/0.1', 'keys': keys}), 'statement.txt': STATEMENT}
    return artifacts, report


def write(path, raw):
    with path.open('xb') as f:
        f.write(raw)


def run(axiom, noema, output):
    axiom, noema, output = axiom.resolve(), noema.resolve(), output.resolve()
    require(not any(output.is_relative_to(r) for r in (ROOT, axiom, noema)) and not output.exists(), 'choose new output outside all repositories')
    def git(*args):
        return subprocess.check_output(['git', '-C', str(axiom), *args], text=True, timeout=30).strip()
    require(git('rev-parse', 'HEAD') == AXIOM_COMMIT and git('rev-parse', 'HEAD^{tree}') == AXIOM_TREE and not git('status', '--porcelain'), 'expected clean pinned current AXIOM checkout')
    codec = load_codec(noema, commit=NOEMA_COMMIT, tree=NOEMA_TREE)
    source = {p: read_json(source_bytes(p, h)) for p,h in SOURCE_PINS.items()}
    entities = source['registry/entities.json']['entities']; discoveries = source['registry/discoveries.json']['discoveries']
    artifacts, expected = project(discoveries, entities)
    canonical_registry = source['registry/verification-records.json']; require(not canonical_registry['verification_records'], 'expected unchanged empty canonical snapshot')
    output.mkdir()
    for path, raw in artifacts.items(): write(output/path, raw)
    expected_report = canonical(expected); write(output/'independent-expected-report.json', expected_report)
    env = dict(os.environ, PYTHONPATH=str(axiom/'src'), PYTHONDONTWRITEBYTECODE='1')
    common = ['reference.json', 'candidate.json', '--statement', 'statement.txt', '--claim-id', CLAIM, '--claim-kind', 'axiom_claim',
              '--expected-count', str(expected['expected_count']), '--expected-keys', 'expected-keys.json', '--source-commit', AXIOM_COMMIT]
    def call(module, command, extra):
        return subprocess.check_output([sys.executable, '-m', module, command, *common, *extra], cwd=output, env=env, timeout=60)
    call('axiom.exact_cli', 'run', ['--output-dir', 'replay'])
    report = checked(output, 'replay/report.json', digest(expected_report)); require(report == expected_report, 'report differs from independent projection')
    raw_record = read_local(output, 'replay/record.json'); record = read_json(raw_record)
    pins = dict(reference=digest(artifacts['reference.json']), candidate=digest(artifacts['candidate.json']), statement=digest(STATEMENT),
                expected_keys=digest(artifacts['expected-keys.json']), record=digest(raw_record), report=digest(expected_report))
    # The fresh CVR is local producer output; the other five pins predate this execution.
    args = ['--record', 'replay/record.json', '--report', 'replay/report.json', '--report-sha256', pins['report'], '--expect-status', expected['status']]
    saved = call('axiom.local_check', 'replay-exact', args); write(output/'saved-envelope.json', saved)
    replay = call('axiom.local_check', 'replay-exact', args + ['--compare-envelope', 'saved-envelope.json'] + [v for k,h in pins.items() for v in ('--pin', k+'='+h)])
    require(saved == replay, 'saved envelope diverged from actual pinned recomputation')
    for role, filename in {'reference':'reference.json','candidate':'candidate.json','statement':'statement.txt','expected_keys':'expected-keys.json','record':'replay/record.json','report':'replay/report.json'}.items():
        checked(output, filename, pins[role])
    for path, pin in SOURCE_PINS.items():
        source_bytes(path, pin)
    envelope = read_json(replay); require(envelope['status'] == 'CONSISTENT' and envelope['result']['recorded_status'] == expected['status'] and envelope['result']['claim_id'] == CLAIM and envelope['result']['record_id'] == record['record_id'] and envelope['result']['expected_keys_sha256'] == pins['expected_keys'] and {x['role']:x['sha256'] for x in envelope['provenance']['inputs']} == pins, 'envelope identity mismatch')
    require(envelope['claim_outcome'] is None and all(envelope[k] is False for k in ('proofs_executed','truth_established','producer_authenticated','canonical_promotion_authorized')), 'unsafe authority')
    doc = {**canonical_registry, 'verification_records': [record]}
    schema = source['registry/verification-record.schema.json']
    require(not verification_record_errors(doc, schema, entities), 'portable Library CVR validation failed')
    require(bool(verification_record_errors(doc, schema, entities, require_library_claim=True)), 'metadata CVR unexpectedly resolved as canonical claim')
    try: check_canonical_admission(record, {})
    except ValueError: pass
    else: raise ValueError('canonical backend gate unexpectedly accepted metadata CVR')
    session = codec.Session('registry-metadata', ('reader','inspector'))
    q = dict(context=session.context,message='m1',act='q1',speaker='reader',recipient='inspector',op='request',target='Pinned Library discovery-to-claim metadata links',constraints=['Exact cardinality comparison', 'No scientific proof or canonical admission'])
    r = dict(context=session.context,message='m2',act='r1',speaker='inspector',recipient='reader',op='reply',reply_to='q1',status='complete',counts=[dict(label='one-to-one metadata links',passed=expected['matched'],total=expected['expected_count'])],artifacts=[dict(role='metadata exact report',algorithm='sha256',digest=pins['report']),dict(role='saved envelope',algorithm='sha256',digest=digest(saved))],sources=[f'https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/{LIBRARY_COMMIT}',f'https://github.com/e-gnatakis/AXIOM/commit/{AXIOM_COMMIT}'],limitations=['Registry metadata only, not a scientific claim or proof.', 'Saved envelope matches independent pinned local replay; producer identity not authenticated.', 'Canonical admission denied.'],blockers=[])
    frames = [codec.encode(m,session) for m in (q,r)]; decoded = codec.validate_exchange(codec.Session.from_hello(session.hello()),frames); require(decoded == [q,r], 'NOEMA metadata handoff mismatch')
    wire = '\n'.join([session.hello(),*frames]).encode(); require([codec.encode(m,session) for m in decoded] == frames, 'noncanonical NOEMA roundtrip')
    result = {'format':'LIBRARY-REGISTRY-METADATA-HANDOFF/0.1','scope':'one pinned metadata snapshot only, not scientific evidence', 'library_source_commit':LIBRARY_COMMIT,'source_pins':SOURCE_PINS,'axiom_commit':AXIOM_COMMIT,'noema_commit':NOEMA_COMMIT,'comparison':expected,'input_pins':pins,'record_id':record['record_id'],'saved_envelope_sha256':digest(saved),'saved_replay_matches':True,'portable_cvr_schema_valid':True,'canonical_admission_denied':True,'canonical_verification_records':0,'canonical_promotion_authorized':False,'truth_established':False,'producer_authenticated':False,'proofs_executed':False,'noema_roundtrip_equal':True,'wire_sha256':digest(wire),'wire_bytes':len(wire),'hello':session.hello(),'frames':frames}
    write(output/'library-attribution.json', canonical(result)+b'\n'); return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('axiom-source','noema-source','output-dir'):p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    try: print(json.dumps(run(a.axiom_source,a.noema_source,a.output_dir),indent=2))
    except (OSError,ValueError,TypeError,KeyError,ValidationError,subprocess.SubprocessError) as exc:p.exit(2,f'Metadata handoff failed: {exc}\n')


if __name__=='__main__':main()

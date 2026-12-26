"""Actual current pinned AXIOM/NOEMA integration acceptance and tamper test."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from registry_metadata import AXIOM_COMMIT, CLAIM, ROOT, SOURCE_PINS, run, project, source_bytes, read_json, canonical


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--axiom-source', type=Path, required=True)
    p.add_argument('--noema-source', type=Path, required=True)
    a = p.parse_args()
    canonical_before = (ROOT/'registry/verification-records.json').read_bytes()
    with tempfile.TemporaryDirectory() as work:
        output = Path(work)/'handoff'
        result = run(a.axiom_source,a.noema_source,output)
        assert (result['comparison']['matched'], result['comparison']['mismatched']) == (7,0)
        assert result['saved_replay_matches'] and result['portable_cvr_schema_valid'] and result['noema_roundtrip_equal']
        assert result['canonical_admission_denied'] and result['canonical_verification_records'] == 0
        assert not result['truth_established'] and not result['canonical_promotion_authorized']
        saved = json.loads((output/'saved-envelope.json').read_bytes()); saved['result']['recorded_status'] = 'REJECTED'
        (output/'tampered-envelope.json').write_text(json.dumps(saved))
        pins = result['input_pins']; env = dict(os.environ,PYTHONPATH=str(a.axiom_source.resolve()/'src'),PYTHONDONTWRITEBYTECODE='1')
        command = [sys.executable,'-m','axiom.local_check','replay-exact','reference.json','candidate.json','--statement','statement.txt',
                   '--claim-kind','axiom_claim','--claim-id',CLAIM,'--source-commit',AXIOM_COMMIT,'--expected-count','7',
                   '--expected-keys','expected-keys.json','--record','replay/record.json','--report','replay/report.json',
                   '--report-sha256',pins['report'],'--expect-status','ACCEPTED','--compare-envelope','tampered-envelope.json',
                   *[v for k,h in pins.items() for v in ('--pin',k+'='+h)]]
        bad=subprocess.run(command,cwd=output,env=env,capture_output=True,timeout=60)
        assert bad.returncode==2 and not bad.stdout and b'differs from independently recomputed result' in bad.stderr, bad.stderr
        print('PASS actual current handoff + tampered saved envelope rejected')
        # Synthetic removal from the independently pinned public metadata only.
        discoveries=read_json(source_bytes('registry/discoveries.json',SOURCE_PINS['registry/discoveries.json']))['discoveries']
        entities=read_json(source_bytes('registry/entities.json',SOURCE_PINS['registry/entities.json']))['entities']
        removed=next(e for e in entities if 'discovery_id' in e)
        artifacts, expected=project(discoveries,[e for e in entities if e is not removed])
        negative=Path(work)/'missing-link';negative.mkdir()
        for path,raw in artifacts.items():(negative/path).write_bytes(raw)
        argv=[sys.executable,'-m','axiom.exact_cli','run','reference.json','candidate.json','--statement','statement.txt',
              '--claim-kind','axiom_claim','--claim-id','synthetic-missing-link-test','--source-commit',AXIOM_COMMIT,
              '--expected-count','7','--expected-keys','expected-keys.json','--output-dir','replay']
        actual=subprocess.run(argv,cwd=negative,env=env,capture_output=True,timeout=60)
        assert actual.returncode==0, actual.stderr
        assert (negative/'replay/report.json').read_bytes()==canonical(expected)
        assert (expected['matched'],expected['mismatched'],expected['status'])==(6,1,'REJECTED')
        print('PASS actual AXIOM missing-link negative control 6/7; original source unchanged')
    assert (ROOT/'registry/verification-records.json').read_bytes() == canonical_before


if __name__=='__main__':main()

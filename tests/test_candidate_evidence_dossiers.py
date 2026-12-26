import json,sys,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import candidate_evidence_dossiers as d
import candidate_intake as intake
import candidate_overlay as old

class CandidateEvidenceDossierTest(unittest.TestCase):
    def test_exact_frozen_associations_and_recomputed_reports(self):
        frozen=json.loads((ROOT/d.MANIFEST).read_bytes());doc=d.snapshot();self.assertEqual(intake.digest(intake.encode(doc)),'910e8a8d96cd6340d0c255dafe3d1c74963b161d8a9b75a9dfca86075702423c')
        self.assertEqual(len(doc['dossiers']),3)
        for p,row in zip(frozen['profiles'],doc['dossiers'],strict=True):
            c=row['candidate'];a=row['scoped_arithmetic'];self.assertEqual(c['candidate']['id'],p['candidate_id']);self.assertEqual(c['calculation']['state'],'NOT_PERFORMED');self.assertEqual(c['review_status'],'UNREVIEWED');self.assertEqual(len(c['obligations']),p['open_obligations']);self.assertEqual(a['outcome'],p['expected_outcome']);self.assertTrue(a['recomputed_local_report_matches'])
            self.assertEqual(a['report']['source_sha256'],c['candidate']['evidence'][0]['artifact_sha256']);self.assertEqual((ROOT/a['path']).read_bytes(),intake.encode(a['report']))
            self.assertFalse(a['report']['canonical_promotion_authorized']);self.assertFalse(c['canonical_promotion_authorized'])
        us=doc['dossiers'][2]['source_history'];self.assertEqual([x['report']['comparison_provenance']['case'] for x in us],['ACTUAL_RETRIEVAL_RECORDED','SYNTHETIC_TEST_ONLY','SYNTHETIC_TEST_ONLY']);self.assertEqual([x['report']['classification'] for x in us],['SAME_BYTES','REORDERED_IDENTICAL_ROWS','RECORDS_CHANGED'])
        self.assertFalse(doc['scientific_review_performed']);self.assertFalse(doc['canonical_promotion_authorized']);self.assertFalse(doc['source_authenticated']);self.assertFalse(doc['network_used'])
        self.assertEqual(intake.digest(intake.encode(old.query())),'976441c72adb517b15aef3af177bcff6a44dadc9f81ac9f844f162437f7fb314')
    def test_actual_cli_and_human_scope_distinctions(self):
        cmd=[sys.executable,'-B',str(ROOT/'scripts/candidate_evidence_dossiers.py')]
        proc=subprocess.run(cmd+['--json'],capture_output=True);self.assertEqual(proc.returncode,0,proc.stderr);self.assertEqual(proc.stdout,intake.encode(d.snapshot()))
        for profile in d.METHODS:
            proc=subprocess.run(cmd+['--profile',profile,'--json'],capture_output=True);self.assertEqual(proc.returncode,0,proc.stderr);self.assertEqual([x['profile'] for x in json.loads(proc.stdout)['dossiers']],[profile])
        proc=subprocess.run(cmd,capture_output=True);self.assertEqual(proc.returncode,0,proc.stderr);text=proc.stdout.decode();self.assertEqual(text.count('Generic intake calculation: NOT_PERFORMED'),3);self.assertEqual(text.count('Review status: UNREVIEWED'),3);self.assertIn('ACTUAL_RETRIEVAL_RECORDED — SAME_BYTES',text);self.assertEqual(text.count('SYNTHETIC_TEST_ONLY'),2);self.assertIn('OPEN obligation:',text)
        proc=subprocess.run(cmd+['--profile','arbitrary'],capture_output=True);self.assertEqual(proc.returncode,2);self.assertFalse(proc.stdout)
    def test_repin_coordinated_candidate_queue_source_report_and_history(self):
        actual=d.checked
        frozen=json.loads((ROOT/d.MANIFEST).read_bytes())
        def attempt(replacements,manifest):
            raw=intake.encode(manifest);replacements={**replacements,d.MANIFEST:raw}
            def fake(root,path,pin):
                if path in replacements:
                    value=replacements[path];self.assertEqual(intake.digest(value),pin);return value
                return actual(root,path,pin)
            with patch.object(d,'PIN',intake.digest(raw)),patch.object(d,'checked',side_effect=fake),self.assertRaises(ValueError):d.snapshot()
        for name,value in [('claim','A different statement from the actual scoped calculation.'),('id','repinned-other-codata'),('scope','A broader measurement inference.')]:
            m=json.loads(json.dumps(frozen));profile=m['profiles'][0];base='examples/'+profile['profile']+'/'
            c=json.loads((ROOT/(base+'candidate.json')).read_bytes());c[name]=value;raw=intake.encode(c);q=intake.encode(intake.queue([raw]));profile['candidate_sha256']=intake.digest(raw);profile['queue_sha256']=intake.digest(q)
            with self.subTest(field=name):attempt({base+'candidate.json':raw,base+'candidate-queue.json':q},m)
        m=json.loads(json.dumps(frozen));profile=m['profiles'][1];base='examples/'+profile['profile']+'/'
        c=json.loads((ROOT/(base+'candidate.json')).read_bytes());c['evidence'][0]['artifact_sha256']='a'*64;raw=intake.encode(c);q=intake.encode(intake.queue([raw]));profile['candidate_sha256']=intake.digest(raw);profile['queue_sha256']=intake.digest(q)
        attempt({base+'candidate.json':raw,base+'candidate-queue.json':q},m)
        m=json.loads(json.dumps(frozen));profile=m['profiles'][2];base='examples/'+profile['profile']+'/'
        result=json.loads((ROOT/(base+'result.json')).read_bytes());result['source_sha256']='b'*64;raw=intake.encode(result);profile['report_sha256']=intake.digest(raw);attempt({base+'result.json':raw},m)
        m=json.loads(json.dumps(frozen));profile=m['profiles'][0];base='examples/'+profile['profile']+'/'
        bad=json.loads((ROOT/(base+'candidate-queue.json')).read_bytes());bad['rows'][0]['calculation']['state']='SCOPED_ARITHMETIC_MATCH';raw=intake.encode(bad);profile['queue_sha256']=intake.digest(raw);attempt({base+'candidate-queue.json':raw},m)
        m=json.loads(json.dumps(frozen));path='examples/usgs-comcat-drift/synthetic-drift-result.json';bad=json.loads((ROOT/path).read_bytes());bad['comparison_provenance']['case']='ACTUAL_RETRIEVAL_RECORDED';raw=intake.encode(bad);m['usgs_history_pins']['synthetic-drift']=intake.digest(raw);attempt({path:raw},m)
if __name__=='__main__':unittest.main()

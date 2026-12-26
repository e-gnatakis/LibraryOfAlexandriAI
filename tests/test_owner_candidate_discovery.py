import json,sys,tempfile,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import candidate_intake as intake
import candidate_overlay as fixed
import owner_candidate_discovery as owner

class OwnerDiscoveryTest(unittest.TestCase):
    def run_cli(self,script,*args):
        return subprocess.run([sys.executable,'-B',str(ROOT/'scripts'/script),*map(str,args)],capture_output=True)
    def prepare(self,root):
        gold_raw=(ROOT/'examples/owner-candidate-discovery/frozen-expectations.json').read_bytes()
        self.assertEqual(intake.digest(gold_raw),'1f92c2eeedc0471cca86ad47f81391dce2202c816204fac18956680887058802')
        gold=json.loads(gold_raw)
        c=json.loads((ROOT/'examples/candidate-intake/generic-pending.json').read_bytes())
        c.update(id=gold['candidate_id'],title='Owner demonstration: proposed bill depth comparison',claim=gold['claim'],evidence_ids=[gold['evidence_id']]);c['evidence'][0]['id']=gold['evidence_id']
        original=root/'candidate.json';original.write_bytes(intake.encode(c));q=root/'queue'
        proc=self.run_cli('candidate_intake.py','submit',original,'--output-dir',q);self.assertEqual(proc.returncode,0,proc.stderr)
        queue=q/'queue.json';pin=json.loads(proc.stdout)['queue_sha256'];row=json.loads(queue.read_bytes())['rows'][0]
        cmd=['--root',root,'--candidate','candidate.json','--queue','queue/queue.json','--queue-sha256',pin]
        return gold,c,row,original,queue,pin,cmd
    def declarations(self,root,gold,row,original,queue,pin):
        d={'format':'LIBRARY-REVIEW-DECLARATION/0.1','candidate_id':gold['candidate_id'],'candidate_input_sha256':row['input_sha256'],'queue_sha256':pin,'previous_decision_sha256':None,
           'reviewer_declared':'Test fixture only; no real person or scientific approval','declaration_kind':gold['first_declaration_kind'],'disposition':gold['first_disposition'],'reason':'Synthetic test change request: provenance incomplete.',
           'obligations':[{'index':i,'text':x,'note':'Acknowledged, remains open.','references':[gold['evidence_id']]} for i,x in enumerate(row['obligations'])]}
        p1=root/'decl1.json';p1.write_bytes(intake.encode(d));h1=root/'history1';base=['--candidate',original,'--queue',queue,'--queue-sha256',pin,'--declaration',p1]
        p=self.run_cli('candidate_review.py','submit',*base,'--output-dir',h1);self.assertEqual(p.returncode,0,p.stderr);raw1=(h1/'history.json').read_bytes();first=json.loads(raw1)['decisions'][0]
        d.update(previous_decision_sha256=first['decision_sha256'],declaration_kind=gold['second_declaration_kind'],disposition=gold['second_disposition'],reason='Fixture declaration demonstrating deferred review; no actual reviewer identity.')
        p2=root/'decl2.json';p2.write_bytes(intake.encode(d));h2=root/'history2';p=self.run_cli('candidate_review.py','submit',*base,'--declaration',p2,'--prior-history',h1/'history.json','--prior-sha256',intake.digest(raw1),'--output-dir',h2);self.assertEqual(p.returncode,0,p.stderr)
        hist=h2/'history.json';hpin=json.loads(p.stdout)['history_sha256'];return hist,hpin,p1,p2
    def test_actual_submit_append_discover_owner_queue(self):
        with tempfile.TemporaryDirectory(prefix='private-candidate-demo-') as tmp:
            root=Path(tmp);gold,c,row,original,queue,pin,cmd=self.prepare(root)
            before=self.run_cli('owner_candidate_discovery.py',*cmd,'--json');self.assertEqual(before.returncode,0,before.stderr);b=json.loads(before.stdout);self.assertEqual(b['rows'][0]['history'],[])
            hist,hpin,p1,p2=self.declarations(root,gold,row,original,queue,pin)
            full=cmd+['--declaration',p1.name,'--declaration',p2.name,'--history','history2/history.json','--history-sha256',hpin]
            result=self.run_cli('owner_candidate_discovery.py',*full,'--query',gold['query'],'--json');self.assertEqual(result.returncode,0,result.stderr);d=json.loads(result.stdout);r=d['rows'][0]
            self.assertEqual(r['matched_fields'],gold['matched_fields']);self.assertEqual(r['review_status'],gold['review_status']);self.assertEqual(r['calculation']['state'],gold['intake_calculation']);self.assertEqual(len(r['obligations']),gold['open_obligations']);self.assertEqual(r['candidate']['id'],gold['candidate_id'])
            self.assertEqual([(x['declaration']['declaration_kind'],x['declaration']['disposition']) for x in r['history']],[(gold['first_declaration_kind'],gold['first_disposition']),(gold['second_declaration_kind'],gold['second_disposition'])]);self.assertTrue(all(not x['scientific_review_performed'] and not x['reviewer_authenticated'] for x in r['history']))
            self.assertFalse(d['canonical_promotion_authorized']);self.assertFalse(d['scientific_review_performed']);self.assertEqual(d['queue_sha256'],pin);self.assertEqual(d['history_sha256'],hpin)
            self.assertNotIn(tmp,result.stdout.decode());self.assertNotIn('history2/history.json',result.stdout.decode())
            human=self.run_cli('owner_candidate_discovery.py',*full,'--id',gold['candidate_id']);self.assertEqual(human.returncode,0,human.stderr);self.assertIn(b'Synthetic test declaration, not actual scientific review: CHANGES_REQUESTED',human.stdout);self.assertIn(b'Unauthenticated local declaration, not scientific review: DEFERRED',human.stdout);self.assertEqual(human.stdout.count(b'OPEN obligation:'),9)
            self.assertEqual(intake.digest(intake.encode(fixed.query())),gold['old_fixed_export_sha256']);self.assertEqual(intake.digest((ROOT/'web/candidate-overlay.json').read_bytes()),gold['old_fixed_export_sha256'])
    def test_repinned_history_queue_invalid_paths_and_controls(self):
        with tempfile.TemporaryDirectory(prefix='private-candidate-demo-') as tmp:
            root=Path(tmp);gold,c,row,original,queue,pin,cmd=self.prepare(root);hist,hpin,p1,p2=self.declarations(root,gold,row,original,queue,pin)
            def check(args):
                p=self.run_cli('owner_candidate_discovery.py',*args,'--json');self.assertEqual(p.returncode,2,(args,p.stderr));self.assertFalse(p.stdout);self.assertNotIn(tmp,p.stderr.decode())
            bad=json.loads(queue.read_bytes());bad['rows'][0]['review_status']='VERIFIED';p=root/'badqueue.json';p.write_bytes(intake.encode(bad));check(cmd[:-3]+['--queue',p.name,'--queue-sha256',intake.digest(p.read_bytes())])
            bad=json.loads(hist.read_bytes());bad['decisions'][0]['declaration']['disposition']='DEFERRED';p=root/'bad-history.json';p.write_bytes(intake.encode(bad));check(cmd+['--declaration',p1.name,'--declaration',p2.name,'--history',p.name,'--history-sha256',intake.digest(p.read_bytes())])
            check(cmd+['--declaration',p2.name,'--declaration',p1.name,'--history','history2/history.json','--history-sha256',hpin]);check(cmd+['--history','history2/history.json','--history-sha256',hpin]);check(cmd+['--declaration',p1.name]);check(cmd+['--query','\u202e']);check(cmd+['--id','unknown']);check(cmd+['--candidate','candidate.json']);check(cmd+['--candidate','../candidate.json']);check(cmd+['--candidate',str(original)]);check(cmd+['--candidate','https://example.com/record.json'])
            alias=root/'alias.json';alias.symlink_to(original);check(cmd+['--candidate',alias.name])
            # Cross-namespace collisions and unsafe text cannot become admitted by repinning a fabricated queue.
            for field,value in [('id','ev-noaa-annual'),('id','local-scoped-arithmetic'),('id',gold['candidate_id']+'\n'),('title','\x1b[31mVERIFIED')]:
                altered={**c,field:value};p=root/'altered.json';p.write_bytes(intake.encode(altered));fake=json.loads(queue.read_bytes());fake['rows'][0]['candidate']=altered;fake['rows'][0]['input_sha256']=intake.digest(p.read_bytes());fq=root/'altered-queue.json';fq.write_bytes(intake.encode(fake));check(['--root',root,'--candidate',p.name,'--queue',fq.name,'--queue-sha256',intake.digest(fq.read_bytes())])
            duplicate={**c,'id':'owner-demo-other','claim':'Distinct proposal.'};p=root/'duplicate-evidence.json';p.write_bytes(intake.encode(duplicate));check(cmd+['--candidate',p.name])
    def test_bounded_deep_json_and_redacted_argument_diagnostics(self):
        with tempfile.TemporaryDirectory(prefix='private-deep-json-') as tmp:
            root=Path(tmp);gold,c,row,original,queue,pin,cmd=self.prepare(root)
            hist,hpin,p1,p2=self.declarations(root,gold,row,original,queue,pin)
            deep=root/'deep.json';deep.write_bytes(b'['*10000+b'0'+b']'*10000)
            self.assertLess(len(deep.read_bytes()),65536)
            digest=intake.digest(deep.read_bytes())
            good_history=['--declaration',p1.name,'--declaration',p2.name,'--history','history2/history.json','--history-sha256',hpin]
            for args in (
                ['--root',root,'--candidate',deep.name,'--queue','queue/queue.json','--queue-sha256',pin],
                cmd[:-3]+['--queue',deep.name,'--queue-sha256',digest],
                cmd+['--declaration',deep.name,'--history','history2/history.json','--history-sha256',hpin],
                cmd+['--declaration',p1.name,'--declaration',p2.name,'--history',deep.name,'--history-sha256',digest],
                cmd+good_history+['--unknown',str(root/'private.json')],
            ):
                proc=self.run_cli('owner_candidate_discovery.py',*args,'--json')
                self.assertEqual(proc.returncode,2,proc.stderr);self.assertFalse(proc.stdout)
                self.assertNotIn(b'Traceback',proc.stderr);self.assertNotIn(tmp.encode(),proc.stderr)
                self.assertNotIn(b'private.json',proc.stderr)
            # Quoted and escaped brackets do not count as JSON structure.
            owner.bound_json_depth(json.dumps({'text':'['*10000+'\\"'+']'*10000}).encode())
            with self.assertRaises(ValueError):owner.bound_json_depth(b'['*65+b'0'+b']'*65)
if __name__=='__main__':unittest.main()

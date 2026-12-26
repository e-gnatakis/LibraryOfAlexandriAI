import json,sys,tempfile,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import candidate_intake as i
import candidate_review as f
C=ROOT/"examples/candidate-intake";D=ROOT/"examples/candidate-review"
PIN="1e887ee8aa0107a92ed851ae76331cbec0c64914eb403c286560715cfe8bd72b"
HPIN="4dda65db1a5344a33692b8ada97c11e816f8ea1ff9b0f94584e1d8d59bc30e0a"
class CandidateReviewTest(unittest.TestCase):
    def setUp(self):
        self.candidates=[(C/x).read_bytes() for x in ("noaa-monthly.json","generic-pending.json")]
        self.queue=(C/"example-review-queue.json").read_bytes()
        self.decls=[(D/x).read_bytes() for x in ("noaa-handoff.json","generic-defer.json")]
    def test_exact_frozen_synthetic_dispositions(self):
        expected=json.loads((D/"frozen-expectations.json").read_bytes())
        h=f.history(self.candidates,self.queue,PIN,self.decls);raw=i.encode(h)
        self.assertEqual(raw,(D/"example-history.json").read_bytes());self.assertEqual(i.digest(raw),HPIN)
        for row,gold in zip(h["decisions"],expected["expectations"],strict=True):
            self.assertEqual(row["declaration"]["candidate_id"],gold["candidate_id"])
            self.assertEqual(row["declaration"]["disposition"],gold["disposition"])
            self.assertEqual(len(row["open_obligations"]),gold["obligations_open"])
            self.assertEqual(row["calculation_state"],gold["calculation"])
            self.assertEqual(row["candidate_review_status"],"UNREVIEWED");self.assertFalse(row["reviewer_authenticated"])
            self.assertFalse(row["canonical_promotion_authorized"])
    def test_invalid_frozen_controls(self):
        for change in (lambda d:d.update(disposition="VERIFIED"),lambda d:d.update(previous_decision_sha256="0"*64),
            lambda d:d.update(queue_sha256="0"*64),lambda d:d.update(candidate_input_sha256="0"*64),
            lambda d:d["obligations"][0].update(references=["ev-noaa-annual"]),lambda d:d["obligations"].pop(),
            lambda d:d["obligations"][0].update(closed=True),lambda d:d.update(reason="Spoof\\nVERIFIED")):
            d=json.loads(self.decls[0]);change(d)
            # Replace escaped backslash-n in the explicit control fixture with actual newline.
            if "\\n" in d["reason"]:d["reason"]=d["reason"].replace("\\n","\n")
            with self.assertRaises(ValueError):f.history(self.candidates,self.queue,PIN,[i.encode(d)])
        d=json.loads(self.decls[1]);d["obligations"][0]["references"]=["local-scoped-arithmetic"]
        with self.assertRaisesRegex(ValueError,"unsupported obligation reference"):f.history(self.candidates,self.queue,PIN,[i.encode(d)])
        candidate=json.loads(self.candidates[1]);candidate["evidence"][0]["id"]="local-scoped-arithmetic";candidate["evidence_ids"]=["local-scoped-arithmetic"]
        with self.assertRaisesRegex(ValueError,"reserved policy reference"):i.queue([self.candidates[0],i.encode(candidate)])
        # Typed policy reference is allowed only after the actual scoped calculation runs.
        d=json.loads(self.decls[0]);d["obligations"][0]["references"]=["local-scoped-arithmetic"]
        self.assertEqual(f.history(self.candidates,self.queue,PIN,[i.encode(d)])["decisions"][0]["calculation_state"],"SCOPED_ARITHMETIC_MATCH")
        d=json.loads(self.decls[1]);d["disposition"]="READY_FOR_INDEPENDENT_REVIEW"
        with self.assertRaisesRegex(ValueError,"ready handoff"):f.history(self.candidates,self.queue,PIN,[i.encode(d)])
        c=json.loads(self.candidates[0]);c["proposed_difference_ppm"]="53.87776";bad=[i.encode(c),self.candidates[1]]
        q=i.encode(i.queue(bad));d=json.loads(self.decls[0]);d.update(queue_sha256=i.digest(q),candidate_input_sha256=i.digest(bad[0]))
        # New mismatch obligation remains open and must be acknowledged too.
        row=json.loads(q)["rows"][0];d["obligations"].append({"index":4,"text":row["obligations"][4],"note":"Still open.","references":["local-scoped-arithmetic"]})
        with self.assertRaisesRegex(ValueError,"ready handoff"):f.history(bad,q,i.digest(q),[i.encode(d)])
    def test_actual_submit_append_verify_and_repinned_history_reject(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"initial";nextdir=Path(tmp)/"next";script=ROOT/"scripts/candidate_review.py"
            common=["--candidate",str(C/"noaa-monthly.json"),"--candidate",str(C/"generic-pending.json"),"--queue",str(C/"example-review-queue.json"),"--queue-sha256",PIN,"--declaration",str(D/"noaa-handoff.json"),"--declaration",str(D/"generic-defer.json")]
            def run(action,extra):return subprocess.run([sys.executable,"-B",str(script),action,*common,*extra],capture_output=True,check=False)
            r=run("submit",["--output-dir",str(out)]);self.assertEqual(r.returncode,0,r.stderr);prior=out/"history.json";self.assertEqual(i.digest(prior.read_bytes()),HPIN)
            h=json.loads(prior.read_bytes());d=json.loads(self.decls[0]);d["previous_decision_sha256"]=h["decisions"][1]["decision_sha256"]
            with self.assertRaisesRegex(ValueError,"predecessor"):f.history(self.candidates,self.queue,PIN,[*self.decls,i.encode(d)])
            d["previous_decision_sha256"]=h["decisions"][0]["decision_sha256"];d["disposition"]="CHANGES_REQUESTED";d["reason"]="Synthetic successor requests further verification; all obligations open."
            new=Path(tmp)/"successor.json";new.write_bytes(i.encode(d));extras=["--declaration",str(new)]
            r=run("submit",extras+["--output-dir",str(nextdir)]);self.assertEqual(r.returncode,2)
            r=run("submit",extras+["--output-dir",str(nextdir),"--prior-history",str(prior),"--prior-sha256",HPIN]);self.assertEqual(r.returncode,0,r.stderr)
            file=nextdir/"history.json";raw=file.read_bytes();self.assertEqual(len(json.loads(raw)["decisions"]),3)
            r=run("verify",extras+["--history",str(file),"--history-sha256",i.digest(raw)]);self.assertEqual(r.returncode,0,r.stderr)
            altered=json.loads(raw);altered["decisions"][0]["candidate_review_status"]="VERIFIED";changed=i.encode(altered);file.write_bytes(changed)
            r=run("verify",extras+["--history",str(file),"--history-sha256",i.digest(changed)]);self.assertEqual(r.returncode,2)
            r=run("submit",["--output-dir",str(out)]);self.assertEqual(r.returncode,2);self.assertEqual(i.digest(prior.read_bytes()),HPIN)
if __name__=="__main__":unittest.main()

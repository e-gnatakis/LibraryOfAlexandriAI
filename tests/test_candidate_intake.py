import json,sys,tempfile,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import candidate_intake as f
from jsonschema.exceptions import ValidationError
class IntakeTest(unittest.TestCase):
    def setUp(self):
        self.raw=(ROOT/f.BASE/"noaa-monthly.json").read_bytes()
        self.generic=(ROOT/f.BASE/"generic-pending.json").read_bytes()
    def test_exact_known_and_generic_unreviewed(self):
        q=f.queue([self.raw,self.generic]);a,b=q["rows"]
        archived=(ROOT/f.BASE/"example-review-queue.json").read_bytes()
        self.assertEqual(f.digest(archived),"1e887ee8aa0107a92ed851ae76331cbec0c64914eb403c286560715cfe8bd72b")
        self.assertEqual(f.encode(q),archived)
        self.assertEqual(a["calculation"]["state"],"SCOPED_ARITHMETIC_MATCH")
        self.assertEqual(a["calculation"]["sums_centippm"],[4141934,4788467])
        self.assertEqual(a["calculation"]["counts"],[120,120])
        self.assertEqual(a["calculation"]["actual_difference_ppm"],"53.87775")
        self.assertEqual(b["calculation"]["state"],"NOT_PERFORMED")
        self.assertTrue(any("Missing provenance" in x for x in b["obligations"]))
        self.assertTrue(any("Missing license_declared" in x for x in b["obligations"]))
        self.assertTrue(all(r["review_status"]=="UNREVIEWED" and not r["license_independently_verified"] for r in q["rows"]))
        self.assertFalse(q["canonical_promotion_authorized"])
    def test_off_by_and_scope_drift(self):
        d=json.loads(self.raw);d["proposed_difference_ppm"]="53.87776"
        q=f.queue([f.encode(d)]);self.assertEqual(q["rows"][0]["calculation"]["state"],"SCOPED_ARITHMETIC_MISMATCH")
        d["scope"]="global climate causal attribution"
        with self.assertRaisesRegex(ValueError,"frozen exact scope"):f.queue([f.encode(d)])
    def test_invalid_frozen_controls(self):
        data=f.source_impact.snapshot()
        for change in (lambda d:d.update(id=data["discoveries"][0]["id"]),
            lambda d:d.update(claim=data["discoveries"][0]["claim"]),lambda d:d.update(status="verified"),
            lambda d:d.update(canonical_promotion_authorized=True),lambda d:d.pop("provenance"),
            lambda d:d["evidence"][0].pop("license_declared"),lambda d:d.update(evidence_ids=["ev-nonexistent"]),
            lambda d:d["evidence"][0].update(url="file:///etc/passwd"),lambda d:d["evidence"][0].update(path="../private"),
            lambda d:d.update(command="echo injected")):
            d=json.loads(self.generic);change(d)
            with self.assertRaises((ValueError,ValidationError)):f.queue([f.encode(d)])
        with self.assertRaises(ValueError):f.queue([self.generic,self.generic])
    def test_global_candidate_and_evidence_namespace_and_exact_ids(self):
        def changed(id=None,evidence=None):
            d=json.loads(self.generic)
            if id is not None:d["id"]=id
            if evidence is not None:d["evidence"][0]["id"]=evidence;d["evidence_ids"]=[evidence]
            return f.encode(d)
        # Existing registry evidence, claim/entity and cross-kind candidate/evidence IDs.
        for raw in (changed(evidence="ev-noaa-annual"),changed(id="ev-noaa-annual"),
                    changed(evidence="claim-exp019-qmaps"),changed(id="local-scoped-arithmetic"),
                    changed(evidence="local-scoped-arithmetic"),changed(id="new-candidate\n"),
                    changed(evidence="ev-new-candidate\n"),changed(id="ev-proposed-flipper-source")):
            with self.assertRaises((ValueError,ValidationError)):f.queue([raw])
        # Two submissions with distinct candidate IDs/claims cannot share evidence identifiers.
        for id,evidence in (("second-candidate","ev-proposed-flipper-source"),
                            ("ev-proposed-flipper-source","ev-second-candidate"),
                            ("second-candidate","palmer-penguins-flipper-length-proposed-comparison")):
            d=json.loads(changed(id,evidence));d["claim"]="A distinct proposed candidate statement."
            with self.assertRaisesRegex(ValueError,"duplicate global"):f.queue([self.generic,f.encode(d)])
    def test_control_and_bidi_spoof_in_review_text_rejected(self):
        for field,text in (("title","Spoof\x1b[31mVERIFIED"),("scope","Scope\nReview status: VERIFIED"),
                           ("title","Title\tVERIFIED"),("title","Title\u0085VERIFIED"),
                           ("scope","Scope\u202eDEIFIREV"),("scope","Scope\u2028VERIFIED")):
            d=json.loads(self.generic);d[field]=text
            with self.assertRaises((ValueError,ValidationError)):f.queue([f.encode(d)])
        r=subprocess.run([sys.executable,"-B",str(ROOT/"scripts/candidate_intake.py"),"review",str(ROOT/f.BASE/"noaa-monthly.json")],capture_output=True,check=True,text=True)
        self.assertIn("Review status: UNREVIEWED",r.stdout)
        self.assertIn("Submitted title: Equal-weight monthly",r.stdout)
    def test_actual_submit_verify_and_repinned_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"queue";script=ROOT/"scripts/candidate_intake.py"
            args=[str(ROOT/f.BASE/"noaa-monthly.json"),str(ROOT/f.BASE/"generic-pending.json")]
            def run(action,extra):return subprocess.run([sys.executable,"-B",str(script),action,*args,*extra],capture_output=True,check=False)
            r=run("submit",["--output-dir",str(out)]);self.assertEqual(r.returncode,0,r.stderr)
            file=out/"queue.json";raw=file.read_bytes();pin=f.digest(raw)
            self.assertEqual(json.loads(r.stdout)["queue_sha256"],pin)
            r=run("verify",["--queue",str(file),"--queue-sha256",pin]);self.assertEqual(r.returncode,0,r.stderr)
            d=json.loads(raw);d["rows"][0]["review_status"]="VERIFIED";altered=f.encode(d);file.write_bytes(altered)
            r=run("verify",["--queue",str(file),"--queue-sha256",f.digest(altered)]);self.assertEqual(r.returncode,2)
            r=run("submit",["--output-dir",str(out)]);self.assertEqual(r.returncode,2);self.assertEqual(file.read_bytes(),altered)
            r=run("submit",["--output-dir",str(ROOT/"forbidden-queue")]);self.assertEqual(r.returncode,2)
if __name__=="__main__":unittest.main()

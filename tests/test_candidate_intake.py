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

"""Explicit pinned receipt 0.2 consumer; actual integration opts in to exact checkout."""
import copy
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_receipt_consumer as c

D=ROOT/"examples/formal-receipt-consumer"
LONGLEY=("c70d6ff889454fdde0ea57ed6dee1e8510d600c64f062376a3a01ca2f9af9cb2",
         "920fa3644cdf9120ce50d8c9471363e6772ca204f22d87aad5dff782467c76c1",
         "bfe6c54e83794a77acf4f26f4650879f550e3e686e0f6d64a009e1ea1154c649")
BLOCKED=("7ea7dde2eb68e430074dd7249dcbcb278b33e5dbbd1c8acea46195fdd89fbb1c",
         "748c51dd4503defbe6d151e4957e4fbd9de62840cc3484e1c4316a7c02b70dae",
         "cd5118cd0e05404928a73e2edf614bb77773e00c7835754df50905acb836d274")


def serialized(doc):
    return (json.dumps(doc,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


class ConsumerContractTests(unittest.TestCase):
    def test_native_result_contract_refuses_wrong_scope_and_counts(self):
        for name,pins,count in (("longley",LONGLEY,(3,0)),("blocked",BLOCKED,(5,3))):
            saved=json.loads((D/(name+"-consumer-result.json")).read_bytes())
            native=saved["native_verification"]
            self.assertEqual(c.checked_result(serialized(native),*pins)["counts"],dict(zip(("executed","not_run"),count)))
            self.assertEqual(sha256(serialized(native)).hexdigest(),saved["native_verification_sha256"])
            for key in c.FALSE_FLAGS:
                bad=copy.deepcopy(native); bad[key]=True
                with self.assertRaises(ValueError): c.checked_result(serialized(bad),*pins)
            for key,value in (("format","AXIOM-PLAN-RECEIPT-VERIFICATION/0.1"),("plan_sha256","0"*64),
                              ("plan_exit_code",1-native["plan_exit_code"]),("counts",{"executed":True,"not_run":0})):
                bad=copy.deepcopy(native);bad[key]=value
                with self.assertRaises(ValueError): c.checked_result(serialized(bad),*pins)

    def test_independent_raw_pin_gate_and_symlink(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"received.json";path.write_bytes(b"{}")
            pin=sha256(path.read_bytes()).hexdigest()
            self.assertEqual(c.pin_input(path,pin),path)
            with self.assertRaises(ValueError): c.pin_input(path,"0"*64)
            link=Path(td)/"alias.json";link.symlink_to(path)
            with self.assertRaises(ValueError): c.pin_input(link,pin)
            with self.assertRaises(ValueError): c.pin_input(path,pin,1)
            with patch.object(c,"check_backend",return_value=ROOT),patch.object(c.subprocess,"run") as process:
                with self.assertRaises(ValueError): c.verify(ROOT,ROOT,path,"0"*64,path,pin,path,pin)
                process.assert_not_called()


@unittest.skipUnless(os.environ.get("LIBRARY_FORMAL_RECEIPT_AXIOM"),"requires exact reviewed AXIOM checkout")
class ActualConsumerTests(unittest.TestCase):
    def setUp(self):
        self.axiom=Path(os.environ["LIBRARY_FORMAL_RECEIPT_AXIOM"]).resolve()
        self.root=self.axiom/"examples"
        self.longley=self.root/"longley-native-rounding"
        self.inputs=(self.longley/"receipt-plan-v07.json",LONGLEY[0],self.longley/"receipt-plan-report-v07.json",LONGLEY[1],
                     self.longley/"receipt-v02.json",LONGLEY[2])

    def test_actual_complete_and_blocked_exact_replay(self):
        for name,inputs in (("longley",self.inputs),
            ("blocked",(self.root/"formal-plans/blocked.json",BLOCKED[0],D/"blocked-plan-report.json",BLOCKED[1],
                         D/"blocked-receipt-v02.json",BLOCKED[2]))):
            actual=c.verify(self.axiom,self.root,*inputs)
            self.assertEqual(serialized(actual),(D/(name+"-consumer-result.json")).read_bytes())

    def test_actual_repinned_received_receipt_path_forgery_refused(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"forged-receipt.json"
            original=json.loads(self.inputs[4].read_bytes())
            original["steps"][0]["declared_artifacts"][0]["path"]="../not-an-authorized-path"
            raw=serialized(original);path.write_bytes(raw)
            with self.assertRaisesRegex(ValueError,"actual AXIOM formal receipt replay refused"):
                c.verify(self.axiom,self.root,*self.inputs[:4],path,sha256(raw).hexdigest())


if __name__=="__main__": unittest.main()

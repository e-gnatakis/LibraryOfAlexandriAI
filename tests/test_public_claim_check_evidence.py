import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import public_claim_check_evidence as chain

class ClaimCheckEvidenceTests(unittest.TestCase):
    def test_exact_public_checkout_preflight(self):
        """Use a real tiny local Git checkout; no external repository or execution."""
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            def git(*args):return subprocess.check_output(['git','-C',str(root),*args],stderr=subprocess.PIPE).decode().strip()
            git('init','-q'); p=root/'fixed.py';p.write_bytes(b'public fixture\n')
            git('add','fixed.py');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','fixture')
            spec=('fixture',git('rev-parse','HEAD'),git('rev-parse','HEAD^{tree}'),'fixed.py',chain.blob(p.read_bytes()))
            self.assertEqual(chain.verify_checkout(root,spec),root)
            for i,reason in ((1,'wrong commit'),(2,'wrong tree'),(4,'source blob mismatch')):
                bad=list(spec);bad[i]='0'*40
                with self.subTest(field=i), self.assertRaisesRegex(ValueError,reason):chain.verify_checkout(root,bad)
            p.write_bytes(b'changed\n')
            with self.assertRaisesRegex(ValueError,'dirty checkout'):chain.verify_checkout(root,spec)

    def test_all_checkout_failures_precede_project_code(self):
        for index in range(4):
            with self.subTest(index=index), patch.object(chain,'verify_checkout',side_effect=[Path('/unused')]*index+[ValueError('bad checkout')]), patch.object(chain,'get_module') as module, patch.object(chain,'run') as run:
                with self.assertRaisesRegex(ValueError,'bad checkout'):chain.execute(*([ROOT]*4))
                module.assert_not_called();run.assert_not_called()

    def test_invalid_packet_cannot_launch_receive_or_native_replay(self):
        v=Mock();v.AXIOM_HEAD='fixed'
        with patch.object(chain,'verify_checkout',side_effect=lambda p,s:p),patch.object(chain,'get_module',return_value=v),patch.object(chain,'run',return_value=subprocess.CompletedProcess([],0,b'bad packet',b'')) as run:
            with self.assertRaisesRegex(ValueError,'packet pin mismatch'):chain.execute(*([ROOT]*4))
            self.assertEqual(run.call_count,1);v.run_case.assert_not_called();v.resolve_pinned_stdout.assert_not_called()

    def test_explicit_config_required_and_no_positive_output_on_wrong_checkout(self):
        cli=[sys.executable,'-B',str(ROOT/'scripts/public_claim_check_evidence.py')]
        missing=subprocess.run(cli,capture_output=True)
        self.assertNotEqual(missing.returncode,0);self.assertEqual(missing.stdout,b'')
        with tempfile.TemporaryDirectory() as tmp:
            wrong=subprocess.run(cli+sum((["--"+r,tmp] for r,*_ in chain.CHECKOUTS),[]),capture_output=True)
            self.assertNotEqual(wrong.returncode,0);self.assertEqual(wrong.stdout,b'')

if __name__=='__main__':unittest.main()

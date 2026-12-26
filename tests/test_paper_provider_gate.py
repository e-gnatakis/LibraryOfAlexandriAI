"""Offline cross-run provider state and fail-closed controls."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import paper_inbox as p

Q={"doi":"10.1234/example-a"}
AR={"category":"math.LO","from":"2026-12-24T00:00:00Z","until":"2026-12-26T00:00:00Z"}


class ProviderGateTests(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.stamp="2026-12-26T00:00:00Z"
        self.clock=lambda:self.stamp

    def gate(self,create=False):
        return p.ProviderGate(self.root,allow_create=create,clock=self.clock)

    def test_long_retry_after_and_cross_provider_restart(self):
        self.assertEqual(p.retry_after("172800",self.stamp),172800)
        self.assertEqual(p.retry_after("Mon, 28 Dec 2026 00:00:00 GMT",self.stamp),172800)
        g=self.gate(True)
        with patch.object(p,"fetch",return_value=p.failed("crossref",Q,self.stamp,429,"RATE_LIMITED",172800)):
            g.call("crossref",Q)
        self.stamp="2026-12-27T23:59:59Z"
        g=self.gate()
        with patch.object(p,"fetch",return_value=p.failed("opencitations",Q,self.stamp,403,"HTTP_ERROR")) as fetch:
            self.assertEqual(g.call("crossref",Q)["outcome"],"PROVIDER_DEFERRED")
            self.assertEqual(g.call("opencitations",Q)["http_status"],403)
            fetch.assert_called_once_with("opencitations",Q)
        self.stamp="2026-12-28T00:00:00Z"
        with patch.object(p,"fetch") as fetch:
            self.assertEqual(self.gate().call("crossref",Q)["outcome"],"PROVIDER_DEFERRED")
            fetch.assert_not_called()
        self.stamp="2026-12-28T00:00:01Z"
        g=self.gate()
        with patch.object(p,"fetch",return_value=p.failed("crossref",Q,self.stamp,503,"HTTP_ERROR",120)) as fetch:
            self.assertEqual(g.call("crossref",Q)["http_status"],503)
            self.assertEqual(g.call("opencitations",Q)["outcome"],"PROVIDER_DEFERRED")
            fetch.assert_called_once_with("crossref",Q)
        self.stamp="2030-01-01T00:00:00Z"
        with patch.object(p,"fetch") as fetch:
            self.assertEqual(self.gate().call("opencitations",Q)["outcome"],"PROVIDER_DEFERRED")
            fetch.assert_not_called()

    def test_network_unknown_retry_and_interrupted_hold(self):
        g=self.gate(True)
        with patch.object(p,"fetch",return_value=p.failed("arxiv",AR,self.stamp,None,"NETWORK_UNAVAILABLE")):
            g.call("arxiv",AR)
        with patch.object(p,"fetch",return_value=p.failed("crossref",Q,self.stamp,429,"RATE_LIMITED")):
            g.call("crossref",Q)
        with patch.object(p,"fetch",side_effect=RuntimeError("crash")):
            with self.assertRaises(RuntimeError): g.call("opencitations",Q)
        self.stamp="2030-01-01T00:00:00Z"
        g=self.gate()
        with patch.object(p,"fetch") as fetch:
            for src,q in (("arxiv",AR),("crossref",Q),("opencitations",Q)):
                self.assertEqual(g.call(src,q)["outcome"],"PROVIDER_DEFERRED")
            fetch.assert_not_called()

    def test_invalid_missing_state_and_clock_rollback(self):
        with self.assertRaises(ValueError): self.gate()
        g=self.gate(True)
        self.stamp="2026-12-25T23:59:59Z"
        with self.assertRaises(ValueError): self.gate()
        self.stamp="2026-12-26T00:00:00Z"
        state=json.loads(g.path.read_text())
        state["providers"]["crossref"]={"reason":"BOGUS","until":None}
        g.path.write_text(json.dumps(state))
        with patch.object(p,"fetch") as fetch:
            with self.assertRaises(ValueError): self.gate()
            fetch.assert_not_called()

    def test_shared_run_guard_and_restart(self):
        with p.run_guard(self.root,provider_gate=True) as prior:
            self.assertFalse(prior)
            self.gate(True)
            with self.assertRaises(FileExistsError):
                with p.run_guard(self.root,provider_gate=True): pass
        with p.run_guard(self.root,provider_gate=True) as prior:
            self.assertTrue(prior)
            self.gate()
        (self.root/p.ProviderGate.NAME).unlink()
        with p.run_guard(self.root,provider_gate=True) as prior:
            self.assertTrue(prior)
            with self.assertRaises(ValueError): self.gate(not prior)

    def test_explicit_prior_cannot_initialize_new_rate_state(self):
        prior=self.root/"prior.json"
        raw=p.encoded(p.build([p.failed("arxiv",AR,self.stamp,None,"NETWORK_UNAVAILABLE")]))
        prior.write_bytes(raw)
        fresh=self.root/"new"; fresh.mkdir()
        args=["paper_inbox.py","live","--category",AR["category"],"--from",AR["from"],"--until",AR["until"],
              "--rate-state-dir",str(fresh),"--prior",str(prior),"--prior-sha256",p.digest(raw),"--output",str(self.root/"out.json")]
        with patch.object(sys,"argv",args),patch.object(p,"fetch") as fetch:
            with self.assertRaises(SystemExit) as ex: p.main()
            self.assertEqual(ex.exception.code,2); fetch.assert_not_called()
        self.assertFalse((fresh/p.ProviderGate.NAME).exists())

    @unittest.skipUnless(hasattr(os,"mkfifo"),"POSIX FIFO test")
    def test_nonregular_legacy_stamp_rejected(self):
        path=self.root/".paper-inbox-last-arxiv"
        os.mkfifo(path)
        with self.assertRaises(ValueError):
            with p.run_guard(self.root,provider_gate=True): self.fail("FIFO admitted")
        self.assertFalse((self.root/".paper-inbox-run.lock").exists())


if __name__=="__main__": unittest.main()

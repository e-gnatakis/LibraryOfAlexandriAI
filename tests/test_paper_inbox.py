"""Frozen synthetic discovery controls; no live network is used in CI."""
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import paper_inbox as p

FIXTURE=ROOT/"examples/paper-inbox/frozen-design-list-contract.json"
PIN="eacca2b38110badd3c9c3738bae589fcd505b0c270a1490039fe78b9fbd8df71"
STAMP="2026-12-26T00:00:00Z"


class PaperInboxTests(unittest.TestCase):
    def setUp(self):
        raw=FIXTURE.read_bytes(); self.assertEqual(p.digest(raw),PIN)
        self.d=p.decode(raw); self.gold=self.d["expected"]; self.q=self.d["window"]
        self.out=p.synthetic_fixture(self.d)

    def test_exact_frozen_output(self):
        o=self.out; g=self.gold
        self.assertEqual([x["id"] for x in o["papers"]],g["paper_ids"])
        self.assertEqual([[x["arxiv_id"],x["doi_id"]] for x in o["source_declared_doi_links"]],g["explicit_doi_pairs"])
        doi=next(x for x in o["papers"] if x["id"]=="doi:10.1234/example-a")
        self.assertEqual(sorted(x["source"] for x in doi["observations"]),g["doi_observation_sources"])
        self.assertEqual({x["source"]:x["metadata"]["citation_count"] for x in doi["observations"]},g["doi_citation_counts"])
        self.assertTrue("published" in doi["conflicting_metadata"])
        self.assertEqual(o["batches"][1]["reported_total"],g["crossref_total"])
        self.assertEqual(o["batches"][1]["returned"],g["crossref_returned"])
        self.assertEqual(o["batches"][1]["complete_within_reported_page"],g["crossref_complete"])
        self.assertEqual(o["papers"][-1]["observations"][0]["metadata"]["citation_count"],g["openalex_unknown_count"])
        for idx,key in [(0,"arxiv"),(2,"historical_openalex")]:
            self.assertEqual(o["batches"][idx]["reported_total"],g[key+"_total"])
            self.assertEqual(o["batches"][idx]["returned"],g[key+"_returned"])
            self.assertFalse(o["batches"][idx]["complete_within_reported_page"])
            self.assertIsNotNone(o["batches"][idx]["backlog"])
        self.assertTrue(all(x["status"]==g["all_papers_status"] and x["calculation_status"]=="NOT_PERFORMED" for x in o["papers"]))
        self.assertFalse(o["canonical_promotion_authorized"])
        self.assertFalse(o["watermark_advanced"])
        self.assertNotIn(g["never_retain"].encode(),p.encoded(o))

    def test_unsafe_and_malformed_sources(self):
        for raw in [b"<!DOCTYPE x [<!ENTITY z SYSTEM 'file:///etc/passwd'>]><feed/>",self.d["arxiv"].encode("utf-16"),b"<bad"]:
            with self.assertRaises((ValueError,UnicodeError,p.ET.ParseError)):
                p.ingest("arxiv",self.q,raw,STAMP,True)
        for raw in [b'{"message":',b'{"message":{},"message":{}}',b'['*10000+b']'*10000,b' '* (p.MAX_RESPONSE+1)]:
            with self.assertRaises((ValueError,KeyError)):
                p.ingest("crossref",{"doi":"10.1234/example-a"},raw,STAMP,True)

    def test_source_scope_mismatch(self):
        for raw in [self.d["arxiv"].replace("2612.00001v1","2612.00001",1),
                    self.d["arxiv"].replace("2026-12-24T01:00:00Z","2026-12-23T01:00:00Z",1),
                    self.d["arxiv"].replace("10.1234/EXAMPLE-A","https://evil.example/secret",1),
                    self.d["arxiv"].replace("Example A","Example\u001b A",1)]:
            with self.assertRaises((ValueError,p.ET.ParseError)):
                p.ingest("arxiv",self.q,raw.encode(),STAMP,True)
        with self.assertRaises(ValueError):
            p.ingest("crossref",{"doi":"10.1234/other"},p.encoded(self.d["crossref"]),STAMP,True)
        d=copy.deepcopy(self.d["openalex"]); d["results"]*=6
        with self.assertRaises(ValueError):
            p.ingest("openalex",dict(p.HISTORICAL_QUERY),p.encoded(d),STAMP,True)

    def test_rate_limit_and_http_redirect(self):
        from email.message import Message
        h=Message(); h["Retry-After"]="60"
        for code in (429,302):
            with patch.object(p.request.OpenerDirector,"open",side_effect=HTTPError("https://example.invalid",code,"test",h,None)) as op:
                b=p.fetch("arxiv",self.q)
            self.assertEqual(op.call_count,1)
            self.assertEqual(b["http_status"],code)
            self.assertEqual(b["retry_after_seconds"],60)
            self.assertFalse(b["watermark_advanced"])
            self.assertFalse(b["complete_within_reported_page"])
            self.assertEqual(b["observations"],[])
            result=p.build([b]); self.assertEqual(result["papers"],[])

    def test_prior_pin_and_reconstruction(self):
        raw=p.encoded(self.out)
        self.assertEqual(p.prior(raw,p.digest(raw)),self.out["batches"])
        with self.assertRaises(ValueError): p.prior(raw,"0"*64)
        for mutation in ("authority","row","query","extra","scope"):
            d=copy.deepcopy(self.out)
            if mutation=="authority": d["papers"][0]["status"]="REVIEWED"
            elif mutation=="row": d["batches"][1]["observations"][0]["id"]="doi:10.1234/other"
            elif mutation=="query": d["batches"][0]["endpoint"]="https://example.org/private"
            elif mutation=="extra": d["batches"][0]["observations"][0]["abstract"]="hidden"
            else: d["batches"][0]["watermark_advanced"]=True
            r=p.encoded(d)
            with self.assertRaises(ValueError): p.prior(r,p.digest(r))

    def test_exact_id_dedup_without_title_heuristic(self):
        self.assertEqual(p.doi("HTTPS://DOI.ORG/10.1234/EXAMPLE-A"),"10.1234/example-a")
        self.assertEqual(len([r for r in self.out["papers"] if any(o["metadata"]["title"]=="Shared title" for o in r["observations"])]),3)
        repeated=p.build([*self.out["batches"],*self.out["batches"]])
        self.assertEqual(repeated["papers"],self.out["papers"])
        self.assertEqual(repeated["source_declared_doi_links"],self.out["source_declared_doi_links"])

    def test_unknown_count_and_zero_differ(self):
        empty=p.ingest("opencitations",{"doi":"10.1234/example-a"},b"[]",STAMP,True)
        self.assertEqual(empty["observations"],[])
        self.assertEqual(self.out["batches"][-1]["observations"][0]["citation_count"],0)

    def test_no_arbitrary_fetch_or_payment(self):
        with patch.object(p.request.OpenerDirector,"open") as op:
            with self.assertRaises(ValueError): p.fetch("arxiv",{"category":"https://evil.example","from":self.q["from"],"until":self.q["until"]})
            op.assert_not_called()
        self.assertIsNone(p.NoRedirect().redirect_request(None,None,None,None,None,"https://evil.example"))
        self.assertNotIn("api_key",p.endpoint("openalex",dict(p.HISTORICAL_QUERY)))

    def test_corrected_field_binding(self):
        self.assertIn("primary_topic.field.id%3A31",p.endpoint("openalex",dict(p.HISTORICAL_QUERY)))
        d=copy.deepcopy(self.d["openalex"]); d["results"][0]["primary_topic"]["field"]["id"]="https://openalex.org/fields/17"
        with self.assertRaises(ValueError):
            p.ingest("openalex",dict(p.HISTORICAL_QUERY),p.encoded(d),STAMP,True)
        with self.assertRaises(ValueError):
            p.endpoint("openalex",{"field":"3100","from":p.HISTORY[0],"until":p.HISTORY[1]})

    def test_single_owner_local_run_guard(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            with p.run_guard(root):
                with self.assertRaises(FileExistsError):
                    with p.run_guard(root): self.fail("concurrent run admitted")
            with self.assertRaises(ValueError):
                with p.run_guard(root): self.fail("cooldown ignored")
            self.assertFalse((root/".paper-inbox-run.lock").exists())
            self.assertTrue((root/".paper-inbox-last-arxiv").exists())

    def test_live_stops_provider_after_rate_limit(self):
        fixture=self.out["batches"]
        second=copy.deepcopy(fixture[2]["observations"][1])
        second["id"]="doi:10.1234/second"; second["declared_doi"]="10.1234/second"
        current=copy.deepcopy(fixture[2]); current["observations"][1]=second
        ar=copy.deepcopy(fixture[0]); ar["synthetic"]=False
        current["synthetic"]=False
        seen=[]
        def fake(source,q):
            seen.append((source,q))
            if source=="arxiv": return ar
            if source=="openalex": return current
            return p.failed(source,q,STAMP,429,"RATE_LIMITED",60)
        with patch.object(p,"fetch",side_effect=fake),patch.object(p.time,"sleep"):
            result=p.run_live(self.q["category"],self.q["from"],self.q["until"])
        self.assertEqual([x[0] for x in seen],["arxiv","openalex","crossref","opencitations"])
        self.assertFalse(result["watermark_advanced"])

    def test_crossref_genuine_list_and_partial_total(self):
        q={"doi":"10.1234/example-a"}
        d=copy.deepcopy(self.d["crossref"]); d["message"]["total-results"]=2
        b=p.ingest("crossref",q,p.encoded(d),STAMP,True)
        self.assertEqual(b["reported_total"],2); self.assertEqual(b["returned"],1)
        self.assertFalse(b["complete_within_reported_page"]); self.assertIsNotNone(b["backlog"])
        self.assertFalse(b["watermark_advanced"])
        d["message"]["items"]=[]
        with self.assertRaises(ValueError): p.ingest("crossref",q,p.encoded(d),STAMP,True)
        d["message"]["total-results"]=0
        self.assertEqual(p.ingest("crossref",q,p.encoded(d),STAMP,True)["reported_total"],0)
        for total in (None,True,-1,"1",0):
            bad=copy.deepcopy(self.d["crossref"]); bad["message"]["total-results"]=total
            with self.assertRaises(ValueError): p.ingest("crossref",q,p.encoded(bad),STAMP,True)
        bad=copy.deepcopy(self.d["crossref"]); del bad["message"]["total-results"]
        with self.assertRaises(KeyError): p.ingest("crossref",q,p.encoded(bad),STAMP,True)
        bad={"status":"ok","message-type":"work","message-version":"1.0.0","message":self.d["crossref"]["message"]["items"][0]}
        with self.assertRaises(ValueError): p.ingest("crossref",q,p.encoded(bad),STAMP,True)

    def test_openalex_retraction_bool_or_null(self):
        q=dict(p.HISTORICAL_QUERY)
        d=copy.deepcopy(self.d["openalex"]); d["results"][0]["is_retracted"]=True
        b=p.ingest("openalex",q,p.encoded(d),STAMP,True)
        self.assertEqual(b["observations"][0]["correction_retraction_signals"],[{"type":"source-retracted","doi":"10.1234/example-a"}])
        for bad in ("true",1,[],{}):
            d["results"][0]["is_retracted"]=bad
            with self.assertRaises(ValueError): p.ingest("openalex",q,p.encoded(d),STAMP,True)

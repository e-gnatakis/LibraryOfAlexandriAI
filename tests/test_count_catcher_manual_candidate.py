"""Existing generic bibliography/claim intake and one exact Count-catcher report."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import candidate_intake as intake
import manual_bibliography as manual

BASE=ROOT/"examples/manual-bibliography"
REPORT_PIN="3e2e77366d9c6893963e90bda0c72846663f005c0d22f655b0274c6a4c8817df"
CNF_PIN="057234d33bca330de7bcb272010633a339159fc178177d541f6b1f579fe9d4be"
EXPECTED_PIN="e61901b87cebd6a494c9ec3ee239eef1af9a465d7f20a920fb73d4f2cdd582a6"
SOURCE="d2f6db13e111292fb5f9981f4d4b4184ab6bfcb8"
MERGE="769298f1f62d152e0a15272c619dd417f3be1e3d"


def digest(doc):
    return sha256((json.dumps(doc,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()).hexdigest()


def require(ok):
    if not ok:
        raise ValueError("archive source or exact model count scope mismatch")


def validate_report(doc,claim):
    source=doc["source"]
    require(source["repository"]=="https://github.com/leansolving/count-catcher" and source["commit"]==SOURCE
            and source["cnf"]=={"bytes":41,"path":"lean/test/data/nohint.cnf","sha256":CNF_PIN}
            and source["expected"]=={"bytes":1679,"path":"lean/test/expected/CountValid.out","sha256":EXPECTED_PIN}
            and claim["evidence"][1]["artifact_sha256"]==CNF_PIN
            and claim["evidence"][2]["artifact_sha256"]==EXPECTED_PIN
            and claim["evidence"][-1]["artifact_sha256"]==REPORT_PIN
            and claim["evidence"][-1]["url"]==f"https://github.com/e-gnatakis/AXIOM/blob/{MERGE}/research/count-catcher-nohint-replay/report.json")
    scope=doc["scope"]
    true_keys={"native_conclusion_is_tautology","native_model_count_is_applicable_count"}
    false_keys={"canonical_promotion_authorized","cpog_lrat_certificate_checked","lean_theorem_replayed","producer_authenticated",
                "raw_upstream_files_redistributed","scientific_truth_established","upstream_tool_executed","whole_paper_verification"}
    require(set(scope)==true_keys|false_keys and all(scope[k] is True for k in true_keys) and all(scope[k] is False for k in false_keys))
    n,k=doc["variables"],doc["clauses"]
    terms=doc["falsifying_intersection_sums_by_order"]
    require((n,k,doc["fixture"])==(8,3,"nohint") and doc["domain"]==2**n and terms==[80,22,2])
    count=2**n-sum((-1)**i*v for i,v in enumerate(terms))
    require(count==doc["author_reported_models"]==doc["direct_bitmask_models"]==doc["independent_inclusion_exclusion_models"]==196
            and doc["adjacent_false_expected"]==197)
    grid=doc["native_finite_grid"]["native_report"]
    require(grid["counts"]=={"domain":256,"applicable":196,"satisfying":196,"violating":0}
            and grid["status"]=="ACCEPTED")
    positive=doc["native_comparison_against_author_expected"]["native_report"]
    negative=doc["native_comparison_against_adjacent_false_expected"]["native_report"]
    require(positive["status"]=="ACCEPTED" and negative["status"]=="REJECTED"
            and negative["counterexample"]["assignment"]=={"count":196})
    for key in ("native_finite_grid","native_comparison_against_author_expected","native_comparison_against_adjacent_false_expected"):
        entry=doc[key]; report=entry["native_report"]
        require(digest(report)==entry["native_report_sha256"] and entry["assertion_sha256"]==report["assertion_sha256"]
                and report["canonical_promotion_authorized"] is False
                and report["truth_established"] is False and report["producer_authenticated"] is False)


class CountCatcherCandidateTests(unittest.TestCase):
    def setUp(self):
        self.note=(BASE/"count-catcher-v1.json").read_bytes()
        self.raw=(BASE/"count-catcher-nohint-claim.json").read_bytes()
        self.claim=json.loads(self.raw)
        raw=(BASE/"count-catcher-nohint-report.json").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),REPORT_PIN)
        self.report=json.loads(raw)

    def test_existing_generic_discovery_and_separate_claim(self):
        queue=json.loads(manual.build([self.note]))
        row=queue["papers"][0]
        self.assertEqual(row["identity"],"arxiv:2610.36196v1")
        self.assertEqual(row["status"],"DISCOVERED")
        self.assertIsNone(row["claim_status"])
        self.assertIs(queue["api_observation"],False)
        doc=intake.queue([self.raw])
        self.assertEqual(doc["rows"][0]["review_status"],"UNREVIEWED")
        self.assertEqual(doc["rows"][0]["calculation"],{"state":"NOT_PERFORMED"})
        self.assertIs(doc["canonical_promotion_authorized"],False)
        self.assertIs(doc["registry_mutated"],False)

    def test_exact_pinned_report_count_arithmetic(self):
        validate_report(self.report,self.claim)

    def test_reject_scope_and_count_forgery(self):
        for key in ("lean_theorem_replayed","cpog_lrat_certificate_checked","upstream_tool_executed","whole_paper_verification","canonical_promotion_authorized"):
            report=deepcopy(self.report);report["scope"][key]=True
            with self.assertRaises(ValueError): validate_report(report,self.claim)
        report=deepcopy(self.report);report["native_finite_grid"]["native_report"]["counts"]["applicable"]=197
        with self.assertRaises(ValueError): validate_report(report,self.claim)
        report=deepcopy(self.report);report["native_comparison_against_adjacent_false_expected"]["native_report"]["status"]="ACCEPTED"
        with self.assertRaises(ValueError): validate_report(report,self.claim)


if __name__=="__main__": unittest.main()

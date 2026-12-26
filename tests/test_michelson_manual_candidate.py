"""Separate historical citation, R-source candidate and exact archived report."""
from copy import deepcopy
from fractions import Fraction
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
REPORT_PIN="7daaea0daa21098b07cbd9933af62a8c4c0fd534c234fe5b3479ca79b81d9d7c"
R_PIN="6247b3d5551d71e2fb882d36a8803c497397a3c0e2ca05448d2b667f537b80b2"
MERGE="e1a888ae2af082ae29163ebf8c600128800d34fa"


def rational(pair):
    return Fraction(pair["num"],pair["den"])


def digest(doc):
    return sha256((json.dumps(doc,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()).hexdigest()


def require(ok):
    if not ok:
        raise ValueError("scope or archive arithmetic mismatch")


def validate_report(doc,claim):
    require(doc["source"]["revision"]==90766 and doc["source"]["bytes"]==2122 and doc["source"]["sha256"]==R_PIN
            and doc["source"]["url"]==claim["evidence"][0]["url"] and claim["evidence"][0]["artifact_sha256"]==R_PIN
            and claim["evidence"][-1]["artifact_sha256"]==REPORT_PIN
            and claim["evidence"][-1]["url"]==f"https://github.com/e-gnatakis/AXIOM/blob/{MERGE}/research/michelson-r-replay/report.json"
            and doc["certified_metadata"]["url"]==claim["evidence"][2]["url"] and doc["row_count"]==100
            and doc["independent_integer_expansion_agrees"] is True)
    scope=doc["scope"]
    require(set(scope)=={"native_raw_row_reconstruction","nist_raw_source_replayed","nist_raw_source_identity_established",
                        "raw_data_redistributed","measurement_replication","whole_paper_verification","scientific_truth_established",
                        "producer_authenticated","canonical_promotion_authorized"} and all(x is False for x in scope.values()))
    coded=doc["integer_coded_aggregates"]; n=doc["row_count"]
    mean=299+Fraction(coded["sum"],1000*n)
    ss=rational(coded["centered_ss"]); adjacent=rational(coded["centered_lag1"])
    variance=ss/((n-1)*10**6); lag=adjacent/ss
    require(mean==rational(doc["mean"])==Fraction(749631,2500) and variance==rational(doc["sample_variance"])==Fraction(2341,375000)
            and lag==rational(doc["lag1_autocorrelation"])==Fraction(2067289,3862650))
    nist=doc["certified_metadata"]
    require(mean==Fraction(nist["mean"]))
    target=Fraction(nist["sample_standard_deviation"]); half=Fraction(1,2*10**16)
    require((target-half)**2<variance<(target+half)**2 and doc["standalone_exact_squared_standard_deviation_midpoint_match"] is True)
    target=Fraction(nist["lag1_autocorrelation"]); half=Fraction(1,2*10**15)
    require(target-half<lag<target+half and doc["standalone_exact_lag1_midpoint_match"] is True)
    false=Fraction(doc["adjacent_false_lag1"])
    require(false==target+2*half and lag<false-half and doc["adjacent_false_matches"] is False)
    cases=doc["native_cases"]
    require([x["expected_status"] for x in cases]==["ACCEPTED"]*4+["REJECTED"])
    for case in cases:
        assertion,report=case["assertion"],case["native_report"]
        require(digest(assertion)==case["assertion_sha256"]==report["assertion_sha256"]
                and digest(report)==case["native_report_sha256"] and assertion["claim_id"]==report["claim_id"]
                and report["status"]==case["expected_status"] and report["canonical_promotion_authorized"] is False
                and report["producer_authenticated"] is False and report["truth_established"] is False)


class MichelsonCandidateTests(unittest.TestCase):
    def setUp(self):
        self.note=(BASE/"dorsey-1944.json").read_bytes()
        self.raw=(BASE/"michelson-r-claim.json").read_bytes()
        self.claim=json.loads(self.raw)
        raw=(BASE/"michelson-r-report.json").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),REPORT_PIN)
        self.report=json.loads(raw)

    def test_generic_manual_dorsey_and_separate_claim(self):
        queue=json.loads(manual.build([self.note]))
        row=queue["papers"][0]
        self.assertEqual(row["identity"],"doi:10.2307/1005532")
        self.assertEqual(row["status"],"DISCOVERED")
        self.assertIsNone(row["claim_status"])
        self.assertIs(queue["api_observation"],False)
        doc=intake.queue([self.raw])
        self.assertEqual(doc["rows"][0]["review_status"],"UNREVIEWED")
        self.assertEqual(doc["rows"][0]["calculation"],{"state":"NOT_PERFORMED"})
        self.assertIs(doc["canonical_promotion_authorized"],False)
        self.assertIs(doc["registry_mutated"],False)

    def test_exact_pinned_report_aggregate_arithmetic_scope(self):
        validate_report(self.report,self.claim)

    def test_no_nist_identity_or_unscoped_authority(self):
        for key in ("nist_raw_source_replayed","nist_raw_source_identity_established","native_raw_row_reconstruction","whole_paper_verification","canonical_promotion_authorized"):
            report=deepcopy(self.report);report["scope"][key]=True
            with self.assertRaises(ValueError): validate_report(report,self.claim)
        report=deepcopy(self.report);report["native_cases"][-1]["expected_status"]="ACCEPTED"
        with self.assertRaises(ValueError): validate_report(report,self.claim)
        claim=deepcopy(self.claim);claim["evidence"][0]["artifact_sha256"]="0"*64
        with self.assertRaises(ValueError): validate_report(self.report,claim)


if __name__=="__main__": unittest.main()

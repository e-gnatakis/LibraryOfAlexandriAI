"""Fixed historical metadata and separate bounded report association, offline only."""
import copy
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import candidate_intake as intake
from paper_inbox import doi

BASE=ROOT/"examples/manual-paper-candidates"
REPORT_PIN="cf8f06e852e0f934b9901b65b0c6fc4315edeb0e483a932906e15de383b2320a"
SOURCE_PIN="fc4b0c824f8f0b834eb8e7d1c4c7e0b3cebdd7987bcb085e8f5e1007582480ea"
DOI="10.1080/01621459.1967.10500896"
CLAIM="nist-longley-intercept-r-squared-rounded"
MERGE="6bab8a86209f77a65c2bfa5748bfdebdbeb9f878"


def validate_binding(note, claim, report):
    # Fixed case contract, not a generic manual metadata parser.
    if not (note["identity"]=="doi:"+DOI and doi(note["sources"][0]["url"].split("/doi/abs/")[1])==DOI and
            note["dates"]["original_issue_year"]==1967 and note["dates"]["online_publication_date"]=="2012-04-10" and
            note["related_claim_candidate_id"]==claim["id"]==CLAIM and
            note["discovery_method"]=="manual-primary-source-metadata-inspection" and note["status"]=="DISCOVERED" and
            all(note[k] is False for k in ("api_observation","source_authenticated","scientific_review_performed","canonical_promotion_authorized","registry_mutated","full_text_retrieved","publication_license_verified")) and
            all(note[k] is None for k in ("citation_count","citation_count_source","peer_review_status","retraction_status"))):
        raise ValueError("bibliographic association mismatch")
    if not (claim["status"]=="candidate" and claim["profile"]=="generic" and claim["claim"].endswith("0.995479004577296.") and
            claim["evidence"][0]["artifact_sha256"]==report["source_sha256"]==SOURCE_PIN and
            claim["evidence"][3]["artifact_sha256"]==REPORT_PIN and
            claim["evidence"][3]["url"]==f"https://github.com/e-gnatakis/AXIOM/blob/{MERGE}/research/longley-replay/report.json" and
            report["observations"]==16 and report["design_rank"]==7 and report["source_bytes"]==2987 and report["exact_methods_agree"] is True and
            all(report[k] is False for k in ("native_axiom_profile_executed","scientific_truth_established","canonical_promotion_authorized"))):
        raise ValueError("claim/report association mismatch")
    r=Fraction(report["r_squared"])
    if r!=1-Fraction(report["sse"])/Fraction(report["sst"]):
        raise ValueError("recorded arithmetic mismatch")
    half=Fraction(1,2*10**15)
    for control, decimal, expected in zip(report["controls"],("0.995479004577296","0.995479004577297"),(True,False),strict=True):
        x=Fraction(decimal)
        left,right=r-(x-half),(x+half)-r
        if not (control["claim"]==decimal and control["strict_interval_accepted"] is expected and
                Fraction(control["left_margin"])==left and Fraction(control["right_margin"])==right and
                (left>0 and right>0 if expected else left<0 or right<0)):
            raise ValueError("rounding control mismatch")


class LongleyManualCandidateTests(unittest.TestCase):
    def setUp(self):
        self.raw=(BASE/"longley-r2-claim.json").read_bytes()
        self.note=json.loads((BASE/"longley-1967-bibliography.json").read_text())
        self.claim=json.loads(self.raw)
        raw=(BASE/"longley-report.json").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),REPORT_PIN)
        self.report=json.loads(raw)

    def test_existing_generic_intake_is_unreviewed(self):
        doc=intake.queue([self.raw])
        self.assertEqual(intake.encode(doc),(BASE/"longley-intake-result.json").read_bytes())
        self.assertEqual(doc["rows"][0]["review_status"],"UNREVIEWED")
        self.assertEqual(doc["rows"][0]["calculation"],{"state":"NOT_PERFORMED"})
        for key in ("canonical_promotion_authorized","registry_mutated","network_used","scientific_truth_established"):
            self.assertIs(doc[key],False)
        with self.assertRaises(ValueError):
            intake.queue([self.raw,self.raw])

    def test_fixed_source_and_recorded_rounding(self):
        validate_binding(self.note,self.claim,self.report)

    def test_reject_swapped_dates_false_api_and_canonical_claim(self):
        for key,value in (("original_issue_year",2012),("online_publication_date","1967-04-10")):
            note=copy.deepcopy(self.note); note["dates"][key]=value
            with self.assertRaises(ValueError):
                validate_binding(note,self.claim,self.report)
        for key in ("api_observation","canonical_promotion_authorized"):
            note=copy.deepcopy(self.note); note[key]=True
            with self.assertRaises(ValueError):
                validate_binding(note,self.claim,self.report)
        note=copy.deepcopy(self.note); note["identity"]="doi:10.1080/other"
        with self.assertRaises(ValueError):
            validate_binding(note,self.claim,self.report)

    def test_reject_wrong_source_report_scope_and_adjacency(self):
        for key,value in (("source_sha256","0"*64),("native_axiom_profile_executed",True),("observations",15),("r_squared","1/2")):
            report=copy.deepcopy(self.report); report[key]=value
            with self.assertRaises(ValueError):
                validate_binding(self.note,self.claim,report)
        report=copy.deepcopy(self.report); report["controls"][1]["strict_interval_accepted"]=True
        with self.assertRaises(ValueError):
            validate_binding(self.note,self.claim,report)
        claim=copy.deepcopy(self.claim); claim["evidence"][3]["url"]="https://example.invalid/report"
        with self.assertRaises(ValueError):
            validate_binding(self.note,claim,self.report)


if __name__=="__main__":
    unittest.main()

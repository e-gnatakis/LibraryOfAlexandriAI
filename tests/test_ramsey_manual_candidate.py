"""Manual preprint metadata and generic scoped claim intake."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import candidate_intake as intake

BASE=ROOT/"examples/manual-paper-candidates"


def validate_scope(note, claim):
    v1,v2=note["versions"]
    if not (note["identity"]=="arxiv:2607.00815" and note["declared_doi"]=="10.48550/arXiv.2607.00815"
            and v1["identity"]=="arxiv:2607.00815v1" and v1["url"]=="https://arxiv.org/abs/2607.00815v1"
            and v2["identity"]=="arxiv:2607.00815v2" and v2["url"]=="https://arxiv.org/abs/2607.00815v2"
            and v1["title"]=="LRAT-Catcher: Importing SAT Solver Certificates into Lean4 by Reflection"
            and v2["title"]=="Streaming LRAT Certificates into Lean Theorems"
            and v1["submitted_utc"]=="2026-07-01T11:41:01Z" and v2["submitted_utc"]=="2026-09-07T06:27:52Z"
            and v1["abstract_reported_ramsey_value"]=="R(4,4)=18" and v2["abstract_reported_ramsey_value"] is None
            and note["latest_observed_version"]==v2["identity"]
            and note["related_claim_candidate_id"]==claim["id"]=="ramsey-four-four-paley17-lower-bound"
            and claim["claim"].endswith("Consequently R(4,4) is at least 18.")
            and claim["status"]=="candidate" and claim["profile"]=="generic"
            and note["status"]=="DISCOVERED"
            and all(note[k] is False for k in ("api_observation","source_authenticated","full_text_retrieved","upstream_code_executed","scientific_review_performed","canonical_promotion_authorized","registry_mutated"))):
        raise ValueError("version identity or claim scope mismatch")
    if not (claim["evidence"][0]["url"]==v1["url"] and claim["evidence"][1]["url"]==v2["url"]
            and claim["evidence"][0]["license_source_url"]==claim["evidence"][1]["license_source_url"]==note["article_license_url"]
            and note["upstream_software"]["license"]=="MIT"
            and note["upstream_software"]["commit"]=="6b1b7ded2d3c36a3f04a07611fb59752097e384e"
            and claim["evidence"][2]["license_source_url"]==note["upstream_software"]["license_url"]):
        raise ValueError("versioned source or license mismatch")


class RamseyManualCandidateTests(unittest.TestCase):
    def setUp(self):
        self.note=json.loads((BASE/"ramsey-lrat-bibliography.json").read_text())
        self.raw=(BASE/"ramsey-paley17-claim.json").read_bytes()
        self.claim=json.loads(self.raw)

    def test_scoped_intake_and_version_binding(self):
        validate_scope(self.note,self.claim)
        doc=intake.queue([self.raw])
        self.assertEqual(doc["rows"][0]["review_status"],"UNREVIEWED")
        self.assertEqual(doc["rows"][0]["calculation"],{"state":"NOT_PERFORMED"})
        self.assertIs(doc["canonical_promotion_authorized"],False)
        self.assertIs(doc["registry_mutated"],False)
        self.assertIs(doc["network_used"],False)

    def test_reject_version_conflation_and_authority(self):
        for key in ("identity","title","submitted_utc","abstract_reported_ramsey_value"):
            note=copy.deepcopy(self.note); note["versions"][1][key]=note["versions"][0][key]
            with self.assertRaises(ValueError): validate_scope(note,self.claim)
        for key in ("api_observation","upstream_code_executed","canonical_promotion_authorized"):
            note=copy.deepcopy(self.note); note[key]=True
            with self.assertRaises(ValueError): validate_scope(note,self.claim)
        claim=copy.deepcopy(self.claim); claim["claim"]="We proved R(4,4)=18."
        with self.assertRaises(ValueError): validate_scope(self.note,claim)
        claim=copy.deepcopy(self.claim); claim["evidence"][0]["url"]=self.note["versions"][1]["url"]
        with self.assertRaises(ValueError): validate_scope(self.note,claim)


if __name__=="__main__": unittest.main()

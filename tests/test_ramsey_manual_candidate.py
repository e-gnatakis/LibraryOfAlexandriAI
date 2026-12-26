"""Manual preprint metadata and generic scoped claim intake."""
import copy
import json
from hashlib import sha256
from itertools import combinations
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
        self.assertEqual(intake.encode(doc),(BASE/"ramsey-intake-result.json").read_bytes())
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


    def test_exact_composite_report_binding_and_independent_census(self):
        names=("ramsey-paley17-report.json","ramsey-native-normalized-positive.json","ramsey-native-normalized-negative.json")
        pins=("3de8b5d8343fc7325b02b25be7d00ca252ea8015a7ede2c3e725ba8920c7c5fe",
              "a6882d0ad95a2b4505715368c4c2c4060a7297df4ddfb51deb403e535754f4fc",
              "e3a2b14ae92e16c6fbc58060dd9964895fa915ff128a154bb06134587c09f7a8")
        paths=("research/paley17-replay/report.json",
               "examples/paley17-normalized/paley17-normalized-red-additional-two-report.json",
               "examples/paley17-normalized/paley17-flipped-normalized-false-unsat-report.json")
        reports=[]
        for i,(name,pin,path) in enumerate(zip(names,pins,paths,strict=True),start=3):
            raw=(BASE/name).read_bytes()
            self.assertEqual(sha256(raw).hexdigest(),pin)
            self.assertEqual(self.claim["evidence"][i]["artifact_sha256"],pin)
            self.assertEqual(self.claim["evidence"][i]["url"],
                             "https://github.com/e-gnatakis/AXIOM/blob/e04d375d2ef4f3fa0ba07391574a19c9c1b6b81e/"+path)
            reports.append(json.loads(raw))
        standalone,positive,negative=reports
        adjacency={x:{(x+y*y)%17 for y in range(1,17)} for x in range(17)}
        for flip,observed in ((False,standalone["positive_coloring"]),(True,standalone["negative_control"])):
            local={x:set(ys) for x,ys in adjacency.items()}
            if flip:
                local[2].add(9); local[9].add(2)
            hist=[0]*7; red=[]; blue=[]
            for vertices in combinations(range(17),4):
                count=sum(len(local[x]&set(vertices)) for x in vertices)//2
                hist[count]+=1
                if count==6: red.append(list(vertices))
                if count==0: blue.append(list(vertices))
            self.assertEqual(sum(hist),2380)
            self.assertEqual(hist,observed["histogram_by_red_edge_count_0_to_6"])
            self.assertEqual(red,observed["red_K4s"])
            self.assertEqual(blue,observed["blue_K4s"])
        self.assertEqual(standalone["lower_bound"],18)
        for key in ("upper_bound_established","full_ramsey_value_established","native_axiom_profile_executed","canonical_promotion_authorized","original_discovery_claimed"):
            self.assertIs(standalone[key],False)
        self.assertEqual((positive["status"],positive["source_clause_count"],positive["verified_proof"]["steps_checked"]),("ACCEPTED",6,5))
        self.assertEqual((negative["status"],negative["source_clause_count"]),("REJECTED",5))
        self.assertEqual(negative["satisfying_assignment"]["assignment"],{"v2":True,"v9":True,"v16":False})
        for result in (positive,negative):
            self.assertIs(result["canonical_promotion_authorized"],False)
            self.assertIs(result["scientific_truth_established"],False)


if __name__=="__main__": unittest.main()

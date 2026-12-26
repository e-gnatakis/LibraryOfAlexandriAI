"""Offline independent exact arithmetic and scope checks for one candidate."""

from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import candidate_intake as intake
import manual_bibliography as manual

BASE = ROOT / "examples/manual-bibliography"
REPORT_PIN = "cd19771b0b80c5f31d3ae88a9b705839ad13053861094aedf36ea789631bf2cd"
META_PIN = "e60de5e06435c58a71d1081cb77985754eeac908caf47b6722b5f0db1bfd2ee0"
MERGE = "aa6dd5fa90c30fc007edadfdd718fcf741e561ec"
UPSTREAM = f"https://github.com/e-gnatakis/AXIOM/blob/{MERGE}/research/stefan-boltzmann-prefix/"
IDENTITY = "stefan-boltzmann-codata2022-prefix-01"
CODATA = "https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf"
BIPM = "https://www.bipm.org/en/committees/cg/cgpm/26-2018/resolution-1"
DLMF = "https://dlmf.nist.gov/4.24"
FALSE_FLAGS = {
    "analytic_and_source_mapping_native_verified", "canonical_promotion_authorized",
    "physical_law_derived", "producer_authenticated", "scientific_truth_established",
    "source_binary_rechecked", "source_identity_authenticated",
}


def require(ok):
    if not ok:
        raise ValueError("Stefan–Boltzmann scope or arithmetic mismatch")


def rational(pair):
    return Fraction(pair["num"], pair["den"])


def series_bounds(n, even_terms):
    require(even_terms > 0 and even_terms % 2 == 0)
    # Independent summation of finite rational terms, no floating point.
    lo = sum((Fraction((-1)**j, (2*j+1)*n**(2*j+1))
              for j in range(even_terms)), Fraction(0))
    return lo, lo + Fraction(1, (2*even_terms+1)*n**(2*even_terms+1))


def validate_report(doc, meta, claim):
    require(meta["claim_id"] == doc["claim_id"] == claim["id"] == IDENTITY
            and meta["format"] == "AXIOM-STEFAN-BOLTZMANN-SOURCE-METADATA/0.1"
            and doc["format"] == "AXIOM-STEFAN-BOLTZMANN-PREFIX-REPLAY/0.1"
            and doc["source_metadata_sha256"] == META_PIN
            and meta["source_binary_pin_status"] == "NOT_AVAILABLE"
            and doc["source_binary_sha256"] is None
            and all(doc[key] is False for key in FALSE_FLAGS)
            and doc["source_formula_and_analytic_premises_assumed"] is True)
    source_ids = [s["id"] for s in meta["sources"]]
    require(source_ids == ["codata-2022", "cgpm-2018-res1", "dlmf-4.24"]
            and [s["url"] for s in meta["sources"]] == [CODATA, BIPM, DLMF]
            and all(s["source_binary_sha256"] is None for s in meta["sources"])
            and meta["sources"][0]["doi"] == "10.1063/5.0279860"
            and meta["sources"][0]["published"] == "2025-09-16"
            and meta["sources"][1]["doi"] == "10.59161/CGPM2018RES1E"
            and meta["sources"][1]["effective"] == "2019-05-20"
            and meta["sources"][2]["version"] == "1.2.9"
            and meta["sources"][2]["released"] == "2026-12-15"
            and meta["sources"][2]["locators"] == ["4.24.E3", "4.24.E15"])
    require(claim["status"] == "candidate" and claim["profile"] == "generic"
            and claim["proposed_difference_ppm"] is None)
    ev = {e["id"]: e for e in claim["evidence"]}
    require(len(ev) == len(claim["evidence"]) == 5
            and set(ev) == set(claim["evidence_ids"])
            and [ev[key]["url"] for key in ("ev-stefan-codata2022", "ev-stefan-cgpm2018", "ev-stefan-dlmf")]
                == [CODATA + "#page=44", BIPM, DLMF]
            and all(ev[key]["artifact_sha256"] is None
                    for key in ("ev-stefan-codata2022", "ev-stefan-cgpm2018", "ev-stefan-dlmf"))
            and ev["ev-stefan-axiom-source-mapping"]["url"] == UPSTREAM + "source-metadata.json"
            and ev["ev-stefan-axiom-source-mapping"]["artifact_sha256"] == META_PIN
            and ev["ev-stefan-axiom-report"]["url"] == UPSTREAM + "report.json"
            and ev["ev-stefan-axiom-report"]["artifact_sha256"] == REPORT_PIN)
    require(meta["units"] == {"c": "m s^-1", "h": "J s", "k": "J K^-1", "sigma": "W m^-2 K^-4"}
            and meta["formula"] == "sigma=2*pi^5*k^4/(15*h^3*c^2)"
            and meta["constants"] == {"c": {"num": 299792458, "den_power10": 0},
                                      "h": {"num": 662607015, "den_power10": 42},
                                      "k": {"num": 1380649, "den_power10": 29}})
    require(meta["claims"] == {"positive": {"lower": 5670374419, "upper": 5670374420, "strict": True},
         "adjacent_negative": {"lower": 5670374420, "upper": 5670374421, "strict": True},
         "coarse": {"lower": 3, "upper": 4, "premise": "3<pi<4"},
         "positive_margin_scaled":{"num":1,"den":10**9}, "scaled_power10":17})
    f = meta["frozen_series"]
    require(f["atan_1_over_5_even_terms"] == 12 and f["atan_1_over_239_even_terms"] == 4)
    a, b = series_bounds(5, 12), series_bounds(239, 4)
    # Conditional on the cited analytic identities and branch conditions.
    pi_lower, pi_upper = 16*a[0]-4*b[1], 16*a[1]-4*b[0]
    x, y = Fraction(657408909,209259755), Fraction(411557987,131002976)
    require(rational(f["rational_pi_lower"]) == x and rational(f["rational_pi_upper"]) == y
            and 3 < x <= pi_lower < pi_upper <= y < 4)
    e = doc["exact_arithmetic"]
    require(rational(e["pi_analytic_lower"]) == pi_lower and rational(e["pi_analytic_upper"]) == pi_upper
            and rational(e["pi_rational_lower"]) == x and rational(e["pi_rational_upper"]) == y
            and e["principal_branch_conditions_checked"] is True)
    # Full SI fractions instead of the implementation's bounded AST scaling.
    h, k, c = Fraction(662607015,10**42), Fraction(1380649,10**29), Fraction(299792458)
    coefficient = Fraction(2*10**17,15)*k**4/(h**3*c**2)
    lo, hi = coefficient*x**5, coefficient*y**5
    require(rational(e["scaled_coefficient"]) == coefficient
            and rational(e["scaled_sigma_lower"]) == lo and rational(e["scaled_sigma_upper"]) == hi)
    epsilon = Fraction(1,10**9)
    L, U = 5670374419, 5670374420
    require(rational(e["epsilon_scaled"]) == epsilon
            and rational(e["strict_lower_margin_scaled"]) == lo-L > epsilon
            and rational(e["strict_upper_margin_scaled"]) == U-hi > epsilon)
    # Tight upper is below the deliberately adjacent interval; coarse
    # bounds span both sides and cannot establish or refute actual pi.
    require(hi < U < U+1)
    cl, cu = coefficient*3**5, coefficient*4**5
    require(rational(e["coarse_scaled_lower"]) == cl and rational(e["coarse_scaled_upper"]) == cu
            and cl < L < U < cu and e["coarse_overlap"] is True)
    require([(r["case"], r["status"]) for r in doc["physical_mapping_decisions_conditional"]]
            == [("positive-prefix","ACCEPTED"),("adjacent-prefix","REJECTED"),
                ("positive-prefix-coarse-pi-premise","INCONCLUSIVE")])
    cases = doc["native_cases"]
    require([(r["case"], r["native_status"]) for r in cases]
            == [("tight-lower","ACCEPTED"),("tight-upper","ACCEPTED"),
                ("adjacent-lower","REJECTED"),("coarse-lower","REJECTED"),("coarse-upper","REJECTED")])
    digests = []
    for case in cases:
        require(case["repinned_tamper_refused"] is True and case["scope_flags_false"] is True)
        for key in ("assertion_sha256","certificate_sha256","producer_sha256","verification_sha256"):
            require(re.fullmatch(r"[a-f0-9]{64}", case[key]) is not None)
            digests.append(case[key])
    require(len(set(digests)) == 20)


class StefanCandidateTests(unittest.TestCase):
    @staticmethod
    def read_fixture(name):
        return (BASE / name).read_bytes()

    def setUp(self):
        self.note = self.read_fixture("codata2022-stefan-bibliography.json")
        self.raw = self.read_fixture("stefan-boltzmann-prefix-claim.json")
        self.claim = json.loads(self.raw)
        meta = self.read_fixture("stefan-boltzmann-prefix-source-metadata.json")
        report = self.read_fixture("stefan-boltzmann-prefix-report.json")
        self.assertEqual(sha256(meta).hexdigest(), META_PIN)
        self.assertEqual(sha256(report).hexdigest(), REPORT_PIN)
        self.assertEqual(len(report), 5575)
        self.meta, self.report = json.loads(meta), json.loads(report)

    def test_generic_manual_note_and_separate_candidate(self):
        queue = json.loads(manual.build([self.note]))
        paper = queue["papers"][0]
        self.assertEqual(paper["identity"], "doi:10.1063/5.0279860")
        self.assertEqual(paper["status"], "DISCOVERED")
        self.assertIsNone(paper["claim_status"])
        self.assertIs(queue["api_observation"], False)
        result = intake.queue([self.raw])
        row = result["rows"][0]
        self.assertEqual(row["review_status"], "UNREVIEWED")
        self.assertEqual(row["calculation"], {"state":"NOT_PERFORMED"})
        self.assertIs(result["canonical_promotion_authorized"], False)
        self.assertIs(result["registry_mutated"], False)

    def test_exact_conditional_arithmetic_and_scope(self):
        validate_report(self.report, self.meta, self.claim)

    def test_repinned_or_misclassified_report_refused(self):
        for key in FALSE_FLAGS:
            doc = deepcopy(self.report)
            doc[key] = True
            with self.assertRaises(ValueError):
                validate_report(doc, self.meta, self.claim)
        for mutate in (
            lambda d: d["physical_mapping_decisions_conditional"][2].update(status="REJECTED"),
            lambda d: d["native_cases"][3].update(native_status="INCONCLUSIVE"),
            lambda d: d["exact_arithmetic"]["scaled_sigma_upper"].update(num=0),
            lambda d: d.update(source_binary_sha256="a"*64),
            lambda d: d.update(source_metadata_sha256="b"*64),
        ):
            doc = deepcopy(self.report); mutate(doc)
            with self.assertRaises(ValueError):
                validate_report(doc, self.meta, self.claim)
        meta = deepcopy(self.meta)
        meta["sources"][0]["source_binary_sha256"] = "0"*64
        with self.assertRaises(ValueError):
            validate_report(self.report, meta, self.claim)
        claim = deepcopy(self.claim)
        claim["evidence"][-1]["artifact_sha256"] = "0"*64
        with self.assertRaises(ValueError):
            validate_report(self.report, self.meta, claim)


if __name__ == "__main__":
    unittest.main()

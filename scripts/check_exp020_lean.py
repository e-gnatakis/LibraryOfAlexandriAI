"""Reconstruct the EXP-020-C Lean inputs from two pinned encodings."""
import hashlib
import json
from pathlib import Path

from convert_alphatensor_text import parse_source
from verify_exp020_alphatensor_coefficient import EXPECTED_SHA256, EXPECTED_ACTIVE_TERMS

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "experiments/fixtures"
EXPERIMENT = ROOT / "experiments/exp020-lean"
PROJECT = EXPERIMENT / "project"
CLAIM = "claim-exp020-c-a03-b30-c12"
TEXT_SHA = "7672f28059a586d377031b8e4e9141dcb1e4a24232c6c8084b5b573d3f988b0e"


def pinned(name, expected):
    data = (FIXTURES / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"source digest mismatch: {name}")
    return data


def catalog_rows():
    catalog = json.loads(pinned("alphatensor-matmulcatalog-scheme.json", EXPECTED_SHA256))
    # Term-major storage with W transposed. Output (1, 2) is column 2*4+1.
    return [(u[3], v[12], w[9]) for u, v, w in
            zip(catalog["u"], catalog["v"], catalog["w"], strict=True)]


def text_rows():
    source = pinned("alphatensor-4x4-f2-rank47.txt", TEXT_SHA)
    factors = parse_source(source.decode("ascii"))
    # The text parser already maps W into ordinary row-major output order.
    return list(zip(factors["U"][0*4+3], factors["V"][3*4+0], factors["W"][1*4+2], strict=True))


def check_rows(challenge, solution):
    if len(challenge) != 47 or challenge != solution:
        raise ValueError("the two encodings must agree on all 47 ordered triples")
    active = [i for i, (u, v, w) in enumerate(challenge) if u * v * w]
    if active != EXPECTED_ACTIVE_TERMS or len(active) % 2:
        raise ValueError(f"unexpected contributing terms: {active}")
    return active


def module(rows, proof, target=0):
    terms = [f"({a} * {b} * {c})" for a, b, c in rows]
    expression = " +\n      ".join(terms)
    return (
        "namespace Exp020\n\n"
        "-- A[0,3] * B[3,0] in C[1,2]. One product per term, in order 0 through 46.\n"
        "theorem coefficient_A03_B30_C12 :\n"
        f"    (({expression} : Nat) % 2) = {target} := by\n"
        f"  {proof}\n\nend Exp020\n"
    ).encode("ascii")


def audit(project=PROJECT):
    challenge, solution = catalog_rows(), text_rows()
    active = check_rows(challenge, solution)
    for name, source in [("Challenge.lean", module(challenge, "decide")),
                         ("Solution.lean", module(solution, "rfl"))]:
        if (project / name).read_bytes() != source:
            raise ValueError(f"{name} differs from reconstructed source")
    config = (project / "comparator.json").read_bytes()
    if json.loads(config) != dict(challenge_module="Challenge", solution_module="Solution",
                                  theorem_names=["Exp020.coefficient_A03_B30_C12"],
                                  permitted_axioms=["propext", "Quot.sound", "Classical.choice"]):
        raise ValueError("unexpected comparator policy")
    bindings = json.loads((EXPERIMENT / "registry/lean-bindings.json").read_bytes())
    if bindings != {CLAIM: {"statement_digest": hashlib.sha256(module(challenge, "decide")).hexdigest(),
                            "config_sha256": [hashlib.sha256(config).hexdigest()]}}:
        raise ValueError("reviewed challenge or configuration digest mismatch")
    return dict(claim=CLAIM, active_terms=active, parity=len(active) % 2,
                catalog_sha256=EXPECTED_SHA256, text_sha256=TEXT_SHA,
                triples_checked=len(challenge), coefficients_checked=1)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

"""Reconstruct the EXP-020-F statement over all lists of binary matrix units."""
from hashlib import sha256
import json

from check_exp020_lean import EXPERIMENT
import exp020_basis as basis

REGISTRY = EXPERIMENT / "bilinear"
CLAIM = "claim-exp020-f-bilinear-f2"
THEOREM = "Exp020F.all_products"
CONFIG = dict(basis.CONFIG, theorem_names=[THEOREM])


def lean_source(terms):
    template = (REGISTRY / "Proof.lean.in").read_text(encoding="utf-8")
    if template.count("__MASKS__") != 1 or len(terms) != 47:
        raise ValueError("expected one slot for 47 mask triples")
    masks = ",\n      ".join(f"(0x{u:04x}, 0x{v:04x}, 0x{w:04x})" for u, v, w in terms)
    return template.replace("__MASKS__", masks).encode("utf-8")


def reconstruct():
    # Keep E frozen and re-evaluate the hypothesis for F during proof checking.
    _, _, _, source = basis.reconstruct()
    challenge, solution = lean_source(basis.catalog_masks()), lean_source(basis.text_masks())
    config = (json.dumps(CONFIG, indent=2) + "\n").encode("ascii")
    binding = {CLAIM: {"statement_digest": sha256(challenge).hexdigest(),
                       "config_sha256": [sha256(config).hexdigest()]}}
    if binding != json.loads((REGISTRY / "lean-bindings.json").read_bytes()) or challenge != solution:
        raise ValueError("bilinear statement or policy mismatch")
    return challenge, solution, config, dict(
        claim=CLAIM, binding=binding, basis_source_audit=source,
        input_representation="two arbitrary lists of Fin 16, added over F2",
        output_index="4*j+i", term_count=47)


if __name__ == "__main__":
    print(json.dumps(reconstruct()[-1], indent=2))

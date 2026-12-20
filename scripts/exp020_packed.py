"""Reconstruct a packed EXP-020-D identity from both frozen factor encodings."""
from hashlib import sha256
from itertools import product
import json

from check_exp020_lean import EXPERIMENT, EXPECTED_SHA256, TEXT_SHA, pinned
from convert_alphatensor_text import parse_source
from verify_tensor_basis_products import verify_basis_products
from verify_tensor_factorization import verify_factorization

REGISTRY = EXPERIMENT / "packed"
CLAIM = "claim-exp020-d-packed-f2"
THEOREM = "Exp020.packed_tensor"
CONFIG = {
    "challenge_module": "Challenge", "solution_module": "Solution",
    "theorem_names": [THEOREM],
    "permitted_axioms": ["propext", "Quot.sound", "Classical.choice"],
}


def pack(bits, stride):
    """Place each bit at its base-16 digit position in the tensor index."""
    return sum(bit << (i * stride) for i, bit in enumerate(bits))


def catalog_terms():
    data = json.loads(pinned("alphatensor-matmulcatalog-scheme.json", EXPECTED_SHA256))
    terms = []
    for u, v, w in zip(data["u"], data["v"], data["w"], strict=True):
        # q = 4*j+i in the catalog becomes c = 4*i+j in the packed word.
        output = [w[4*j+i] for i, j in product(range(4), repeat=2)]
        terms.append((pack(u, 256), pack(v, 16), pack(output, 1)))
    return terms


def reference_word():
    # The 64 basis products E_ik E_kj = E_ij give the nonzero bits.
    return sum(1 << (256*(4*i+k) + 16*(4*k+j) + 4*i+j)
               for i, k, j in product(range(4), repeat=3))


def validate_words(terms, factors):
    if len(terms) != 47:
        raise ValueError("expected 47 terms")
    combined = 0
    for t, (u, v, w) in enumerate(terms):
        word = u * v * w
        if not 0 <= word < 1 << 4096:
            raise ValueError("product outside tensor")
        # Inspect the entire term, including all zero bits, before cancellation.
        for bit in range(4096):
            a, b, c = bit >> 8, (bit >> 4) & 15, bit & 15
            expected = factors["U"][a][t] & factors["V"][b][t] & factors["W"][c][t]
            if ((word >> bit) & 1) != expected:
                raise ValueError(f"term {t}, bit {bit} disagrees with text source")
        combined ^= word
    if combined != reference_word():
        raise ValueError("packed product differs from matrix multiplication")


def xor_tree(words):
    if len(words) == 1:
        return words[0]
    middle = len(words) // 2
    return f"(Nat.xor {xor_tree(words[:middle])}\n    {xor_tree(words[middle:])})"


def lean_source(terms, target, proof):
    expressions = [f"(0x{u:x} * 0x{v:x} * 0x{w:x})" for u, v, w in terms]
    return (f"-- Bit 256*a + 16*b + c. All factors are natural numbers.\n"
            f"theorem {THEOREM} :\n    {xor_tree(expressions)} =\n"
            f"    0x{target:x} := by\n  {proof}\n").encode("ascii")


def reconstruct():
    text = pinned("alphatensor-4x4-f2-rank47.txt", TEXT_SHA)
    factors = parse_source(text.decode("ascii"))
    tensor = verify_factorization(factors, expected_rank=47)
    basis = verify_basis_products(factors, expected_rank=47)
    terms = catalog_terms()
    validate_words(terms, factors)
    columns = [zip(*factors[key]) for key in ("U", "V", "W")]
    solution = [(pack(u, 256), pack(v, 16), pack(w, 1))
                for u, v, w in zip(*columns, strict=True)]
    if terms != solution:
        raise ValueError("packed factors differ between encodings")
    target = reference_word()
    challenge = lean_source(terms, target, "decide")
    config = (json.dumps(CONFIG, indent=2) + "\n").encode("ascii")
    binding = {CLAIM: {"statement_digest": sha256(challenge).hexdigest(),
                       "config_sha256": [sha256(config).hexdigest()]}}
    if binding != json.loads((REGISTRY / "lean-bindings.json").read_bytes()):
        raise ValueError("packed statement or configuration differs from pinned hashes")
    report = dict(claim=CLAIM, term_bits=len(terms)*4096, nonzero_bits=target.bit_count(),
                  catalog_sha256=EXPECTED_SHA256, text_sha256=TEXT_SHA,
                  coefficient_check=tensor, basis_check=basis, binding=binding)
    return challenge, lean_source(solution, target, "rfl"), config, report


if __name__ == "__main__":
    print(json.dumps(reconstruct()[-1], indent=2))

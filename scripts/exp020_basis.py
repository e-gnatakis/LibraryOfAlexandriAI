"""EXP-020-E. Compare the 47-mask algorithm directly with every basis product."""
from hashlib import sha256
from itertools import product
import json

from check_exp020_lean import EXPERIMENT, EXPECTED_SHA256, TEXT_SHA, pinned
from convert_alphatensor_text import parse_source
from exp020_packed import CONFIG as PACKED_CONFIG, xor_tree

REGISTRY = EXPERIMENT / "basis"
CLAIM = "claim-exp020-e-basis-f2"
THEOREM = "Exp020.basis_products"
CONFIG = dict(PACKED_CONFIG, theorem_names=[THEOREM])


def mask(bits):
    if len(bits) != 16 or any(type(bit) is not int or bit not in (0, 1) for bit in bits):
        raise ValueError("expected 16 binary coefficients")
    return sum(bit << i for i, bit in enumerate(bits))


def catalog_masks():
    data = json.loads(pinned("alphatensor-matmulcatalog-scheme.json", EXPECTED_SHA256))
    # Preserve the catalog W convention verbatim. Lean computes the output index.
    return [tuple(map(mask, triple)) for triple in zip(data["u"], data["v"], data["w"], strict=True)]


def text_masks():
    factors = parse_source(pinned("alphatensor-4x4-f2-rank47.txt", TEXT_SHA).decode("ascii"))
    # The independent text parser returns row-major W. Undo that transpose here.
    columns = [zip(*factors[key]) for key in ("U", "V", "W")]
    return [(mask(u), mask(v), mask([w[4*i+j] for j, i in product(range(4), repeat=2)]))
            for u, v, w in zip(*columns, strict=True)]


def evaluate(terms, a, b):
    value = 0
    for u, v, w in terms:
        if u & (1 << a) and v & (1 << b):
            value ^= w
    return value


def check_tables(terms, other):
    if len(terms) != 47 or terms != other:
        raise ValueError("expected 47 matching ordered mask triples")
    nonzero = wrong_orientation = 0
    for i, k, l, j in product(range(4), repeat=4):
        value = evaluate(terms, 4*i+k, 4*l+j)
        if value != (1 << (4*j+i) if k == l else 0):
            raise ValueError(f"basis mismatch at ({i},{k}) x ({l},{j})")
        nonzero += bool(value)
        wrong_orientation += value != (1 << (4*i+j) if k == l else 0)
    if (nonzero, wrong_orientation) != (64, 48):
        raise ValueError("orientation control failed")
    return dict(basis_pairs=256, output_bits=4096, nonzero_outputs=nonzero,
                wrong_orientation_mismatches=wrong_orientation)


def tuple_tree(values):
    if len(values) == 1:
        return values[0]
    mid = len(values) // 2
    return f"({tuple_tree(values[:mid])}, {tuple_tree(values[mid:])})"


def lean_source(terms):
    # Bound the tuple depth and share definitions instead of unrolling 12,032 products.
    expression = xor_tree([f"(term 0x{u:04x} 0x{v:04x} 0x{w:04x})" for u, v, w in terms])
    row = tuple_tree([f"f a {b}" for b in range(16)])
    table = tuple_tree([f"row f {a}" for a in range(16)])
    return f"""-- EXP-020-E. Input indices are row-major. The output uses catalog W order.
set_option maxHeartbeats 8000000 in
theorem {THEOREM} :
    let bit := fun (m p : Nat) => (m / (2 ^ p)) % 2
    let scheme := fun (a b : Nat) =>
      let term := fun (u v w : Nat) => bit u a * bit v b * w
      {expression.replace(chr(10), chr(10) + '      ')}
    -- E_ik times E_lj is zero unless k = l. W stores C_ij at bit 4*j+i.
    let basis := fun (a b : Nat) =>
      if a % 4 = b / 4 then (2 : Nat) ^ (4 * (b % 4) + a / 4) else 0
    let row := fun (f : Nat -> Nat -> Nat) (a : Nat) => {row}
    let grid := fun (f : Nat -> Nat -> Nat) => {table}
    grid scheme = grid basis := by
  rfl
""".encode("ascii")


def reconstruct():
    terms, solution = catalog_masks(), text_masks()
    checks = check_tables(terms, solution)
    challenge = lean_source(terms)
    config = (json.dumps(CONFIG, indent=2) + "\n").encode("ascii")
    binding = {CLAIM: {"statement_digest": sha256(challenge).hexdigest(),
                       "config_sha256": [sha256(config).hexdigest()]}}
    if binding != json.loads((REGISTRY / "lean-bindings.json").read_bytes()):
        raise ValueError("basis statement or policy differs from reviewed hashes")
    report = dict(claim=CLAIM, catalog_sha256=EXPECTED_SHA256, text_sha256=TEXT_SHA,
                  ordered_mask_triples=len(terms), binding=binding, **checks)
    return challenge, lean_source(solution), config, report


if __name__ == "__main__":
    print(json.dumps(reconstruct()[-1], indent=2))

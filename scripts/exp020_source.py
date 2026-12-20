"""EXP-020-G. Link one pinned AlphaTensor NPZ member to the archived Lean module."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import struct
import zipfile

from check_exp020_lean import EXPERIMENT, EXPECTED_SHA256, TEXT_SHA, pinned
import exp020_basis as basis
import exp020_bilinear as bilinear
from verify_tensor_basis_products import verify_basis_products
from verify_tensor_factorization import verify_factorization

REVISION = "1949163da3bef7e3eb268a3ac015fd1c2dbfc767"
NPZ_SHA = "70f09f349d8d2874ef0e0e089459c7320f5aa3eef277df5ffa67f573709db2da"
MEMBER = "4,4,4.npy"
NPY_SHA = "dbb26eb19bc009a311bb69d9b10b5f33c2dd0e1f40e7e92301c9a47b2a602fd0"
# This fixed-format reader accepts only the reviewed numeric NPY v1 member.
HEADER = (b"\x93NUMPY\x01\x00v\x00"
          + b"{'descr': '<i8', 'fortran_order': False, 'shape': (3, 16, 47), }".ljust(117)
          + b"\n")
PAYLOAD = struct.Struct("<2256q")
ARCHIVE = EXPERIMENT / "evidence/50685170744/bilinear"
RESULT = EXPERIMENT / "source/result.json"


def extract(raw):
    if sha256(raw).hexdigest() != NPZ_SHA:
        raise ValueError("unexpected NPZ digest")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.namelist().count(MEMBER) != 1:
            raise ValueError("expected one 4,4,4 member")
        if archive.getinfo(MEMBER).file_size != len(HEADER) + PAYLOAD.size:
            raise ValueError("wrong NPY length")
        data = archive.read(MEMBER)
    if sha256(data).hexdigest() != NPY_SHA:
        raise ValueError("unexpected NPY digest")
    return data


def fixture_members():
    """Rebuild the expected uncompressed NPY from each term-major fixture."""
    catalog = json.loads(pinned("alphatensor-matmulcatalog-scheme.json", EXPECTED_SHA256))
    lines = pinned("alphatensor-4x4-f2-rank47.txt", TEXT_SHA).splitlines()
    if len(lines) != 4 or lines[0].split() != [b"4", b"4", b"4", b"47"]:
        raise ValueError("unexpected text dimensions")
    text = [list(map(int, line.split())) for line in lines[1:]]
    if any(len(row) != 47 * 16 for row in text):
        raise ValueError("unexpected text length")
    json_values = [v for key in "uvw" for row in zip(*catalog[key], strict=True) for v in row]
    text_values = [v for row in text for i in range(16) for v in row[i::16]]
    return {"catalog": HEADER + PAYLOAD.pack(*json_values),
            "text": HEADER + PAYLOAD.pack(*text_values)}


def decode(data):
    if not data.startswith(HEADER) or len(data) != len(HEADER) + PAYLOAD.size:
        raise ValueError("unexpected numeric NPY layout")
    values = PAYLOAD.unpack_from(data, len(HEADER))
    if any(v not in (0, 1) for v in values):
        raise ValueError("nonbinary factor")
    return {name: [list(values[i:i+47]) for i in range(start, start+752, 47)]
            for name, start in zip("UVW", (0, 752, 1504))}


def audit(data):
    factors = decode(data)
    for name, candidate in fixture_members().items():
        if candidate != data:
            raise ValueError(f"{name} disagrees with ordered NPY coefficients")
    if sha256(data).hexdigest() != NPY_SHA:
        raise ValueError("unexpected NPY digest")
    # Keep upstream W for Lean. Only the two row-major verifiers need a transpose.
    terms = [tuple(sum(factors[key][i][t] << i for i in range(16)) for key in "UVW")
             for t in range(47)]
    normal = dict(factors, W=[factors["W"][4*j+i] for i in range(4) for j in range(4)])
    challenge = bilinear.lean_source(terms)
    binding = json.loads((bilinear.REGISTRY / "lean-bindings.json").read_bytes())[bilinear.CLAIM]
    if sha256(challenge).hexdigest() != binding["statement_digest"]:
        raise ValueError("unreviewed challenge")
    for module in ("Challenge.lean", "Solution.lean"):
        if (ARCHIVE / "project" / module).read_bytes() != challenge:
            raise ValueError(f"source differs from archived {module}")
    result = {
        "experiment": "EXP-020-G",
        "source": f"https://github.com/google-deepmind/alphatensor/blob/{REVISION}/algorithms/factorizations_f2.npz",
        "npz_sha256": NPZ_SHA, "member": MEMBER, "npy_sha256": NPY_SHA,
        "shape": [3, 16, 47], "dtype": "<i8", "order": "C",
        "coefficients": 2256, "ones": sum(sum(row) for f in factors.values() for row in f),
        "catalog_sha256": EXPECTED_SHA256, "text_sha256": TEXT_SHA,
        "reconstructed_npy_bytes_matched_per_fixture": len(data),
        "ordered_terms": len(terms), "output_bit": "4*j+i",
        "tensor": verify_factorization(normal, expected_rank=47),
        "basis": verify_basis_products(normal, expected_rank=47),
        "orientation_control": basis.check_tables(terms, basis.text_masks()),
        "lean_claim": bilinear.CLAIM, "challenge_sha256": binding["statement_digest"],
        "archived_run": "50685170744",
        "report_sha256": sha256((ARCHIVE / "adapter.json").read_bytes()).hexdigest(),
        "record_sha256": sha256((ARCHIVE / "record.json").read_bytes()).hexdigest(),
        "proofs_executed_by_source_audit": False,
    }
    return result, challenge


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("npz", type=Path)
    parser.add_argument("--check", action="store_true", help="require the committed result")
    parser.add_argument("--emit-challenge", type=Path, help="write a new Lean file for AXIOM")
    args = parser.parse_args()
    try:
        result, challenge = audit(extract(args.npz.read_bytes()))
        output = json.dumps(result, indent=2) + "\n"
        if args.check and RESULT.read_bytes() != output.encode():
            raise ValueError("audit differs from committed result")
        if args.emit_challenge:
            with args.emit_challenge.open("xb") as target:
                target.write(challenge)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(output, end="")


if __name__ == "__main__":
    main()

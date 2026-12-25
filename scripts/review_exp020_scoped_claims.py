"""Independent finite declaration-content comparison; no Lean execution or external dataset."""
import argparse
import hashlib
import io
import itertools
import json
from pathlib import Path
import random
import re
import zipfile

from audit_exp020_archive import RUNS

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments/exp020-lean"
LEDGER = EXP / "review/scoped-claim-review.json"
if not __debug__:
    raise RuntimeError("Run the declaration checks without Python optimization")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--origin-zip-dir", type=Path, required=True)
parser.add_argument("--check", action="store_true", help="compare regenerated ledger to the checked-in snapshot")
args = parser.parse_args()
ZEN = args.origin_zip_dir
SHA = lambda b: hashlib.sha256(b).hexdigest()
M = [
    ("50598855042", "coefficient", "registry", "claim-exp020-c-a03-b30-c12", "Exp020.coefficient_A03_B30_C12",
     "For the exact 47 literal binary triples in the archived declaration, their product sum is congruent to zero modulo two. In the archived mask encoding these are the positions A[0,3], B[3,0], and C[1,2].",
     "The declaration itself proves literal parity, not the extraction of these coefficients from external data."),
    ("50598855042", "packed", "packed", "claim-exp020-d-packed-f2", "Exp020.packed_tensor",
     "The XOR of the 47 explicit natural-number products in the archived declaration equals its exact specified 4096-bit tensor word, using bit index 256*a+16*b+c.",
     "The theorem is a packed integer equality. Tensor-index interpretation and carry-free factor expansion are separate mathematical checks, not Lean source-data lineage."),
    ("50606046735", "basis", "basis", "claim-exp020-e-basis-f2", "Exp020.basis_products",
     "For all 256 enumerated row-major pairs (a,b) in 0..15, the archived 47 fixed 16-bit mask triples produce the same output as the stated matrix-unit rule, storing C[i,j] at bit 4*j+i.",
     "This theorem is a finite tuple equality, not a proof of arbitrary input matrices or of minimal rank."),
    ("50685170744", "bilinear", "bilinear", "claim-exp020-f-bilinear-f2", "Exp020F.all_products",
     "For any two finite lists of Fin 16 indices, with parity addition and repetitions allowed, the stated fixed 47 mask triples give the XOR sum of the declared pairwise matrix-unit products in catalog W order.",
     "The theorem quantifies over the declared list encoding; it does not prove extraction from the original published files, algorithmic novelty, efficiency, or rank optimality."),
]
records, texts = [], {}
for run, mode, local, cid, theorem, claim, limit in M:
    raw_manifest=(EXP/"evidence"/run/"manifest.json").read_bytes()
    assert SHA(raw_manifest)==RUNS[run][0]
    manifest=json.loads(raw_manifest)
    archive=ZEN/(run+".zip")
    assert archive.is_file() and not archive.is_symlink() and archive.stat().st_size <= 10 * 1024 * 1024
    raw=archive.read_bytes()
    assert SHA(raw)==manifest["original_zip_sha256"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        challenge=z.read(mode+"/project/Challenge.lean")
        solution=z.read(mode+"/project/Solution.lean")
        config=z.read(mode+"/project/comparator.json")
        raw_record=z.read(mode+"/record.json")
        raw_adapter=z.read(mode+"/adapter.json")
        axioms=z.read(mode+"/proof-axioms.txt").decode()
        r=json.loads(raw_record); report=json.loads(raw_adapter)
    c=json.loads(config)
    bind=json.loads((EXP/local/"lean-bindings.json").read_bytes())[cid]
    e=json.loads((EXP/local/"entities.json").read_bytes())["entities"][0]
    assert e["id"]==cid and e["type"]=="claim"
    assert c["theorem_names"]==[theorem]
    assert SHA(challenge)==bind["statement_digest"]==r["claim"]["statement_digest"]
    assert bind["config_sha256"]==[SHA(config)]
    chall=[x for x in r["verification"]["subject"] if x["role"]=="challenge"]
    sol=[x for x in r["verification"]["subject"] if x["role"]=="solution"]
    assert len(chall)==1==len(sol) and chall[0]["sha256"]==SHA(challenge) and sol[0]["sha256"]==SHA(solution)
    assert SHA(raw_adapter)==r["verification"]["report"]["sha256"]
    assert r["record_id"]=="cvr:lean:"+SHA(raw_adapter)
    assert r["verification"]["status"]=="ACCEPTED"==report["status"]
    assert r["claim"]["reference"]=={"kind":"library_entity","value":cid}
    comparator=report["comparator_report"]["report"]
    assert comparator["compare_statements"]["judgement"]=="success"
    assert comparator["check_axioms"]["judgement"]=="success"
    kernels=comparator["kernel_reports"]
    assert set(kernels)=={"Lean default","Lean paranoid","nanoda","lean4lean","con-leche","con-ron"} and all(k["judgement"]=="success" for k in kernels.values())
    text=challenge.decode()
    if mode in {"coefficient","packed"}:
        assert text.rsplit(":= by",1)[0]==solution.decode().rsplit(":= by",1)[0]
    else:
        assert challenge==solution
    texts[mode]=text
    records.append({
        "candidate_claim_id":cid,"theorem":theorem,"proposed_exact_scope":claim,
        "recorded_status":"ACCEPTED","review_disposition":"pending_human_or_external_independent_scoped_claim_review",
        "statement_sha256":SHA(challenge),"solution_sha256":SHA(solution),"configuration_sha256":SHA(config),
        "record_id":r["record_id"],"record_sha256":SHA(raw_record),"adapter_sha256":SHA(raw_adapter),
        "source_run":manifest["run"],"artifact_id":manifest["artifact_id"],"zip_sha256":SHA(raw),
        "original_zip_challenge_path":mode+"/project/Challenge.lean",
        "original_zip_dependency_report_path":mode+"/proof-axioms.txt",
        "local_claim_proposal":e["title"],"original_lean_axioms_report":axioms.strip().splitlines(),
        "scope_exclusion":limit,"remaining_obligations":[
             "Independent external/human review of the proposed scientific wording and exact statement-to-claim scope.",
             "Create a distinct canonical claim/discovery identity under the project's schema; do not relabel to the broad rank-47 claim.",
             "Explicitly review and approve canonical statement and comparator configuration binding; separately retain provenance and raw artifacts.",
             "Approve a separate canonical admission decision under the reviewed Lean intake policy; no automatic status change.",
        ],"canonical_promotion_authorized":False,
    })

# Independently parse literal term lists from the ORIGINAL Lean challenge bytes.
c=[tuple(map(int,m)) for m in re.findall(r"\(([01]) \* ([01]) \* ([01])\)",texts["coefficient"])]
d=[tuple(int(x,16) for x in m) for m in re.findall(r"\((0x[0-9a-f]+) \* (0x[0-9a-f]+) \* (0x[0-9a-f]+)\)",texts["packed"])]
e=[tuple(int(x,16) for x in m) for m in re.findall(r"\(term (0x[0-9a-f]+) (0x[0-9a-f]+) (0x[0-9a-f]+)\)",texts["basis"])]
f=[tuple(int(x,16) for x in m) for m in re.findall(r"\((0x[0-9a-f]+), (0x[0-9a-f]+), (0x[0-9a-f]+)\)",texts["bilinear"])]
assert len(c)==len(d)==len(e)==len(f)==47 and e==f
assert all(0<=v<65536 for t in e for v in t)
def unstride(word, stride):
    positions=[i for i in range(word.bit_length()) if word>>i&1]
    assert all(p%stride==0 and 0<=p//stride<16 for p in positions)
    return sum(1<<(p//stride) for p in positions)
def transpose(mask):
    return sum(1<<(4*j+i) for i in range(4) for j in range(4) if mask>>(4*i+j)&1)
d_masks=[(unstride(u,256),unstride(v,16),transpose(unstride(w,1))) for u,v,w in d]
assert d_masks==e
assert c==[(u>>3&1,v>>12&1,w>>9&1) for u,v,w in e]
active=[i for i,t in enumerate(c) if all(t)]
assert len(active)==6 and len(active)%2==0
target=int(re.findall(r"0x[0-9a-f]+",texts["packed"])[-1],16)
xor=0
for u,v,w in d:
    p=u*v*w
    assert 0<=p<1<<4096
    xor ^= p
reference=sum(1<<(256*(4*i+k)+16*(4*k+j)+4*i+j)
              for i,k,j in itertools.product(range(4),repeat=3))
assert xor==reference==target and target.bit_count()==64
# Check the printed grid really enumerates each input index 0..15 once.
rowline=next(x for x in texts["basis"].splitlines() if "let row :=" in x)
gridline=next(x for x in texts["basis"].splitlines() if "let grid :=" in x)
assert sorted(map(int,re.findall(r"f a (\d+)",rowline)))==list(range(16))
assert sorted(map(int,re.findall(r"row f (\d+)",gridline)))==list(range(16))
def scheme(a,b):
    out=0
    for u,v,w in e:
        if (u&a).bit_count()%2 and (v&b).bit_count()%2: out^=w
    return out
def schoolbook(a,b):
    out=0
    for i,j in itertools.product(range(4),repeat=2):
        bit=0
        for k in range(4): bit^=(a>>(4*i+k)&1)&(b>>(4*k+j)&1)
        if bit: out|=1<<(4*j+i)
    return out
assert all(scheme(1<<a,1<<b)==schoolbook(1<<a,1<<b) for a,b in itertools.product(range(16),repeat=2))
# Direct list representation controls; finite sampled checks are not a proof.
def listmask(values):
    out=0
    for v in values:out^=1<<v
    return out
rng=random.Random(20261225)
pairs=[([],[]),([],list(range(16))),([3,3],[12]),([3],[12,12]),(list(range(16)),list(range(16)))]
for _ in range(64):
    pairs.append(([rng.randrange(16) for _ in range(rng.randrange(33))],
                  [rng.randrange(16) for _ in range(rng.randrange(33))]))
assert all(scheme(listmask(a),listmask(b))==schoolbook(listmask(a),listmask(b)) for a,b in pairs)
result = json.dumps({
    "format":"LIBRARY-EXP020-SCOPED-CLAIM-REVIEW/0.1",
    "classification":"independent declaration-content review; candidate decision ledger only",
    "source_basis":"original archived Lean Challenge/Solution/config/adapter/record bytes from three previously verified ZIPs",
    "checks":{"four_record_bindings_verified":4,"six_recorded_kernels_per_candidate":True,
              "ordered_mask_triples_match_across_D_E_F":47,"C_literal_triples_match_mask_positions":47,
              "C_active_term_indices_zero_based":active,"C_parity":0,"D_exact_packed_word_matches":True,
              "D_reference_word_set_bits":64,"E_basis_pairs_direct_schoolbook":256,
              "E_output_bits_direct_schoolbook":4096,"F_sampled_list_pairs_direct_schoolbook":len(pairs),
              "F_sampling_seed":20261225,"F_sampled_list_pairs_proof":False},
    "candidates":records,"control_disposition":"REJECTED alternate theorem remains negative-control-only, not a contradiction of the original claim",
    "canonical_registry_modified":False,"canonical_promotion_authorized":False,
    "proofs_executed":False,"scientific_truth_established":False,
    "limitations":["No external original factor dataset was read or verified by this declaration-only check.",
                   "The four archived Lean declarations encode related arithmetic, not four independent scientific discoveries.",
                   "The recorded historical kernel judgments are corroborated evidence, not proof replay during this review.",
                   "No proof of global rank optimality, underlying data provenance, novelty or runtime performance.",
                   "The F sample controls are not substitutes for the archived universally quantified Lean proof or independent external claim adjudication."],
},indent=2,ensure_ascii=False) + "\n"
if args.check:
    if result.encode("utf-8") != LEDGER.read_bytes():
        raise SystemExit("Scoped candidate review ledger differs from regenerated evidence")
    print("Scoped candidate review ledger matches pinned declarations")
else:
    print(result, end="")

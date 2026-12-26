#!/usr/bin/env python3
"""Local public-fixture interoperability, not proof or canonical admission."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

# Independently frozen public merge commits and trees; replay stays on #108.
CHECKOUTS = (
    ("library", "c0b65e22f72f959687f38e7d6313181f594ca498", "492a44eb91877d6b2de63c68cdaa88a5dc5e6ac6", "scripts/public_reference_packet.py", "c99e9c7c099b602754bb386d6342adfa42154b39"),
    ("noema", "032d695c7294114602e23fe3c5685d3602769fa5", "87d44bb1f2dcb78f7cceb75b0bb15d90f7efcbb8", "experiments/public-library-handoff-017/handoff.py", "d0860e1cab9c0fd4164b83dc5744f8141eb5d8d1"),
    ("axiom", "f52d1adeafdaa5966ca62b3c2e88f99470ffb224", "a8000bde639efe8633825350af6d0c7fc30f75c4", "research/public-report-handoff/public_report_handoff.py", "b4a53815a68070d455307d7c2c16223eddc2ea63"),
    ("baseline", "b0cb3ba999374df543868e87cad49f4fbf9003a3", "b9c4f9c87e5f0961c43cfcba4387a0ab3608f7e1", None, None),
)
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "GIT_OPTIONAL_LOCKS": "0"}
def sha(raw): return hashlib.sha256(raw).hexdigest()
def need(x,reason):
    if not x: raise ValueError(reason)
def run(args, cwd, raw=None):
    return subprocess.run([str(x) for x in args], cwd=cwd, input=raw,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV, timeout=30)
def blob(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
def get_module(path):
    spec=importlib.util.spec_from_file_location("public_fixed_axiom",path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def verify_checkout(root, spec):
    role, commit, tree, relative, expected_blob = spec
    def git(*args):
        p=run(["git", "-C", root, *args], cwd=root)
        need(p.returncode==0 and not p.stderr, role+": git read refused")
        return p.stdout
    need(git("rev-parse", "HEAD").decode().strip()==commit, role+": wrong commit")
    need(git("rev-parse", "HEAD^{tree}").decode().strip()==tree, role+": wrong tree")
    need(git("status", "--porcelain", "--untracked-files=all")==b"", role+": dirty checkout")
    if relative is not None:
        path=root/relative
        need(path.resolve()==path and path.is_file(), role+": invalid source path")
        need(blob(path.read_bytes())==expected_blob, role+": source blob mismatch")
        need(git("rev-parse", "HEAD:"+relative).decode().strip()==expected_blob, role+": committed blob mismatch")
    return root

def execute(library, noema, axiom, baseline):
    # All four caller-supplied trusted roots are validated before importing or running project code.
    roots=tuple(Path(p).resolve() for p in (library,noema,axiom,baseline))
    LIB, NOEMA, AXIOM, PINNED = [verify_checkout(p,spec) for p,spec in zip(roots,CHECKOUTS,strict=True)]
    PRODUCER=LIB/CHECKOUTS[0][3]
    CONSUMER=NOEMA/CHECKOUTS[1][3]
    VERIFIER=AXIOM/CHECKOUTS[2][3]
    v=get_module(VERIFIER)
    v.checkout(PINNED,v.AXIOM_HEAD)
    encoded=run([sys.executable,"-B",PRODUCER],cwd=LIB)
    need(encoded.returncode==0 and not encoded.stderr,"Library packet refused")
    envelope=encoded.stdout
    need(len(envelope)==14896 and sha(envelope)=="24912446852484b1a34c81ffbbc986d5288d29ed0460659eeb0f946a0950b49c","packet pin mismatch")
    launches=0
    base=PINNED/Path(v.REPORT_PATH).parent
    original=(PINNED/v.REPORT_PATH).read_bytes()
    need(sha(original)==v.REPORT_SHA and sha((base/"replay.py").read_bytes())==v.REPLAY_SHA and sha((base/"source-metadata.json").read_bytes())==v.METADATA_SHA,"native files not pinned")
    def replay():
        nonlocal launches
        launches+=1
        p=subprocess.run([sys.executable,"-B",str(base/"replay.py"),"--source-metadata",str(base/"source-metadata.json")],
            cwd=PINNED, env={**ENV,"PYTHONPATH":str(PINNED/"src")}, stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=True)
        need(not p.stderr,"unexpected replay stderr")
        return p.stdout
    negatives={}
    with tempfile.TemporaryDirectory(prefix="claim-check-evidence-") as temp:
        dest=Path(temp)/"recovered"
        p=run([sys.executable,"-B",CONSUMER,"consume","--output",dest],cwd=NOEMA,raw=envelope)
        need(p.returncode==0 and not p.stderr,"NOEMA receive failed")
        receipt=json.loads(p.stdout)
        need(receipt["status"]=="MATCH" and receipt["receipt"]["matched_artifact_count"]==2
             and all(v is False for v in receipt["authority"].values()),"transport scope mismatch")
        reference=(dest/"received-reference.json").read_bytes()
        report=(dest/"received-archived-report.json").read_bytes()
        need(reference!=report and len(reference)==3832 and sha(reference)==v.RESOLVER_STDOUT_SHA
             and report==original,"decoded objects mismatch")
        ref=v.resolve_pinned_stdout(reference)
        # Native check consumes bytes actually recovered by the NOEMA receiver.
        outcome=v.run_case(ref,report,original,replay)
        need(outcome["decision"]=="PINNED_REPORT_REPLAY_MATCH" and launches==1,"native positive mismatch")
        # No raw material leaves this temp directory or appears in the receipt.
        bad=bytearray(envelope);bad[len(bad)//2]^=1
        refusal=run([sys.executable,"-B",CONSUMER,"consume"],cwd=NOEMA,raw=bytes(bad))
        need(refusal.returncode!=0 and not refusal.stdout and launches==1,"tampered transport not refused")
        negatives["tampered_envelope"]={"decision":"REFUSED","stage":"NOEMA","native_started":False}
        def refused(label, changed, source, archived, reason):
            before=launches;res=v.run_case(changed,source,archived,replay)
            need(res=={"decision":"REFUSED","reason":reason,"native_replay_started":False} and launches==before,label)
            negatives[label]={"decision":"REFUSED","stage":"AXIOM","native_started":False,"reason":reason}
        refused("changed_recovered_report",ref,report+b" ",original,"SOURCE_BYTES_MISMATCH")
        forged=copy.deepcopy(ref);forged["archived_reports"][0]["recorded_scope"]="Synthetic forged authority"
        refused("forged_scope",forged,report,original,"PROVIDER_SCOPE_PIN_MISMATCH")
        old_flag=b'"scientific_truth_established": false'
        new_flag=b'"scientific_truth_established": true '
        need(reference.count(old_flag)==1 and len(old_flag)==len(new_flag),"authority flag layout changed")
        forged_raw=reference.replace(old_flag,new_flag,1)
        need(len(forged_raw)==len(reference) and json.loads(forged_raw)["scientific_truth_established"] is True,
             "authority-only mutation failed")
        before=launches
        try:v.resolve_pinned_stdout(forged_raw)
        except ValueError as exc:
            need(str(exc)=="RESOLVER_STDOUT_PIN_MISMATCH" and launches==before,"authority pin refusal wrong")
        else: raise ValueError("forged authority admitted")
        negatives["forged_authority"]={"decision":"REFUSED","stage":"AXIOM","native_started":False,"reason":"RESOLVER_STDOUT_PIN_MISMATCH"}
        wrong={**ref,"source_url":v.REPORT_URL.replace(v.REPORT_COMMIT,v.AXIOM_HEAD)}
        refused("wrong_source_commit",wrong,report,original,"REPORT_VERSION_MISMATCH")
        refused("changed_archive",ref,report,original+b" ","ARCHIVE_BYTES_MISMATCH")
        need(launches==1, "negative launched native replay")
    v.checkout(PINNED,v.AXIOM_HEAD)
    for p,spec in zip(roots,CHECKOUTS,strict=True):verify_checkout(p,spec)
    return {"format":"CLAIM-CHECK-EVIDENCE-FIXED-020/0.1",
          "transport": {"status":"MATCH","matched":2,"envelope_bytes":len(envelope),
                        "reference_sha256":sha(reference),"report_sha256":sha(report)},
          "native": {"decision":outcome["decision"],"rank_results":outcome["native_results"],
                     "report_sha256":outcome["report_sha256"],"scope":"exact rational matrix rank only"},
          "negative_controls":negatives,"native_launches":launches,"registry_mutated":False,
          "source_identity_authenticated":False,"scientific_truth_established":False,
          "scientific_dependency_inferred":False,"canonical_promotion_authorized":False,
          "lean_comparator_executed":False,"network_used":False}
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    for role, *_ in CHECKOUTS:
        cli.add_argument("--"+role, required=True,type=Path,help="exact authorized local "+role+" checkout")
    args=cli.parse_args()
    try:
        result=execute(args.library,args.noema,args.axiom,args.baseline)
        print(json.dumps(result,sort_keys=True,indent=2))
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        cli.exit(2,"Fixed interoperability check refused: "+str(exc)+"\n")
if __name__=="__main__":main()

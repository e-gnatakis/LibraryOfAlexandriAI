#!/usr/bin/env python3
"""Component-level recorded license and selected raw source inspections; no reuse verdict."""
import argparse,json,sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from inspect_evidence import ROOT,checked,read_json,read_local,require
from validate_registry import schema_errors
from source_impact import PINS
BASE="examples/license-inventory/"
REGISTRY="a407a0d4c0dd60f47f81a1dfa2e081de2e9b482bd482d2b2fd53ef23a6f9a65b"
FROZEN="5b197fb8b19837ab9001d6b42cec0c73d1369d25b5b95f9607b30645d7476355"
FOLLOW="4099c98cb63cdd544e125f7de4a88609e415a326cee3c234643c635dabab3e0e"
INSPECTION="890b2c9da05163ec9823d569baf2a33abde6702c856279a8fabe741f9f01e969"
def digest(raw):return sha256(raw).hexdigest()
def encode(d):return (json.dumps(d,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=2)+"\n").encode()
def sources():
    frozen=read_json(checked(ROOT,BASE+"frozen-targets.json",FROZEN))
    follow=read_json(checked(ROOT,BASE+"followup-targets.json",FOLLOW))
    report=read_json(checked(ROOT,BASE+"source-inspection.json",INSPECTION))
    specs=frozen["source_targets"]+follow["source_targets"]
    require(len(specs)==len(report["sources"]) and report["legal_reuse_authorized"] is False,"unexpected inspection scope")
    for n,(s,r) in enumerate(zip(specs,report["sources"],strict=True)):
        require(r["cache_file"]==str(n) and all(s[k]==r[k] for k in ("repository_id","commit","file"))
                and r["source_url"]=="https://raw.githubusercontent.com/"+s["owner_repo"]+"/"+s["commit"]+"/"+s["file"],"source locator differs")
        targets=s["checks"]+[t for t in follow["additional_checks"] if t["target_index"]==n]
        require(len(targets)==len(r["checks"]),"inspection check count differs")
        for t,c in zip(targets,r["checks"],strict=True):
            require(t["component"]==c["component"] and c["lines"]==(t["lines"] or [1,r["line_count"]]) and t["keywords"]==[m["marker"] for m in c["markers"]],"inspection marker/locator differs")
    return frozen,report
def recheck(directory):
    _,report=sources()
    for r in report["sources"]:
        raw=read_local(directory,r["cache_file"]);require(len(raw)==r["bytes"] and digest(raw)==r["sha256"],"source raw byte pin differs")
        lines=raw.decode().splitlines();require(len(lines)==r["line_count"],"source line count differs")
        for c in r["checks"]:
            start,end=c["lines"];require(1<=start<=end<=len(lines),"invalid line locator")
            subset=lines[start-1:end]
            require(digest(("\n".join(subset)+"\n").encode())==c["normalized_lines_sha256"],"source locator digest differs")
            require(all(m["matched"]==any(m["marker"].casefold() in line.casefold() for line in subset) for m in c["markers"]),"source marker outcome differs")
    return {"status":"MATCHES_RECORDED_SOURCE_BYTES_AND_LOCATORS","files_checked":len(report["sources"]),"legal_reuse_authorized":False,"source_inspection_sha256":INSPECTION}
def inventory(root=ROOT,query=None):
    raw=checked(root,"registry/repositories.json",REGISTRY);doc=read_json(raw)
    schema=read_json(checked(root,"registry/schema.json",PINS["schema.json"]))
    require(not schema_errors(doc,schema,"repositories"),"registry schema invalid")
    d,report=sources();repos=doc["repositories"]
    require(len(repos)==d["repositories"] and len({r["id"] for r in repos})==len(repos),"unexpected registry count or duplicate IDs")
    rows=[]
    for r in sorted(repos,key=lambda x:x["id"]):
        license=r["license"]
        for j,c in enumerate(license["components"]):
            refs=[{"cache_file":s["cache_file"],"source_kind":s["source_kind"],"source_url":s["source_url"],"source_sha256":s["sha256"],"inspection_note":s["inspection_note"],"checks":[check for check in s["checks"] if check["component"]==c["scope"]]}
                  for s in report["sources"] if s["repository_id"]==r["id"] and s["commit"]==license["source_commit"] and any(check["component"]==c["scope"] for check in s["checks"])]
            spdx=c["spdx"];flags=[]
            if license["status"]=="mixed":flags.append("mixed_component_scope")
            if license["status"]=="confirmed_with_restrictions":flags.append("separate_terms_recorded")
            if spdx=="NOASSERTION":flags.append("unresolved_component_terms")
            if "-NC" in spdx:flags.append("recorded_noncommercial_expression")
            if " OR " in spdx:flags.append("alternative_terms_recorded")
            rows.append({"repository_id":r["id"],"title":r["title"],"repository_status":r["record_status"],"recorded_license_status":license["status"],
                         "component_index":j,"component_scope":c["scope"],"recorded_spdx":spdx,"source_commit":license["source_commit"],"recorded_source_url":c["source_url"],
                         "inspection_state":"SELECTED_SOURCE_BYTES_INSPECTED" if refs else "RECORDED_METADATA_ONLY",
                         "inspection_references":refs,"review_flags":flags,"recorded_review_notes":r["review_notes"],"legal_reuse_authorized":False})
    counts=dict(sorted(Counter(r["license"]["status"] for r in repos).items()))
    require(len(rows)==d["components"] and counts==d["recorded_status_counts"] and sum(r["recorded_spdx"]=="NOASSERTION" for r in rows)==d["expected_noassertion_components"],"frozen component totals differ")
    filtered=rows if query is None else [r for r in rows if query.casefold() in " ".join((r["repository_id"],r["title"],r["component_scope"],r["recorded_spdx"],r["recorded_license_status"],r["inspection_state"]," ".join(r["review_flags"]))).casefold()]
    return {"format":"LIBRARY-COMPONENT-LICENSE-INVENTORY/0.1","query":query,"registry_sha256":REGISTRY,"source_inspection_sha256":INSPECTION,
      "repository_count":len(repos),"component_count":len(rows),"recorded_repository_status_counts":counts,"selected_inspected_components":sum(bool(r["inspection_references"]) for r in rows),
      "selected_inspected_files":len(report["sources"]),"returned_components":len(filtered),"components":filtered,
      "legal_reuse_authorized":False,"repo_wide_license_inferred":False,"project_license_assigned":False,
      "limitations":["Recorded SPDX declarations are component-specific and not legal approval.","Selected exact source bytes inspected previously; inventory does not fetch or recheck them.","NOASSERTION and separate third-party or dataset terms remain unresolved.","Uninspected components are recorded metadata only. Source text is not bundled."]}
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="action",required=True)
    for act in ("inventory","review"):
        p=sub.add_parser(act);p.add_argument("--query")
    p=sub.add_parser("recheck");p.add_argument("--source-dir",type=Path,required=True)
    args=parser.parse_args()
    try:
        if args.action=="recheck":sys.stdout.buffer.write(encode(recheck(args.source_dir)));return
        d=inventory(query=args.query)
        if args.action=="review":
            print(f'{d["returned_components"]} of {d["component_count"]} components; recorded declarations, not reuse approval.')
            for row in d["components"]:
                print(row["repository_id"],"·",row["component_scope"],"·",row["recorded_spdx"],"·",row["inspection_state"])
                print(" Source:",row["recorded_source_url"]);print(" Review flags:",", ".join(row["review_flags"]) or "file-level review still required")
        else:sys.stdout.buffer.write(encode(d))
    except (OSError,ValueError,TypeError,KeyError) as exc:parser.exit(2,f"License inventory rejected: {exc}\n")
if __name__=="__main__":main()

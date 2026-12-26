"""Build v0.3 static claim dossiers with a fixed, typed auxiliary evidence section."""
import argparse
from pathlib import Path

from build_claim_export import snapshot, encode, digest, file_record, SOURCES, SCHEMAS
from inspect_evidence import ROOT, read_local, read_json, require
from auxiliary_claim_catalog import CATALOG


def snapshot_v03():
    files = snapshot()
    index = read_json(files["index.json"])
    require(index["canonical_records_in_registry"]==0,"current v0.3 profile requires empty canonical registry")
    bundles={claim:load() for claim,load in CATALOG.items()}
    require(set(bundles)<= {row["claim_id"] for row in index["claims"]},"missing reviewed auxiliary claim")
    for row in index["claims"]:
        dossier=read_json(files[row["path"]])
        require(dossier["canonical_records_for_claim"]==[],"unexpected canonical records")
        dossier["format"]="LIBRARY-CLAIM-EVIDENCE/0.3"
        dossier["auxiliary_evidence"]=[bundles[row["claim_id"]][0]] if row["claim_id"] in bundles else []
        raw=encode(dossier)
        files[row["path"]]=raw
        row.update(file_record(row["path"],raw))
    for name in SCHEMAS:
        files[name]=read_local(ROOT,"registry/export-schemas-v03/"+name)
    index["schema_files"]=[file_record(name,files[name]) for name in SCHEMAS]
    index["format"]="LIBRARY-READONLY-INDEX/0.3"
    index["generator_sources"]=[{"path":p,"sha256":digest(read_local(ROOT,p))} for p in
          (*SOURCES,"scripts/build_claim_export_v03.py","scripts/auxiliary_claim_evidence.py","scripts/auxiliary_claim_catalog.py")]
    index["limitations"].append("Typed auxiliary records are reviewed archived transport evidence only; no replay or canonical claim binding by API.")
    for descriptor, auxiliary in bundles.values():
        require(not (set(auxiliary) & set(files)),"overlapping reviewed auxiliary paths")
        files.update(auxiliary)
    files["index.json"]=encode(index)
    return files


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    try:
        target=args.destination.resolve()
        require(not target.is_relative_to(ROOT) and not args.destination.is_symlink(),
                "choose new destination outside repository")
        require(target.parent.is_dir() and not target.exists(),"destination must be new with existing parent")
        files=snapshot_v03()
        target.mkdir()
        for path,raw in sorted(files.items()):
            dest=target/"v0.3"/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open("xb") as f:f.write(raw)
        print(encode({"format":"LIBRARY-READONLY-INDEX/0.3","index_sha256":digest(files["index.json"]),
                      "files":len(files),"claims":sum(path.startswith("claims/") for path in files)}).decode(),end="")
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,f"Static v0.3 export rejected: {exc}\n")


if __name__=="__main__":
    main()

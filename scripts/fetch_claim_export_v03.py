"""Fetch the versioned static API and validate reviewed auxiliary artifact bytes, not replay."""
import argparse
import base64
from http.client import HTTPException
import sys
from urllib.parse import urlsplit, urlunsplit

from fetch_claim_export import (get, validate, validate_dossier_consistency, digest,
                                MAX_INDEX, MAX_DOSSIER, ID)
from build_claim_export import encode
from export_claim_evidence import export_claim
from inspect_evidence import ROOT, read_local, read_json, require
from auxiliary_claim_catalog import CATALOG


def base_url(url):
    p=urlsplit(url)
    require(p.hostname and p.username is None and p.password is None and not p.query and not p.fragment,
            "invalid index URL credentials/query/fragment")
    require(p.scheme=="https" or (p.scheme=="http" and p.hostname in ("127.0.0.1","::1","localhost")),
            "HTTPS required except explicit loopback preview")
    require(p.path.endswith("/v0.3/index.json") and all(x not in (".","..") for x in p.path.split("/"))
            and "%" not in p.path and "\\" not in p.path,"expected versioned index URL")
    return urlunsplit((p.scheme,p.netloc,p.path.removesuffix("index.json"),"",""))


def fetch(url,pin,claim=None,include=False):
    base=base_url(url)
    schemas={name:read_local(ROOT,"registry/export-schemas-v03/"+name)
             for name in ("index.schema.json","dossier.schema.json")}
    raw=get(url,pin,MAX_INDEX)
    index=validate(raw,schemas["index.schema.json"])
    require(index["canonical_records_in_registry"]==0,"nonzero canonical verification unsupported")
    rows=index["schema_files"]
    require(len(rows)==len(schemas) and {r["path"] for r in rows}==set(schemas)
            and all(r["sha256"]==digest(schemas[r["path"]]) and r["size_bytes"]==len(schemas[r["path"]]) for r in rows),
            "index schema pins differ from trusted consumer schemas")
    rows=index["claims"]
    ids={r["claim_id"] for r in rows}
    require(rows and len(ids)==len({r["discovery_id"] for r in rows})==len(rows),"duplicate or empty claim IDs")
    for row in rows:
        require(ID.fullmatch(row["claim_id"]) and row["path"]==f"claims/{row['claim_id']}.json"
                and 0<row["size_bytes"]<=MAX_DOSSIER,"invalid pinned claim path or size")
    if claim is None:
        require(not include,"include-auxiliary requires an exact claim")
        return raw
    require(claim in ids,"unknown exact claim ID")
    row=next(r for r in rows if r["claim_id"]==claim)
    raw=get(base+row["path"],row["sha256"],MAX_DOSSIER,row["size_bytes"])
    dossier=validate(raw,schemas["dossier.schema.json"])
    entity=dossier["claim_entity"]
    require(entity["type"]=="claim" and entity["id"]==claim and entity["discovery_id"]==row["discovery_id"]
            and dossier["discovery"]["id"]==row["discovery_id"] and entity["title"]==row["title"]
            and dossier["registry_sources"]==index["registry_sources"] and dossier["canonical_records_in_registry"]==0
            and dossier["canonical_records_for_claim"]==[] and dossier["preserved_replay"] is None,
            "dossier identity, canonical boundary or snapshot differs")
    validate_dossier_consistency(dossier)
    for item in dossier["staged_evidence"]["exact_target"]:
        require(item.get("claim_id")==claim and item.get("canonical_promotion_authorized") is False,
                "unexpected exact experimental binding")
    for item in dossier["staged_evidence"]["topic_only"]:
        require(item.get("topic_navigation_id")==claim and item.get("claim_id")!=claim
                and item.get("canonical_promotion_authorized") is False,"unexpected topic-only binding")
    artifacts=[]
    if claim in CATALOG:
        expected, known=CATALOG[claim]()
        require(dossier["auxiliary_evidence"]==[expected],"auxiliary descriptor differs from reviewed profile")
        # This fixed profile is tied to the exact reviewed discovery and
        # registry source snapshot, not merely a reusable claim ID.
        trusted = export_claim(claim)
        require(encode({k:v for k,v in dossier.items() if k not in ("format","auxiliary_evidence")})
                == encode({k:v for k,v in trusted.items() if k!="format"}),
                "Reviewed auxiliary dossier differs from trusted local evidence snapshot")
        # Use fixed reviewed paths, not any paths selected by received content.
        for item in expected["files"]:
            received=get(base+item["path"],item["sha256"],MAX_DOSSIER,item["size_bytes"])
            require(received==known[item["path"]],"auxiliary artifact differs from reviewed archive")
            artifacts.append({**item,"document":read_json(received),
                              "raw_base64":base64.b64encode(received).decode("ascii")})
    else:
        require(dossier["auxiliary_evidence"]==[],"unexpected auxiliary evidence")
    if not include:
        return raw
    return encode({"format":"LIBRARY-AUXILIARY-RETRIEVAL/0.2","dossier":dossier,"artifacts":artifacts,
                   "replay_performed_by_api":False,"canonical_promotion_authorized":False})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index_url")
    parser.add_argument("--index-sha256",required=True)
    parser.add_argument("--claim")
    parser.add_argument("--include-auxiliary",action="store_true")
    args=parser.parse_args()
    try:
        sys.stdout.buffer.write(fetch(args.index_url,args.index_sha256,args.claim,args.include_auxiliary))
    except (ValueError,KeyError,TypeError,OSError,HTTPException) as exc:
        parser.exit(2,f"Auxiliary fetch rejected: {exc}\n")


if __name__=="__main__":
    main()

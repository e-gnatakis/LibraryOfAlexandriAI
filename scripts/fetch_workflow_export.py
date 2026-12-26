"""Fetch the fixed archive workflow API without executing AXIOM."""
import argparse
from http.client import HTTPException
import sys
from urllib.parse import urlsplit,urlunsplit

from inspect_evidence import require
from claim_research_packet import MAX_PACKET,digest
from fetch_claim_export import get
from build_workflow_export import snapshot,MAX_INDEX,VERSION
from mixed_workflow_catalog import PINS


def base_url(url):
    p=urlsplit(url)
    require(p.hostname and p.username is None and p.password is None and not p.query and not p.fragment,
            "invalid index URL credentials/query/fragment")
    require(p.scheme=="https" or (p.scheme=="http" and p.hostname in ("127.0.0.1","::1","localhost")),
            "HTTPS required except explicit loopback preview")
    require(p.path.endswith("/"+VERSION+"/index.json") and all(x not in (".","..") for x in p.path.split("/"))
            and "%" not in p.path and "\\" not in p.path,"expected versioned workflow index URL")
    return urlunsplit((p.scheme,p.netloc,p.path.removesuffix("index.json"),"",""))


def fetch(url,pin,variant=None):
    base=base_url(url)
    require(variant is None or variant in PINS,"unknown reviewed workflow variant")
    trusted=snapshot()
    raw=get(url,pin,MAX_INDEX)
    # Exact canonical comparison rejects malformed data, repinned path/status
    # changes and stale local snapshots. Never parse received JSON or use its paths.
    require(raw==trusted["index.json"],"workflow index differs from trusted local archive")
    if variant is None:return raw
    path=f"packets/{variant}.json"
    expected=trusted[path]
    raw=get(base+path,digest(expected),MAX_PACKET,len(expected))
    require(raw==expected,"workflow packet differs from trusted local archive")
    return raw


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index_url")
    parser.add_argument("--index-sha256",required=True)
    parser.add_argument("--variant",choices=list(PINS))
    args=parser.parse_args()
    try:sys.stdout.buffer.write(fetch(args.index_url,args.index_sha256,args.variant))
    except (OSError,ValueError,TypeError,KeyError,HTTPException) as exc:
        parser.exit(2,f"Workflow fetch rejected: {exc}\n")

if __name__=="__main__":main()

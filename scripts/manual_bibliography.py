#!/usr/bin/env python3
"""Offline, candidate-only manual official-web bibliographic observations.

Reuses the paper inbox's bounded JSON/identifier/date/link normalizers.
Does not read a provider response, access a URL, create a scientific claim,
follow source paths, or mutate the canonical registry.
"""
import argparse
from datetime import datetime
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit
from jsonschema import Draft202012Validator, ValidationError
from inspect_evidence import ROOT, checked, require, read_json, read_local
import paper_inbox as p

FORMAT="LIBRARY-MANUAL-BIBLIOGRAPHIC-NOTE/0.2"
SCHEMA_PATH="registry/manual-bibliographic-note-0.2.schema.json"
SCHEMA_PIN="0ae92d486e61e3500707781f85ea9584ddb08eba51f1ea4e53c1438fd6b37d53"
MAX_NOTE=32768
MAX_NOTES=20
MAX_QUEUE=1024*1024


def text(value,limit):
    require(isinstance(value,str) and not any(unicodedata.category(x) in {"Cc","Cf","Cs","Zl","Zp"} for x in value),
            "unsafe metadata text")
    return p.clean(value,limit)


def https(value):
    require(p.link(value) is not None and value.startswith("https://"),"explicit HTTPS metadata source required")
    return value


def date_value(event,value,observed):
    if event=="version_submitted":
        stamp=p.utc(value)
        require(stamp<=observed,"version submission is after observation")
    elif event=="original_issue" and re.fullmatch(r"[0-9]{4}",value):
        require(1000<=int(value)<=observed.year,"invalid issue year")
    else:
        if len(value)==20:
            require(p.utc(value)<=observed,"publication is after observation")
        else:
            require(p.day(value) is not None and datetime.fromisoformat(value).date()<=observed.date(),
                    "publication is after observation")
    return value


def normalize(raw):
    note=p.decode(raw,MAX_NOTE)
    schema=read_json(checked(ROOT,SCHEMA_PATH,SCHEMA_PIN))
    Draft202012Validator(schema).validate(note)
    identity=note["identity"]
    if identity.startswith("doi:"):
        ident="doi:"+p.doi(identity[4:])
    elif identity.startswith("arxiv:"):
        ident="arxiv:"+p.arxiv_id(identity[6:])
    else:
        raise ValueError("supported identity is DOI or exact arXiv version")
    declared=p.doi(note["declared_doi"])
    if ident.startswith("doi:"):
        require(declared is None or declared==ident[4:],"conflicting declared DOI")
    source=note["source"]
    observed=p.utc(source["observed_utc"])
    url=https(source["url"])
    host=urlsplit(url).hostname.rstrip(".").lower()
    if source["role"]=="preprint-metadata" or host=="arxiv.org" or host.endswith(".arxiv.org"):
        require(source["role"]=="preprint-metadata" and ident.startswith("arxiv:") and
                url=="https://arxiv.org/abs/"+ident[6:],
                "arXiv metadata must bind the exact version URL and role")
    require((note["kind"]=="preprint") or not ident.startswith("arxiv:"),
            "arXiv version metadata must retain preprint scope")
    events={}
    for entry in note["date_events"]:
        event=entry["event"]
        require(event not in events,"duplicate date event")
        if event=="version_submitted":
            require(ident.startswith("arxiv:"),"version submission requires exact arXiv ID")
        events[event]=date_value(event,entry["value"],observed)
    rights=note["rights"]
    require((rights["declaration"] is None)==(rights["url"] is None),"rights declaration and source together")
    return {"format":FORMAT,"identity":ident,"title":text(note["title"],1000),
            "authors":[text(a,256) for a in note["authors"]],"kind":note["kind"],
            "date_events":[{"event":event,"value":events[event]} for event in sorted(events)],
            "declared_doi":declared,
            "source":{"method":source["method"],"role":source["role"],"url":url,
                      "observed_utc":source["observed_utc"],"locator":text(source["locator"],500)},
            "rights":{"declaration":text(rights["declaration"],200) if rights["declaration"] is not None else None,
                      "url":https(rights["url"]) if rights["url"] is not None else None},
            "priority_reason":text(note["priority_reason"],500)}


def build(raws):
    require(1<=len(raws)<=MAX_NOTES,"bounded input note count")
    papers={}
    links=set()
    for raw in raws:
        note=normalize(raw)
        ident=note["identity"]
        # Exact normalized observation dedup only. A later source timestamp is
        # a distinct observation; title similarity never conflates identities.
        observations=papers.setdefault(ident,{})
        observations[p.encoded(note)]=note
        if ident.startswith("arxiv:") and note["declared_doi"] is not None:
            links.add((ident,"doi:"+note["declared_doi"]))
    rows=[]
    for ident,observations in sorted(papers.items()):
        notes=[observations[k] for k in sorted(observations)]
        conflicts={}
        for field in ("title","authors","kind","declared_doi","rights"):
            vals={p.encoded(n[field]):n[field] for n in notes if n[field] is not None and n[field]!=[]
                  and not (field=="rights" and n[field]["declaration"] is None)}
            if len(vals)>1: conflicts[field]=[vals[k] for k in sorted(vals)]
        for event in ("original_issue","published_online","version_submitted"):
            vals=sorted({e["value"] for n in notes for e in n["date_events"] if e["event"]==event})
            if len(vals)>1: conflicts["date:"+event]=vals
        rows.append({"identity":ident,"status":"DISCOVERED","claim_status":None,
                     "calculation_status":"NOT_PERFORMED","observations":notes,
                     "conflicting_metadata":conflicts,
                     "arxiv_base":ident[6:].rsplit("v",1)[0] if ident.startswith("arxiv:") else None,
                     "citation_count":None,"peer_review_status":None,"retraction_status":None,
                     "open_obligations":["independent source/rights verification","determine publication/review/retraction status",
                                         "separately scope any scientific claim and its actual evidence"]})
    doc={"format":"LIBRARY-MANUAL-BIBLIOGRAPHY-QUEUE/0.2","schema_sha256":SCHEMA_PIN,
         "status":"DISCOVERY_ONLY","api_observation":False,"network_used":False,"source_authenticated":False,
         "raw_response_retained":False,"fulltext_retrieved":False,"scientific_review_performed":False,
         "registry_mutated":False,"canonical_promotion_authorized":False,"watermark_advanced":False,
         "papers":rows,"source_declared_doi_links":[{"arxiv_id":a,"doi_id":d,
            "relationship":"manual-source-declared-doi","publication_equivalence_inferred":False} for a,d in sorted(links)]}
    result=p.encoded(doc)
    require(len(result)<=MAX_QUEUE,"manual bibliography output bound")
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes",type=Path,nargs="+")
    a=parser.parse_args()
    try:
        require(len(a.notes)<=MAX_NOTES,"bounded input note count")
        raws=[]
        for path in a.notes:
            raw=read_local(path.parent,path.name)
            require(0<len(raw)<=MAX_NOTE,"manual note byte bound")
            raws.append(raw)
        sys.stdout.buffer.write(build(raws))
    except (ValueError,TypeError,KeyError,OSError,ValidationError,RecursionError) as exc:
        parser.exit(2,"Manual bibliography refused: invalid local observation or bound.\n")


if __name__=="__main__":
    main()

#!/usr/bin/env python3
"""Bounded owner-local bibliographic discovery; never a scientific claim or canonical admission."""
import argparse
from datetime import datetime, timezone, timedelta
from contextlib import contextmanager
from email.utils import parsedate_to_datetime
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path
import re
import sys
import time
import unicodedata
from urllib import error, parse, request
import xml.etree.ElementTree as ET

from owner_candidate_discovery import bound_json_depth
from inspect_evidence import require

FORMAT = "LIBRARY-PAPER-INBOX/0.1"
MAX_RESPONSE = 512 * 1024
MAX_SNAPSHOT = 8 * 1024 * 1024
MAX_BATCHES = 256
CATEGORIES = {"math.LO", "math.NA", "math.OC", "math.PR", "math.NT", "cs.AI", "cs.LG", "cs.LO", "cs.PL", "quant-ph", "gr-qc", "hep-th", "physics.data-an", "physics.comp-ph"}
SOURCES = {"arxiv", "crossref", "openalex", "opencitations"}
LIMITS = {"arxiv": 20, "crossref": 1, "openalex": 10, "opencitations": 1}
HISTORY = ("2010-01-01", "2015-12-31")
HISTORICAL_QUERY = {"field":"31","from":HISTORY[0],"until":HISTORY[1]}
TERMS = {
    "arxiv": "https://info.arxiv.org/help/api/tou.html",
    "crossref": "https://www.crossref.org/documentation/retrieve-metadata/rest-api/rest-api-metadata-license-information/",
    "openalex": "https://help.openalex.org/api/authentication/",
    "opencitations": "https://opencitations.net/",
}
OBLIGATIONS = ["inspect exact source version and access/reuse terms", "identify a literal scoped claim with pinpoint source evidence", "locate and pin any data/code/proof explicitly supplied", "run applicable scoped reproduction or record why not run", "obtain independent scientific review"]
SHA = re.compile(r"[0-9a-f]{64}")
ARXIV = re.compile(r"(?:[0-9]{4}\.[0-9]{4,5}|[a-z][a-z.-]*/[0-9]{7})v[1-9][0-9]*")
DOI = re.compile(r"10\.[0-9]{4,9}/[A-Za-z0-9._;()/:+\-]+")
OA_ID = re.compile(r"W[1-9][0-9]*")
ATOM = "{http://www.w3.org/2005/Atom}"
AR = "{http://arxiv.org/schemas/atom}"
OS = "{http://a9.com/-/spec/opensearch/1.1/}"


def encoded(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def decode(raw, limit=MAX_RESPONSE):
    require(isinstance(raw, bytes) and 0 < len(raw) <= limit, "JSON byte bound")
    bound_json_depth(raw)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def clean(value, cap=1000):
    require(isinstance(value, str) and 0 < len(value) <= cap, "invalid text")
    value = " ".join(value.split())
    require(bool(value) and all(unicodedata.category(c) not in {"Cc", "Cf", "Cs"} for c in value), "unsafe text")
    return value


def optional_text(value, cap=1000):
    return None if value is None or value == "" else clean(value, cap)


def doi(value):
    if value is None:
        return None
    require(isinstance(value, str) and len(value) <= 256, "invalid DOI")
    for prefix in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "http://dx.doi.org/"):
        if value.lower().startswith(prefix):
            value = value[len(prefix):]
            break
    require(DOI.fullmatch(value) is not None, "unsupported DOI")
    return value.lower()


def arxiv_id(value):
    require(isinstance(value, str), "invalid arXiv identifier")
    for prefix in ("https://arxiv.org/abs/", "http://arxiv.org/abs/"):
        if value.startswith(prefix):
            value = value[len(prefix):]
            break
    require(len(value) <= 80 and ARXIV.fullmatch(value) is not None, "versioned arXiv identifier required")
    return value


def oa_id(value):
    require(isinstance(value, str), "invalid OpenAlex ID")
    if value.startswith("https://openalex.org/"):
        value = value.removeprefix("https://openalex.org/")
    require(len(value) <= 24 and OA_ID.fullmatch(value) is not None, "invalid OpenAlex ID")
    return value


def utc(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value) is not None, "UTC timestamp required")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def day(value):
    if value is None:
        return None
    require(isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value) is not None, "invalid publication date")
    datetime.fromisoformat(value)
    return value


def count(value):
    require(value is None or (type(value) is int and 0 <= value <= 10**12), "invalid count")
    return value


def link(value):
    if value is None:
        return None
    require(isinstance(value, str) and len(value) <= 2048 and not any(c.isspace() or unicodedata.category(c) in {"Cc","Cf","Cs"} for c in value), "invalid declared link")
    p = parse.urlsplit(value)
    require(p.scheme in {"http","https"} and p.hostname is not None and p.username is None and p.password is None, "unsupported declared link")
    # Stored only as metadata; never dereferenced or used as request target.
    return value


def row(identity, title=None, published=None, authors=(), categories=(), observed_doi=None,
        openalex_id=None, updated=None, kind=None, citations=None, access=None, signals=()):
    require(len(authors) <= 100 and len(categories) <= 50 and len(signals) <= 30, "metadata list bound")
    return {"id": identity, "title": title, "published": published, "authors": list(authors),
            "categories": sorted(set(categories)), "declared_doi": observed_doi, "openalex_id": openalex_id,
            "updated": updated, "type": kind, "citation_count": citations, "access_declaration": access,
            "correction_retraction_signals": list(signals)}


def atom_rows(raw, query):
    require(0 < len(raw) <= MAX_RESPONSE and b"<!DOCTYPE" not in raw.upper() and b"<!ENTITY" not in raw.upper(), "unsafe Atom")
    root = ET.fromstring(raw.decode("utf-8"))
    require(root.tag == ATOM+"feed", "invalid Atom feed")
    entries = root.findall(ATOM+"entry")
    require(len(entries) <= LIMITS["arxiv"], "arXiv row cap")
    total = int(root.findtext(OS+"totalResults"))
    require(total >= len(entries) and root.findtext(OS+"startIndex") == "0", "inconsistent Atom pagination")
    rows = []
    for e in entries:
        aid = arxiv_id(e.findtext(ATOM+"id"))
        pub, updated = e.findtext(ATOM+"published"), e.findtext(ATOM+"updated")
        require(utc(query["from"]) <= utc(pub) < utc(query["until"]) and utc(updated) >= utc(pub), "arXiv outside frozen window")
        cats = [clean(x.get("term"), 100) for x in e.findall(ATOM+"category")]
        require(query["category"] in cats, "arXiv category mismatch")
        authors = [clean(a.findtext(ATOM+"name"), 256) for a in e.findall(ATOM+"author")]
        rows.append(row("arxiv:"+aid, clean(e.findtext(ATOM+"title")), pub, authors, cats,
                        doi(e.findtext(AR+"doi")), updated=updated, kind="preprint",
                        access={"landing_page":"https://arxiv.org/abs/"+aid,"oa":None,"license_declared":None,"version":aid}))
    return rows, total


def crossref_rows(raw, query):
    envelope=decode(raw)
    require(isinstance(envelope,dict) and envelope.get("status")=="ok" and envelope.get("message-type")=="work-list" and envelope.get("message-version")=="1.0.0","Crossref work-list envelope required")
    message=envelope["message"]
    total=count(message["total-results"])
    items=message["items"]
    require(total is not None and isinstance(items,list) and len(items)<=1 and len(items)<=total,"Crossref row/count mismatch")
    require(bool(items)==(total>0),"Crossref empty/nonempty result inconsistent with reported total")
    if not items:
        return [],total
    d=items[0]
    ident = doi(d["DOI"])
    require(ident == query["doi"], "Crossref DOI mismatch")
    dates = d.get("published", {}).get("date-parts", [])
    published = None
    if dates:
        ints = dates[0]
        require(isinstance(ints,list) and 1 <= len(ints) <= 3 and all(type(x) is int for x in ints), "invalid date parts")
        require(1000 <= ints[0] <= 9999, "invalid year")
        published = str(ints[0])
        if len(ints) >= 2:
            require(1 <= ints[1] <= 12, "invalid month")
            published += f"-{ints[1]:02d}"
        if len(ints) == 3:
            published = day(published+f"-{ints[2]:02d}")
    authors = [clean(" ".join(filter(None,[a.get("given"),a.get("family"),a.get("name")])), 256) for a in d.get("author", [])]
    titles = d.get("title", [])
    signals = [{"type":clean(s["type"],80),"doi":doi(s["DOI"])} for s in d.get("update-to",[]) if s.get("DOI") and s.get("type")]
    licenses = [{"url":link(x.get("URL")),"content_version":optional_text(x.get("content-version"),80)}
                for x in d.get("license",[])]
    require(len(licenses)<=20, "license declaration cap")
    return [row("doi:"+ident, clean(titles[0]) if titles else None, published, authors,
                observed_doi=ident,kind=optional_text(d.get("type"),80),citations=count(d.get("is-referenced-by-count")),
                access={"landing_page":"https://doi.org/"+ident,"oa":None,"license_declared":licenses,"version":None},
                signals=signals)], total


def openalex_rows(raw, query):
    d = decode(raw)
    records = d["results"]
    require(isinstance(records,list) and len(records)<=LIMITS["openalex"], "OpenAlex row cap")
    total = count(d["meta"]["count"])
    require(total is not None and total>=len(records),"OpenAlex count mismatch")
    rows = []
    for r in records:
        oid = oa_id(r["id"])
        ident = doi(r.get("doi"))
        pub = day(r.get("publication_date"))
        require(pub is not None and query["from"] <= pub <= query["until"], "historical date band mismatch")
        field=(r.get("primary_topic") or {}).get("field",{}).get("id")
        require(field=="https://openalex.org/fields/"+query["field"],"historical primary field mismatch")
        loc = r.get("best_oa_location") or {}
        oa = (r.get("open_access") or {}).get("is_oa")
        require(oa is None or type(oa) is bool, "invalid OA indication")
        retracted=r.get("is_retracted")
        require(retracted is None or type(retracted) is bool,"invalid OpenAlex retraction indication")
        signals = [{"type":"source-retracted","doi":ident}] if retracted is True else []
        rows.append(row("doi:"+ident if ident else "openalex:"+oid,
                        optional_text(r.get("display_name")),pub,categories=["openalex-field:"+query["field"]],observed_doi=ident,openalex_id=oid,
                        kind=optional_text(r.get("type"),80),citations=count(r.get("cited_by_count")),
                        access={"landing_page":link(loc.get("landing_page_url")),"oa":oa,
                                "license_declared":optional_text(loc.get("license"),200),"version":optional_text(loc.get("version"),80)},
                        signals=signals))
    return rows,total


def citations_rows(raw, query):
    data = decode(raw)
    require(isinstance(data,list) and len(data)<=1,"OpenCitations count row cap")
    if not data:
        return [],0
    v = data[0].get("count")
    require(isinstance(v,str) and re.fullmatch(r"[0-9]{1,13}",v) is not None,"invalid OpenCitations count")
    return [row("doi:"+query["doi"],observed_doi=query["doi"],citations=count(int(v)))],1


def valid_query(source, q):
    require(isinstance(q,dict), "invalid query")
    if source=="arxiv":
        require(set(q)=={"category","from","until"} and q["category"] in CATEGORIES, "invalid fixed category")
        start,end=utc(q["from"]),utc(q["until"])
        require(start<end and end-start<=timedelta(days=3) and start.second==end.second==0, "window bound")
    elif source in {"crossref","opencitations"}:
        require(set(q)=={"doi"} and doi(q["doi"])==q["doi"] and q["doi"] is not None,"invalid requested DOI")
    elif source=="openalex":
        require(q==HISTORICAL_QUERY, "unsupported historical profile")
    else:
        raise ValueError("unknown source")
    return q


def endpoint(source,q):
    valid_query(source,q)
    if source=="arxiv":
        start=utc(q["from"]).strftime("%Y%m%d%H%M")
        # arXiv range is inclusive to minute, model half-open UTC window.
        end=(utc(q["until"])-timedelta(minutes=1)).strftime("%Y%m%d%H%M")
        return "https://export.arxiv.org/api/query?"+parse.urlencode({"search_query":f"cat:{q['category']} AND submittedDate:[{start} TO {end}]","sortBy":"submittedDate","sortOrder":"ascending","start":0,"max_results":20})
    if source=="crossref":
        return "https://api.crossref.org/works?"+parse.urlencode({"filter":"doi:"+q["doi"],"rows":1,"select":"DOI,title,author,published,type,is-referenced-by-count,update-to,license"})
    if source=="openalex":
        filt=f"primary_topic.field.id:{q['field']},from_publication_date:{q['from']},to_publication_date:{q['until']}"
        return "https://api.openalex.org/works?"+parse.urlencode({"filter":filt,"sort":"cited_by_count:desc","per_page":10,"select":"id,doi,display_name,publication_date,cited_by_count,open_access,best_oa_location,type,is_retracted,primary_topic"})
    return "https://api.opencitations.net/index/v2/citation-count/doi:"+parse.quote(q["doi"],safe="")


PARSERS={"arxiv":atom_rows,"crossref":crossref_rows,"openalex":openalex_rows,"opencitations":citations_rows}


def ingest(source,q,raw,retrieved,synthetic=False):
    valid_query(source,q); utc(retrieved)
    rows,total=PARSERS[source](raw,q)
    require(len({r['id'] for r in rows})==len(rows),"duplicate identity in one response")
    return {"source":source,"query":q,"endpoint":endpoint(source,q),"terms":TERMS[source],"retrieved_utc":retrieved,
            "raw_sha256":digest(raw),"raw_bytes":len(raw),"raw_retained":False,"synthetic":synthetic,
            "outcome":"RECEIVED","reported_total":total,"returned":len(rows),
            "complete_within_reported_page":len(rows)==total,"watermark_advanced":False,
            "backlog":None if len(rows)==total else {"query":q,"reason":"bounded first page; later pagination/re-query required"},
            "retry_after_seconds":None,"http_status":200,"observations":rows}


def failed(source,q,retrieved,status,reason,retry=None):
    valid_query(source,q); utc(retrieved)
    require(reason in {"HTTP_ERROR","RATE_LIMITED","NETWORK_UNAVAILABLE","INVALID_OR_OVERSIZE_RESPONSE","UNEXPECTED_MEDIA","FREE_BUDGET_UNAVAILABLE","PROVIDER_DEFERRED","RETRY_AFTER_UNPARSEABLE"},"invalid failure")
    return {"source":source,"query":q,"endpoint":endpoint(source,q),"terms":TERMS[source],"retrieved_utc":retrieved,
            "raw_sha256":None,"raw_bytes":None,"raw_retained":False,"synthetic":False,"outcome":reason,
            "reported_total":None,"returned":0,"complete_within_reported_page":False,"watermark_advanced":False,
            "backlog":{"query":q,"reason":"source failed; no progress advanced"},"retry_after_seconds":retry,
            "http_status":status,"observations":[]}


def paper_identity(value):
    require(isinstance(value,str),"invalid paper ID")
    if value.startswith("doi:"):
        require(doi(value[4:])==value[4:],"noncanonical DOI")
    elif value.startswith("arxiv:"):
        require(arxiv_id(value[6:])==value[6:],"noncanonical arXiv ID")
    elif value.startswith("openalex:"):
        require(oa_id(value[9:])==value[9:],"noncanonical OpenAlex ID")
    else:
        raise ValueError("unsupported paper identifier")


def check_row(r):
    require(set(r)==set(row("unused")), "unexpected metadata fields")
    paper_identity(r["id"])
    for key in ("title","type","updated","published"):
        value=r[key]
        require(value is None or clean(value)==value,"invalid metadata text")
    for key,cap in (("authors",100),("categories",50)):
        vals=r[key]
        require(isinstance(vals,list) and len(vals)<=cap and all(clean(v,256)==v for v in vals),"invalid metadata list")
    require(r["categories"]==sorted(set(r["categories"])),"noncanonical categories")
    require(r["openalex_id"] is None or oa_id(r["openalex_id"])==r["openalex_id"],"invalid OpenAlex ID")
    a=r["access_declaration"]
    if a is not None:
        require(set(a)=={"landing_page","oa","license_declared","version"},"unexpected access fields")
        require(link(a["landing_page"])==a["landing_page"] and (a["oa"] is None or type(a["oa"]) is bool),"invalid access declaration")
        require(a["version"] is None or clean(a["version"],80)==a["version"],"invalid version declaration")
        lic=a["license_declared"]
        if isinstance(lic,list):
            require(len(lic)<=20,"license declaration cap")
            for x in lic:
                require(set(x)=={"url","content_version"} and link(x["url"])==x["url"] and optional_text(x["content_version"],80)==x["content_version"],"invalid license declaration")
        else:
            require(lic is None or clean(lic,200)==lic,"invalid license declaration")
    signals=r["correction_retraction_signals"]
    require(isinstance(signals,list) and len(signals)<=30,"invalid correction list")
    for x in signals:
        require(set(x)=={"type","doi"} and clean(x["type"],80)==x["type"] and doi(x["doi"])==x["doi"],"invalid correction declaration")


def build(batches):
    require(isinstance(batches,list) and 0<len(batches)<=MAX_BATCHES,"batch bound")
    require(len({b["synthetic"] for b in batches})==1,"synthetic/live separation")
    papers={}; relationships=set()
    for b in batches:
        source=b["source"]; q=valid_query(source,b["query"]); utc(b["retrieved_utc"])
        require(set(b)=={"source","query","endpoint","terms","retrieved_utc","raw_sha256","raw_bytes","raw_retained","synthetic","outcome","reported_total","returned","complete_within_reported_page","watermark_advanced","backlog","retry_after_seconds","http_status","observations"},"unexpected batch fields")
        require(b["endpoint"]==endpoint(source,q) and b["terms"]==TERMS[source] and b["raw_retained"] is False and b["watermark_advanced"] is False,"batch provenance/scope mismatch")
        require(type(b["synthetic"]) is bool and type(b["complete_within_reported_page"]) is bool,"invalid batch state")
        observations=b["observations"]
        require(isinstance(observations,list) and b["returned"]==len(observations)<=LIMITS[source],"batch observations mismatch")
        if b["outcome"]=="RECEIVED":
            require(isinstance(b["raw_sha256"],str) and SHA.fullmatch(b["raw_sha256"]) and type(b["raw_bytes"]) is int and 0<b["raw_bytes"]<=MAX_RESPONSE and b["http_status"]==200,"received response pins")
            require(type(b["reported_total"]) is int and b["reported_total"]>=len(observations) and b["complete_within_reported_page"]==(b["reported_total"]==len(observations)),"page completion mismatch")
            require(b["retry_after_seconds"] is None and b["backlog"]==(None if b["complete_within_reported_page"] else {"query":q,"reason":"bounded first page; later pagination/re-query required"}),"invalid backlog")
        else:
            require(not observations and b["raw_sha256"] is None and b["raw_bytes"] is None and b["reported_total"] is None and b["complete_within_reported_page"] is False,"failed page cannot contain progress")
            require(b["synthetic"] is False and b==failed(source,q,b["retrieved_utc"],b["http_status"],b["outcome"],b["retry_after_seconds"]),"invalid failure record")
        require(len({r['id'] for r in observations})==len(observations),"duplicate identity")
        for r in observations:
            check_row(r); ident=r["id"]
            d=r.get("declared_doi")
            require(doi(d)==d,"declared DOI mismatch")
            if source=="arxiv":
                require(ident.startswith("arxiv:") and utc(q["from"])<=utc(r["published"])<utc(q["until"]) and q["category"] in r["categories"],"arXiv binding mismatch")
                if d: relationships.add((ident,"doi:"+d))
            elif source in {"crossref","opencitations"}:
                require(ident=="doi:"+q["doi"] and d==q["doi"],"queried DOI binding mismatch")
            else:
                oid=oa_id(r["openalex_id"]); require(ident==("doi:"+d if d else "openalex:"+oid),"OpenAlex identity mismatch")
                require(q["from"]<=day(r["published"])<=q["until"] and r["categories"]==["openalex-field:"+q["field"]],"OpenAlex date/field mismatch")
            count(r["citation_count"])
            p=papers.setdefault(ident,[])
            obs={"source":source,"query":q,"retrieved_utc":b["retrieved_utc"],"response_sha256":b["raw_sha256"],"synthetic":b["synthetic"],"metadata":r}
            if obs not in p: p.append(obs)
    result=[]
    for ident,obs in sorted(papers.items()):
        conflicts={}
        for field in ("title","published"):
            vals=sorted({o["metadata"][field] for o in obs if o["metadata"][field] is not None})
            if len(vals)>1: conflicts[field]=vals
        result.append({"id":ident,"status":"DISCOVERED","claim_status":None,"calculation_status":"NOT_PERFORMED",
                       "observations":sorted(obs,key=encoded),"conflicting_metadata":conflicts,
                       "arxiv_base":ident[6:].rsplit("v",1)[0] if ident.startswith("arxiv:") else None,"open_obligations":OBLIGATIONS})
    return {"format":FORMAT,"scientific_review_performed":False,"canonical_promotion_authorized":False,
            "registry_mutated":False,"source_authenticated":False,"fulltext_retrieved":False,"citation_is_truth":False,
            "raw_retained":False,"watermark_advanced":False,"batches":batches,"papers":result,
            "source_declared_doi_links":[{"arxiv_id":a,"doi_id":d,"relationship":"arxiv-declared-doi","publication_equivalence_inferred":False} for a,d in sorted(relationships)]}


def read_bounded(path,limit):
    with path.open("rb") as f:
        raw=f.read(limit+1)
    require(0<len(raw)<=limit,"input byte bound")
    return raw


def prior(raw,pin):
    require(isinstance(pin,str) and SHA.fullmatch(pin) and digest(raw)==pin,"prior digest mismatch")
    doc=decode(raw,MAX_SNAPSHOT)
    require(doc["format"]==FORMAT and encoded(build(doc["batches"]))==raw,"prior snapshot not reconstructed")
    return doc["batches"]


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def retry_after(value,as_of):
    if value is None: return None
    try:
        if re.fullmatch(r"[0-9]{1,8}",value): return int(value)
        return max(0,int((parsedate_to_datetime(value)-utc(as_of)).total_seconds()))
    except (ValueError,TypeError,OverflowError):
        return None


def fetch(source,q):
    retrieved=now()
    target=endpoint(source,q)
    req=request.Request(target,headers={"User-Agent":"LibraryOfAlexandriAI-paper-inbox/0.1","Accept":"application/atom+xml, application/xml" if source=="arxiv" else "application/json","Accept-Encoding":"identity"})
    # No proxy inherited from ambient environment, no cookies, no credentials, no redirects.
    opener=request.build_opener(request.ProxyHandler({}),NoRedirect())
    try:
        with opener.open(req,timeout=12) as res:
            if res.status!=200: return failed(source,q,retrieved,res.status,"HTTP_ERROR")
            media=res.headers.get_content_type()
            if res.headers.get("Content-Encoding","identity")!="identity" or media not in ({"application/atom+xml","application/xml","text/xml"} if source=="arxiv" else {"application/json","application/vnd.crossref-api-message+json"}):
                return failed(source,q,retrieved,200,"UNEXPECTED_MEDIA")
            raw=res.read(MAX_RESPONSE+1)
        return ingest(source,q,raw,retrieved)
    except error.HTTPError as e:
        header=e.headers.get("Retry-After")
        delay=retry_after(header,retrieved)
        reason="RETRY_AFTER_UNPARSEABLE" if header is not None and delay is None else ("RATE_LIMITED" if e.code==429 else "HTTP_ERROR")
        return failed(source,q,retrieved,e.code,reason,delay)
    except (error.URLError,TimeoutError,OSError):
        return failed(source,q,retrieved,None,"NETWORK_UNAVAILABLE")
    except (ValueError,KeyError,TypeError,IndexError,AttributeError,ET.ParseError,RecursionError):
        return failed(source,q,retrieved,200,"INVALID_OR_OVERSIZE_RESPONSE")


class ProviderGate:
    """Persist conservative per-provider eligibility under the shared run lock.

    No retries; uncertain interrupted requests and explicit denials require
    legitimate operator resolution, not time expiration.
    """
    COOLDOWN={"arxiv":4,"crossref":2,"openalex":2,"opencitations":1}
    MANUAL={"AUTHORIZATION","CONNECTIVITY","UNKNOWN_RETRY_AFTER","INTERRUPTED"}
    NAME=".paper-inbox-provider-state.json"

    def __init__(self,root,*,allow_create=False,clock=now):
        self.root=root
        self.path=root/self.NAME
        self.clock=clock
        require(not self.path.is_symlink(),"unsafe provider state")
        stamp=self.clock(); utc(stamp)
        if self.path.exists():
            require(stat.S_ISREG(self.path.lstat().st_mode),"provider state must be regular")
            self.state=decode(read_bounded(self.path,8192),8192)
            self.validate()
            self.check_clock(stamp)
        else:
            require(allow_create,"missing provider state; inspect prior provider outcomes")
            self.state={"format":"PAPER-INBOX-PROVIDER-STATE/0.1","last_utc":stamp,
                        "providers":{s:{"reason":"READY","until":None} for s in SOURCES}}
            self.save()

    def validate(self):
        d=self.state
        require(type(d) is dict and set(d)=={"format","last_utc","providers"} and
                d["format"]=="PAPER-INBOX-PROVIDER-STATE/0.1","invalid provider state")
        utc(d["last_utc"])
        require(type(d["providers"]) is dict and set(d["providers"])==SOURCES,"invalid providers")
        for entry in d["providers"].values():
            require(type(entry) is dict and set(entry)=={"reason","until"},"invalid provider entry")
            r,u=entry["reason"],entry["until"]
            if r=="TIMED":
                utc(u)
            else:
                require(r in self.MANUAL|{"READY"} and u is None,"invalid provider reason")

    def check_clock(self,stamp):
        require(utc(stamp)>=utc(self.state["last_utc"]),"provider clock rollback")

    def save(self):
        self.validate()
        require(not self.path.is_symlink(),"unsafe provider state")
        fd, tmp=tempfile.mkstemp(prefix=".provider-state-",dir=self.root)
        try:
            with os.fdopen(fd,"wb") as stream:
                stream.write(encoded(self.state)); stream.flush(); os.fsync(stream.fileno())
            os.replace(tmp,self.path)
            dfd=os.open(self.root,os.O_RDONLY)
            try: os.fsync(dfd)
            finally: os.close(dfd)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)

    def call(self,source,q):
        valid_query(source,q)
        stamp=self.clock(); self.check_clock(stamp)
        entry=self.state["providers"][source]
        if entry["reason"] in self.MANUAL or (entry["reason"]=="TIMED" and utc(stamp)<utc(entry["until"])):
            return failed(source,q,stamp,None,"PROVIDER_DEFERRED")
        self.state["last_utc"]=stamp
        self.state["providers"][source]={"reason":"INTERRUPTED","until":None}
        self.save()  # crash/exception before next save leaves a conservative hold
        result=fetch(source,q)
        finish=self.clock(); self.check_clock(finish)
        status=result["http_status"]; delay=result["retry_after_seconds"]
        if status in {401,403}:
            entry={"reason":"AUTHORIZATION","until":None}
        elif result["outcome"]=="NETWORK_UNAVAILABLE":
            entry={"reason":"CONNECTIVITY","until":None}
        elif result["outcome"]=="RETRY_AFTER_UNPARSEABLE" or (status in {429,503} and delay is None):
            entry={"reason":"UNKNOWN_RETRY_AFTER","until":None}
        else:
            require(delay is None or (type(delay) is int and delay>=0),"invalid retry duration")
            wait=max(self.COOLDOWN[source],delay+1 if delay is not None else 0)  # UTC clock truncates fractional seconds
            try:
                until=(utc(finish)+timedelta(seconds=wait)).strftime("%Y-%m-%dT%H:%M:%SZ")
                entry={"reason":"TIMED","until":until}
            except OverflowError:
                entry={"reason":"UNKNOWN_RETRY_AFTER","until":None}
        self.state["last_utc"]=finish
        self.state["providers"][source]=entry
        self.save()
        return result


def run_live(category,start,until,existing=(),gate=None):
    # One invocation only; run serially; no retry or next page. Caller must coordinate
    # a single arXiv connection and >=3 seconds globally between invocations.
    q=valid_query("arxiv",{"category":category,"from":start,"until":until})
    call=gate.call if gate is not None else fetch
    batches=[call("arxiv",q)]
    # Keyless, public first page only; no signup, key or payment.
    batches.append(call("openalex",dict(HISTORICAL_QUERY)))
    ids=sorted({r["declared_doi"] for b in batches for r in b["observations"] if r["declared_doi"]})[:5]
    blocked=set()
    for ident in ids:
        for source,delay in (("crossref",2.05 if gate else 1.05),("opencitations",1.05 if gate else 0.35)):
            if source in blocked:
                continue
            b=call(source,{"doi":ident})
            batches.append(b)
            if b["http_status"] in {401,403,429,503} or b["retry_after_seconds"] is not None or b["outcome"] in {"NETWORK_UNAVAILABLE","PROVIDER_DEFERRED","RETRY_AFTER_UNPARSEABLE"}:
                blocked.add(source)  # honor denial/rate/network failure for remainder of invocation
            time.sleep(delay)
    return build([*existing,*batches])


def synthetic_fixture(fixture):
    q=fixture["window"]; stamp="2026-12-26T00:00:00Z"
    return build([ingest("arxiv",q,fixture["arxiv"].encode(),stamp,True),
                  ingest("crossref",{"doi":"10.1234/example-a"},encoded(fixture["crossref"]),stamp,True),
                  ingest("openalex",fixture["historical_query"],encoded(fixture["openalex"]),stamp,True),
                  ingest("opencitations",{"doi":"10.1234/example-a"},encoded(fixture["opencitations"]),stamp,True)])


@contextmanager
def run_guard(root,*,provider_gate=False):
    # All local runs must share one owner-selected state directory; do not run
    # another instance elsewhere or coordinate via multiple IPs.
    require(root.is_dir() and not root.is_symlink(),"invalid rate-state root")
    lock=root/".paper-inbox-run.lock"
    stamp=root/".paper-inbox-last-arxiv"
    with lock.open("xb") as f:
        f.write(b"single active owner-local run\n")
    try:
        require(not stamp.is_symlink(),"invalid rate state")
        previously_ran=stamp.exists()
        if previously_ran:
            info=stamp.lstat()
            require(stat.S_ISREG(info.st_mode) and info.st_nlink==1,"invalid rate state")
        if previously_ran and not provider_gate:
            previous=utc(read_bounded(stamp,64).decode().strip())
            require((datetime.now(timezone.utc)-previous).total_seconds()>=4,"arXiv cooldown; defer")
        # Conservatively account for request even when it fails; UTC seconds
        # are truncated, hence four-second observed delta before next run.
        fd,tmp=tempfile.mkstemp(prefix=".last-arxiv-",dir=root)
        try:
            with os.fdopen(fd,"wb") as f:
                f.write((now()+"\n").encode()); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,stamp)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
        yield previously_ran
    finally:
        lock.unlink()


class Parser(argparse.ArgumentParser):
    def error(self,message):
        self.exit(2,"Paper inbox unavailable: invalid arguments. Use --help.\n")


def main():
    parser=Parser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    s=sub.add_parser("fixture"); s.add_argument("--file",type=Path,required=True)
    s=sub.add_parser("live"); s.add_argument("--category",choices=sorted(CATEGORIES),required=True); s.add_argument("--from",dest="start",required=True); s.add_argument("--until",required=True)
    s.add_argument("--prior",type=Path); s.add_argument("--prior-sha256"); s.add_argument("--output",type=Path,required=True); s.add_argument("--rate-state-dir",type=Path,required=True,help="shared owner-local directory for all runs")
    s=sub.add_parser("inspect"); s.add_argument("--file",type=Path,required=True); s.add_argument("--sha256",required=True)
    a=parser.parse_args()
    try:
        if a.command=="fixture":
            out=encoded(synthetic_fixture(decode(read_bounded(a.file,MAX_RESPONSE))))
            sys.stdout.buffer.write(out)
        elif a.command=="inspect":
            raw=read_bounded(a.file,MAX_SNAPSHOT); prior(raw,a.sha256); sys.stdout.buffer.write(raw)
        else:
            require((a.prior is None)==(a.prior_sha256 is None),"prior and pin together")
            require(not a.output.exists() and not a.output.is_symlink(),"output must be new")
            old=prior(read_bounded(a.prior,MAX_SNAPSHOT),a.prior_sha256) if a.prior else []
            require(not any(b["synthetic"] for b in old),"synthetic and live batches must remain separate")
            require(len(old)+12<=MAX_BATCHES,"snapshot cap; retain historical archive and start new bounded run")
            with run_guard(a.rate_state_dir,provider_gate=True) as previously_ran:
                gate=ProviderGate(a.rate_state_dir,allow_create=not previously_ran and a.prior is None)
                out=encoded(run_live(a.category,a.start,a.until,old,gate))
            require(len(out)<=MAX_SNAPSHOT,"snapshot size cap")
            with a.output.open("xb") as f: f.write(out)
            sys.stdout.write(f"Saved owner-local discovery snapshot SHA-256 {digest(out)}\n")
    except (ValueError,OSError,KeyError,TypeError,IndexError,AttributeError,ET.ParseError,RecursionError,OverflowError):
        parser.exit(2,"Paper inbox unavailable: input, integrity, bounds or output rejected.\n")


if __name__=="__main__":
    main()

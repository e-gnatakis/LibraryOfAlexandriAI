#!/usr/bin/env python3
"""Read-only Crossref/OpenAlex/arXiv metadata suggestions for scholarly records.

The tool never edits the canonical registry. It emits reviewable candidate
patches and source provenance. Network access is only used when explicitly run.
"""
import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ENTITIES = ROOT / "registry" / "entities.json"
USER_AGENT = "LibraryOfAlexandriAI-metadata-audit/0.2 (https://github.com/e-gnatakis/LibraryOfAlexandriAI)"
ATOM_NS = "http://www.w3.org/2005/Atom"
ARXIV_NS = "http://arxiv.org/schemas/atom"


def request_json(url, timeout=20):
    request = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    })
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def request_text(url, timeout=30):
    request = urllib.request.Request(url, headers={
        "Accept": "application/atom+xml, application/xml;q=0.9",
        "User-Agent": USER_AGENT,
    })
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8")


def doi_for(entity):
    doi = (entity.get("external_ids") or {}).get("doi")
    if not doi:
        url = entity.get("canonical_url", "")
        if url.lower().startswith("https://doi.org/"):
            doi = urllib.parse.unquote(url.split("doi.org/", 1)[1])
    if not doi:
        return None
    doi = doi.strip()
    if doi.lower().startswith("https://doi.org/"):
        doi = urllib.parse.unquote(doi.split("doi.org/", 1)[1])
    return doi


def arxiv_id_for(entity):
    value = (entity.get("external_ids") or {}).get("arxiv")
    if not value:
        url = entity.get("canonical_url", "")
        if "arxiv.org/" in url:
            value = url.split("arxiv.org/", 1)[1].split("?", 1)[0]
            value = re.sub(r"^(abs|pdf)/", "", value)
    if not value:
        return None
    value = value.strip().rstrip("/")
    value = re.sub(r"^(https?://)?(www\.)?arxiv\.org/(abs|pdf)/", "", value)
    return re.sub(r"v\d+$", "", value)


def normalize_title(value):
    return " ".join((value or "").casefold().split())


def crossref_record(payload):
    item = payload.get("message", {})
    title = (item.get("title") or [None])[0]
    published = item.get("published") or item.get("published-online") or item.get("published-print") or {}
    date_parts = published.get("date-parts") or []
    year = date_parts[0][0] if date_parts and date_parts[0] else None
    container = (item.get("container-title") or [None])[0]
    authors = []
    for author in item.get("author") or []:
        name = " ".join(x for x in (author.get("given"), author.get("family")) if x)
        if name:
            authors.append(name)
    return {
        "title": title,
        "publication_year": year,
        "venue": container,
        "authors": authors,
        "type": item.get("type"),
        "publisher": item.get("publisher"),
        "URL": item.get("URL"),
        "license": item.get("license") or [],
        "indexed": item.get("indexed"),
    }


def openalex_record(payload):
    primary = payload.get("primary_location") or {}
    source = primary.get("source") or {}
    return {
        "title": payload.get("title"),
        "publication_year": payload.get("publication_year"),
        "venue": source.get("display_name"),
        "authors": [
            a.get("author", {}).get("display_name")
            for a in payload.get("authorships") or []
            if a.get("author", {}).get("display_name")
        ],
        "type": payload.get("type"),
        "openalex_id": payload.get("id"),
        "doi": payload.get("doi"),
        "landing_page_url": primary.get("landing_page_url"),
        "open_access": payload.get("open_access"),
        "updated_date": payload.get("updated_date"),
    }


def compare(entity, source, metadata):
    fields = {}
    local_title = entity.get("title")
    if metadata.get("title") and normalize_title(metadata["title"]) != normalize_title(local_title):
        fields["title"] = {"current": local_title, "suggested": metadata["title"]}
    for key in ("publication_year", "venue", "type"):
        suggested = metadata.get(key)
        current = (int(entity.get("first_public_date", "")[:4]) if entity.get("first_public_date", "")[:4].isdigit() else None) if key == "publication_year" else (entity.get("publication_type") if key == "type" else entity.get(key))
        output_key = "publication_type" if key == "type" else key
        if suggested is not None and suggested != current:
            fields[output_key] = {"current": current, "suggested": suggested}
    if metadata.get("authors"):
        fields["authors"] = {"current": entity.get("authors"), "suggested": metadata["authors"]}
    return {
        "entity_id": entity["id"],
        "entity_type": entity.get("type"),
        "doi": doi_for(entity),
        "source": source,
        "source_record_url": metadata.get("URL") or metadata.get("openalex_id"),
        "suggested_fields": fields,
        "metadata": metadata,
    }


def parse_arxiv_feed(xml_text):
    root = ET.fromstring(xml_text)
    entries = []
    for entry in root.findall(f"{{{ATOM_NS}}}entry"):
        def text_at(path):
            node = entry.find(path)
            return node.text.strip() if node is not None and node.text else None

        identifier = text_at(f"{{{ATOM_NS}}}id")
        arxiv_id = None
        if identifier:
            arxiv_id = identifier.rstrip("/").rsplit("/", 1)[-1]
            arxiv_id = re.sub(r"v\d+$", "", arxiv_id)
        published = text_at(f"{{{ATOM_NS}}}published")
        authors = [
            node.text.strip()
            for node in entry.findall(f"{{{ATOM_NS}}}author/{{{ATOM_NS}}}name")
            if node.text and node.text.strip()
        ]
        categories = [
            node.attrib["term"]
            for node in entry.findall(f"{{{ATOM_NS}}}category")
            if node.attrib.get("term")
        ]
        primary = entry.find(f"{{{ARXIV_NS}}}primary_category")
        doi = text_at(f"{{{ARXIV_NS}}}doi")
        entries.append({
            "arxiv_id": arxiv_id,
            "title": text_at(f"{{{ATOM_NS}}}title"),
            "publication_year": int(published[:4]) if published and published[:4].isdigit() else None,
            "published": published,
            "updated": text_at(f"{{{ATOM_NS}}}updated"),
            "authors": authors,
            "primary_category": primary.attrib.get("term") if primary is not None else None,
            "categories": categories,
            "doi": doi,
            "journal_ref": text_at(f"{{{ARXIV_NS}}}journal_ref"),
            "abstract_url": identifier,
        })
    return entries


def compare_arxiv(entity, metadata):
    fields = {}
    if metadata.get("title") and normalize_title(metadata["title"]) != normalize_title(entity.get("title")):
        fields["title"] = {"current": entity.get("title"), "suggested": metadata["title"]}
    year = int(entity.get("first_public_date", "")[:4]) if entity.get("first_public_date", "")[:4].isdigit() else None
    if metadata.get("publication_year") is not None and metadata["publication_year"] != year:
        fields["publication_year"] = {"current": year, "suggested": metadata["publication_year"]}
    if metadata.get("authors"):
        fields["authors"] = {"current": entity.get("authors"), "suggested": metadata["authors"]}
    for key, local_key in (
        ("primary_category", "arxiv_primary_category"),
        ("categories", "arxiv_categories"),
        ("journal_ref", "journal_reference"),
    ):
        if metadata.get(key) and metadata[key] != entity.get(local_key):
            fields[local_key] = {"current": entity.get(local_key), "suggested": metadata[key]}
    current_doi = (entity.get("external_ids") or {}).get("doi")
    if metadata.get("doi") and metadata["doi"] != current_doi:
        fields["external_ids.doi"] = {"current": current_doi, "suggested": metadata["doi"]}
    return fields


def build_suggestions(entities, fetch_json=request_json, fetch_text=request_text):
    suggestions = []
    errors = []
    papers = [entity for entity in entities if entity.get("type") == "paper"]
    for entity in papers:
        doi = doi_for(entity)
        if not doi:
            continue
        encoded = urllib.parse.quote(doi, safe="/")
        for source, url, transform in (
            ("crossref", f"https://api.crossref.org/works/{encoded}", crossref_record),
            ("openalex", f"https://api.openalex.org/works/https://doi.org/{encoded}", openalex_record),
        ):
            try:
                payload = fetch_json(url)
                metadata = transform(payload)
                canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
                suggestions.append({
                    **compare(entity, source, metadata),
                    "response_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
                    "review_status": "unreviewed_suggestion",
                })
            except (OSError, urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError) as exc:
                errors.append({"entity_id": entity["id"], "doi": doi, "source": source, "error": str(exc)})

    arxiv_entities = [(entity, arxiv_id_for(entity)) for entity in papers]
    arxiv_entities = [(entity, arxiv_id) for entity, arxiv_id in arxiv_entities if arxiv_id]
    if arxiv_entities:
        ids = list(dict.fromkeys(arxiv_id for _, arxiv_id in arxiv_entities))
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({
            "id_list": ",".join(ids),
            "max_results": len(ids),
        })
        try:
            xml_text = fetch_text(url)
            digest = hashlib.sha256(xml_text.encode("utf-8")).hexdigest()
            records = {record["arxiv_id"]: record for record in parse_arxiv_feed(xml_text)}
            for entity, arxiv_id in arxiv_entities:
                metadata = records.get(arxiv_id)
                if metadata is None:
                    errors.append({
                        "entity_id": entity["id"],
                        "arxiv_id": arxiv_id,
                        "source": "arxiv",
                        "error": "No matching entry returned by arXiv API",
                    })
                    continue
                suggestions.append({
                    "entity_id": entity["id"],
                    "entity_type": entity.get("type"),
                    "arxiv_id": arxiv_id,
                    "doi": doi_for(entity),
                    "source": "arxiv",
                    "source_record_url": metadata.get("abstract_url"),
                    "suggested_fields": compare_arxiv(entity, metadata),
                    "metadata": metadata,
                    "response_sha256": digest,
                    "review_status": "unreviewed_suggestion",
                })
        except (OSError, urllib.error.URLError, TimeoutError, ValueError, ET.ParseError, KeyError, TypeError) as exc:
            for entity, arxiv_id in arxiv_entities:
                errors.append({
                    "entity_id": entity["id"],
                    "arxiv_id": arxiv_id,
                    "source": "arxiv",
                    "error": str(exc),
                })

    return {
        "profile": "LIBRARY-METADATA-SUGGESTIONS/0.2",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "canonical_registry_modified": False,
        "suggestions": suggestions,
        "errors": errors,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entities", type=Path, default=DEFAULT_ENTITIES)
    parser.add_argument("--output", type=Path, help="Write suggestions JSON to this path; default stdout.")
    args = parser.parse_args(argv)
    try:
        entities = json.loads(args.entities.read_text(encoding="utf-8"))["entities"]
        result = build_suggestions(entities)
        rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
        return 1 if result["errors"] else 0
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"Metadata enrichment failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

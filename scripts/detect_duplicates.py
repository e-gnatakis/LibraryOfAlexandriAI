#!/usr/bin/env python3
"""Conservative duplicate detection for the Library registries (stdlib only).

This tool reports candidates; it never merges, deletes, or rewrites records.
Identity comparisons are type-aware. Shared source URLs across different
entity types are not treated as duplicates.
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "registry"
COLLECTIONS = ("repositories", "entities", "discoveries")
DOI_RE = re.compile(r"(?:https?://(?:dx\.)?doi\.org/)?(10\.\d{4,9}/[^\s]+)", re.I)
ARXIV_RE = re.compile(r"(?:https?://arxiv\.org/(?:abs|pdf)/)?(\d{4}\.\d{4,5})(?:v\d+)?", re.I)


def normalize_doi(value):
    if not isinstance(value, str):
        return None
    match = DOI_RE.fullmatch(value.strip().rstrip(".,;"))
    return match.group(1).lower() if match else None


def normalize_arxiv(value):
    if not isinstance(value, str):
        return None
    match = ARXIV_RE.fullmatch(value.strip().rstrip(".,;"))
    return match.group(1).lower() if match else None


def normalize_url(value):
    if not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    try:
        parts = urlsplit(value)
        if parts.scheme.lower() not in {"http", "https"} or not parts.netloc:
            return None
        host = parts.netloc.lower()
        path = re.sub(r"/+$", "", parts.path)
        # GitHub owner/repository identity is case-insensitive.
        if host == "github.com":
            segments = [segment.lower() for segment in path.split("/") if segment]
            path = "/" + "/".join(segments) if segments else ""
            path = re.sub(r"\.git$", "", path)
        # DOI resolver URLs are canonicalized independently of resolver host.
        doi = normalize_doi(value)
        if doi:
            return "doi:" + doi
        arxiv = normalize_arxiv(value)
        if "arxiv.org" in host and arxiv:
            return "arxiv:" + arxiv
        return urlunsplit((parts.scheme.lower(), host, path, "", "")).rstrip("/")
    except ValueError:
        return None


def load_records(registry_dir=REGISTRY):
    records = []
    for collection in COLLECTIONS:
        path = Path(registry_dir) / f"{collection}.json"
        if not path.exists():
            continue
        document = json.loads(path.read_text(encoding="utf-8"))
        for item in document.get(collection, []):
            record_type = item.get("type", "discovery" if collection == "discoveries" else collection[:-1])
            records.append({
                "collection": collection,
                "id": item["id"],
                "title": item.get("title", ""),
                "type": record_type,
                "canonical_url": item.get("canonical_url"),
                "external_ids": item.get("external_ids", {}),
            })
    return records


def identity_keys(record):
    """Return high-confidence typed identity keys only."""
    keys = []
    record_type = record["type"]
    external = record.get("external_ids") or {}
    for namespace, value in sorted(external.items()):
        namespace = namespace.casefold()
        normalized = None
        if namespace == "doi":
            normalized = normalize_doi(value)
        elif namespace == "arxiv":
            normalized = normalize_arxiv(value)
        elif isinstance(value, str) and value.strip():
            normalized = value.strip().casefold()
        if normalized:
            keys.append((record_type, namespace, normalized))
    url = normalize_url(record.get("canonical_url"))
    if url:
        keys.append((record_type, "canonical_url", url))
    return keys


def detect_duplicates(records):
    """Return exact same-type identity collisions and cross-collection mirrors."""
    buckets = defaultdict(list)
    for record in records:
        for key in identity_keys(record):
            buckets[key].append(record)

    duplicate_groups = []
    seen_groups = set()
    for key, members in sorted(buckets.items()):
        unique = {(m["collection"], m["id"]): m for m in members}
        members = list(unique.values())
        if len(members) < 2:
            continue
        # One catalogue repository plus its graph entity is an intentional
        # cross-collection mirror. Only collisions within a collection are
        # exact duplicate candidates.
        by_collection = defaultdict(list)
        for member in members:
            by_collection[member["collection"]].append(member)
        colliding_members = [member for group in by_collection.values() if len(group) > 1 for member in group]
        if len(colliding_members) < 2:
            continue
        members = colliding_members
        # The same pair can collide on DOI and canonical URL; report once,
        # preserving all matching identity keys.
        pair_key = tuple(sorted((m["collection"], m["id"]) for m in members))
        if pair_key in seen_groups:
            existing = next(g for g in duplicate_groups if tuple(sorted((m["collection"], m["id"]) for m in g["records"])) == pair_key)
            existing["matched_keys"].append({"namespace": key[1], "value": key[2]})
            continue
        seen_groups.add(pair_key)
        duplicate_groups.append({
            "record_type": key[0],
            "records": sorted(members, key=lambda m: (m["collection"], m["id"])),
            "matched_keys": [{"namespace": key[1], "value": key[2]}],
        })

    # Repositories intentionally appear in both the repository catalogue and
    # the graph entity registry. Report these as mirrors, not duplicate errors.
    by_url = defaultdict(list)
    for record in records:
        url = normalize_url(record.get("canonical_url"))
        if url:
            by_url[(record["type"], url)].append(record)
    mirrors = []
    for (record_type, url), members in sorted(by_url.items()):
        collections = {m["collection"] for m in members}
        collection_counts = defaultdict(int)
        for member in members:
            collection_counts[member["collection"]] += 1
        if len(members) > 1 and len(collections) > 1 and all(count == 1 for count in collection_counts.values()):
            mirrors.append({
                "record_type": record_type,
                "canonical_identity": url,
                "records": sorted(members, key=lambda m: (m["collection"], m["id"])),
            })
    return {"exact_duplicate_groups": duplicate_groups, "cross_collection_mirrors": mirrors}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    parser.add_argument("--registry-dir", type=Path, default=REGISTRY, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        report = detect_duplicates(load_records(args.registry_dir))
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            duplicates = report["exact_duplicate_groups"]
            mirrors = report["cross_collection_mirrors"]
            print(f"Duplicate scan: {len(duplicates)} exact same-type collision group(s); {len(mirrors)} cross-collection mirror group(s).")
            for group in duplicates:
                print(f"\n[REVIEW REQUIRED] {group['record_type']} identity collision:")
                for record in group["records"]:
                    print(f"  {record['collection']}: {record['id']} — {record['title']}")
                for key in group["matched_keys"]:
                    print(f"  matched {key['namespace']}: {key['value']}")
            for group in mirrors:
                ids = ", ".join(f"{r['collection']}:{r['id']}" for r in group["records"])
                print(f"[EXPECTED MIRROR] {group['record_type']}: {ids}")
        return 1 if report["exact_duplicate_groups"] else 0
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"Duplicate scan failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

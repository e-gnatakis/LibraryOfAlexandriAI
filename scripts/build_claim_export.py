"""Generate a deterministic versioned read-only local claim export."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from export_claim_evidence import ROOT, export_claim, source_snapshot
from inspect_evidence import read_local, require

VERSION = "v0.1"
SCHEMAS = ("index.schema.json", "dossier.schema.json")
SOURCES = ("scripts/build_claim_export.py", "scripts/export_claim_evidence.py",
           "scripts/inspect_evidence.py", "scripts/search_registry.py")


def encode(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       indent=2) + "\n").encode()


def digest(raw):
    return sha256(raw).hexdigest()


def file_record(path, raw):
    return {"path": path, "sha256": digest(raw), "size_bytes": len(raw)}


def snapshot():
    docs, source_pins = source_snapshot()
    expected_ids = sorted(d["id"] for d in docs["discoveries"])
    require(len(expected_ids) == len(set(expected_ids)) and expected_ids,
            "empty or duplicate discovery IDs")
    generator_sources = [{"path": p, "sha256": digest(read_local(ROOT, p))} for p in SOURCES]
    files = {name: read_local(ROOT, "registry/export-schemas/" + name) for name in SCHEMAS}
    schema_files = [file_record(name, files[name]) for name in SCHEMAS]
    claims = []
    for discovery_id in expected_ids:
        dossier = export_claim(discovery_id)
        claim = dossier["claim_entity"]
        require(dossier["registry_sources"] == source_pins, "registry changed during index export")
        require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", claim["id"]) is not None, "unsafe claim ID")
        path = "claims/" + claim["id"] + ".json"
        require(path not in files, "duplicate claim path")
        raw = encode(dossier)
        files[path] = raw
        claims.append({"claim_id": claim["id"], "discovery_id": discovery_id,
                       "title": claim["title"], **file_record(path, raw)})
    require(source_snapshot()[1] == source_pins, "registry changed")
    require(all(digest(read_local(ROOT, p["path"])) == p["sha256"] for p in generator_sources),
            "generator source changed")
    require(all(read_local(ROOT, "registry/export-schemas/" + name) == files[name] for name in SCHEMAS),
            "schema changed")
    index = {"format":"LIBRARY-READONLY-INDEX/0.1", "claims": sorted(claims, key=lambda x:x["claim_id"]),
             "registry_sources": source_pins, "generator_sources":generator_sources,
             "schema_files":schema_files, "canonical_records_in_registry":len(docs["verification-records"]),
             "canonical_promotion_authorized":False,
             "limitations":["Snapshot of trusted local source bytes, not identity authentication or scientific proof.",
                            "Static JSON only; no mutation endpoints, raw source data, new reviews or canonical admission.",
                            "A historical dossier uses its original independently trusted checkout for verification."]}
    files["index.json"] = encode(index)
    return files


def build(destination):
    target = destination.resolve()
    require(not target.is_relative_to(ROOT) and not destination.is_symlink(),
            "choose a new destination outside the repository")
    require(target.parent.is_dir() and not target.exists(), "destination must be new with existing parent")
    files = snapshot()
    target.mkdir()
    folder = target / VERSION
    folder.mkdir()
    (folder/"claims").mkdir()
    for path, raw in sorted(files.items()):
        with (folder/path).open("xb") as f:
            f.write(raw)
    return {"format":"LIBRARY-READONLY-INDEX/0.1", "index_sha256":digest(files["index.json"]),
            "files":len(files), "claims":sum(path.startswith("claims/") for path in files)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.destination), sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f"Static export rejected: {exc}\n")


if __name__ == "__main__":
    main()

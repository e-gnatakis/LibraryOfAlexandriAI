"""Audit the fixed EXP-020 CVR archive offline; never execute Lean or promote claims."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import tempfile

from import_lean_record import decode, stage
from run_exp020_lean import (
    CLAIM, EXPERIMENT, GENERATORS, audit, check_dependencies, prepare_project,
)

EVIDENCE = EXPERIMENT / "evidence"
# Freeze the manifest bytes from the checked-in evidence. Updating an archive
# requires an explicit reviewed change to this index, not just a new self-hash.
RUNS = {
    "50598855042": (
        "0cc638bc64a23686d44248cfcf4dcf86a7b958666194905d7e9fc22080efb594",
        "0fa0021b66748a01ba1ccc6907b9cc31fdd845e1",
        "fcb526116e8b376802c730f908d3af543b228772",
        ("coefficient", "control", "packed"),
    ),
    "50606046735": (
        "553ed4638135653843a5296f7ddd395bbdd8820c87d38a2c3d6c6e214a0191a0",
        "33ccc3fe3cb262cd699cdfd5493cedfc7639fda0",
        "86db0ef009029729c1f26d3a644a207151c3ca40",
        ("basis",),
    ),
    "50685170744": (
        "42d659946611c6282f19262ab99daf7576731b11089366dfb3b21a1aeeb8ea61",
        "4f8f56127916c3059dab718fd740966b71a6e047",
        "09aee57b35063f24cc9282076df51de8452b51bb",
        ("bilinear",),
    ),
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_manifest(folder, run_id, expected_digest):
    manifest_path = folder / "manifest.json"
    require(manifest_path.is_file() and not manifest_path.is_symlink(),
            f"{run_id}: invalid manifest or symlink")
    raw_manifest = manifest_path.read_bytes()
    require(sha256(raw_manifest) == expected_digest, f"{run_id}: manifest digest mismatch")
    manifest = decode(raw_manifest)
    paths = {}
    for path in sorted(folder.rglob("*")):
        require(not path.is_symlink(), f"{run_id}: symlink in archive: {path.name}")
        if path.is_dir() or path == manifest_path:
            continue
        require(path.is_file(), f"{run_id}: nonregular archive member: {path.name}")
        paths[path.relative_to(folder).as_posix()] = path
    require(paths.keys() == manifest["member_sha256"].keys(),
            f"{run_id}: archive member inventory mismatch")
    for name, path in paths.items():
        require(sha256(path.read_bytes()) == manifest["member_sha256"][name],
                f"{run_id}: archive member digest mismatch: {name}")
    require(manifest["run"] ==
            f"https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/{run_id}",
            f"{run_id}: manifest run mismatch")
    return manifest, len(paths)


def check_record(folder, run_id, mode, manifest, library_commit, axiom_commit,
                 include_review_record=False):
    record_bytes = (folder / "record.json").read_bytes()
    record = decode(record_bytes)
    require(sha256(record_bytes) == manifest["member_sha256"][f"{mode}/record.json"],
            f"{run_id}/{mode}: record changed after manifest audit")
    raw_report = (folder / "adapter.json").read_bytes()
    generator = GENERATORS.get(mode)
    claim = generator.CLAIM if generator else CLAIM
    registry = generator.REGISTRY if generator else EXPERIMENT / "registry"
    theorem = generator.THEOREM if generator else "Exp020.coefficient_A03_B30_C12"
    expected_status = "REJECTED" if mode == "control" else "ACCEPTED"
    require(record["claim"]["reference"] == {"kind": "library_entity", "value": claim},
            f"{run_id}/{mode}: unexpected claim reference")
    require(record["provenance"]["source_commit"] == axiom_commit,
            f"{run_id}/{mode}: AXIOM provenance mismatch")
    require(record["verification"]["status"] == expected_status,
            f"{run_id}/{mode}: unexpected recorded status")
    with tempfile.TemporaryDirectory() as work:
        project, source_audit = prepare_project(Path(work), mode)
        if generator:
            require(source_audit == decode((folder / "source-audit.json").read_bytes()),
                    f"{run_id}/{mode}: source audit differs from reconstruction")
        if (folder / "project").exists():
            expected_files = {p.relative_to(project).as_posix(): p.read_bytes()
                              for p in project.rglob("*") if p.is_file()}
            archived_files = {p.relative_to(folder / "project").as_posix(): p.read_bytes()
                              for p in (folder / "project").rglob("*") if p.is_file()}
            require(expected_files == archived_files,
                    f"{run_id}/{mode}: archived project differs from reconstruction")
        check_dependencies((folder / "proof-axioms.txt").read_bytes(), theorem, bool(generator))
        require(stage(record, raw_report, project, registry)["verification_records"] == [record],
                f"{run_id}/{mode}: CVR staging mismatch")
    if (folder / "recheck.json").exists():
        check = decode((folder / "recheck.json").read_bytes())
        require(check["consistent"] is True and check["record_id"] == record["record_id"]
                and check["claim_id"] == claim and check["recorded_status"] == expected_status
                and check["proofs_executed"] is False and check["truth_established"] is False,
                f"{run_id}/{mode}: archived offline recheck mismatch")
    result = {
        "mode": mode,
        "negative_control": mode == "control",
        "claim_id": claim,
        "record_id": record["record_id"],
        "recorded_status": expected_status,
        "offline_consistency": True,
        "run_url": manifest["run"],
        "artifact_id": manifest["artifact_id"],
        "library_commit": library_commit,
        "axiom_commit": axiom_commit,
        "adapter_sha256": sha256(raw_report),
        "record_path": f"{run_id}/{mode}/record.json",
        "limitations": record["limitations"],
    }
    if include_review_record:
        result["record"] = record
        result["record_sha256"] = sha256(record_bytes)
        result["manifest_sha256"] = RUNS[run_id][0]
    return result


def audit_all(evidence=EVIDENCE, include_review_records=False):
    require(evidence.is_dir() and not evidence.is_symlink(), "invalid evidence directory or symlink")
    entries = {path.name: path for path in evidence.iterdir()}
    require(entries.keys() == RUNS.keys(), "archive run set differs from pinned index")
    records, members = [], 0
    for run_id, (digest, library_commit, axiom_commit, modes) in RUNS.items():
        folder = entries[run_id]
        require(folder.is_dir() and not folder.is_symlink(), f"{run_id}: invalid run directory or symlink")
        manifest, checked = check_manifest(folder, run_id, digest)
        members += checked
        require((folder / "library-commit.txt").read_text().strip() == library_commit,
                f"{run_id}: Library provenance mismatch")
        require((folder / "axiom-commit.txt").read_text().strip() == axiom_commit,
                f"{run_id}: AXIOM provenance mismatch")
        if (folder / "source-audit.json").exists():
            require(audit() == decode((folder / "source-audit.json").read_bytes()),
                    f"{run_id}: coefficient source audit mismatch")
        for mode in modes:
            records.append(check_record(folder / mode, run_id, mode, manifest,
                                        library_commit, axiom_commit, include_review_records))
    require(len({record["record_id"] for record in records}) == len(records),
            "duplicate archived CVR ID")
    return {
        "format": "LIBRARY-EXP020-ARCHIVE-AUDIT/0.1",
        "archive_runs": len(RUNS),
        "archive_members_checked": members,
        "records_checked": len(records),
        "recorded_status_counts": dict(sorted(Counter(x["recorded_status"] for x in records).items())),
        "records": records,
        "proofs_executed": False,
        "truth_established": False,
        "canonical_registry_modified": False,
        "limitations": [
            "The pinned local manifests and reconstructed project inputs are checked against archived CVRs.",
            "The original CI ZIPs, remote run logs and Lean kernels are not retrieved or executed.",
            "ACCEPTED and REJECTED describe the recorded comparator judgments, not scientific truth.",
            "The REJECTED control intentionally uses a different theorem; it does not refute the claim.",
        ],
    }



def canonical_bytes(document):
    """Stable JSON encoding for the review payload, not a signature."""
    return json.dumps(document, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def review_bundle(evidence=EVIDENCE):
    """Export a preparation-only review queue from independently pinned input."""
    report = audit_all(evidence, include_review_records=True)
    candidates = []
    for item in report["records"]:
        # An intentionally rejected statement can never be offered as a
        # verification candidate supporting the original mathematical claim.
        state = "negative_control_only" if item["negative_control"] else "pending_review"
        source = {key: item[key] for key in (
            "record_path", "record_sha256", "manifest_sha256", "adapter_sha256",
            "run_url", "artifact_id", "library_commit", "axiom_commit"
        )}
        candidates.append({
            "review_state": state,
            "canonical_promotion_authorized": False,
            "mode": item["mode"],
            "claim_id": item["claim_id"],
            "record_id": item["record_id"],
            "source": source,
            "offline_consistency": item["offline_consistency"],
            "record": item["record"],
            "review_gates": [
                {"id": "external_run_provenance", "status": "not_reviewed"},
                {"id": "canonical_claim_binding", "status": "not_reviewed"},
                {"id": "independent_scientific_scope", "status": "not_reviewed"},
            ],
        })
    bundle = {
        "format": "LIBRARY-EXP020-REVIEW-BUNDLE/0.1",
        "candidates": candidates,
        "candidate_counts": dict(sorted(Counter(c["review_state"] for c in candidates).items())),
        "proofs_executed": False,
        "truth_established": False,
        "canonical_registry_modified": False,
        "limitations": report["limitations"] + [
            "The bundle is a docket for review, not a canonical verification registry.",
            "All review gates remain unreviewed and no promotion is authorized.",
            "The bundle hash is an integrity identifier, not reviewer identity or proof.",
        ],
    }
    bundle["bundle_sha256"] = sha256(canonical_bytes(bundle))
    return bundle


def check_review_bundle(raw, evidence=EVIDENCE):
    supplied = decode(raw)
    expected = review_bundle(evidence)
    # Rebuild from the pin and compare exact normalized JSON. A caller cannot
    # attest a modified gate, claim, or status simply by recalculating the hash.
    require(canonical_bytes(supplied) == canonical_bytes(expected),
            "review bundle differs from reconstructed pinned archive")
    return {
        "format": "LIBRARY-EXP020-REVIEW-BUNDLE-CHECK/0.1",
        "consistent": True,
        "bundle_sha256": expected["bundle_sha256"],
        "candidates_checked": len(expected["candidates"]),
        "proofs_executed": False,
        "truth_established": False,
        "canonical_registry_modified": False,
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=EVIDENCE,
                        help="copy of the pinned evidence directory (default: checked-in archive)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--review-bundle", action="store_true",
                      help="export exact archived CVRs for review, not canonical promotion")
    mode.add_argument("--check-review-bundle", type=Path, metavar="BUNDLE",
                      help="rebuild and recheck a review bundle offline")
    args = parser.parse_args()
    try:
        if args.review_bundle:
            report = review_bundle(args.evidence)
        elif args.check_review_bundle:
            report = check_review_bundle(args.check_review_bundle.read_bytes(), args.evidence)
        else:
            report = audit_all(args.evidence)
        print(json.dumps(report, indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        parser.exit(1, f"Archive audit failed: {exc}\n")


if __name__ == "__main__":
    main()

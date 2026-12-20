"""Stage one AXIOM Lean CVR for review. Never execute or fetch supplied artifacts."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from validate_registry import (
    REGISTRY, VERIFICATION_REGISTRY, VERIFICATION_SCHEMA, check_lean_binding,
    load, require, verification_record_errors,
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def decode(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object)


def check_files(project, verification, report, binding):
    # Enumerate local files independently. Never open a path taken from a CVR.
    require(project.is_dir() and not project.is_symlink(), "invalid project directory")
    manifest = []
    for path in sorted(project.rglob("*")):
        relative = path.relative_to(project)
        if {".lake", ".git"}.intersection(relative.parts):
            continue
        require(not path.is_symlink(), "symlink in project")
        if not path.is_file() or (path.suffix not in {".lean", ".toml", ".json"}
                                  and relative.name != "lean-toolchain"):
            continue
        data = path.read_bytes()
        manifest.append({"path": relative.as_posix(), "sha256": digest(data), "bytes": len(data)})
    encoded = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    require(manifest == report["project_source_manifest"]
            and digest(encoded) == report["project_source_manifest_sha256"],
            "local project differs from the adapter manifest")
    hashes = {item["path"]: item["sha256"] for item in manifest}
    config = report["comparator_config"]
    require(config["path"] in hashes and hashes[config["path"]] == config["sha256"]
            and config["sha256"] in binding["config_sha256"],
            "active comparator configuration is not reviewed")
    settings = decode((project / config["path"]).read_bytes())
    require(all(settings[key] == config[key] for key in
                ("theorem_names", "permitted_axioms", "challenge_module", "solution_module")),
            "report disagrees with comparator configuration")
    require(hashes["lake-manifest.json"] == report["lake_manifest_sha256"]
            and ("lakefile.toml" in hashes or "lakefile.lean" in hashes)
            and "lean-toolchain" in hashes
            and (project / "lean-toolchain").read_text().strip() == report["toolchain"],
            "toolchain or lockfile mismatch")
    roles = {}
    for role in ("challenge", "solution"):
        name = settings[role + "_module"].replace(".", "/") + ".lean"
        require(name not in roles and name == config[role + "_source_path"]
                and hashes[name] == config[role + "_source_sha256"], "invalid " + role)
        roles[name] = role
    subjects, configs = [], []
    for path, sha in hashes.items():
        item = {"path": path, "sha256": sha}
        if path.endswith(".lean") and path != "lakefile.lean":
            subjects.append(dict(item, role=roles.get(path, "source")))
        else:
            configs.append(item)
    require(verification["subject"] == subjects and verification["configuration"] == configs,
            "CVR inputs differ from project")


def check_report(record, raw):
    verification = record["verification"]
    require(verification["report"] == {"sha256": digest(raw), "media_type": "application/json"}
            and record["record_id"] == "cvr:lean:" + digest(raw), "wrong report bytes or ID")
    report = decode(raw)
    require(report["format"] == "AXIOM-LEAN-COMPARATOR-RESULT/0.1"
            and report["backend"] == "Lean Lake comparator" and report["mode"] == "paranoid"
            and report["claim_outcome"] is None and report["axiom_outcome"] is None
            and report["backend_version"] == report["toolchain"] == "leanprover/lean4:v4.37.0"
            and verification["method"] == "formal_proof"
            and verification["backend"] == {"name": report["backend"], "version": report["toolchain"]},
            "unsupported execution")
    execution = {k: report[k] for k in ("elapsed_seconds", "timeout_seconds", "exit_code")}
    execution["sandbox"] = report["sandbox"]["mechanism"]
    command = ["lake", "comparator", "--paranoid", "--json"]
    path = report["comparator_config"]["path"]
    if path != "comparator.json":
        command.append("--config=" + path)
    require(report["command"] == command and verification["execution"] == execution
            and report["sandbox"] == {"required": True, "available": True,
                                      "mechanism": "Lake comparator bubblewrap sandbox"}
            and record["limitations"] == report["limitations"]
            and all(verification[k] == report[k] for k in ("status", "started_at", "completed_at")),
            "CVR disagrees with adapter report")
    status = "INCONCLUSIVE"
    if report["error"] is None and not report["stdout_truncated"]:
        result = report["comparator_report"] or {}
        judgement = result.get("judgement")
        stages = result.get("report", {})
        # A checker crash also gives exit 1. Only a statement or axiom
        # rejection explains a generic failure as a negative verdict.
        kernels = stages.get("kernel_reports", {})
        allowed = ("success",) if judgement == "accepted" else ("success", "skipped")
        reliable = all(item.get("judgement") in allowed for item in kernels.values())
        failed = any(stages.get(key, {}).get("judgement") == "failure"
                     for key in ("compare_statements", "check_axioms"))
        if reliable and report["exit_code"] == 0 and judgement == "accepted" and not failed:
            status = "ACCEPTED"
        elif reliable and report["exit_code"] == 1 and (
            judgement == "rejected" or (judgement == "failure" and failed)
        ):
            status = "REJECTED"
    require(status == verification["status"], "inconsistent comparator judgement")
    return report


def stage(record, raw, project, registry=REGISTRY):
    current = decode((registry / VERIFICATION_REGISTRY).read_bytes())
    entities = decode((registry / "entities.json").read_bytes())["entities"]
    bindings = decode((registry / "lean-bindings.json").read_bytes())
    current["verification_records"].append(record)
    errors = verification_record_errors(current, load(VERIFICATION_SCHEMA), entities)
    require(not errors, "\n".join(errors))
    check_lean_binding(record, bindings)
    report = check_report(record, raw)
    binding = bindings[record["claim"]["reference"]["value"]]
    check_files(project, record["verification"], report, binding)
    current["last_updated"] = datetime.now(timezone.utc).date().isoformat()
    return current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("project", type=Path)
    parser.add_argument("--registry", type=Path, default=REGISTRY, help="trusted registry directory")
    args = parser.parse_args()
    try:
        candidate = stage(decode(args.record.read_bytes()), args.report.read_bytes(),
                          args.project, args.registry)
        print(json.dumps(candidate, indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        parser.error(f"cannot import Lean record: {exc}")


if __name__ == "__main__":
    main()

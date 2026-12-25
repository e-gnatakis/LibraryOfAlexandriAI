"""Generate bound-key AXIOM CLI evidence from the existing pinned EXP-019 archive."""
import argparse
import ast
import json
import os
from pathlib import Path
import subprocess
import sys

import replay_exp019 as existing

ROOT = existing.ROOT
INDEX = existing.ARCHIVE.with_name("bound-key-handoff.json")
SUFFIXES = {"qmaps": existing.legacy.DETECTORS, "correlations": existing.legacy.BANDS}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def frozen_windows():
    """Derive expected window IDs from the frozen design, never observed rows."""
    lock = json.loads((ROOT / "data/exp018/selection-manifest-lock.json").read_bytes(),
                      object_pairs_hook=existing.unique)
    raw = (ROOT / "scripts/analyze_gw150914_exp018_calibration.py").read_text()
    constants = {}
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and target.id == "EXPECTED_STARTS":
                constants[target.id] = ast.literal_eval(node.value)
            elif isinstance(target, ast.Tuple) and all(isinstance(e, ast.Name) for e in target.elts):
                names = [e.id for e in target.elts]
                if names == ["N_FRAME", "N_SAMPLE", "N_CONTROLS"]:
                    constants.update(zip(names, ast.literal_eval(node.value), strict=True))
    starts = lock["selected_gps_starts"]
    require(constants["N_FRAME"] == lock["candidate_frame_size"] == 746
            and constants["N_SAMPLE"] == lock["sample_size"] == len(starts) == len(set(starts)) == 100
            and tuple(starts) == constants["EXPECTED_STARTS"]
            and constants["N_CONTROLS"] == 92, "frozen selection/design mismatch")
    require('label=f"exp018-{start}"' in raw and 'wid=f"{label}-{ci:03d}"' in raw,
            "changed generator window ID convention")
    return lock, starts, [f"exp018-{start}-{i:03d}" for start in starts for i in range(1, 93)]


def prepare(index):
    """Reuse the existing source verifier and exact-value projection, plus design binding."""
    for name, pin in index["source_file_sha256"].items():
        require(existing.digest((ROOT / name).read_bytes()) == pin, "source pin mismatch: " + name)
    documents = [json.loads(data, object_pairs_hook=existing.unique) for data in existing.preserved()]
    result = existing.legacy.compare_results(*documents)
    require(result["status"] != "full_sample_mismatch"
            and result["counts"]["records"] == 100
            and result["counts"]["paired_windows"] == result["counts"]["window_identity_metadata_exact"] == 9200
            and result["counts"]["source_sha256_exact"] == 200
            and documents[0]["sampling_design"] == documents[1]["sampling_design"],
            "unaligned archived sources, sample or endpoints")
    lock, starts, windows = frozen_windows()
    for doc in documents:
        design = doc["sampling_design"]
        require(design["selection_seed_hex"] == lock["selection_seed_hex"]
                and design["sample_size"] == 100 and design["fixed_controls_per_record"] == 92
                and design["selection_outcome_independent"] is True
                and [r["record_gps_start"] for r in doc["record_results"]] == starts
                and [r["window_id"] for r in doc["window_results"]] == windows,
                "result does not match independently frozen sample")
    prior = json.loads(existing.ARCHIVE.read_bytes(), object_pairs_hook=existing.unique)
    artifacts = {}
    for mode, suffixes in SUFFIXES.items():
        statement, count = existing.TARGETS[mode]
        keys = sorted(wid + "/" + suffix for wid in windows for suffix in suffixes)
        require(len(keys) == len(set(keys)) == count, "invalid independently derived keyset")
        artifacts[f"{mode}/expected-keys.json"] = existing.canonical({
            "format": "AXIOM-EXPECTED-KEYS/0.1", "keys": keys})
        artifacts[f"{mode}/statement.txt"] = statement.encode()
        for role, doc in zip(("reference", "candidate"), documents, strict=True):
            values = list(existing.observations(doc, mode))
            mapping = dict(values)
            require(len(values) == len(mapping) == count and mapping.keys() == set(keys),
                    "observations differ from independently derived keyset")
            artifacts[f"{mode}/{role}.json"] = existing.canonical({
                "format": "AXIOM-KEYED-BYTES/0.1",
                "rows": [{"key": key, "hex": mapping[key].hex()} for key in keys]})
        require(existing.digest(existing.canonical(prior["checks"][mode]["report"]))
                == index["comparisons"][mode]["report_sha256"], "historical report pin mismatch")
    require({path: existing.digest(data) for path, data in artifacts.items()}
            == index["projected_artifact_sha256"], "projected bytes differ from reviewed handoff")
    return artifacts


def run(output, axiom_source, index):
    output = output.resolve()
    axiom_source = axiom_source.resolve()
    require(not output.is_relative_to(ROOT) and not output.is_relative_to(axiom_source),
            "output must be outside both repositories")
    require(not output.exists(), "choose a new output directory")
    def git(*args):
        return subprocess.check_output(["git", "-C", str(axiom_source), *args], text=True).strip()
    require(git("rev-parse", "HEAD") == index["producer"]["commit"]
            and git("rev-parse", "HEAD^{tree}") == index["producer"]["tree"]
            and not git("status", "--porcelain"), "expected clean pinned AXIOM producer checkout")
    artifacts = prepare(index)
    output.mkdir()
    for mode in SUFFIXES:
        folder = output / mode
        folder.mkdir()
        for name, data in artifacts.items():
            if name.startswith(mode + "/"):
                (output / name).write_bytes(data)
    env = dict(os.environ, PYTHONPATH=str(axiom_source / "src"), PYTHONDONTWRITEBYTECODE="1")
    summaries = {}
    for mode in SUFFIXES:
        folder = output / mode
        target = index["comparisons"][mode]
        arguments = ["reference.json", "candidate.json", "--statement", "statement.txt",
                     "--claim-kind", "library_entity", "--claim-id", "claim-exp019-" + mode,
                     "--expected-count", str(target["expected"]), "--expected-keys", "expected-keys.json",
                     "--source-commit", index["producer"]["commit"]]
        def cli(command, extra):
            return subprocess.check_output([sys.executable, "-m", "axiom.exact_cli", command,
                                            *arguments, *extra], cwd=folder, env=env)
        created = cli("run", ["--output-dir", "replay"])
        replay = cli("recheck", ["--record", "replay/record.json", "--report", "replay/report.json",
                                 "--report-sha256", target["report_sha256"], "--expect-status", target["status"]])
        report = json.loads((folder / "replay/report.json").read_bytes())
        check = json.loads(replay)
        require([report[k] for k in ("expected_count", "matched", "mismatched", "first_difference", "status")]
                == [target[k] for k in ("expected", "matched", "mismatched", "first_difference", "status")]
                and check["expected_keys_sha256"] == target["expected_keys_sha256"]
                and all(check[k] is True for k in ("consistent", "comparison_recomputed",
                                                  "expected_keyset_checked", "external_report_digest_checked",
                                                  "source_commit_field_checked"))
                and all(check[k] is False for k in ("proofs_executed", "truth_established",
                                                   "producer_authenticated")), "unexpected replay result")
        (folder / "run-summary.json").write_bytes(created)
        (folder / "replay-summary.json").write_bytes(replay)
        summaries[mode] = {"report": report, "recheck": check}
    return {"format": index["format"], "comparisons": summaries,
            "canonical_promotion_authorized": False, "truth_established": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--axiom-source", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    index = json.loads(INDEX.read_bytes(), object_pairs_hook=existing.unique)
    result = run(args.output_dir, args.axiom_source, index)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

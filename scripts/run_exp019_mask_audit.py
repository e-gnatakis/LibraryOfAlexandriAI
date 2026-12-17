#!/usr/bin/env python3
"""Independent DQ-mask and injection-flag audit over the frozen EXP-018 sample."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import h5py
import numpy as np

from scripts.analyze_gw150914_exp018_calibration import download_file
from scripts.exp019_mask_audit import (
    REQUIRED_DQ_FLAGS,
    candidate_grid,
    classify_injection_window,
    independent_dq_window_valid,
    select_evenly_spaced_92,
)


def emit(path: Path, event: str, **fields) -> None:
    payload = {"timestamp_utc": datetime.now(timezone.utc).isoformat(), "event": event, **fields}
    line = json.dumps(payload, sort_keys=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(line + "\n")
        stream.flush()
    print("EXP019_MASK_AUDIT " + line, flush=True)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_array(values, dtype="<u4") -> str:
    array = np.asarray(values, dtype=dtype)
    return hashlib.sha256(array.tobytes(order="C")).hexdigest()


def decode(value):
    if isinstance(value, bytes):
        return value.decode("utf-8")
    if isinstance(value, np.ndarray):
        if value.ndim == 0:
            return decode(value.item())
        return [decode(item) for item in value.tolist()]
    if isinstance(value, np.generic):
        return decode(value.item())
    return value


def read_hdf5_independently(path: Path, expected_detector: str, expected_start: int) -> dict:
    with h5py.File(path, "r") as handle:
        strain_dataset = handle["strain/Strain"]
        strain = np.asarray(strain_dataset[...], dtype=np.float64)
        gps_start = float(strain_dataset.attrs["Xstart"])
        sample_rate = 1.0 / float(strain_dataset.attrs["Xspacing"])
        detector = decode(handle["meta/Detector"][()]) if "meta/Detector" in handle else None
        dq_names = [decode(x) for x in handle["quality/simple/DQShortnames"][()]]
        dq_masks = np.asarray(handle["quality/simple/DQmask"][...], dtype=np.uint32)
        injection_names = [decode(x) for x in handle["quality/injections/InjShortnames"][()]]
        injection_masks = np.asarray(handle["quality/injections/Injmask"][...], dtype=np.uint32)

    if detector != expected_detector or int(round(gps_start)) != expected_start:
        raise ValueError(f"{path.name}: detector or GPS metadata mismatch")
    if not np.isclose(sample_rate, 4096.0, atol=1e-9) or strain.size != 4096 * 4096:
        raise ValueError(f"{path.name}: unexpected strain sample rate or duration")
    if dq_masks.size != 4096 or injection_masks.size != 4096:
        raise ValueError(f"{path.name}: expected 4096 one-second quality/injection mask entries")
    nonfinite_prefix = np.concatenate((
        np.zeros(1, dtype=np.int64),
        np.cumsum(~np.isfinite(strain), dtype=np.int64),
    ))
    return {
        "detector": detector,
        "gps_start": gps_start,
        "sample_rate": sample_rate,
        "strain": strain,
        "nonfinite_prefix": nonfinite_prefix,
        "dq_names": dq_names,
        "dq_masks": dq_masks,
        "injection_names": injection_names,
        "injection_masks": injection_masks,
    }


def audit_pair(start: int, records: dict, preflight_row: dict, baseline_windows: list[dict]) -> dict:
    candidate_rows = candidate_grid(records["H1"]["gps_start"])
    detector_validity = {"H1": {}, "L1": {}}
    detector_dq_summary = {}
    detector_mask_hashes = {}
    detector_injection_hashes = {}

    for detector in ("H1", "L1"):
        record = records[detector]
        names = record["dq_names"]
        masks = record["dq_masks"]
        if len(set(names)) != len(names) or any(flag not in names for flag in REQUIRED_DQ_FLAGS):
            raise ValueError(f"{start} {detector}: required DQ names missing or duplicated")
        for index, center, excluded in candidate_rows:
            valid = False
            if not excluded:
                valid = independent_dq_window_valid(
                    gps_start=record["gps_start"],
                    sample_rate=record["sample_rate"],
                    center_gps=center,
                    dq_names=names,
                    dq_masks=masks,
                    strain_values=record["strain"],
                    nonfinite_prefix=record["nonfinite_prefix"],
                )
            detector_validity[detector][index] = valid

        flag_counts = {}
        for flag in REQUIRED_DQ_FLAGS:
            bit = names.index(flag)
            flag_counts[flag] = {
                "active_seconds": int(np.count_nonzero((masks & (1 << bit)) != 0)),
                "total_seconds": int(masks.size),
            }
        detector_dq_summary[detector] = flag_counts
        detector_mask_hashes[detector] = sha256_array(masks)
        detector_injection_hashes[detector] = sha256_array(record["injection_masks"])

    common_centres = [
        center for index, center, excluded in candidate_rows
        if not excluded and detector_validity["H1"][index] and detector_validity["L1"][index]
    ]
    expected_centres = [float(value) for value in preflight_row["eligible_centres_gps"]]
    if common_centres != expected_centres:
        raise AssertionError(
            f"{start}: independently recomputed common-centre list differs from frozen preflight "
            f"({len(common_centres)} != {len(expected_centres)})"
        )
    selected_centres = select_evenly_spaced_92(common_centres)

    expected_windows = sorted(
        [row for row in baseline_windows if int(row["record_gps_start"]) == start],
        key=lambda row: float(row["center_gps"]),
    )
    expected_window_centres = [float(row["center_gps"]) for row in expected_windows]
    if selected_centres != expected_window_centres or len(expected_windows) != 92:
        raise AssertionError(f"{start}: independent 92-control selection differs from frozen result windows")

    injection_state_counts = {
        detector: {} for detector in ("H1", "L1")
    }
    selected_window_flags = []
    for center, expected_window in zip(selected_centres, expected_windows):
        flags_by_detector = {}
        statuses = {}
        for detector in ("H1", "L1"):
            record = records[detector]
            classified = classify_injection_window(
                gps_start=record["gps_start"],
                center_gps=center,
                injection_names=record["injection_names"],
                injection_masks=record["injection_masks"],
            )
            flags_by_detector[detector] = classified
            statuses[detector] = classified["status"]
            for flag, detail in classified["flags"].items():
                bucket = injection_state_counts[detector].setdefault(
                    flag, {"absent": 0, "present": 0, "mixed": 0, "unknown": 0}
                )
                bucket[detail["state"]] += 1
        cw_stratum = f"H1_{statuses['H1']}__L1_{statuses['L1']}"
        if cw_stratum != expected_window["CW_injection_stratum"]:
            raise AssertionError(
                f"{start} at {center}: independently classified CW stratum {cw_stratum} "
                f"differs from frozen result {expected_window['CW_injection_stratum']}"
            )
        selected_window_flags.append({
            "center_gps": center,
            "CW_injection_stratum": cw_stratum,
            "H1_flags": flags_by_detector["H1"]["flags"],
            "L1_flags": flags_by_detector["L1"]["flags"],
        })

    candidate_outcomes = [
        {
            "candidate_index": index,
            "center_gps": center,
            "excluded_event_region": excluded,
            "H1_valid": detector_validity["H1"][index],
            "L1_valid": detector_validity["L1"][index],
            "common_valid": (not excluded and detector_validity["H1"][index] and detector_validity["L1"][index]),
        }
        for index, center, excluded in candidate_rows
    ]
    return {
        "record_gps_start": start,
        "candidate_count": len(candidate_rows),
        "eligible_common_centres": len(common_centres),
        "eligible_centres_exactly_match_preflight": True,
        "selected_control_count": len(selected_centres),
        "selected_centres_exactly_match_frozen_result": True,
        "all_selected_contexts_pass_independent_DQ_and_finite_sample_checks": True,
        "dq_mask_sha256": detector_mask_hashes,
        "injection_mask_sha256": detector_injection_hashes,
        "per_detector_DQ_flag_active_seconds": detector_dq_summary,
        "selected_window_injection_state_counts": injection_state_counts,
        "selected_window_flags": selected_window_flags,
        "candidate_outcomes": candidate_outcomes,
    }


PREFLIGHT_JSON_SHA256 = "c3a71772286d6548358e281a09215ba30f12711deb80c4c88afb2fb4fd17c68b"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--preflight", type=Path, required=True)
    parser.add_argument("--baseline-results", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--progress-file", type=Path, required=True)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text())
    preflight = json.loads(args.preflight.read_text())
    baseline = json.loads(args.baseline_results.read_text())
    if sha256_file(args.preflight) != PREFLIGHT_JSON_SHA256:
        raise ValueError("preflight JSON SHA-256 differs from the frozen EXP-018 value")
    if (
        preflight.get("experiment") != "EXP-018"
        or preflight.get("stage") != "eligibility_only_preflight"
        or preflight.get("outcome_blind") is not True
        or preflight.get("qmaps_computed") != 0
        or preflight.get("psds_computed") != 0
        or preflight.get("correlations_computed") != 0
        or preflight.get("partial_failed_run_results_reused") is not False
        or preflight.get("sample_size") != 100
        or preflight.get("fixed_controls_per_record") != 92
    ):
        raise ValueError("invalid or non-outcome-blind frozen preflight")
    if len(manifest["selected_records"]) != 100 or len(preflight["records"]) != 100:
        raise ValueError("frozen sample must contain exactly 100 records")
    if manifest.get("selection_seed_hex") != preflight.get("selection_seed_hex"):
        raise ValueError("selection manifest seed differs from the frozen preflight")
    if len(baseline.get("record_results", [])) != 100 or len(baseline.get("window_results", [])) != 9200:
        raise ValueError("baseline result does not contain the frozen 100-record/9,200-window sample")

    preflight_rows = {int(row["gps_start"]): row for row in preflight["records"]}
    expected_hashes = {}
    for line in preflight["source_checksums"]:
        digest, filename = line.split("  ", 1)
        detector, gps_text = filename.split("-", 1)
        gps = int(gps_text.split(".", 1)[0])
        expected_hashes.setdefault(gps, {})[detector] = digest

    baseline_windows = baseline["window_results"]
    record_results = []
    global_injection_counts = {"H1": {}, "L1": {}}
    args.data_dir.mkdir(parents=True, exist_ok=True)
    emit(args.progress_file, "audit_started", records_total=100, candidate_positions_per_record=128)

    for index, item in enumerate(manifest["selected_records"], 1):
        start = int(item["gps_start"])
        paths = {d: args.data_dir / f"{d}-{start}.hdf5" for d in ("H1", "L1")}
        try:
            for detector in ("H1", "L1"):
                download_file(
                    item[f"{detector}_hdf5_url"], paths[detector],
                    progress_path=args.progress_file, gps_start=start, detector=detector,
                )
                actual = sha256_file(paths[detector])
                if actual != expected_hashes[start][detector]:
                    raise ValueError(f"{start} {detector}: source hash differs from frozen preflight")
                emit(
                    args.progress_file, "source_checksum_verified",
                    record_index=index, records_total=100, gps_start=start,
                    detector=detector, sha256=actual, bytes=paths[detector].stat().st_size,
                )
            records = {
                detector: read_hdf5_independently(paths[detector], detector, start)
                for detector in ("H1", "L1")
            }
            if round(records["H1"]["gps_start"], 6) != round(records["L1"]["gps_start"], 6):
                raise ValueError(f"{start}: H1/L1 GPS starts differ")
            result = audit_pair(start, records, preflight_rows[start], baseline_windows)
            result["source_sha256"] = {
                detector: sha256_file(paths[detector]) for detector in ("H1", "L1")
            }
            record_results.append(result)
            for detector in ("H1", "L1"):
                for flag, states in result["selected_window_injection_state_counts"][detector].items():
                    target = global_injection_counts[detector].setdefault(
                        flag, {"absent": 0, "present": 0, "mixed": 0, "unknown": 0}
                    )
                    for state, count in states.items():
                        target[state] += count
            emit(
                args.progress_file, "record_audited",
                record_index=index, records_total=100, gps_start=start,
                eligible_common_centres=result["eligible_common_centres"],
                selected_controls=result["selected_control_count"],
            )
        finally:
            for path in paths.values():
                path.unlink(missing_ok=True)

    if len(record_results) != 100 or sum(x["selected_control_count"] for x in record_results) != 9200:
        raise AssertionError("mask audit did not cover all 100 records and 9,200 selected controls")
    result = {
        "experiment": "EXP-019",
        "work_package": "WP-D",
        "status": "completed_independent_DQ_and_injection_mask_audit",
        "scope": {
            "records": 100,
            "candidate_positions_per_record": 128,
            "candidate_positions_total": 12800,
            "selected_paired_windows": 9200,
            "detector_contexts": 18400,
            "sample_rate_hz": 4096,
            "context_seconds": 8,
        },
        "method": {
            "DQ_logic": "independent standard-library implementation of the frozen DATA/CBC_CAT1/CBC_CAT2 bit tests and finite-sample checks",
            "candidate_grid": "file_start + 16 seconds + 32 seconds * index, index 0..127; exclude centres within 16 seconds of GW150914",
            "selection": "92 evenly spaced GPS-order quantiles with Python round ties-to-even",
            "injection_logic": "independent classification of every NO_* flag across floor(start)..ceil(stop) 1-Hz mask samples",
            "preflight_limitation": "The frozen eligibility preflight preserves source hashes and eligible-centre lists, but not raw mask vectors. Therefore this audit independently hashes raw HDF5 masks and requires exact equality of every derived common-centre list with preflight; it does not claim direct mask-vector equality to a preflight vector that was never stored.",
        },
        "summary": {
            "records_exactly_match_preflight": sum(x["eligible_centres_exactly_match_preflight"] for x in record_results),
            "records_selected_centres_match_frozen_results": sum(x["selected_centres_exactly_match_frozen_result"] for x in record_results),
            "all_selected_contexts_DQ_valid": all(x["all_selected_contexts_pass_independent_DQ_and_finite_sample_checks"] for x in record_results),
            "source_files_checksum_verified": 200,
            "DQ_mask_arrays_hashed": 200,
            "injection_mask_arrays_hashed": 200,
            "paired_windows_injection_strata_match_frozen_results": sum(len(x["selected_window_flags"]) for x in record_results),
            "global_injection_flag_state_counts": global_injection_counts,
        },
        "record_results": record_results,
        "non_claims": [
            "DQ flags are data-quality labels and do not establish astrophysical or instrumental causation.",
            "Injection flags describe operating conditions; they do not prove that an observed morphology was caused by an injection.",
            "This audit does not establish a p-value, false-alarm rate, or detection significance.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    emit(args.progress_file, "audit_completed", records=100, paired_windows=9200)
    print(json.dumps(result["summary"], indent=2), flush=True)


if __name__ == "__main__":
    main()

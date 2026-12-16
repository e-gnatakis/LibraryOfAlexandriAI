#!/usr/bin/env python3
"""Build the frozen EXP-015 paired-control manifest from official O1 HDF5 files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from .analyze_gw150914_background import read_long_strain, select_common_controls
    from .prepare_gw150914_exp015_controls import (
        build_selection_manifest,
        classify_injection_flags,
    )
except ImportError:
    from analyze_gw150914_background import read_long_strain, select_common_controls
    from prepare_gw150914_exp015_controls import (
        build_selection_manifest,
        classify_injection_flags,
    )

EVENT_RECORD_START = 1126256640
EVENT_REFERENCE_GPS = 1126259462.422
CANDIDATE_STARTS = (
    1127002112, 1127690240, 1129037824, 1129730048, 1130475520,
    1131765760, 1133129728, 1134497792, 1135869952, 1137242112,
)
EXPECTED_STARTS = (EVENT_RECORD_START, *CANDIDATE_STARTS)


def analyse_records(records: list[tuple[str, Path, Path]]) -> dict:
    if len(records) != len(EXPECTED_STARTS):
        raise ValueError(f"expected exactly 11 source records; received {len(records)}")

    prepared = []
    provenance = {}
    seen_starts = set()
    for label, h1_path, l1_path in records:
        h1 = read_long_strain(h1_path)
        l1 = read_long_strain(l1_path)
        if h1["metadata"].get("Detector") != "H1" or l1["metadata"].get("Detector") != "L1":
            raise ValueError(f"{label}: detector metadata mismatch")
        h1_start = round(float(h1["gps_start"]), 6)
        l1_start = round(float(l1["gps_start"]), 6)
        if h1_start != l1_start:
            raise ValueError(f"{label}: H1/L1 GPS starts differ")
        if h1_start not in EXPECTED_STARTS:
            raise ValueError(f"{label}: unexpected GPS start {h1_start}")
        if h1_start in seen_starts:
            raise ValueError(f"duplicate source GPS start {h1_start}")
        seen_starts.add(h1_start)

        selected = select_common_controls([h1], [l1], max_controls_per_record=128)
        centres = sorted(float(item[2]) for item in selected)
        if len(centres) < 16:
            raise ValueError(f"{label}: only {len(centres)} valid paired centres; need at least 16")

        def injection_payload(record: dict) -> dict:
            quality = record["metadata"]["quality"]
            return {
                "gps_start": float(record["gps_start"]),
                "inj_names": list(quality["inj_names"]),
                "inj_mask": [int(value) for value in quality["inj_mask"]],
            }

        prepared.append({
            "gps_start": h1_start,
            "eligible_common_centres_gps": centres,
            "detectors": {"H1": injection_payload(h1), "L1": injection_payload(l1)},
        })
        provenance[str(int(h1_start))] = {
            "label": label,
            "role": "event-reference-record" if int(h1_start) == EVENT_RECORD_START else "candidate-control-record",
            "H1": {
                "file": h1["file"], "sha256": h1["sha256"], "bytes": h1["bytes"],
                "nan_fraction": h1["nan_fraction"],
            },
            "L1": {
                "file": l1["file"], "sha256": l1["sha256"], "bytes": l1["bytes"],
                "nan_fraction": l1["nan_fraction"],
            },
            "eligible_common_center_count": len(centres),
        }
        if int(h1_start) == EVENT_RECORD_START:
            provenance[str(int(h1_start))]["event_reference_injection_context"] = {
                "H1": classify_injection_flags(injection_payload(h1), EVENT_REFERENCE_GPS),
                "L1": classify_injection_flags(injection_payload(l1), EVENT_REFERENCE_GPS),
            }
        del h1, l1

    missing = sorted(set(EXPECTED_STARTS) - seen_starts)
    if missing:
        raise ValueError(f"missing expected source records: {missing}")

    manifest = build_selection_manifest(prepared, count_per_record=16)
    if manifest["source_record_count"] != 11 or manifest["paired_control_window_count"] != 176:
        raise ValueError("manifest did not produce the required 11 × 16 paired control windows")

    for item in manifest["records"]:
        key = str(int(item["record_gps_start"]))
        item["source"] = provenance[key]
        item["role"] = provenance[key]["role"]

    manifest["event_reference_target"] = {
        "center_gps": EVENT_REFERENCE_GPS,
        "record_gps_start": EVENT_RECORD_START,
        "role": "separate-reference-observation-not-included-in-control-count",
        "injection_by_detector": provenance[str(EVENT_RECORD_START)]["event_reference_injection_context"],
    }
    manifest["source_record_selection"] = {
        "method": "ten EXP-006 farthest-point metadata candidates plus the established event record",
        "candidate_gps_starts": list(CANDIDATE_STARTS),
        "event_record_gps_start": EVENT_RECORD_START,
        "generalization_limit": "The ten candidates are not a random sample of O1.",
    }
    manifest["source_provenance"] = provenance
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--record", nargs=3, action="append",
        metavar=("LABEL", "H1_HDF5", "L1_HDF5"), required=True,
    )
    parser.add_argument("--output", type=Path, default=Path("exp015-selection-manifest.json"))
    args = parser.parse_args()
    records = [(label, Path(h1), Path(l1)) for label, h1, l1 in args.record]
    result = analyse_records(records)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"],
        "source_records": result["source_record_count"],
        "paired_control_windows": result["paired_control_window_count"],
        "event_reference_gps": result["event_reference_target"]["center_gps"],
        "output": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()

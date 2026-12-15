#!/usr/bin/env python3
"""Select well-spaced matched H1/L1 O1 strain files for a background extension.

This is a metadata-only candidate selector. It does not certify data-quality
segments, inspect hardware-injection masks, or replace the analysis pipeline.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


FILE_DURATION_SECONDS = 4096
DEFAULT_ARCHIVE_INTERVAL = (1126224017, 1126310417)


def _records_by_start(payload: dict, detector: str) -> dict[int, dict]:
    if payload.get("dataset") != "O1":
        raise ValueError("expected GWOSC O1 archive metadata")
    records = {}
    for item in payload.get("strain", []):
        if item.get("detector") != detector:
            continue
        if item.get("format", "").lower() != "hdf5":
            continue
        if int(item.get("sampling_rate", 0)) != 4096:
            continue
        if int(item.get("duration", 0)) != FILE_DURATION_SECONDS:
            continue
        start = int(item["GPSstart"])
        if start in records:
            raise ValueError(f"duplicate {detector} file start: {start}")
        records[start] = item
    return records


def _overlaps(start: int, other_start: int) -> bool:
    return (
        start < other_start + FILE_DURATION_SECONDS
        and start + FILE_DURATION_SECONDS > other_start
    )


def select_candidates(
    h1_payload: dict,
    l1_payload: dict,
    *,
    existing_starts: tuple[int, ...] = (1126256640, 1126260736, 1126309888),
    max_selected: int = 6,
    min_duty_cycle: float = 90.0,
    archive_interval_gps: tuple[int, int] = DEFAULT_ARCHIVE_INTERVAL,
) -> dict:
    if max_selected < 1:
        raise ValueError("max_selected must be at least one")
    if not 0 <= min_duty_cycle <= 100:
        raise ValueError("min_duty_cycle must be between 0 and 100")
    if len(archive_interval_gps) != 2 or archive_interval_gps[0] >= archive_interval_gps[1]:
        raise ValueError("archive_interval_gps must be an increasing (start, end) pair")

    h1 = _records_by_start(h1_payload, "H1")
    l1 = _records_by_start(l1_payload, "L1")
    common = sorted(set(h1) & set(l1))
    candidates = []
    matched_interval_screen = []
    for start in common:
        h1_duty = float(h1[start].get("duty_cycle", 0.0))
        l1_duty = float(l1[start].get("duty_cycle", 0.0))
        pair_duty = min(h1_duty, l1_duty)
        overlaps_existing = any(
            _overlaps(start, old) for old in existing_starts
        )
        exclusion_reasons = []
        if overlaps_existing:
            exclusion_reasons.append("overlaps_existing_EXP004_interval")
        if pair_duty < min_duty_cycle:
            exclusion_reasons.append("minimum_detector_duty_cycle_below_threshold")
        screen_record = {
            "gps_start": start,
            "H1_duty_cycle_percent": h1_duty,
            "L1_duty_cycle_percent": l1_duty,
            "minimum_detector_duty_cycle_percent": pair_duty,
            "overlaps_existing_EXP004_interval": overlaps_existing,
            "eligible": not exclusion_reasons,
            "exclusion_reasons": exclusion_reasons,
        }
        matched_interval_screen.append(screen_record)
        if exclusion_reasons:
            continue
        candidates.append({
            "gps_start": start,
            "duration_seconds": FILE_DURATION_SECONDS,
            "H1": {
                "url": h1[start]["url"],
                "duty_cycle_percent": h1_duty,
            },
            "L1": {
                "url": l1[start]["url"],
                "duty_cycle_percent": l1_duty,
            },
            "minimum_detector_duty_cycle_percent": pair_duty,
        })

    # Deterministic farthest-point selection spreads new intervals across the
    # archive instead of taking a contiguous block near the event.
    selected = []
    remaining = list(candidates)
    anchors = list(existing_starts)
    if remaining and not anchors:
        # With no pre-existing intervals, seed deterministically with the
        # highest-duty candidate (earliest GPS start breaks ties).
        choice = max(
            remaining,
            key=lambda item: (
                item["minimum_detector_duty_cycle_percent"],
                -item["gps_start"],
            ),
        )
        selected.append(choice)
        anchors.append(choice["gps_start"])
        remaining.remove(choice)
    while remaining and len(selected) < max_selected:
        choice = max(
            remaining,
            key=lambda item: (
                min(abs(item["gps_start"] - anchor) for anchor in anchors),
                item["minimum_detector_duty_cycle_percent"],
                -item["gps_start"],
            ),
        )
        selected.append(choice)
        anchors.append(choice["gps_start"])
        remaining.remove(choice)

    selected.sort(key=lambda item: item["gps_start"])
    return {
        "experiment": "EXP-006",
        "title": "GWOSC O1 matched H1/L1 background segment candidate survey",
        "status": "metadata_screen_only",
        "source": {
            "dataset": "O1",
            "archive_interval_gps": list(archive_interval_gps),
            "archive_endpoints": [
                f"https://gwosc.org/archive/links/O1/H1/{archive_interval_gps[0]}/{archive_interval_gps[1]}/json/",
                f"https://gwosc.org/archive/links/O1/L1/{archive_interval_gps[0]}/{archive_interval_gps[1]}/json/",
            ],
            "selection_requirements": [
                "matched H1/L1 GPS start",
                "4096-second HDF5 strain",
                "4096 Hz sampling",
                f"minimum detector duty cycle >= {min_duty_cycle:.1f}%",
                "no overlap with the three existing EXP-004 intervals",
            ],
        },
        "counts": {
            "H1_eligible_files": len(h1),
            "L1_eligible_files": len(l1),
            "matched_intervals": len(common),
            "eligible_new_pairs": len(candidates),
            "selected_pairs": len(selected),
        },
        "existing_exp004_starts": list(existing_starts),
        "matched_interval_screen": matched_interval_screen,
        "selected_pairs": selected,
        "limitations": [
            "Duty cycle is a coarse archive statistic, not a substitute for per-sample DATA, CBC_CAT1, and CBC_CAT2 checks.",
            "Hardware-injection masks are not assessed by this metadata-only survey.",
            "Selected files must be downloaded, hash-pinned, and passed through the existing quality-aware analysis before inclusion.",
            "The farthest-point rule is a deterministic sampling heuristic, not a statistical sampling design.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--h1", type=Path, required=True)
    parser.add_argument("--l1", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("exp006-candidates.json"))
    parser.add_argument("--max-selected", type=int, default=6)
    parser.add_argument("--min-duty-cycle", type=float, default=90.0)
    parser.add_argument("--gps-start", type=int, default=DEFAULT_ARCHIVE_INTERVAL[0])
    parser.add_argument("--gps-end", type=int, default=DEFAULT_ARCHIVE_INTERVAL[1])
    args = parser.parse_args()
    result = select_candidates(
        json.loads(args.h1.read_text(encoding="utf-8")),
        json.loads(args.l1.read_text(encoding="utf-8")),
        max_selected=args.max_selected,
        min_duty_cycle=args.min_duty_cycle,
        archive_interval_gps=(args.gps_start, args.gps_end),
    )
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"],
        "matched_intervals": result["counts"]["matched_intervals"],
        "eligible_new_pairs": result["counts"]["eligible_new_pairs"],
        "selected_pairs": result["counts"]["selected_pairs"],
        "output": str(args.output),
        "warning": "metadata screen only; per-sample DQ and injection masks remain unverified",
    }, indent=2))


if __name__ == "__main__":
    main()

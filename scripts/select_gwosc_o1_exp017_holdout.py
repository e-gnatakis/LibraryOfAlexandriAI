#!/usr/bin/env python3
"""Reproduce the metadata-only, stratified EXP-017 O1 holdout selection."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

INPUT_SHA256 = "395c3dab4c6f7f1d6240a6b5f2a7d9d85ab3551eca449416303d6a1e183b19a0"
SEED = "EXP-017-v1"
STRATA = 10
RECORD_SECONDS = 4096
PREVIOUS_STARTS = (
    1126256640, 1127002112, 1127690240, 1129037824, 1129730048,
    1130475520, 1131765760, 1133129728, 1134497792, 1135869952,
    1137242112,
)
EXPECTED_STARTS = (
    1126649856, 1127718912, 1129070592, 1129979904, 1131642880,
    1132744704, 1132937216, 1134575616, 1135489024, 1136275456,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def rank_hash(gps_start: int) -> str:
    return hashlib.sha256(f"{SEED}|{gps_start}".encode("ascii")).hexdigest()


def select_holdout_records(candidate_data: dict) -> dict:
    rows = candidate_data.get("matched_interval_screen")
    if not isinstance(rows, list) or len(rows) != 1330:
        raise ValueError("candidate input must contain the frozen 1,330-row matched-interval screen")

    eligible = [
        row for row in rows
        if row.get("eligible") is True
        and row.get("overlaps_existing_EXP004_interval") is False
    ]
    if len(eligible) != 766:
        raise ValueError(f"expected 766 metadata-eligible pairs, received {len(eligible)}")

    prior = set(PREVIOUS_STARTS)
    remaining = [row for row in eligible if int(row["gps_start"]) not in prior]
    if len(remaining) != 756:
        raise ValueError(f"expected 756 candidates after prior-record exclusion, received {len(remaining)}")

    starts = [int(row["gps_start"]) for row in remaining]
    if len(starts) != len(set(starts)):
        raise ValueError("candidate GPS starts must be unique")
    gps_min, gps_max = min(starts), max(starts)
    span = gps_max - gps_min + 1
    selected = []
    strata = []

    for stratum in range(STRATA):
        lower = gps_min + (span * stratum) // STRATA
        upper = gps_min + (span * (stratum + 1)) // STRATA
        pool = [row for row in remaining if lower <= int(row["gps_start"]) < upper]
        ranked = sorted(pool, key=lambda row: rank_hash(int(row["gps_start"])))
        chosen = None
        occupied = list(PREVIOUS_STARTS) + [item["gps_start"] for item in selected]
        for row in ranked:
            start = int(row["gps_start"])
            if all(abs(start - old) >= RECORD_SECONDS for old in occupied):
                chosen = row
                break
        if chosen is None:
            raise ValueError(f"no non-overlapping candidate available in GPS stratum {stratum}")

        start = int(chosen["gps_start"])
        h1_duty = float(chosen["H1_duty_cycle_percent"])
        l1_duty = float(chosen["L1_duty_cycle_percent"])
        if min(h1_duty, l1_duty) < 90.0:
            raise ValueError(f"selected record {start} fails the 90% metadata duty-cycle screen")
        bucket = (start // 4096) * 4096
        selected.append({
            "stratum": stratum,
            "gps_start": start,
            "candidate_pool_size": len(pool),
            "selection_rank_sha256": rank_hash(start),
            "H1_archive_duty_cycle_percent": h1_duty,
            "L1_archive_duty_cycle_percent": l1_duty,
            "H1_hdf5_url": f"https://gwosc.org/archive/data/O1/{bucket}/H-H1_LOSC_4_V1-{start}-4096.hdf5",
            "L1_hdf5_url": f"https://gwosc.org/archive/data/O1/{bucket}/L-L1_LOSC_4_V1-{start}-4096.hdf5",
        })
        strata.append({
            "stratum": stratum,
            "gps_start_min_inclusive": lower,
            "gps_start_max_exclusive": upper,
            "eligible_candidates_after_prior_exclusions": len(pool),
            "selected_gps_start": start,
        })

    actual = tuple(item["gps_start"] for item in selected)
    if actual != EXPECTED_STARTS:
        raise ValueError(f"frozen selection mismatch: expected {EXPECTED_STARTS}, received {actual}")

    all_starts = list(PREVIOUS_STARTS) + list(actual)
    for index, start in enumerate(all_starts):
        for other in all_starts[index + 1:]:
            if abs(start - other) < RECORD_SECONDS:
                raise ValueError(f"selected or prior records overlap: {start}, {other}")

    return {
        "experiment": "EXP-017",
        "selection_seed": SEED,
        "source_candidate_json_sha256": INPUT_SHA256,
        "candidate_population": {
            "matched_intervals": 1330,
            "eligible_minimum_detector_duty_cycle_at_least_90_percent": 766,
            "previously_analyzed_records_excluded": 11,
            "remaining_eligible_records": 756,
            "gps_start_min": gps_min,
            "gps_start_max": gps_max,
            "strata": strata,
        },
        "previously_analyzed_gps_starts": list(PREVIOUS_STARTS),
        "selected_records": selected,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate_json", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    digest = sha256_file(args.candidate_json)
    if digest != INPUT_SHA256:
        raise SystemExit(f"candidate JSON SHA-256 mismatch: {digest}")
    data = json.loads(args.candidate_json.read_text(encoding="utf-8"))
    result = select_holdout_records(data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\\n", encoding="utf-8")
    print(f"EXP-017 frozen selection reproduced: {len(result['selected_records'])} records")


if __name__ == "__main__":
    main()

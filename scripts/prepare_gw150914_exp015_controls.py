#!/usr/bin/env python3
"""EXP-015 deterministic control-centre selection and injection-mask stratification.

This module deliberately uses only the Python standard library so the
selection contract can be tested independently of the numerical pipeline.
"""
from __future__ import annotations

import math
from typing import Any

DETECTORS = ("H1", "L1")
PRIMARY_INJECTION_FLAG = "NO_CW_HW_INJ"


def _finite_number(value: Any, label: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be numeric") from exc
    if not math.isfinite(number):
        raise ValueError(f"{label} must be finite")
    return number


def select_evenly_spaced_centres(centres_gps: list[float], count: int | None = 16) -> list[dict]:
    """Select fixed GPS-order quantiles, or every eligible centre when count is None."""
    if count is not None and (not isinstance(count, int) or isinstance(count, bool) or count < 1):
        raise ValueError("count must be a positive integer or None")
    values = [_finite_number(value, "GPS centre") for value in centres_gps]
    if len(set(values)) != len(values):
        raise ValueError("eligible GPS centres must be unique")
    ordered = sorted(values)
    if count is None:
        indices = list(range(len(ordered)))
    elif len(values) < count:
        raise ValueError(f"need at least {count} eligible centres; found {len(values)}")
    elif count == 1:
        indices = [(len(ordered) - 1) // 2]
    else:
        indices = [int(round(i * (len(ordered) - 1) / (count - 1))) for i in range(count)]
    if len(set(indices)) != len(indices):
        raise ValueError("control selection produced duplicate indices")
    return [
        {"eligible_index": index, "center_gps": ordered[index]}
        for index in indices
    ]


def classify_injection_flags(
    detector_record: dict,
    center_gps: float,
    *,
    context_half_width_seconds: float = 4.0,
) -> dict:
    """Classify every NO_* absence flag across the full sample-quality context.

    The injection mask is sampled at 1 Hz. The interval uses floor(start) and
    ceil(stop), matching the established quality-mask indexing convention.
    """
    center = _finite_number(center_gps, "center_gps")
    gps_start = _finite_number(detector_record.get("gps_start"), "gps_start")
    half = _finite_number(context_half_width_seconds, "context_half_width_seconds")
    if half <= 0:
        raise ValueError("context_half_width_seconds must be positive")

    names = detector_record.get("inj_names")
    masks = detector_record.get("inj_mask")
    if not isinstance(names, list) or not isinstance(masks, list) or not names or not masks:
        return {
            "status": "unknown",
            "reason": "missing_or_malformed_injection_mask",
            "flags": {},
        }
    if len(set(names)) != len(names) or not all(isinstance(name, str) for name in names):
        return {"status": "unknown", "reason": "invalid_injection_flag_names", "flags": {}}

    first = math.floor(center - half - gps_start)
    last = math.ceil(center + half - gps_start)
    if first < 0 or last > len(masks) or first >= last:
        return {
            "status": "unknown",
            "reason": "context_outside_injection_mask",
            "flags": {},
            "mask_slice": [first, last],
        }
    selected = masks[first:last]
    try:
        values = [int(value) for value in selected]
    except (TypeError, ValueError, OverflowError):
        return {"status": "unknown", "reason": "non_integer_injection_mask", "flags": {}}

    flags = {}
    for bit, name in enumerate(names):
        if not name.startswith("NO_"):
            continue
        set_count = sum(bool(value & (1 << bit)) for value in values)
        total = len(values)
        if set_count == total:
            state = "absent"
        elif set_count == 0:
            state = "present"
        else:
            state = "mixed"
        flags[name] = {
            "state": state,
            "set_seconds": set_count,
            "total_seconds": total,
        }

    if PRIMARY_INJECTION_FLAG not in flags:
        status = "unknown"
        reason = "NO_CW_HW_INJ_flag_missing"
    else:
        status = flags[PRIMARY_INJECTION_FLAG]["state"]
        reason = None
    return {
        "status": status,
        "reason": reason,
        "flags": flags,
        "mask_slice": [first, last],
    }


def build_selection_manifest(records: list[dict], count_per_record: int | None = 16, experiment: str = "EXP-015") -> dict:
    """Build a frozen manifest from validated common centres; None selects the full census."""
    if not isinstance(records, list) or not records:
        raise ValueError("records must be a non-empty list")
    starts = [_finite_number(record.get("gps_start"), "record gps_start") for record in records]
    if len(set(starts)) != len(starts):
        raise ValueError("source records must have unique GPS start times")

    output_records = []
    total_controls = 0
    for record in sorted(records, key=lambda item: float(item["gps_start"])):
        start = float(record["gps_start"])
        centres = record.get("eligible_common_centres_gps")
        selected = select_evenly_spaced_centres(centres, count_per_record)
        detector_data = record.get("detectors", {})
        detector_classifications = {}
        for detector in DETECTORS:
            payload = detector_data.get(detector, {})
            detector_classifications[detector] = [
                {
                    "center_gps": item["center_gps"],
                    **classify_injection_flags(payload, item["center_gps"]),
                }
                for item in selected
            ]
        output_records.append({
            "record_gps_start": start,
            "eligible_common_center_count": len(centres),
            "selected_center_count": len(selected),
            "selected_centres": selected,
            "injection_by_detector": detector_classifications,
        })
        total_controls += len(selected)

    return {
        "experiment": experiment,
        "selection_method": ("all_eligible_common_centres_sorted_by_gps" if count_per_record is None else "evenly_spaced_gps_order_indices_with_python_round_ties_to_even"),
        "count_per_record": count_per_record,
        "source_record_count": len(output_records),
        "paired_control_window_count": total_controls,
        "records": output_records,
        "interpretation_warning": (
            "Controls from preselected O1 records; not a random O1 sample "
            "and not a set of statistically independent trials."
        ),
    }


if __name__ == "__main__":
    raise SystemExit("Import build_selection_manifest from the EXP-015 workflow driver.")

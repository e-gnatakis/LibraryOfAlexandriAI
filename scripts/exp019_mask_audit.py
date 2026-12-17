"""Independent, standard-library DQ and injection-mask audit primitives for EXP-019."""
from __future__ import annotations

import math

REQUIRED_DQ_FLAGS = ("DATA", "CBC_CAT1", "CBC_CAT2")
PRIMARY_CW_FLAG = "NO_CW_HW_INJ"
EVENT_GPS = 1126259462.422
CONTROL_FIRST_OFFSET = 16.0
CONTROL_SPACING = 32.0
CONTROL_CANDIDATES = 128
EVENT_EXCLUSION = 16.0
CONTEXT_HALF_WIDTH = 4.0
CONTROLS_PER_RECORD = 92


def candidate_grid(gps_start: float) -> list[tuple[int, float, bool]]:
    """Return all 128 inherited candidate centres and event-exclusion status."""
    start = float(gps_start)
    return [
        (index, start + CONTROL_FIRST_OFFSET + CONTROL_SPACING * index,
         abs(start + CONTROL_FIRST_OFFSET + CONTROL_SPACING * index - EVENT_GPS) <= EVENT_EXCLUSION)
        for index in range(CONTROL_CANDIDATES)
    ]


def _window_mask_slice(gps_start: float, center_gps: float, mask_length: int) -> tuple[int, int]:
    first = math.floor(float(center_gps) - CONTEXT_HALF_WIDTH - float(gps_start))
    last = math.ceil(float(center_gps) + CONTEXT_HALF_WIDTH - float(gps_start))
    if first < 0 or last > mask_length or first >= last:
        raise ValueError("8-second context is outside the 1-Hz quality mask")
    return first, last


def independent_dq_window_valid(
    *,
    gps_start: float,
    sample_rate: float,
    center_gps: float,
    dq_names: list[str],
    dq_masks: list[int],
    strain_values,
    nonfinite_prefix=None,
) -> bool:
    """Recompute DQ and finite-sample validity without project helper functions."""
    if len(set(dq_names)) != len(dq_names):
        raise ValueError("duplicate DQ short names")
    if any(flag not in dq_names for flag in REQUIRED_DQ_FLAGS):
        raise ValueError("required DATA/CBC_CAT1/CBC_CAT2 flag missing")
    first, last = _window_mask_slice(gps_start, center_gps, len(dq_masks))
    for flag in REQUIRED_DQ_FLAGS:
        bit = dq_names.index(flag)
        required_bit = 1 << bit
        if any((int(value) & required_bit) == 0 for value in dq_masks[first:last]):
            return False

    fs = float(sample_rate)
    start_index = int(round((float(center_gps) - CONTEXT_HALF_WIDTH - float(gps_start)) * fs))
    stop_index = int(round((float(center_gps) + CONTEXT_HALF_WIDTH - float(gps_start)) * fs))
    if start_index < 0 or stop_index > len(strain_values) or stop_index - start_index != int(8 * fs):
        return False
    if nonfinite_prefix is not None:
        return int(nonfinite_prefix[stop_index]) - int(nonfinite_prefix[start_index]) == 0
    return all(math.isfinite(float(value)) for value in strain_values[start_index:stop_index])


def select_evenly_spaced_92(centres: list[float]) -> list[float]:
    ordered = sorted(float(value) for value in centres)
    if len(ordered) < CONTROLS_PER_RECORD or len(set(ordered)) != len(ordered):
        raise ValueError("need at least 92 unique eligible centres")
    indices = [
        int(round(i * (len(ordered) - 1) / (CONTROLS_PER_RECORD - 1)))
        for i in range(CONTROLS_PER_RECORD)
    ]
    if len(set(indices)) != CONTROLS_PER_RECORD:
        raise ValueError("92-control quantile selection produced duplicate indices")
    return [ordered[index] for index in indices]


def classify_injection_window(
    *,
    gps_start: float,
    center_gps: float,
    injection_names: list[str],
    injection_masks: list[int],
) -> dict:
    """Independently classify every NO_* injection-absence bit over the 8-s context."""
    if len(set(injection_names)) != len(injection_names):
        raise ValueError("duplicate injection short names")
    first, last = _window_mask_slice(gps_start, center_gps, len(injection_masks))
    selected = [int(value) for value in injection_masks[first:last]]
    flags = {}
    for bit, name in enumerate(injection_names):
        if not name.startswith("NO_"):
            continue
        set_count = sum(bool(value & (1 << bit)) for value in selected)
        total = len(selected)
        state = "absent" if set_count == total else "present" if set_count == 0 else "mixed"
        flags[name] = {"state": state, "set_seconds": set_count, "total_seconds": total}
    if PRIMARY_CW_FLAG not in flags:
        status = "unknown"
        reason = "NO_CW_HW_INJ flag missing"
    else:
        status = flags[PRIMARY_CW_FLAG]["state"]
        reason = None
    return {"status": status, "reason": reason, "flags": flags, "mask_slice": [first, last]}

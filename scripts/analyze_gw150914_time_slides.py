#!/usr/bin/env python3
"""Build an exploratory H1/L1 time-slide background from per-record Q-peak inputs.

This reuses detector-specific Q-transform peaks from EXP-004/007/010-style inputs; it does not rerun transforms.
It is a coincidence diagnostic, not a calibrated false-alarm calculation.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


DEFAULT_SHIFTS = tuple(range(-256, 0, 32)) + tuple(range(32, 257, 32))
SOURCE_FILE_DURATION_SECONDS = 4096.0


def empirical_midrank(value: float, reference: list[float]) -> float:
    """Return midrank percentile in [0, 1], with ties assigned half weight."""
    if not reference:
        raise ValueError("reference distribution must not be empty")
    less = sum(item < value for item in reference)
    equal = sum(item == value for item in reference)
    return (less + 0.5 * equal) / len(reference)


def _percentile(values: list[float], percentile: float) -> float:
    """Linear-interpolated percentile, with endpoints retained."""
    if not values:
        raise ValueError("percentile requires at least one value")
    ordered = sorted(values)
    position = (len(ordered) - 1) * percentile
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def _distribution_summary(values: list[float]) -> dict:
    return {
        "count": len(values),
        "median": _percentile(values, 0.50),
        "p95": _percentile(values, 0.95),
        "p99": _percentile(values, 0.99),
        "maximum": max(values),
    }


def _index_windows(summary: dict, detector: str) -> dict[tuple[int, float], dict]:
    indexed = {}
    for item in summary["results"][detector]["control_windows"]:
        key = (int(round(item["record_gps_start"])), float(item["center_gps"]))
        if key in indexed:
            raise ValueError(f"duplicate {detector} control window: {key}")
        indexed[key] = item
    return indexed


def build_time_slides(summary: dict, shifts: tuple[int, ...] = DEFAULT_SHIFTS, experiment_label: str = "EXP-005") -> dict:
    """Pair H1(t) with L1(t+shift), only within the same source-file interval."""
    if not shifts or any(not isinstance(shift, int) or shift == 0 for shift in shifts):
        raise ValueError("time slides must be nonzero integer-second offsets")
    if len(set(shifts)) != len(shifts):
        raise ValueError("time-slide offsets must be unique")

    h1 = _index_windows(summary, "H1")
    l1 = _index_windows(summary, "L1")
    h1_values = [item["peak_energy_raw"] for item in h1.values()]
    l1_values = [item["peak_energy_raw"] for item in l1.values()]
    if not h1_values or not l1_values:
        raise ValueError("both detectors need at least one valid control window")

    # Rank values against their own detector's complete valid control distribution.
    def ranked(item, reference):
        return empirical_midrank(item["peak_energy_raw"], reference)

    h1_ranks = {key: ranked(item, h1_values) for key, item in h1.items()}
    l1_ranks = {key: ranked(item, l1_values) for key, item in l1.items()}

    pairs = []
    used_h1 = Counter()
    used_l1 = Counter()
    for shift in sorted(shifts):
        for (file_start, h_center), h_item in sorted(h1.items()):
            l_center = h_center + shift
            l_key = (file_start, l_center)
            l_item = l1.get(l_key)
            if l_item is None:
                continue
            h_rank = h1_ranks[(file_start, h_center)]
            l_rank = l1_ranks[l_key]
            pairs.append({
                "shift_seconds": shift,
                "file_gps_start": file_start,
                "H1_center_gps": h_center,
                "L1_center_gps": l_center,
                "H1_peak_energy_raw": h_item["peak_energy_raw"],
                "L1_peak_energy_raw": l_item["peak_energy_raw"],
                "H1_midrank_percentile": h_rank,
                "L1_midrank_percentile": l_rank,
                "coincidence_statistic": min(h_rank, l_rank),
            })
            used_h1[(file_start, h_center)] += 1
            used_l1[l_key] += 1

    if not pairs:
        raise ValueError("no valid nonzero time-slide pairs; check shift grid and windows")

    h_event = summary["results"]["H1"]["event"]
    l_event = summary["results"]["L1"]["event"]
    event_h_rank = empirical_midrank(h_event["peak_energy_raw"], h1_values)
    event_l_rank = empirical_midrank(l_event["peak_energy_raw"], l1_values)
    event_stat = min(event_h_rank, event_l_rank)
    slide_stats = [item["coincidence_statistic"] for item in pairs]
    exceedances = sum(value >= event_stat for value in slide_stats)
    interval_counts = Counter(str(item["file_gps_start"]) for item in pairs)
    shift_counts = Counter(str(item["shift_seconds"]) for item in pairs)

    # Sensitivity analysis: normalize each detector against controls from the
    # same source-file interval, rather than pooling across potentially
    # non-stationary segments.
    common_file_starts = sorted(
        {key[0] for key in h1} & {key[0] for key in l1}
    )
    event_file_starts = [
        start for start in common_file_starts
        if start <= float(summary["event_gps"]) < start + SOURCE_FILE_DURATION_SECONDS
    ]
    if len(event_file_starts) != 1:
        raise ValueError(
            "event GPS must fall in exactly one common source-file interval "
            "for segment-conditioned sensitivity"
        )
    event_file_start = event_file_starts[0]
    h1_by_file = {
        start: [item["peak_energy_raw"] for (file_start, _), item in h1.items()
                if file_start == start]
        for start in common_file_starts
    }
    l1_by_file = {
        start: [item["peak_energy_raw"] for (file_start, _), item in l1.items()
                if file_start == start]
        for start in common_file_starts
    }
    segment_event_h_rank = empirical_midrank(
        h_event["peak_energy_raw"], h1_by_file[event_file_start]
    )
    segment_event_l_rank = empirical_midrank(
        l_event["peak_energy_raw"], l1_by_file[event_file_start]
    )
    segment_event_stat = min(segment_event_h_rank, segment_event_l_rank)
    segment_slide_stats = []
    for item in pairs:
        file_start = item["file_gps_start"]
        h_rank = empirical_midrank(
            item["H1_peak_energy_raw"], h1_by_file[file_start]
        )
        l_rank = empirical_midrank(
            item["L1_peak_energy_raw"], l1_by_file[file_start]
        )
        segment_slide_stats.append(min(h_rank, l_rank))
    segment_exceedances = sum(
        value >= segment_event_stat for value in segment_slide_stats
    )
    segment_counts = Counter(
        str(item["file_gps_start"]) for item in pairs
    )

    # Report every source interval separately. These summaries are useful
    # for multi-interval pilots where only one interval contains the event.
    segment_summaries = {}
    for file_start in common_file_starts:
        segment_pairs = [
            item for item in pairs if item["file_gps_start"] == file_start
        ]
        h_values = h1_by_file[file_start]
        l_values = l1_by_file[file_start]
        segment_h_reuse = Counter(
            item["H1_center_gps"] for item in segment_pairs
        )
        segment_l_reuse = Counter(
            item["L1_center_gps"] for item in segment_pairs
        )
        joint_values = [item["coincidence_statistic"] for item in segment_pairs]
        segment_summaries[str(file_start)] = {
            "event_interval": file_start == event_file_start,
            "control_count_per_detector": {
                "H1": len(h_values),
                "L1": len(l_values),
            },
            "control_peak_energy_raw": {
                "H1": _distribution_summary(h_values),
                "L1": _distribution_summary(l_values),
            },
            "time_slide": {
                "pair_count": len(segment_pairs),
                "unique_shifts": sorted({
                    item["shift_seconds"] for item in segment_pairs
                }),
                "joint_rank_distribution": _distribution_summary(joint_values),
                "maximum_H1_window_reuse": max(segment_h_reuse.values()),
                "maximum_L1_window_reuse": max(segment_l_reuse.values()),
                "unique_H1_windows_used": len(segment_h_reuse),
                "unique_L1_windows_used": len(segment_l_reuse),
            },
        }

    # A per-record PSD changes the scale of raw Q energies from one source
    # interval to another. In that mode, the segment-conditioned ranks are
    # the primary result; pooled raw-energy ranks are not statistically
    # comparable and must not be reported as the primary statistic.
    psd_mode = summary.get("method", {}).get("psd_mode", "global")
    if psd_mode == "per-record":
        for pair in pairs:
            file_start = pair["file_gps_start"]
            h_rank = empirical_midrank(
                pair["H1_peak_energy_raw"], h1_by_file[file_start]
            )
            l_rank = empirical_midrank(
                pair["L1_peak_energy_raw"], l1_by_file[file_start]
            )
            pair["H1_midrank_percentile"] = h_rank
            pair["L1_midrank_percentile"] = l_rank
            pair["coincidence_statistic"] = min(h_rank, l_rank)
        event_h_rank = segment_event_h_rank
        event_l_rank = segment_event_l_rank
        event_stat = segment_event_stat
        slide_stats = [item["coincidence_statistic"] for item in pairs]
        exceedances = sum(value >= event_stat for value in slide_stats)

        # Rebuild per-record summaries only after the pair ranks have been
        # replaced with within-record ranks. Computing these earlier would
        # silently summarize the pooled-rank sensitivity values instead.
        segment_summaries = {}
        for file_start in common_file_starts:
            segment_pairs = [
                item for item in pairs if item["file_gps_start"] == file_start
            ]
            h_values = h1_by_file[file_start]
            l_values = l1_by_file[file_start]
            segment_h_reuse = Counter(
                item["H1_center_gps"] for item in segment_pairs
            )
            segment_l_reuse = Counter(
                item["L1_center_gps"] for item in segment_pairs
            )
            joint_values = [
                item["coincidence_statistic"] for item in segment_pairs
            ]
            segment_summaries[str(file_start)] = {
                "event_interval": file_start == event_file_start,
                "control_count_per_detector": {
                    "H1": len(h_values),
                    "L1": len(l_values),
                },
                "control_peak_energy_raw": {
                    "H1": _distribution_summary(h_values),
                    "L1": _distribution_summary(l_values),
                },
                "time_slide": {
                    "pair_count": len(segment_pairs),
                    "unique_shifts": sorted({
                        item["shift_seconds"] for item in segment_pairs
                    }),
                    "joint_rank_distribution": _distribution_summary(joint_values),
                    "maximum_H1_window_reuse": max(segment_h_reuse.values()),
                    "maximum_L1_window_reuse": max(segment_l_reuse.values()),
                    "unique_H1_windows_used": len(segment_h_reuse),
                    "unique_L1_windows_used": len(segment_l_reuse),
                },
            }

    return {
        "experiment": experiment_label,
        "title": f"GW150914 exploratory H1/L1 time-slide coincidence background ({experiment_label})",
        "status": "computed_from_input_control_peak_records",
        "event": {
            "event_gps": summary["event_gps"],
            "H1_peak_energy_raw": h_event["peak_energy_raw"],
            "L1_peak_energy_raw": l_event["peak_energy_raw"],
            "H1_midrank_percentile": event_h_rank,
            "L1_midrank_percentile": event_l_rank,
            "coincidence_statistic_min_detector_percentile": event_stat,
            "ranking_scope": "within-source-record" if psd_mode == "per-record" else "pooled-controls",
        },
        "method": {
            "pairing": "H1 at t paired with L1 at t + shift; exact same source-file GPS interval required",
            "shift_seconds": list(sorted(shifts)),
            "zero_lag_included": False,
            "rank": (
                "detector-specific empirical midrank percentile within each source-file interval; ties receive half weight"
                if psd_mode == "per-record"
                else "detector-specific empirical midrank percentile; ties receive half weight"
            ),
            "ranking_scope": (
                "within-source-record"
                if psd_mode == "per-record"
                else "pooled-controls"
            ),
            "coincidence_statistic": "minimum of H1 and L1 detector-specific midrank percentiles",
            "input": "detector-specific maximum raw Q-transform peak records",
        },
        "per_record_background_summaries": {
            "description": "Each source record is summarized independently; raw Q-energy values are not pooled across records.",
            "records": segment_summaries,
        },
        "segment_conditioned_sensitivity": {
            "method": "Each detector's window is ranked only against valid control windows from the same 4096-second source-file interval; the event is ranked against its own source interval.",
            "is_primary_ranking_for_input": psd_mode == "per-record",
            "event_source_file_gps_start": event_file_start,
            "event": {
                "H1_midrank_percentile": segment_event_h_rank,
                "L1_midrank_percentile": segment_event_l_rank,
                "coincidence_statistic_min_detector_percentile": segment_event_stat,
            },
            "background": {
                "pair_count": len(segment_slide_stats),
                "pairs_by_file_gps_start": dict(segment_counts),
                "maximum_coincidence_statistic": max(segment_slide_stats),
                "event_or_above_count": int(segment_exceedances),
                "empirical_event_exceedance_fraction": (
                    segment_exceedances / len(segment_slide_stats)
                ),
            },
            "limitations": [
                (
                    "For per-record PSD inputs, this segment-conditioned calculation is the primary ranking; pooled raw-energy ranks are not comparable across records."
                    if psd_mode == "per-record"
                    else "This is a sensitivity analysis, not a replacement for the pooled primary statistic."
                ),
                "Each interval contains only about 121–128 controls per detector, so its empirical ranks are coarse.",
                "Time-slide pairs remain dependent because windows are reused across shifts.",
                "The L1 continuous-wave hardware-injection condition remains present.",
            ],
        },
        "background": {
            "ranking_scope": "within-source-record" if psd_mode == "per-record" else "pooled-controls",
            "pair_count": len(pairs),
            "unique_H1_windows_used": len(used_h1),
            "unique_L1_windows_used": len(used_l1),
            "maximum_H1_window_reuse": max(used_h1.values()),
            "maximum_L1_window_reuse": max(used_l1.values()),
            "pairs_by_file_gps_start": dict(interval_counts),
            "pairs_by_shift_seconds": dict(shift_counts),
            "event_or_above_count": int(exceedances),
            "empirical_event_exceedance_fraction": exceedances / len(pairs),
            "slide_coincidence_statistics": slide_stats,
            "pairs": pairs,
        },
        "limitations": [
            "The number of pairs is not the number of independent trials: windows are reused across shifts.",
            "The 32-second control cadence and finite number of source intervals limit the background resolution.",
            "Pairing is restricted to the same source-file interval; no circular wrap or cross-file pairing is performed.",
            "The detector-specific marginal distributions are estimated from the same finite control sample used to construct slides.",
            "The L1 continuous-wave hardware-injection condition remains present in the source records.",
            "The Q-transform maximum is not a matched-filter signal-to-noise ratio.",
            "The empirical exceedance fraction is exploratory, not a p-value, false-alarm probability, false-alarm rate, or calibrated significance.",
            "This does not reproduce the collaboration's detection pipeline or establish an independent detection.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Input JSON containing detector-specific Q-transform control-peak records (e.g. EXP-004, EXP-007, or EXP-010)")
    parser.add_argument("--output", type=Path, default=Path("exp005-results.json"))
    parser.add_argument("--shifts", type=int, nargs="+", default=list(DEFAULT_SHIFTS))
    parser.add_argument("--experiment-label", default="EXP-005", help="Experiment identifier for this time-slide result.")
    args = parser.parse_args()
    source = json.loads(args.input.read_text(encoding="utf-8"))
    result = build_time_slides(source, tuple(args.shifts), experiment_label=args.experiment_label)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"],
        "pair_count": result["background"]["pair_count"],
        "event_statistic": result["event"]["coincidence_statistic_min_detector_percentile"],
        "event_or_above_count": result["background"]["event_or_above_count"],
        "empirical_exceedance_fraction": result["background"]["empirical_event_exceedance_fraction"],
        "output": str(args.output),
        "warning": "exploratory only; pairs are dependent and this is not calibrated significance",
    }, indent=2))


if __name__ == "__main__":
    main()

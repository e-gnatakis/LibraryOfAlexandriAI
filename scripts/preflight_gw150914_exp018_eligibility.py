#!/usr/bin/env python3
"""Eligibility-only preflight for EXP-018; never computes PSDs or Q maps."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
try:
    from .analyze_gw150914_background import read_long_strain, select_common_controls
    from .analyze_gw150914_exp018_calibration import download_pair, sha256_file, EXPECTED_STARTS
except ImportError:
    from analyze_gw150914_background import read_long_strain, select_common_controls
    from analyze_gw150914_exp018_calibration import download_pair, sha256_file, EXPECTED_STARTS

def preflight(manifest_path: Path, data_dir: Path, output_path: Path) -> dict:
    frozen=json.loads(Path(manifest_path).read_text())
    specs=frozen["selected_records"]
    starts=tuple(int(x["gps_start"]) for x in specs)
    if len(specs)!=100 or starts!=EXPECTED_STARTS:
        raise ValueError("EXP-018 frozen 100-record sample mismatch")
    rows=[]
    checksums=[]
    data_dir=Path(data_dir)
    data_dir.mkdir(parents=True,exist_ok=True)
    for index,item in enumerate(specs,1):
        start=int(item["gps_start"])
        paths={d:data_dir/f"{d}-{start}.hdf5" for d in ("H1","L1")}
        try:
            download_pair(item,paths)
            data={d:read_long_strain(paths[d]) for d in ("H1","L1")}
            for d in ("H1","L1"):
                r=data[d]
                if r["metadata"].get("Detector")!=d or int(round(float(r["gps_start"])))!=start:
                    raise ValueError(f"{start}: {d} metadata/GPS mismatch")
                digest=sha256_file(paths[d])
                if digest!=r["sha256"]:
                    raise ValueError(f"{start}: {d} source checksum mismatch")
                checksums.append(f"{digest}  {paths[d].name}")
            if round(float(data["H1"]["gps_start"]),6)!=round(float(data["L1"]["gps_start"]),6):
                raise ValueError(f"{start}: H1/L1 GPS starts differ")
            eligible=sorted(float(x[2]) for x in select_common_controls(
                [data["H1"]],[data["L1"]],max_controls_per_record=128))
            rows.append({"gps_start":start,"gps_stratum":item["gps_stratum"],
                         "eligible_common_centres":len(eligible),
                         "eligible_centres_gps":eligible})
            print(f"Preflight {index}/100: GPS {start}, eligible {len(eligible)}",flush=True)
        finally:
            for path in paths.values():
                path.unlink(missing_ok=True)
    counts=[r["eligible_common_centres"] for r in rows]
    if len(rows)!=100 or len(checksums)!=200 or min(counts)<1:
        raise ValueError("incomplete or unusable eligibility census")
    common=min(96,min(counts))
    result={
      "experiment":"EXP-018","stage":"eligibility_only_preflight",
      "selection_seed_hex":frozen["selection_seed_hex"],
      "sample_size":100,"requested_max_controls_per_record":96,
      "eligibility_rule":"common H1/L1 candidate centres passing the existing finite-sample and DATA/CBC_CAT1/CBC_CAT2 validity checks on the inherited 128-position grid",
      "control_count_rule":"minimum of 96 and the minimum eligible-centre count across all 100 frozen records",
      "fixed_controls_per_record":common,
      "minimum_eligible_centres":min(counts),"maximum_eligible_centres":max(counts),
      "eligible_count_distribution":{str(k):counts.count(k) for k in sorted(set(counts))},
      "records":rows,
      "source_checksums":checksums,
      "outcome_blind":True,
      "qmaps_computed":0,"psds_computed":0,"correlations_computed":0,
      "partial_failed_run_results_reused":False
    }
    Path(output_path).parent.mkdir(parents=True,exist_ok=True)
    Path(output_path).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--data-dir",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    r=preflight(a.manifest,a.data_dir,a.output)
    print(json.dumps({"records":len(r["records"]),
      "minimum_eligible":r["minimum_eligible_centres"],
      "fixed_controls_per_record":r["fixed_controls_per_record"],
      "qmaps_computed":0},indent=2),flush=True)
if __name__=="__main__":
    main()

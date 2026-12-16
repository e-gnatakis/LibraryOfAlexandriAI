#!/usr/bin/env python3
"""Freeze an SRSWOR sample of non-overlapping O1 records for EXP-018."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
INPUT_SHA256="395c3dab4c6f7f1d6240a6b5f2a7d9d85ab3551eca449416303d6a1e183b19a0"
SEED="e8b2406b98dbd6c05bbfde2c6a6e26e777dd97a050d9c374b2c309d208b7f638"
SAMPLE_SIZE,RECORD_SECONDS,STRATA=100,4096,10
PREVIOUS_STARTS=(1126256640,1127002112,1127690240,1129037824,1129730048,1130475520,1131765760,1133129728,1134497792,1135869952,1137242112,1126649856,1127718912,1129070592,1129979904,1131642880,1132744704,1132937216,1134575616,1135489024,1136275456)
EXPECTED_STARTS=(1126080512,1126404096,1126559744,1126580224,1126653952,1127014400,1127038976,1127059456,1127063552,1127096320,1127202816,1127235584,1127399424,1127518208,1127526400,1127534592,1127608320,1127620608,1127641088,1127702528,1127731200,1127981056,1127989248,1128054784,1128157184,1128329216,1128398848,1128652800,1128677376,1128742912,1128759296,1128816640,1129046016,1129521152,1129533440,1129537536,1129545728,1130049536,1130131456,1130156032,1130160128,1130196992,1130233856,1130500096,1130512384,1130516480,1130811392,1130844160,1130905600,1131167744,1131380736,1131401216,1132019712,1132122112,1132130304,1132154880,1132273664,1132371968,1132376064,1132396544,1132797952,1132810240,1132920832,1132924928,1132957696,1133060096,1133105152,1133371392,1133453312,1133608960,1133682688,1133785088,1133944832,1133948928,1133953024,1134170112,1134284800,1134297088,1134383104,1134395392,1134460928,1134620672,1134788608,1134809088,1134923776,1135157248,1135226880,1135251456,1135546368,1135644672,1135779840,1135800320,1136209920,1136279552,1136361472,1136590848,1136607232,1136611328,1136627712,1137229824)

def sha256_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def rank_hash(gps):
    return hashlib.sha256(f"EXP-018-v1|{SEED}|{gps}".encode("ascii")).hexdigest()
def select_records(data):
    rows=data.get("matched_interval_screen")
    if not isinstance(rows,list) or len(rows)!=1330:raise ValueError("expected frozen 1,330-row screen")
    eligible=[r for r in rows if r.get("eligible") is True and r.get("overlaps_existing_EXP004_interval") is False]
    if len(eligible)!=766:raise ValueError(f"expected 766 eligible rows, got {len(eligible)}")
    frame=[r for r in eligible if int(r["gps_start"]) not in set(PREVIOUS_STARTS)]
    if len(frame)!=746:raise ValueError(f"expected 746 records after prior exclusions, got {len(frame)}")
    if any(min(float(r["H1_duty_cycle_percent"]),float(r["L1_duty_cycle_percent"]))<90 for r in frame):raise ValueError("record below 90% duty-cycle screen")
    frame.sort(key=lambda r:int(r["gps_start"])); starts=[int(r["gps_start"]) for r in frame]
    if len(starts)!=len(set(starts)):raise ValueError("duplicate candidate GPS starts")
    gaps=[b-a for a,b in zip(starts,starts[1:])]
    if not gaps or min(gaps)<RECORD_SECONDS:raise ValueError("candidate frame is not non-overlapping")
    chosen=sorted(sorted(frame,key=lambda r:rank_hash(int(r["gps_start"])))[:SAMPLE_SIZE],key=lambda r:int(r["gps_start"]))
    actual=tuple(int(r["gps_start"]) for r in chosen)
    if actual!=EXPECTED_STARTS:raise ValueError("frozen EXP-018 sample mismatch")
    gmin,gmax=starts[0],starts[-1]; span=gmax-gmin+1; pop=[]; sample=[]
    for h in range(STRATA):
        lo=gmin+(span*h)//STRATA; hi=gmin+(span*(h+1))//STRATA
        pop.append(sum(lo<=s<hi for s in starts)); sample.append(sum(lo<=s<hi for s in actual))
    selected=[]
    for r in chosen:
        s=int(r["gps_start"]); bucket=(s//4096)*4096; h=min(STRATA-1,((s-gmin)*STRATA)//span)
        selected.append({"gps_start":s,"gps_stratum":h,"selection_rank_sha256":rank_hash(s),
          "H1_archive_duty_cycle_percent":float(r["H1_duty_cycle_percent"]),
          "L1_archive_duty_cycle_percent":float(r["L1_duty_cycle_percent"]),
          "H1_hdf5_url":f"https://gwosc.org/archive/data/O1/{bucket}/H-H1_LOSC_4_V1-{s}-4096.hdf5",
          "L1_hdf5_url":f"https://gwosc.org/archive/data/O1/{bucket}/L-L1_LOSC_4_V1-{s}-4096.hdf5"})
    return {"experiment":"EXP-018","selection_seed_hex":SEED,
      "selection_method":"simple_random_sample_without_replacement_by_SHA256_rank",
      "sampling_unit":"non-overlapping 4096-second H1/L1 source-record pair",
      "candidate_source_json_sha256":INPUT_SHA256,
      "candidate_frame":{"matched_intervals_total":1330,"metadata_eligible_before_prior_exclusions":766,
        "prior_source_records_excluded":21,"eligible_non_overlapping_records":746,"gps_start_min":gmin,
        "gps_start_max":gmax,"record_duration_seconds":4096,"gps_strata":STRATA,
        "population_records_per_gps_stratum":pop,"sample_records_per_gps_stratum":sample,
        "minimum_adjacent_frame_start_gap_seconds":min(gaps)},
      "previously_analyzed_gps_starts":list(PREVIOUS_STARTS),"sample_size":SAMPLE_SIZE,
      "selected_records":selected,
      "analysis_contract":{"requested_max_controls_per_record":96,
        "fixed_controls_per_record":92,
        "control_count_rule":"min(96, minimum eligible common H1/L1 centre count across all 100 records), finalized by the outcome-blind eligibility preflight",
        "selection_of_controls":"92 evenly spaced GPS-order centres from eligible common H1/L1 centres on the inherited 128-position grid, selected after the outcome-blind eligibility preflight",
        "primary_band":"20-300Hz","primary_statistic":"maximum zero-lag H1/L1 band-trace correlation across 92 controls per record",
        "event_reference_benchmark":0.8607,"record_exceedance":"record maximum >= 0.8607",
        "finite_population_inference":"exact hypergeometric interval for SRS without replacement from the 746-record frame"}}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("candidate_json",type=Path);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    digest=sha256_file(a.candidate_json)
    if digest!=INPUT_SHA256:raise SystemExit(f"candidate JSON SHA-256 mismatch: {digest}")
    out=select_records(json.loads(a.candidate_json.read_text(encoding="utf-8")))
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print("EXP-018 frozen SRS reproduced: 100 records from 746")
if __name__=="__main__":main()

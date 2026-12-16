#!/usr/bin/env python3
"""EXP-018: record-level calibration on a frozen SRS of O1 source records."""
from __future__ import annotations
import argparse,hashlib,json,shutil,time
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
import numpy as np
import h5py
try:
 from .analyze_gw150914_background import estimate_per_record_psds,read_long_strain,select_common_controls,window_is_valid
 from .analyze_gw150914_exp011 import q_transform_map
 from .analyze_gw150914_exp014_qmap_coincidence import BANDS
 from .analyze_gw150914_exp016 import _injection_payload
 from .analyze_gw150914_exp017 import paired_zero_lag_morphology_from_maps
 from .prepare_gw150914_exp015_controls import classify_injection_flags,select_evenly_spaced_centres
 from .prepare_gw150914_exp018_calibration import exact_hypergeometric_interval,one_sided_exact_upper,summarize
except ImportError:
 from analyze_gw150914_background import estimate_per_record_psds,read_long_strain,select_common_controls,window_is_valid
 from analyze_gw150914_exp011 import q_transform_map
 from analyze_gw150914_exp014_qmap_coincidence import BANDS
 from analyze_gw150914_exp016 import _injection_payload
 from analyze_gw150914_exp017 import paired_zero_lag_morphology_from_maps
 from prepare_gw150914_exp015_controls import classify_injection_flags,select_evenly_spaced_centres
 from prepare_gw150914_exp018_calibration import exact_hypergeometric_interval,one_sided_exact_upper,summarize

N_FRAME,N_SAMPLE,N_CONTROLS=746,100,92
PRIMARY_BAND,BENCHMARK="20-300Hz",0.8607
EXPECTED_STARTS=(
1126080512,1126404096,1126559744,1126580224,1126653952,1127014400,1127038976,1127059456,1127063552,1127096320,
1127202816,1127235584,1127399424,1127518208,1127526400,1127534592,1127608320,1127620608,1127641088,1127702528,
1127731200,1127981056,1127989248,1128054784,1128157184,1128329216,1128398848,1128652800,1128677376,1128742912,
1128759296,1128816640,1129046016,1129521152,1129533440,1129537536,1129545728,1130049536,1130131456,1130156032,
1130160128,1130196992,1130233856,1130500096,1130512384,1130516480,1130811392,1130844160,1130905600,1131167744,
1131380736,1131401216,1132019712,1132122112,1132130304,1132154880,1132273664,1132371968,1132376064,1132396544,
1132797952,1132810240,1132920832,1132924928,1132957696,1133060096,1133105152,1133371392,1133453312,1133608960,
1133682688,1133785088,1133944832,1133948928,1133953024,1134170112,1134284800,1134297088,1134383104,1134395392,
1134460928,1134620672,1134788608,1134809088,1134923776,1135157248,1135226880,1135251456,1135546368,1135644672,
1135779840,1135800320,1136209920,1136279552,1136361472,1136590848,1136607232,1136611328,1136627712,1137229824)

def emit_progress(progress_path,event,**fields):
 payload={"timestamp_utc":datetime.now(timezone.utc).isoformat(),"event":event,**fields}
 line=json.dumps(payload,sort_keys=True)
 if progress_path is not None:
  progress_path=Path(progress_path);progress_path.parent.mkdir(parents=True,exist_ok=True)
  with progress_path.open("a",encoding="utf-8") as stream:stream.write(line+"\n");stream.flush()
 print("EXP018_PROGRESS "+line,flush=True)

def sha256_file(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()

def download_file(url,destination,max_attempts=12,progress_path=None,gps_start=None,detector=None):
 destination=Path(destination);destination.parent.mkdir(parents=True,exist_ok=True)
 last_error=None
 for attempt in range(max_attempts):
  try:
   emit_progress(progress_path,"source_download_attempt",gps_start=gps_start,detector=detector,attempt=attempt+1,attempts_total=max_attempts)
   request=Request(url,headers={"User-Agent":"LibraryOfAlexandriAI-EXP018/1.0"})
   with urlopen(request,timeout=300) as response,destination.open("wb") as output:
    shutil.copyfileobj(response,output,length=1024*1024)
   size=destination.stat().st_size
   if size<=0:raise IOError("downloaded source file is empty")
   # Reject truncated/corrupt HDF5 downloads before handing them to the analysis.
   with h5py.File(destination,"r") as handle:
    handle.visititems(lambda _name,_obj: None)
   emit_progress(progress_path,"source_download_validated",gps_start=gps_start,detector=detector,bytes=size,attempt=attempt+1)
   return size
  except Exception as exc:
   last_error=exc;destination.unlink(missing_ok=True)
   emit_progress(progress_path,"source_download_retry",gps_start=gps_start,detector=detector,attempt=attempt+1,attempts_total=max_attempts,error_type=type(exc).__name__,error=str(exc)[:300])
   if attempt+1<max_attempts:time.sleep(min(5*(2**attempt),60))
 raise RuntimeError(f"failed to download {url} after {max_attempts} attempts") from last_error

def download_pair(spec,paths,progress_path=None):
 # Download sequentially to reduce simultaneous load on the public GWOSC endpoint.
 sizes={}
 for detector in ("H1","L1"):
  sizes[detector]=download_file(spec[f"{detector}_hdf5_url"],paths[detector],progress_path=progress_path,gps_start=spec["gps_start"],detector=detector)
 return sizes

def analyse(manifest_path,eligibility_manifest_path,data_dir,checksums_output,output_path,work_dir,progress_path=None):
 frozen=json.loads(Path(manifest_path).read_text());specs=frozen["selected_records"]
 starts=tuple(int(x["gps_start"]) for x in specs)
 if len(specs)!=N_SAMPLE or starts!=EXPECTED_STARTS:raise ValueError("frozen sample mismatch")
 if frozen["candidate_frame"]["eligible_non_overlapping_records"]!=N_FRAME:raise ValueError("frame size mismatch")
 preflight=json.loads(Path(eligibility_manifest_path).read_text())
 if preflight.get("experiment")!="EXP-018" or preflight.get("stage")!="eligibility_only_preflight":raise ValueError("invalid EXP-018 eligibility preflight")
 if preflight.get("outcome_blind") is not True or any(preflight.get(k)!=0 for k in ("qmaps_computed","psds_computed","correlations_computed")):raise ValueError("preflight is not outcome-blind")
 if preflight.get("partial_failed_run_results_reused") is not False:raise ValueError("preflight must not reuse partial failed-run results")
 if preflight.get("sample_size")!=N_SAMPLE or preflight.get("fixed_controls_per_record")!=N_CONTROLS:raise ValueError("preflight sample/K mismatch")
 if preflight.get("selection_seed_hex")!=frozen.get("selection_seed_hex"):raise ValueError("preflight and sample-lock seeds differ")
 preflight_rows={int(r["gps_start"]):r for r in preflight.get("records",[])}
 if set(preflight_rows)!=set(EXPECTED_STARTS) or len(preflight_rows)!=N_SAMPLE:raise ValueError("preflight record set mismatch")
 checksum_map={}
 for line in preflight.get("source_checksums",[]):
  digest,filename=line.split("  ",1);detector,gps_text=filename.split("-",1);gps=int(gps_text.split(".",1)[0])
  checksum_map.setdefault(gps,{})[detector]=digest
 if len(checksum_map)!=N_SAMPLE or any(set(v)!={"H1","L1"} for v in checksum_map.values()):raise ValueError("preflight source checksum manifest is incomplete")
 if preflight.get("minimum_eligible_centres")!=N_CONTROLS:raise ValueError("K is not the observed minimum eligibility count")
 data_dir=Path(data_dir);data_dir.mkdir(parents=True,exist_ok=True)
 work_dir=Path(work_dir);work_dir.mkdir(parents=True,exist_ok=True)
 records=[];windows=[];provenance={};digests=[];injection_counts={};checksum_lines=[]
 emit_progress(progress_path,"analysis_started",records_total=N_SAMPLE,controls_per_record=N_CONTROLS,paired_windows_total=N_SAMPLE*N_CONTROLS)
 for ri,item in enumerate(specs,1):
  start=int(item["gps_start"]);label=f"exp018-{start}"
  emit_progress(progress_path,"record_started",record_index=ri,records_total=N_SAMPLE,gps_start=start)
  paths={d:data_dir/f"{d}-{start}.hdf5" for d in ("H1","L1")}
  try:
   download_sizes=download_pair(item,paths,progress_path)
   emit_progress(progress_path,"source_pair_downloaded",record_index=ri,gps_start=start,bytes=download_sizes)
   data={d:read_long_strain(paths[d]) for d in ("H1","L1")}
   for d in ("H1","L1"):
    r=data[d]
    if r["metadata"].get("Detector")!=d or int(round(float(r["gps_start"])))!=start:raise ValueError(f"{label}: {d} metadata/GPS mismatch")
    if sha256_file(paths[d])!=r["sha256"]:raise ValueError(f"{label}: {d} source checksum mismatch")
    if r["sha256"]!=checksum_map[start].get(d):raise ValueError(f"{label}: {d} source differs from the frozen eligibility preflight")
    checksum_lines.append(f"{r['sha256']}  {paths[d].name}")
   if round(float(data["H1"]["gps_start"]),6)!=round(float(data["L1"]["gps_start"]),6):raise ValueError(f"{label}: detector starts differ")
   common=select_common_controls([data["H1"]],[data["L1"]],max_controls_per_record=128)
   eligible=sorted(float(x[2]) for x in common)
   preflight_row=preflight_rows[start]
   frozen_eligible=sorted(float(x) for x in preflight_row["eligible_centres_gps"])
   if len(eligible)!=preflight_row["eligible_common_centres"] or eligible!=frozen_eligible:raise ValueError(f"{label}: recomputed eligibility differs from frozen preflight")
   chosen=select_evenly_spaced_centres(eligible,N_CONTROLS)
   if len(chosen)!=N_CONTROLS:raise ValueError(f"{label}: fewer than {N_CONTROLS} eligible centres")
   emit_progress(progress_path,"eligibility_validated",record_index=ri,gps_start=start,eligible_centres=len(eligible),fixed_controls=len(chosen))
   start_key=round(float(data["H1"]["gps_start"]),6)
   psds={d:estimate_per_record_psds([data[d]])[start_key] for d in ("H1","L1")}
   inj_payload={d:_injection_payload(data[d]) for d in ("H1","L1")}
   emit_progress(progress_path,"psd_ready",record_index=ri,gps_start=start,H1_valid_seconds=psds["H1"]["valid_seconds"],L1_valid_seconds=psds["L1"]["valid_seconds"])
   provenance[str(start)]={"gps_stratum":item["gps_stratum"],"eligible_centres_on_128_grid":len(eligible),
    "fixed_controls":len(chosen),
    "H1":{"sha256":data["H1"]["sha256"],"bytes":data["H1"]["bytes"],"nan_fraction":data["H1"]["nan_fraction"],"psd_valid_seconds":psds["H1"]["valid_seconds"]},
    "L1":{"sha256":data["L1"]["sha256"],"bytes":data["L1"]["bytes"],"nan_fraction":data["L1"]["nan_fraction"],"psd_valid_seconds":psds["L1"]["valid_seconds"]}}
   rows=[]
   for ci,centre in enumerate(chosen,1):
    gps=float(centre["center_gps"]);wid=f"{label}-{ci:03d}"
    if not all(window_is_valid(data[d],gps) for d in ("H1","L1")):raise ValueError(f"{wid}: selected window failed validity")
    maps={};map_hash={};inj={}
    for d in ("H1","L1"):
     power,times,freqs=q_transform_map(data[d],psds[d],gps)
     if not np.isfinite(power).all():raise ValueError(f"{wid}: non-finite {d} Q map")
     p=work_dir/f"{wid}-{d}.npz";np.savez_compressed(p,power=power,times=times,frequencies=freqs)
     map_hash[d]=sha256_file(p);p.unlink();digests.append(map_hash[d])
     maps[d]=(power,times,freqs);inj[d]=classify_injection_flags(inj_payload[d],gps)
    morph=paired_zero_lag_morphology_from_maps(maps)
    corr={b:float(morph["band_trace_correlations"][b]["zero_lag"]) for b in BANDS}
    cw=f"H1_{inj['H1'].get('status','unknown')}__L1_{inj['L1'].get('status','unknown')}"
    injection_counts[cw]=injection_counts.get(cw,0)+1
    row={"window_id":wid,"center_gps":gps,"zero_lag_correlations":corr,
     "H1_qmap_sha256":map_hash["H1"],"L1_qmap_sha256":map_hash["L1"],
     "CW_injection_stratum":cw,"lag_search_performed":False}
    rows.append(row);windows.append({"record_gps_start":start,**row})
    if ci%5==0 or ci==N_CONTROLS:
     emit_progress(progress_path,"qmap_heartbeat",record_index=ri,gps_start=start,controls_completed=ci,controls_total=N_CONTROLS,paired_windows_completed=(ri-1)*N_CONTROLS+ci,paired_windows_total=N_SAMPLE*N_CONTROLS,qmaps_hashed=len(digests))
   maxima={}
   for band in BANDS:
    best=max(rows,key=lambda x:x["zero_lag_correlations"][band])
    maxima[band]={"maximum":best["zero_lag_correlations"][band],"center_gps":best["center_gps"],"CW_injection_stratum":best["CW_injection_stratum"]}
   primary=maxima[PRIMARY_BAND]["maximum"]
   records.append({"record_gps_start":start,"gps_stratum":item["gps_stratum"],
    "eligible_centres_on_128_grid":len(eligible),"fixed_controls":len(rows),
    "primary_record_maximum":primary,"primary_exceedance":primary>=BENCHMARK,
    "band_record_maxima":maxima,
    "window_exceedances_primary":sum(r["zero_lag_correlations"][PRIMARY_BAND]>=BENCHMARK for r in rows)})
   emit_progress(progress_path,"record_completed",record_index=ri,records_total=N_SAMPLE,gps_start=start,eligible_centres=len(eligible),controls_completed=len(rows),primary_record_maximum=primary,paired_windows_completed=len(windows),qmaps_hashed=len(digests))
  finally:
   for path in paths.values():path.unlink(missing_ok=True)
 if len(records)!=N_SAMPLE or len(windows)!=N_SAMPLE*N_CONTROLS or len(digests)!=2*len(windows):raise ValueError("processed counts differ from frozen design")
 if len(checksum_lines)!=2*N_SAMPLE:raise ValueError("source checksum count differs from 200")
 Path(checksums_output).parent.mkdir(parents=True,exist_ok=True)
 Path(checksums_output).write_text("\n".join(checksum_lines)+"\n",encoding="utf-8")
 vals=[r["primary_record_maximum"] for r in records];exceed=sum(v>=BENCHMARK for v in vals)
 ci=exact_hypergeometric_interval(N_FRAME,N_SAMPLE,exceed,.95)
 upper=one_sided_exact_upper(N_FRAME,N_SAMPLE,exceed,.95)
 result={"experiment":"EXP-018","status":"completed_record_level_calibration",
  "sampling_design":{"frame_size":N_FRAME,"sample_size":N_SAMPLE,"design":"simple random sample without replacement by pre-generated seed and SHA-256 rank",
   "sampling_unit":"non-overlapping 4096-second O1 H1/L1 source-record pair","selection_seed_hex":frozen["selection_seed_hex"],
   "population_records_per_gps_stratum":frozen["candidate_frame"]["population_records_per_gps_stratum"],
   "sample_records_per_gps_stratum":frozen["candidate_frame"]["sample_records_per_gps_stratum"],
   "fixed_controls_per_record":N_CONTROLS,"selection_outcome_independent":True},
  "eligibility_preflight":{"workflow_run_id":49791093128,"artifact_id":16996369029,"artifact_sha256":"adbdfd7237fba5040c20664da613114e2b3757586580d01728d442b2075f8560","minimum_eligible_centres":preflight["minimum_eligible_centres"],"maximum_eligible_centres":preflight["maximum_eligible_centres"],"fixed_controls_per_record":N_CONTROLS,"outcome_blind":True},
  "primary_endpoint":{"band":PRIMARY_BAND,"event_reference_benchmark":BENCHMARK,
   "record_statistic":f"maximum zero-lag H1/L1 band-trace correlation across {N_CONTROLS} fixed controls",
   "record_exceedance_rule":"record maximum >= 0.8607","sample_record_exceedances":exceed,
   "sample_record_exceedance_fraction":exceed/N_SAMPLE,"record_maximum_summary":summarize(vals),
   "exact_finite_population_interval_95":ci,"one_sided_exact_finite_population_upper_95":upper,
   "interpretation":f"finite-frame prevalence of records whose {N_CONTROLS}-control maximum reaches the fixed event benchmark; not a p-value or false-alarm rate"},
  "secondary_band_record_maxima_descriptive_only":{b:summarize([r["band_record_maxima"][b]["maximum"] for r in records]) for b in BANDS if b!=PRIMARY_BAND},
  "injection_strata_at_window_level":injection_counts,"source_provenance":provenance,
  "record_results":records,"window_results":windows,
  "integrity":{"source_files_expected":200,"source_files_checksum_verified":len(checksum_lines),
   "paired_windows_expected":N_SAMPLE*N_CONTROLS,"paired_windows_processed":len(windows),
   "detector_qmaps_expected":2*N_SAMPLE*N_CONTROLS,"detector_qmaps_hashed":len(digests),
   "unique_detector_qmap_digests":len(set(digests)),"qmap_arrays_retained":False,
   "source_files_streamed_one_pair_at_a_time":True},
  "limitations":[
   "The finite sampling frame contains 746 metadata-qualified non-overlapping 4096-second O1 records after excluding 21 previously analyzed records; it is not all possible O1 time.",
   "The sample uses the same O1 observing run and H1/L1 detectors; it is not an independent event or observing-run replication.",
   f"The primary statistic is a record maximum over {N_CONTROLS} windows, not a per-window event probability.",
   f"The {N_CONTROLS} windows within a record are not treated as independent; the record is the sampling unit.",
   "The frequency band and benchmark were informed by earlier experiments; this is not a blind discovery.",
   "The exact interval estimates prevalence only in the defined finite frame; it is not an astrophysical false-alarm rate per unit time or detection significance.",
   "Injection flags describe operating conditions and do not establish causal origins of morphology."]}
 emit_progress(progress_path,"analysis_completed",records_completed=len(records),paired_windows_completed=len(windows),qmaps_hashed=len(digests),sample_exceedances=exceed)
 Path(output_path).parent.mkdir(parents=True,exist_ok=True)
 Path(output_path).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 return result

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--manifest",type=Path,required=True);p.add_argument("--eligibility-manifest",type=Path,required=True);p.add_argument("--data-dir",type=Path,required=True)
 p.add_argument("--checksums-output",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 p.add_argument("--work-dir",type=Path,required=True);p.add_argument("--progress-file",type=Path,default=None);a=p.parse_args()
 r=analyse(a.manifest,a.eligibility_manifest,a.data_dir,a.checksums_output,a.output,a.work_dir,a.progress_file)
 print(json.dumps({"records":len(r["record_results"]),"windows":r["integrity"]["paired_windows_processed"],
  "qmaps":r["integrity"]["detector_qmaps_hashed"],"primary_exceedances":r["primary_endpoint"]["sample_record_exceedances"],
  "primary_summary":r["primary_endpoint"]["record_maximum_summary"],
  "finite_population_ci95":r["primary_endpoint"]["exact_finite_population_interval_95"]["population_proportion_interval"]},indent=2),flush=True)
if __name__=="__main__":main()

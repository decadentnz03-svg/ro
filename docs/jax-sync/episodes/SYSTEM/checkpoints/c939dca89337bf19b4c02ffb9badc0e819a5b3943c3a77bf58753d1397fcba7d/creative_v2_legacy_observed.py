"""Narrow existing-current PR Scene1 R3 historic receipt parser. No timestamp/device invention; not a final approval."""
import re,ast,json,math
from pathlib import Path
from fractions import Fraction
from check_remote_native import need,file_ref,sha,utc
from PIL import Image
import hashlib
SCENE_NATIVE="65662c4148f7fee279fcfc5c2f4ba79420b0db758b6dc2b5c60297b59f418116"
SOURCE="aecc03f6061811819399625638e9268feda546d54be36248199711124be41dfc"
SCHEMA="jax-creative-v2-current-native-chunk/legacy-observed-1"
UNKNOWN=("exact_historical_process_start_utc","exact_historical_process_end_utc","historical_gpu_device_backend_driver")
# Exactly the genuine four recorded immutable current native groups, not arbitrary old footage/other provider.
ACTUAL_PR_R3={
"609729c2d0ad06572990b5713f8731c48d2f65dcb248215c6093a6ea0991412f":("1da0c6f3b74aa23e336594fa0c8f406b29bedef8c1919854baef75b64b87b533",[0,28,47,71,72,73,104,108,114,120,166,213]),
"d723a8de0c7398ae53963b56791596ad05e37a28fd653a30f404f1d6857e16a2":("b42c7da99e24fc66709d2c847d5aa5ef4df82b367f62a459ec82d08abdcb08a9",list(range(1,13))),
"ba0107073ab7d4e581419e16009aedf407a4012aceb164b8d91c898546d720a4":("e26ca311aa0f8bc934d38d68737a6725b55a2f6b184320726466a08823e3802c",list(range(13,25))),
"a4e622fe0633e1872fbffd358cf7d55402790c7f2ccd9461768e020853181536":("996bc70f56c7f4a7b7cb7a1f3e979ea529325ca044fadbe8c3bc72b6e678ed2b",[25,26,27,29,30,31,32,33,34,35,36,37])}
def read(root,r):return json.loads(file_ref(root,r).read_text(encoding="utf-8"))
def rgb(p):
    with Image.open(p) as im:
        need(im.size==(360,640),"historical current raw dimensions mismatch")
        return hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()
def validate_legacy_pr_chunk(packet,root,chunk,nsha,started,runtime):
    need(packet["episode"]=="PRINCIPAL" and packet["scene_id"]=="SCENE01" and packet["source"]["video"]["sha256"]==SOURCE and nsha==SCENE_NATIVE,
         "historical current receipt only exact PRINCIPAL Scene1 V2 R3 native, no generic/other provider route")
    need(chunk["schema"]==SCHEMA and chunk["provider"]=="ACTUAL_LOCAL_CREATIVE_V2" and chunk["native_sha256"]==nsha==chunk["actual_clean_reopened_native_sha256"]
      and chunk["actual_render_runtime_sha256"]==packet["candidate"]["actual_render_runtime_sha256"]
      and chunk["historical_exact_start_utc"] is None and chunk["historical_exact_end_utc"] is None and chunk["historical_gpu_device_backend_driver"] is None
      and tuple(chunk["historical_unknown_fields"])==UNKNOWN and chunk["no_historical_metadata_invented"] is True,
      "historical receipt must explicitly preserve actual unknown exact time/device/backend/driver")
    plan=read(root,packet["creative_plan"])
    need(plan["target_range"]==[0,213] and Fraction(plan["target_fps"])==60 and Fraction(plan["target_time_base"])==Fraction(1,60000)
         and plan["target_first_pts"]==0,"exact PR normalized authorized current creative target clock is 214@60, 1/60000 with zero first PTS")
    oldref=chunk["actual_original_receipt"];need(oldref["sha256"] in ACTUAL_PR_R3,"historical original receipt hash not specifically known/approved")
    loghash,ords=ACTUAL_PR_R3[oldref["sha256"]];old=read(root,oldref)
    need(old["status"]=="ACTUAL_CURRENT_LOCAL_SCENE01_V2_NATIVE_CHUNK" and old["scene_id"]=="SCENE01" and old["version"]=="V2"
      and old["provider"]=="ACTUAL_CURRENT_LOCAL_SCENE01_V2_CREATIVE" and old["native_scene_sha256"]==nsha and old["original_source_event_reference"]==SOURCE
      and old["raw_current_native_only"] is True and old["creative_output_clock"] is True and old["final_scene_qa_or_cold_pass"] is False
      and old["actual_render_log"]["sha256"]==loghash==chunk["actual_render_log"]["sha256"]
      and [v["ordinal"] for v in old["rows"]]==ords and [v["ordinal"] for v in chunk["rows"]]==ords,
      "exact original genuine current provider/receipt/log/ordinals mismatch")
    log=file_ref(root,old["actual_render_log"]).read_text(encoding="utf-8");need(sha(file_ref(root,chunk["actual_render_log"]))==loghash,"current historic log changed")
    obs=read(root,chunk["actual_historical_observation_receipt"]);need(obs["schema"]=="jax-creative-v2-pr-r3-historical-bounds-observation/1"
      and obs["actual_original_receipt_sha256"]==oldref["sha256"] and obs["actual_native_sha256"]==nsha and obs["actual_log_sha256"]==loghash
      and obs["actual_source_sha256"]==SOURCE and obs["actual_observed_producer_process_exit_code"]==0
      and obs["observation_type"]=="ACTUAL_FILESYSTEM_AND_GENUINE_PRODUCER_EXIT_REPORT_NOT_EXACT_HISTORICAL_RUNTIME"
      and obs["actual_known_blender_version"]=="4.3.2" and obs["actual_known_engine"]=="BLENDER_EEVEE_NEXT" and obs["actual_known_samples"]==20
      and obs["actual_known_threads_from_observed_command"]==2 and obs["actual_known_dimensions"]==[360,640] and obs["actual_known_fps"]=="60"
      and tuple(obs["actual_unknown_fields"])==UNKNOWN and obs["actual_historical_gpu_device_backend_driver"] is None
      and obs["actual_exact_start_utc"] is None and obs["actual_exact_end_utc"] is None
      and obs["actual_old_receipt_recorded_utc"]==old["actual_recorded_utc"] and obs["actual_original_scope_not_new_approval"] is True
      and obs["actual_observer_role"]=="COORDINATOR_DIRECT_FILE_CHECK_AND_PRODUCER_EXIT_REPORT",
      "actual bounds observed original immutable receipts/known runtime fields or explicit unknowns absent")
    begin=obs["actual_launch_interval_utc"];end=obs["actual_completion_interval_utc"]
    need(len(begin)==len(end)==2 and started<=utc(begin[0])<=utc(begin[1])<=utc(end[0])<=utc(end[1])<=utc(old["actual_recorded_utc"])<=utc(obs["actual_observed_utc"])
      and begin[0]==obs["actual_log_birth_utc"] and end[1]==old["actual_recorded_utc"]
      and utc(end[0])<=utc(obs["actual_log_mtime_utc"])<=utc(end[1])
      and chunk["actual_launch_interval_utc"]==begin and chunk["actual_completion_interval_utc"]==end,
      "historical current observed start/end interval bounds invalid")
    need(runtime["history_mode"]=="CURRENT_NATIVE_BOUNDED_LEGACY_PR_R3" and tuple(runtime["historical_unknown_fields"])==UNKNOWN
      and runtime["historical_gpu_device_backend_driver"] is None and runtime["historical_exact_process_times"] is None and runtime["does_not_assert_historical_driver_equivalence"] is True
      and runtime["actual_blender_version"]=="Blender 4.3.2" and runtime["actual_render_engine"]=="BLENDER_EEVEE_NEXT" and runtime["samples"]==20 and runtime["threads"]==2
      and runtime["dimensions"]==[360,640] and str(runtime["fps"]) in ("60","60/1"),
      "historical runtime cannot be silently upgraded to exact device/time")
    stamps=obs["actual_raw_saved_mtime_observations"]
    need([v["ordinal"] for v in stamps]==ords and all(utc(begin[0])<=utc(v["actual_raw_mtime_utc"])<=utc(end[1]) for v in stamps)
      and utc(stamps[0]["actual_raw_mtime_utc"])==utc(begin[1]) and utc(stamps[-1]["actual_raw_mtime_utc"])==utc(end[0])
      and [utc(v["actual_raw_mtime_utc"]) for v in stamps]==sorted(utc(v["actual_raw_mtime_utc"]) for v in stamps),
      "historical actual raw file observation bounds mismatch")
    need("Blender 4.3.2" in log and "Blender quit" in log and f"ACTUAL_NATIVE_RENDER_BATCH_COMPLETE V2 {ords} {nsha}" in log
         and len(re.findall(r"Rendering 20 / 20 samples",log))==len(ords),"exact completed native log/runtime/sample markers absent")
    reads=[v.split("Read blend:",1)[1].strip().strip('"') for v in log.splitlines() if "Read blend:" in v]
    need(len(reads)==1 and reads[0]==chunk["actual_loaded_native_log_path"] and Path(reads[0]).name==Path(packet["candidate"]["native_scene"]["path"]).name,
         "historical exact loaded same-native log path absent")
    expected_paths=[v.split("Saved:",1)[1].strip().strip("'\"") for v in log.splitlines() if "Saved:" in v]
    need(len(expected_paths)==len(ords),"exact historical actual Saved log count differs")
    for i,(a,b,c) in enumerate(zip(old["rows"],chunk["rows"],stamps)):
        f=ords[i];raw=file_ref(root,a["actual_raw_frame"]);raw2=file_ref(root,b["actual_raw_frame"]);rawhash=sha(raw)
        need(raw==raw2 and a["native_scene_sha256"]==b["native_sha256"]==nsha and a["output_time_base"]=="1/15360"
          and a["output_pts"]==b["historical_output_pts"]==f*256 and b["historical_output_time_base"]==a["output_time_base"]=="1/15360"
          and b["canonical_output_time_base"]==plan["target_time_base"]=="1/60000" and b["pts"]==f*1000
          and Fraction(a["output_pts"])*Fraction(a["output_time_base"])==Fraction(b["pts"])*Fraction(b["canonical_output_time_base"])==Fraction(f,60)
          and a["actual_raw_frame"]["sha256"]==b["actual_raw_frame"]["sha256"]==c["actual_raw_sha256"]==rawhash
          and a["actual_raw_decoded_rgb_sha256"]==b["raw_rgb_sha256"]==rgb(raw)
          and b["actual_saved_log_path"]==expected_paths[i] and Path(expected_paths[i]).name==raw.name
          and f"ACTUAL_NATIVE_RENDER_START V2 {f} {nsha}" in log
          and re.search(r"^ACTUAL_NATIVE_RENDER_END V2 "+str(f)+r" "+re.escape(rawhash)+r" [0-9.]+$",log,re.M)
          and c["actual_raw_rgb_sha256"]==b["raw_rgb_sha256"],"historical actual raw/native/PTS/decoded RGB/start/end/Saved markers differ")
    # Retained file stamps can change during later private restore; the authenticated
    # original observation, exact old log, old receipt and raw hashes are the evidence.
    return utc(end[1]) # conservative latest bound, NEVER exact completion UTC

def check_exact_pr_runtime_log(chunk,root,runtime,nsha,log):
    from check_remote_native import digest
    found=[json.loads(l.split(" ",1)[1]) for l in log.splitlines() if l.startswith("ACTUAL_CURRENT_NATIVE_RENDER_RUNTIME_JSON ")]
    need(len(found)==1,"exact future PR chunk missing actual runtime marker; do not relabel as historical")
    z=found[0]
    need(z["current_native_sha256"]==nsha and z["actual_blender_version"]=="4.3.2" and z["actual_render_engine"]==runtime["actual_render_engine"]
      and z["actual_render_device"]==runtime["actual_render_device"] and z["actual_render_backend"]==runtime["actual_render_backend"]
      and z["actual_renderer_executable_sha256"]==runtime["actual_renderer_executable_sha256"]
      and digest(z["actual_loaded_graphics_driver_libraries_sha256"])==runtime["actual_driver_manifest_sha256"]
      and bool(z["actual_loaded_graphics_driver_libraries_sha256"]) and all(re.fullmatch("[0-9a-f]{64}",v) for v in z["actual_loaded_graphics_driver_libraries_sha256"].values())
      and z["dimensions"]==runtime["dimensions"] and z["fps"]=="60" and z["samples"]==runtime["samples"] and z["threads_command_line"]==z["native_threads_property"]==runtime["threads"]
      and z["use_shadows"] is True and z["raw_color_mode"]=="RGBA" and z["raw_file_format"]=="PNG"
      and z["native_thread_mode"]=="FIXED" and z["observation_not_final_approval"] is True
      and digest(z)==runtime["actual_current_exact_runtime_observation_sha256"],
      "actual later exact same current native/runtime device/backend/driver/settings marker differs")
    for prefix,key in (("ACTUAL_CURRENT_NATIVE_RENDER_PROCESS_START_UTC ","actual_render_started_utc"),("ACTUAL_CURRENT_NATIVE_RENDER_PROCESS_COMPLETED_UTC ","actual_render_completed_utc")):
        q=[l[len(prefix):] for l in log.splitlines() if l.startswith(prefix)]
        need(len(q)==1 and utc(q[0])==utc(chunk[key]),"exact later observed process UTC mismatch")
    for row in chunk["rows"]:
        f=row["ordinal"]
        for pre in ("ACTUAL_NATIVE_FRAME_START_UTC ","ACTUAL_NATIVE_FRAME_COMPLETED_UTC "):
            q=[l.split(" ",2)[2] for l in log.splitlines() if l.startswith(pre+str(f)+" ")]
            need(len(q)==1 and utc(chunk["actual_render_started_utc"])<=utc(q[0])<=utc(chunk["actual_render_completed_utc"]),"actual exact later frame UTC marker missing/out of process")
        need(f"ACTUAL_NATIVE_RENDER_START V2 {f} {nsha}" in log and re.search(r"^ACTUAL_NATIVE_RENDER_END V2 "+str(f)+r" "+re.escape(row["actual_raw_frame"]["sha256"])+r" [0-9.]+$",log,re.M),
            "actual exact later output native/hash markers missing")

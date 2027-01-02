"""Retain exact generated F7 media/proof when the separate independent verifier fails.
Technical quarantine only; no native, original source, raw PNG, or verified identity.
No actual run authority or rendering; call only via the separately authorized future
workflow after a successful packaging step and failed independent-verifier outcome.
"""
import argparse,hashlib,json,os,pathlib,re,shutil,subprocess
from datetime import datetime,timezone
EXPECTED={"Agent4-WHOLEHOUSE-F7-hosted-lossless-RGB-master.mp4","Agent4-WHOLEHOUSE-F7-hosted-whole-scene-review.mp4",
 "actual-f7-fresh-native-build-proof.json","actual-f7-uniform-369-frame-receipt.json","actual-f7-uniform-derived-media-receipt.json"}
PROHIBITED=(r"\b(?:libfile[_-]|CalpicoFile_)[A-Za-z0-9_-]{12,}\b",r"oai-library:/{2}|sandbox:[/]|file:/{2}|/(?:workspace|home/agent|mnt/data|private/var)/",
 r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{25,}|sk-(?:proj-)?[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16}|AIza[0-9A-Za-z_-]{30,})\b",
 r"\bBearer\s+[A-Za-z0-9._~-]{20,}",r"[?&](?:access_token|token|sig|signature|x-amz-signature|key)=[^&#\s\"']+",
 r"data:[^;\s]+;base64,|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|[A-Za-z0-9+/]{1200,}={0,2}")
def need(ok,msg):
    if not ok:raise ValueError("QUARANTINE BLOCKED: "+msg)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def check_hex(v):return isinstance(v,str) and re.fullmatch(r"[0-9a-f]{64}",v)
def check_allowed_directory(d,names=EXPECTED):
    need(d.is_dir() and not d.is_symlink(),"generated-only directory must exist and be a real directory")
    need({x.name for x in d.iterdir()}==set(names),"only exact generated media and numeric proof files accepted")
    for x in d.iterdir():need(x.is_file() and not x.is_symlink() and x.stat().st_size>0,"empty, symlink, directory or nonregular artifact")
def safe_json(p):
    raw=p.read_bytes();need(0<len(raw)<=100_000_000 and b"\x00" not in raw,"unexpected binary/oversize JSON proof")
    txt=raw.decode("utf-8")
    for q in PROHIBITED:need(not re.search(q,txt,re.I),"private ID, credential or inline binary proof content")
    return json.loads(txt)
def video_only(p):
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_entries","stream=codec_type","-of","json",str(p)]))
    need(len(probe.get("streams",[]))==1 and probe["streams"][0].get("codec_type")=="video","quarantine refuses audio or any non-video stream")
def validate_package(d,run_id,head,attempt):
    check_allowed_directory(d)
    b=safe_json(d/"actual-f7-fresh-native-build-proof.json")
    f=safe_json(d/"actual-f7-uniform-369-frame-receipt.json")
    m=safe_json(d/"actual-f7-uniform-derived-media-receipt.json")
    g=b["actual_github"];need(g==m["actual_github"] and g["GITHUB_RUN_ID"]==run_id and g["GITHUB_SHA"]==head and g["GITHUB_RUN_ATTEMPT"]==attempt and re.fullmatch(r"[0-9a-f]{40}",head),"actual packaging run/head/attempt mismatches")
    n=b["actual_new_transient_native_sha256"];need(check_hex(n) and n==b["actual_clean_reopened_native_sha256"]==f["actual_native_sha256"]==m["actual_native_sha256"] and not b["same_native_binary_claim"],"fresh native lineage not exact")
    need(b["whole_scene_technical_only"] is True and b["formal_scene_pass"] is False and b["no_native_or_source_artifact"] is True and f["same_native_all369"] is True and f["no_probe_cloud_or_other_provider_pixels"] is True and f["formal_source_scene_pass"] is False,"packaging status is not source-free technical-only")
    need(m["actual_source_scene_review_pending"] is True and m["no_public_native_or_raw_source"] is True and m["actual_no_audio"] is True and m["actual_lossless_all_decoded_RGB_equal"] is True and m["frame_count"]==369,"packager not completed or source review not pending")
    need(len(f["actual_bounded_batches"])==31 and [q["ordinal"] for q in f["actual_frames"]]==list(range(369)) and all(q["actual_native_sha256"]==n and check_hex(q["actual_raw_png_sha256"]) and check_hex(q["actual_raw_decoded_RGB_sha256"]) for q in f["actual_frames"]),"actual covered frame/native/hash rows incomplete")
    need(sha(d/"actual-f7-fresh-native-build-proof.json")==m["actual_build_proof_sha256"] and sha(d/"actual-f7-uniform-369-frame-receipt.json")==m["actual_frame_receipt_sha256"],"package proof hash differs")
    for key,name in (("actual_lossless_master","Agent4-WHOLEHOUSE-F7-hosted-lossless-RGB-master.mp4"),("actual_compact_preview","Agent4-WHOLEHOUSE-F7-hosted-whole-scene-review.mp4")):
        v=m[key];need(v["name"]==name and check_hex(v["sha256"]) and sha(d/name)==v["sha256"],"packaged derived media SHA differs")
        video_only(d/name)
    return n
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=pathlib.Path,required=True);p.add_argument("--quarantine",type=pathlib.Path,required=True);p.add_argument("--failed-verifier-outcome",required=True);a=p.parse_args()
    need(os.environ.get("GITHUB_ACTIONS")=="true" and a.failed_verifier_outcome=="failure","only actual CI after separate verifier failure")
    run=os.environ["GITHUB_RUN_ID"];head=os.environ["GITHUB_SHA"];attempt=os.environ["GITHUB_RUN_ATTEMPT"]
    need(run.isdecimal() and attempt.isdecimal() and not a.quarantine.exists() and a.output.resolve()!=a.quarantine.resolve(),"fresh quarantine scope required")
    n=validate_package(a.output,run,head,attempt);a.quarantine.mkdir(parents=True)
    for name in sorted(EXPECTED):
        shutil.copyfile(a.output/name,a.quarantine/name)
        need(sha(a.output/name)==sha(a.quarantine/name),"quarantine copy differs")
    receipt={"status":"QUARANTINED_GENERATED_TECHNICAL_OUTPUT_INDEPENDENT_VERIFIER_FAILED_NO_PASS",
        "actual_run_id":run,"actual_head":head,"actual_run_attempt":attempt,"actual_native_sha256":n,
        "actual_packager_output_sha256":{name:sha(a.quarantine/name) for name in sorted(EXPECTED)},
        "observed_independent_verifier_outcome":a.failed_verifier_outcome,"actual_quarantine_utc":datetime.now(timezone.utc).isoformat(),
        "independent_verification_passed":False,"source_scene_or_visual_pass":False,"no_native_raw_source_or_audio":True,
        "do_not_release_or_mix_until_independently_checked":True}
    (a.quarantine/"QUARANTINED-TECHNICAL-OUTPUT-NOT-PASS.json").write_text(json.dumps(receipt,indent=2)+"\n")
    check_allowed_directory(a.quarantine,EXPECTED|{"QUARANTINED-TECHNICAL-OUTPUT-NOT-PASS.json"})
    print("ACTUAL PACKAGER-GENERATED-ONLY QUARANTINE READY; INDEPENDENT VERIFIER FAILED, NO APPROVAL",flush=True)
if __name__=="__main__":main()

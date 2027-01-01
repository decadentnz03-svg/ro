"""Tiny 4-frame generated-only real-media pipeline self-test.
No source/native/rig/music, no production authorization, no scene approval.
In CI: genuine positive artifact roundtrip and intentional negative verifier route
with generated-only quarantine; intentional failure cannot affect real render gate.
"""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,tempfile
from PIL import Image,ImageDraw,PngImagePlugin
from verify_exact_silent_video_clock import verify_video_clock
from safe_generated_png_package import package_generated_png,decoded_rgb,sha
from prepare_F7_quarantined_derived import check_allowed_directory,safe_json
ORD=range(4);W,H,FPS=360,640,60;TIME="1/60000";STEP=1000
PNGS={f"synthetic-f{n:04}.png" for n in ORD}
MASTER="synthetic-lossless-master.mp4";PREVIEW="synthetic-compact-preview.mp4";RECEIPT="synthetic-package-receipt.json";MARKER="SYNTHETIC-EXPECTED-FAILURE-QUARANTINE-NOT-PASS.json"
EXPECTED=PNGS|{MASTER,PREVIEW,RECEIPT}
def need(ok,msg):
    if not ok:raise ValueError("SYNTHETIC SELFTEST BLOCKED: "+msg)
def write(p,j):p.write_text(json.dumps(j,indent=2)+"\n")
def run_identity():
    if os.environ.get("GITHUB_ACTIONS")=="true":
        return {"observed_provider":"ACTUAL_GITHUB_SYNTHETIC_SELFTEST","run_id":os.environ["GITHUB_RUN_ID"],"head":os.environ["GITHUB_SHA"],"attempt":os.environ["GITHUB_RUN_ATTEMPT"]}
    return {"observed_provider":"LOCAL_SYNTHETIC_TEST_NO_ARTIFACT_UPLOAD"}
def package(out):
    need(not out.exists(),"fresh synthetic package folder");out.mkdir(parents=True);rows=[]
    with tempfile.TemporaryDirectory(prefix="synthetic-generated-not-source-") as td:
        for n in ORD:
            im=Image.new("RGB",(W,H),(32+n*7,62,92));dr=ImageDraw.Draw(im);dr.rectangle((20+n*35,80,120+n*35,310),fill=(220,160,35+n*15));dr.ellipse((170,400+n*12,240,470+n*12),fill=(50,200,160))
            raw=pathlib.Path(td)/f"synthetic-f{n:04}.png";meta=PngImagePlugin.PngInfo();meta.add_text("synthetic_note","generated test shape only; remove metadata");im.save(raw,pnginfo=meta)
            r=package_generated_png(raw,out/raw.name,W,H);rows.append({"ordinal":n,"pts":n*STEP,"time_base":TIME,"image":raw.name,**r})
    for name,opts in ((MASTER,["-c:v","libx264rgb","-threads","2","-preset","ultrafast","-crf","0","-pix_fmt","rgb24"]),(PREVIEW,["-c:v","libx264","-threads","2","-preset","fast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart"])):
        subprocess.run(["ffmpeg","-v","error","-framerate",str(FPS),"-start_number","0","-i",str(out/"synthetic-f%04d.png"),"-frames:v","4","-an",*opts,"-video_track_timescale","60000",str(out/name)],check=True)
    write(out/RECEIPT,{"status":"ACTUAL_SYNTHETIC_PACKAGE_ONLY_NOT_REAL_SCENE","identity":run_identity(),"frame_count":4,"width":W,"height":H,"fps":FPS,"time_base":TIME,"pts_step":STEP,"frames":rows,"sha256":{n:sha(out/n) for n in sorted(EXPECTED-{RECEIPT})},"no_source_native_audio_or_scene":True})
    envelope(out,False);print("ACTUAL GENERATED FOUR-FRAME SYNTHETIC PACKAGE CREATED",flush=True)
def envelope(d,quarantined=False):
    names=EXPECTED|({MARKER} if quarantined else set());check_allowed_directory(d,names);m=safe_json(d/RECEIPT)
    need(m["status"]=="ACTUAL_SYNTHETIC_PACKAGE_ONLY_NOT_REAL_SCENE" and m["identity"]==run_identity() and m["no_source_native_audio_or_scene"] is True and (m["frame_count"],m["width"],m["height"],m["fps"],m["time_base"],m["pts_step"])==(4,W,H,FPS,TIME,STEP),"wrong actual synthetic identity/scope")
    need(set(m["sha256"])==EXPECTED-{RECEIPT} and all(sha(d/k)==v for k,v in m["sha256"].items()),"actual synthetic package hash mismatch")
    need([q["ordinal"] for q in m["frames"]]==list(ORD),"wrong synthetic ordinal set")
    for n,row in zip(ORD,m["frames"]):
        f=d/row["image"];v=hashlib.sha256(decoded_rgb(f,W,H,True)).hexdigest()
        need(row["image"]==f"synthetic-f{n:04}.png" and row["pts"]==n*STEP and row["time_base"]==TIME and row["actual_raw_vs_packaged_RGB_identical"] is True and row["actual_raw_decoded_RGB_sha256"]==row["actual_packaged_decoded_RGB_sha256"]==v and sha(f)==row["actual_metadata_free_packaged_png_sha256"],"actual synthetic decoded PNG mismatch")
    if quarantined:
        a=safe_json(d/MARKER);need(a["status"]=="SYNTHETIC_EXPECTED_INDEPENDENT_FAILURE_ONLY_NOT_PASS" and a["actual_verifier_outcome"]=="failure" and a["identity"]==run_identity() and a["independent_verification_passed"] is False and a["source_or_scene_pass"] is False and a["original_generated_package_sha256"]=={k:sha(d/k) for k in sorted(EXPECTED)},"synthetic quarantine lost its failure-only identity")
    return m
def verify(d,negative=False):
    m=envelope(d,False)
    # Deliberate wrong required cadence ONLY on the synthetic negative route.
    expected=59 if negative else FPS
    for f in (MASTER,PREVIEW):verify_video_clock(d/f,W,H,expected,TIME,4,STEP)
    import numpy as np
    data=[]
    for f in (MASTER,PREVIEW):
        x=subprocess.check_output(["ffmpeg","-v","error","-threads","2","-i",str(d/f),"-an","-f","rawvideo","-pix_fmt","rgb24","pipe:1"])
        need(len(x)==4*W*H*3,"synthetic decoded video count mismatch");data.append(x)
    count=W*H*3;mae=[]
    for n,row in zip(ORD,m["frames"]):
        a,b=(t[n*count:(n+1)*count] for t in data)
        need(hashlib.sha256(a).hexdigest()==row["actual_raw_decoded_RGB_sha256"],"actual synthetic lossless video RGB mismatch")
        mae.append(float(np.abs(np.frombuffer(a,np.uint8).astype(np.int16)-np.frombuffer(b,np.uint8).astype(np.int16)).mean()))
    need(max(mae)<12,"synthetic preview MAE too high");print("ACTUAL SYNTHETIC ABSOLUTE CLOCK AND DECODED LOSSLESS/COMPACT VERIFIED",max(mae),flush=True)
def quarantine(d,out,actual):
    m=envelope(d,False);need(actual=="failure" and not out.exists(),"synthetic quarantine only after observed verifier failure")
    # Source-free generated package only. Check single video/no other stream on both fixture videos.
    for f in (MASTER,PREVIEW):
        p=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_entries","stream=codec_type","-of","json",str(d/f)]))
        need(len(p["streams"])==1 and p["streams"][0]["codec_type"]=="video","synthetic quarantine refuses other streams")
    out.mkdir(parents=True)
    for k in sorted(EXPECTED):shutil.copyfile(d/k,out/k);need(sha(d/k)==sha(out/k),"quarantine bytes differ")
    write(out/MARKER,{"status":"SYNTHETIC_EXPECTED_INDEPENDENT_FAILURE_ONLY_NOT_PASS","identity":m["identity"],"actual_verifier_outcome":actual,"independent_verification_passed":False,"source_or_scene_pass":False,"original_generated_package_sha256":{k:sha(d/k) for k in sorted(EXPECTED)}})
    envelope(out,True);print("ACTUAL SYNTHETIC EXPECTED-FAILURE GENERATED-ONLY QUARANTINE READY",flush=True)
def readback(original,positive,quarantined,negative_status,normal_negative_upload,quarantine_upload):
    envelope(original,False);envelope(positive,False);envelope(quarantined,True)
    need(negative_status=="failure" and normal_negative_upload=="skipped" and quarantine_upload=="success","authentic CI step outcomes did not prove forced verifier failure/normal upload skip/quarantine upload")
    for name in EXPECTED:need(sha(original/name)==sha(positive/name)==sha(quarantined/name),"actual synthetic artifact download bytes differ")
    verify(positive,False)
    print("ACTUAL SYNTHETIC POSITIVE AND EXPECTED-FAILURE QUARANTINE ARTIFACT READBACK; normal negative upload skipped; no production PASS",flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=("package","verify","negative-verify","quarantine","readback"));p.add_argument("--package",type=pathlib.Path,required=True);p.add_argument("--output",type=pathlib.Path);p.add_argument("--failed-verifier-outcome");p.add_argument("--positive",type=pathlib.Path);p.add_argument("--quarantined",type=pathlib.Path);p.add_argument("--normal-negative-upload-outcome");p.add_argument("--quarantine-upload-outcome");a=p.parse_args()
    if a.mode=="package":package(a.package)
    elif a.mode=="verify":verify(a.package)
    elif a.mode=="negative-verify":verify(a.package,True)
    elif a.mode=="quarantine":quarantine(a.package,a.output,a.failed_verifier_outcome)
    else:
        need(os.environ.get("GITHUB_ACTIONS")=="true","actual artifact readback only in authenticated CI")
        readback(a.package,a.positive,a.quarantined,a.failed_verifier_outcome,a.normal_negative_upload_outcome,a.quarantine_upload_outcome)
if __name__=="__main__":main()

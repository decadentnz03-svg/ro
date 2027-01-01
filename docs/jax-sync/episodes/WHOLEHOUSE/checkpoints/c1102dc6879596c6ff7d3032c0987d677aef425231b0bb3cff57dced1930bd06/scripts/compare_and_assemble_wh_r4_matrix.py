#!/usr/bin/env python3
"""Separate OFFLINE downloaded artifact comparison; never automatically stitches running jobs.
Live GitHub observation bytes must be independently obtained by authorized humans/agents.
The structural checker cannot authenticate a JSON author's claims of live observation.
"""
import argparse,json,hashlib,re,stat,zipfile,tempfile,subprocess,shutil
from pathlib import Path
from datetime import datetime
import wh_r4_full_matrix_media as m
EXPECTED_STEPS=[
    "Verify exact root-authorized full matrix public input closure",
    "Actual synthetic absolute core and mapped local witness clock selftest",
    "Fresh independently rebuilt current native full guard and shard render",
    "Independent exact derived shard clock RGB world runtime verification",
    "Upload exact generated-only verified shard"]
def file_ref(root,r):
    p=root/r["path"]
    m.need(not Path(r["path"]).is_absolute() and p.resolve().is_relative_to(root) and p.is_file() and not p.is_symlink() and m.sha(p)==r["sha256"] and p.stat().st_size==r["bytes"],"private actual recorded log/ZIP reference changed")
    return p
def collect(obs_path,obs_sha,root,expected,auth,workflow,tmp):
    m.need(m.sha(obs_path)==obs_sha,"exact independently observed live proof changed")
    obs=json.loads(obs_path.read_text());m.need(obs["status"]=="ACTUAL_LIVE_GITHUB_MATRIX_RUN_AND_THREE_ARTIFACTS_OBSERVATION_ONLY" and obs["actual_repository"]=="decadentnz03-svg/ro" and obs["actual_provider"]=="github-actions" and obs["actual_run_conclusion"]=="success" and obs["actual_run_attempt"].isdigit() and obs["actual_run_id"].isdigit() and re.fullmatch("[0-9a-f]{40}",obs["actual_head"]),"actual completed same-provider live observation scope")
    m.need(obs["actual_root_hash_only_pin_sha256"]==m.sha(auth) and obs["actual_workflow_sha256"]==m.sha(workflow),"live observation authorization/workflow pin")
    jobs=obs["actual_jobs"];m.need(set(jobs)==set(m.CORES) and len({j["actual_job_id"] for j in jobs.values()})==3 and len({j["actual_artifact_id"] for j in jobs.values()})==3,"exact three distinct actual jobs/artifacts")
    packets={};lineage={}
    for label,j in jobs.items():
        m.need(j["actual_job_id"].isdigit() and j["actual_artifact_id"].isdigit() and j["actual_label"]==label and j["actual_job_conclusion"]=="success" and j["actual_head"]==obs["actual_head"] and j["actual_run_id"]==obs["actual_run_id"] and j["actual_run_attempt"]==obs["actual_run_attempt"] and j["actual_artifact_name"]==f"WHOLEHOUSE-CREATIVE-R4-MATRIX-{label}-generated-only" and j["actual_artifact_expired"] is False and j["actual_no_normal_release_from_quarantine"],"actual live job/artifact identity")
        steps=j["actual_observed_steps"];m.need(all(any(s["name"]==x and s["conclusion"]=="success" and s["status"]=="completed" for s in steps) for x in EXPECTED_STEPS),"actual live job steps incomplete")
        z=file_ref(root,j["actual_server_artifact_zip"]);log=file_ref(root,j["actual_connector_job_log"])
        m.need(j["actual_server_artifact_digest"]=="sha256:"+m.sha(z) and j["actual_server_artifact_size_bytes"]==z.stat().st_size,"actual server ZIP digest/size differs")
        out=tmp/label;out.mkdir(exist_ok=False);names=m.packnames(m.plan(label))|{m.PACKAGE,m.VERIFY}
        with zipfile.ZipFile(z) as f:
            info=f.infolist()
            m.need(len(info)==len(names) and {a.filename for a in info}==names and all("/" not in a.filename and "\\" not in a.filename and not stat.S_ISLNK(a.external_attr>>16) and 0<a.file_size<=250_000_000 for a in info) and sum(a.file_size for a in info)<=600_000_000,"actual artifact unsafe/unsupported generated-only archive layout")
            for a in info:
                with f.open(a) as src,(out/a.filename).open("xb") as dst:shutil.copyfileobj(src,dst)
        packet,guard,summary=m.verify(out,expected,auth,label,workflow)
        gh=packet["actual_github"];m.need((gh["GITHUB_RUN_ID"],gh["GITHUB_RUN_ATTEMPT"],gh["GITHUB_SHA"])==(obs["actual_run_id"],obs["actual_run_attempt"],obs["actual_head"]),"real downloaded manifest not observed run")
        text=log.read_text();native=packet["actual_current_hosted_native_sha256"]
        m.need(f"ACTUAL CURRENT CREATIVE numeric native clean technical build {native}" in text and f"ACTUAL CURRENT WH R4 SHARD INDEPENDENT TECHNICAL STRUCTURE PASS {label} {native}" in text,"actual job log lacks fresh native / strict independent verifier marker")
        for q in packet["actual_rows"]:
            m.need(f"ACTUAL CURRENT R4 HOSTED SHARD FRAME {q['ordinal']} {q['actual_raw_png_sha256']}" in text,"actual frame raw SHA not current job log")
        packets[label]=out;lineage[label]={"actual_job_id":j["actual_job_id"],"actual_server_artifact_id":j["actual_artifact_id"],"actual_server_artifact_sha256":m.sha(z),"actual_connector_job_log_sha256":m.sha(log),"actual_native_sha256":native,"actual_package_sha256":m.sha(out/m.PACKAGE),"actual_guard_sha256":m.sha(out/m.GUARD),"actual_independent_summary_sha256":m.sha(out/m.VERIFY)}
    data,rgb=m.compare_actual_shards(packets,expected,auth,workflow);mr,gr,_=data["LEFT"]
    overlaps={}
    for a,b in (("LEFT","MIDDLE"),("MIDDLE","RIGHT"),("LEFT","RIGHT")):
        overlap=sorted(set(m.plan(a)["actual_requested_ordinals"])&set(m.plan(b)["actual_requested_ordinals"]))
        overlaps[a+"_"+b]=overlap
    receipt={"status":"ACTUAL_EXACT_CROSS_HOST_MATRIX_TECHNICAL_COMPARISON_PASS_SEPARATE_ASSEMBLY_AUTH_REQUIRED","actual_observation_sha256":obs_sha,"actual_run_id":obs["actual_run_id"],"actual_run_attempt":obs["actual_run_attempt"],"actual_head":obs["actual_head"],"actual_root_hash_only_pin_sha256":m.sha(auth),"actual_workflow_sha256":m.sha(workflow),"actual_matrix_policy_sha256":m.digest(m.policy()),"actual_shards":lineage,"actual_exact_overlaps":overlaps,"actual_independently_decoded_453_core_RGB_sha256":rgb,"actual_all453_current_normalized_world_physical_sha256":gr["actual_normalized_world_rows_sha256"],"actual_static_semantics_sha256":gr["actual_normalized_static_semantics_sha256"],"actual_runtime_identity_sha256":mr["actual_runtime_identity"]["actual_runtime_identity_sha256"],"actual_cloud_or_probe_or_other_run_pixels_used":False,"actual_source_cold_scene_PASS":False}
    return packets,receipt

def assemble(packets,proof,out):
    m.need(not out.exists(),"fresh private candidate output")
    # At most three 151-frame raw files and one full file, never uploaded raw; bounded disk.
    out.mkdir(parents=True);nbytes=m.W*m.H*3;rgb=proof["actual_independently_decoded_453_core_RGB_sha256"]
    with tempfile.TemporaryDirectory(prefix="WH-R4-current-exact-local-stitch-",dir=out.parent) as td:
        d=Path(td);m.need(shutil.disk_usage(d).free>1_100_000_000,"private exact decoded stitch disk budget")
        raw=d/"full-current.rgb";k=0
        with raw.open("xb") as dst:
            for label in m.CORES:
                part=m.plan(label)["core"];f=d/"one-core.rgb"
                subprocess.run(["ffmpeg","-v","error","-threads","2","-i",str(packets[label]/m.CORE),"-map","0:v:0","-an","-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo",str(f)],check=True,timeout=300)
                m.need(f.stat().st_size==len(part)*nbytes,"actual decoded core bytes count")
                with f.open("rb") as src:
                    for n in part:
                        frame=src.read(nbytes);m.need(len(frame)==nbytes and hashlib.sha256(frame).hexdigest()==rgb[n] and n==k,"actual decoded stitch source/frame mismatch");dst.write(frame);k+=1
                f.unlink()
        m.need(k==453 and raw.stat().st_size==453*nbytes,"exact full actual decoded union")
        master=out/"WH-Creative-R4-current-matrix-lossless-technical.mp4";compact=out/"WH-Creative-R4-current-matrix-technical-review.mp4"
        for path,opts in ((master,["-c:v","libx264rgb","-threads","2","-preset","ultrafast","-crf","0","-pix_fmt","rgb24"]),(compact,["-c:v","libx264","-threads","2","-preset","fast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart"])):
            subprocess.run(["ffmpeg","-v","error","-f","rawvideo","-pixel_format","rgb24","-video_size","360x640","-framerate","60","-i",str(raw),"-frames:v","453","-an",*opts,"-video_track_timescale","60000","-movie_timescale","60000",str(path)],check=True,timeout=600)
            m.media_clock(path,list(m.ORD),True)
        m.need(m.video_rgb(master,453)==rgb,"assembled actual master exact every decoded core RGB")
        preview=d/"review.rgb"
        subprocess.run(["ffmpeg","-v","error","-threads","2","-i",str(compact),"-an","-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo",str(preview)],check=True,timeout=300)
        m.need(preview.stat().st_size==raw.stat().st_size,"compact actual decoded count")
        import numpy as np
        ma=[]
        with raw.open("rb") as a,preview.open("rb") as b:
            for n in m.ORD:
                aa=np.frombuffer(a.read(nbytes),np.uint8).astype(np.int16);bb=np.frombuffer(b.read(nbytes),np.uint8).astype(np.int16)
                ma.append(float(np.abs(aa-bb).mean()))
        m.need(max(ma)<12,"compact actual decoded preview relation")
    m.write(out/"ACTUAL-MATRIX-TECHNICAL-ASSEMBLY-NOT-SOURCE-COLD-SCENE-PASS.json",{"status":"ACTUAL_COMPLETE_EXACT_HOSTED_CURRENT_MATRIX_TECHNICAL_ONLY_PENDING_SEPARATE_SOURCE_COLD","actual_comparison_basis_sha256":m.digest(proof),"actual_lossless_file_sha256":m.sha(master),"actual_compact_file_sha256":m.sha(compact),"actual_frame_count":453,"actual_resolution":[360,640],"actual_fps":60,"actual_absolute_pts":list(range(0,453000,1000)),"actual_all453_decoded_RGB_exact":True,"actual_compact_max_frame_MAE":max(ma),"actual_no_cloud_probe_or_prior_pixel_mix":True,"actual_source_cold_scene_PASS":False})
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=["compare","assemble"]);p.add_argument("--private-root",type=Path,required=True);p.add_argument("--live-observation",type=Path,required=True);p.add_argument("--actual-observation-sha256",required=True);p.add_argument("--expected",type=Path,required=True);p.add_argument("--auth",type=Path,required=True);p.add_argument("--workflow",type=Path,required=True);p.add_argument("--comparison",type=Path,required=True);p.add_argument("--root-assembly-authorization",type=Path);p.add_argument("--actual-root-assembly-authorization-sha256");p.add_argument("--output",type=Path);a=p.parse_args()
    root=a.private_root.resolve()
    with tempfile.TemporaryDirectory(prefix="WH-R4-exact-matrix-downloads-",dir=root) as td:
        packets,proof=collect(a.live_observation,a.actual_observation_sha256,root,a.expected,a.auth,a.workflow,Path(td))
        if a.mode=="compare":
            m.need(not a.comparison.exists(),"fresh comparison proof");m.write(a.comparison,proof);print("ACTUAL CROSS-HOST TECHNICAL COMPARISON PASS; separate root assembly authorization needed")
        else:
            q=json.loads(a.root_assembly_authorization.read_text())
            m.need(m.sha(a.root_assembly_authorization)==a.actual_root_assembly_authorization_sha256 and q["status"]=="ACTUAL_ROOT_AUTHORIZE_ONE_CURRENT_WHOLEHOUSE_R4_MATRIX_TECHNICAL_ASSEMBLY_ONLY" and q["actual_comparison_sha256"]==m.sha(a.comparison) and json.loads(a.comparison.read_text())==proof and q["actual_run_id"]==proof["actual_run_id"] and q["actual_head"]==proof["actual_head"] and q["actual_no_source_cold_scene_PASS"] is True,"actual separate root assembly scope differs")
            assemble(packets,proof,a.output)
if __name__=="__main__":main()

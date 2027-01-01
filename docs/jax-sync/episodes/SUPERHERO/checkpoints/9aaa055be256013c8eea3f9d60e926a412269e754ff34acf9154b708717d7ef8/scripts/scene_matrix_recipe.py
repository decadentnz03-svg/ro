#!/usr/bin/env python3
"""Future optional single-scene GitHub matrix recipe; NO dispatch/API/authentication.

Planning/received artifact byte+clock/world comparisons only. This separate
experimental lane is NOT the canonical local/remote scene gate, nor source QA.
Use only after root's actual source-scope approval and independent hosted pilot.
"""
import argparse
import hashlib
import json
import math
import signal
from datetime import datetime, timezone
import os
from fractions import Fraction
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import zipfile
from PIL import Image
from check_remote_native import Blocked,need,canon,digest,sha,file_ref,probe,pixel_hashes,stream_rgb,is_sha,matrix,vector,utc

SCHEMA="jax-hosted-matrix-recipe/1.1"
PIN_FIELDS=("source_sha256","recipe_sha256","input_manifest_sha256","authorization_basis_sha256",
            "runtime_sha256","original_rig_sha256","original_misc_sha256","static_world_sha256",
            "workflow_sha256","adapter_sha256","world_exporter_sha256","matrix_policy_sha256","runtime_recipe_sha256")
RUNTIME_FIELDS={"blender_archive_sha256","blender_version","host_image","mesa_renderer","cpu_arch","threads",
                "engine","samples","driver_sha256","dependency_manifest_sha256","pixel_format","cpu_model_and_flags_sha256"}
WORLD_FIELDS={"camera","actors","props","lighting","physical_state"}

# Additive, exact current approved SUPERHERO R5d Scene1 pilot. This does not
# change generic synthetic/future matrix scope or the canonical source gate.
R5D_PROFILE="SUPERHERO_V1_R5D_SCENE001"
R5D_SOURCE="1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133"
R5D_OFFICIAL={
    "official_cloud_release_receipt_sha256":"9e529f631e9df7bf74912d5b1acfa5762cc7b676310824ac001fe3dc34393829",
    "approved_cloud_scene_basis_sha256":"a5a4a032c274208a543f2d553d061f7390542544703af1ac3100eb923b78d1f0",
    "official_cloud_current_native_sha256":"cd942f1e81a94bad3b719e9eb65bc9737321e29ac60a64273d352b7aa3b5c2dc",
    "approved_cloud_numeric_anchor_manifest_sha256":"c03da1e4f2c5237d3b5b97b8c94d63f8128dcd3be25bc94562cb892b3125b125",
    "matrix_policy_sha256":"9d1d682add5ef8cc26469927e55b23dc8d226924b3225cadda39895daaf3dfa2"
}
R5D_ANCHOR_SHA={"77":"ddf0bb845d09f3c474d7fb096f1d5e7979785339c2593baa2424f002e0168bf2",
                 "90":"79c1ae2029a37dc766b6c12d2ec58440e94c84b418009674961d867ba2159e66",
                 "93":"ebd5d3e6c00049af9b5f5edb89bc518ae47cd68354d1ffc89fd188e0743659f0"}
R5D_ACTORS=["Hero","BlondeFan","BrunetteFan","BlueFan","WhiteFan","Statue"]

def is_r5d_scope(s):
    # The known source and scene range cannot omit the pilot profile to bypass
    # the stricter downloaded-world/current-release checks.
    return s.get("pilot_profile")==R5D_PROFILE or (
        s.get("source_sha256")==R5D_SOURCE and s.get("first")==0 and s.get("last")==101)

def validate_r5d_scope(s):
    need(s.get("pilot_profile")==R5D_PROFILE and s.get("source_sha256")==R5D_SOURCE and
         (s.get("first"),s.get("last"),s.get("source_first_pts"),s.get("source_time_base"),s.get("fps"),s.get("width"),s.get("height"))==(0,101,0,"1/15360","30",540,960)
         and s.get("actor_ids")==R5D_ACTORS and s.get("shard_labels")==["LEFT","RIGHT"],
         "exact current approved R5d pilot source/profile required")
    need(all(s.get(k)==v for k,v in R5D_OFFICIAL.items()) and s.get("approved_cloud_numeric_subset_sha256")==R5D_ANCHOR_SHA,
         "exact current official cloud release/basis/native/approved numeric anchor pins required")
    need(is_sha(s.get("actual_full_normalized_current_world_sha256")),"actual full current all102 world digest required")

def r5d_approved_input(pack,root,s):
    # Independently verify the exact authorized ordinary numeric anchor file bytes,
    # not an attacker-supplied expected hash or unreviewed native/source binary.
    pp=file_ref(root,pack["approved_cloud_numeric_anchors"])
    need(sha(pp)==R5D_OFFICIAL["approved_cloud_numeric_anchor_manifest_sha256"],"approved numeric anchor file differs")
    j=json.loads(pp.read_text(encoding="utf-8"))
    need(j.get("source_sha256")==R5D_SOURCE and j.get("approved_cloud_scene_basis_sha256")==R5D_OFFICIAL["approved_cloud_scene_basis_sha256"] and
         j.get("approved_cloud_native_sha256")==R5D_OFFICIAL["official_cloud_current_native_sha256"] and
         j.get("same_provider_matrix_cross_job_world_and_decoded_rgb_must_be_bit_exact") is True and
         j.get("numeric_position_tolerance_for_fresh_approved_source_fit")==.005,
         "approved numeric input actual prior source/native/basis differs")
    anchors=j["anchors"]
    need([x["ordinal"] for x in anchors]==[77,90,93] and {str(x["ordinal"]):digest(x) for x in anchors}==R5D_ANCHOR_SHA==s["approved_cloud_numeric_subset_sha256"],
         "exact approved source numeric anchor subhashes differ")
    return {x["ordinal"]:x for x in anchors}

def close_numeric(a,e,tol=.005):
    if e is None or isinstance(e,(str,bool)):return type(a)==type(e) and a==e
    if type(e) in (int,float):
        return type(a) in (int,float) and math.isfinite(a) and math.isfinite(e) and (a==e if type(e) is int else abs(a-e)<=tol)
    if isinstance(e,list):return isinstance(a,list) and len(a)==len(e) and all(close_numeric(x,y,tol) for x,y in zip(a,e))
    if isinstance(e,dict):return isinstance(a,dict) and set(a)==set(e) and all(close_numeric(a[k],v,tol) for k,v in e.items())
    return False

def r5d_numeric_from_world(row,expected):
    # Recompute exactly the approved raw numeric subsection from the downloaded
    # normalized evaluated native world. No trust in renderer PASS strings.
    w=row["evaluated_world"];phys=w["physical_state"]["actual_contact_witness"];cash=phys["actual_existing_cash"];piano=phys["piano"]
    actual={"ordinal":row["ordinal"],"source_pts":row["source_pts"],"camera_world_matrix":w["camera"]["world_matrix"],
        "camera_lens_mm":w["camera"]["lens_mm"],"actor_samples":{r:{"root_world_matrix":v["root_world_matrix"],
           "misc":f"{r} Misc {v['misc_id']}","left_distal":v["left_hand"]["distal_endpoint_world_xyz"],
           "right_distal":v["right_hand"]["distal_endpoint_world_xyz"],"left_sole":v["left_foot"]["evaluated_sole_xyz"],
           "right_sole":v["right_foot"]["evaluated_sole_xyz"],"rig_equivalent":v["native_rig_verified"]} for r,v in w["actors"].items()},
        "piano_root_world_xyz":piano["root_world_xyz"],"piano_physical_clearance_hero_y":piano["physical_clearance_hero_y"],
        "cash_world_matrix":w["props"]["cash"]["world_matrix"],"cash_visible":w["props"]["cash"]["visible"],
        "cash_mesh_vertices":cash["source_mesh_vertices"],"global_shadows":w["lighting"]["global_shadows"]}
    if "cash_actual_triangular_underside_support" in expected:
        support=cash["actual_triangular_underside_support"]
        actual["cash_actual_triangular_underside_support"]={k:support[k] for k in expected["cash_actual_triangular_underside_support"]}
    return actual

def r5d_downloaded_native(n,s,approved):
    need(n.get("actual_full_native_clean_reopen_world_count")==102 and
         n.get("actual_full_native_clean_reopen_world_digest")==s["actual_full_normalized_current_world_sha256"] and
         n.get("actual_all16_original_rig_fingerprint_equal") is True and
         n.get("actual_approved_cloud_numeric_anchor_sha256")==R5D_OFFICIAL["approved_cloud_numeric_anchor_manifest_sha256"],
         "downloaded native full all102 world/approved source input proof differs")
    checks=n.get("actual_approved_current_source_numeric_anchor_checks",[])
    need([x.get("ordinal") for x in checks]==[77,90,93],"downloaded native approved anchor proof coverage differs")
    rows={v["ordinal"]:v for v in n["rows"]}
    for c in checks:
        f=c["ordinal"];expected=approved[f]
        need(f in rows and c.get("expected_approved_numeric_subset_sha256")==digest(expected)==R5D_ANCHOR_SHA[str(f)] and c.get("approved_source_numeric_comparison_within_tolerance") is True,
             "downloaded expected approved source anchor hash differs")
        recomputed=r5d_numeric_from_world(rows[f],expected)
        need(c.get("actual_numeric_subset_sha256")==digest(recomputed) and close_numeric(recomputed,expected,.005),
             "downloaded actual source numeric anchor values/hash differ")
        
def r5d_merged_world_check(p,observed):
    s=p["scope"]
    exact=digest([{"ordinal":n,"source_pts":pts_at(p,n),"world_sha256":observed[n][1]} for n in range(0,102)])
    need(exact==s["actual_full_normalized_current_world_sha256"],"merged actual all102 normalized world digest differs; no stitch")
    return exact

def r5d_auth_check(auth,s,p):
    need(all(auth.get(k)==v for k,v in R5D_OFFICIAL.items()) and auth.get("pilot_profile")==R5D_PROFILE and
         auth.get("approved_cloud_numeric_subset_sha256")==R5D_ANCHOR_SHA and
         auth.get("matrix_shards")==2 and auth.get("halo")==3 and auth.get("common_anchors")==[77,90,93] and
         len(p["shards"])==2 and p["halo"]==3 and p["common_anchors"]==[77,90,93],
         "actual independent root authorization must bind exact current official cloud release/basis and matrix scope")



def validate_scope(s):
    if is_r5d_scope(s):validate_r5d_scope(s)
    need(all(is_sha(s[k]) for k in PIN_FIELDS),"exact private scope/recipe/runtime/source pins required")
    need(isinstance(s["prior_cloud_native_sha256"],list) and all(is_sha(v) for v in s["prior_cloud_native_sha256"]),
         "declare actual known prior private cloud native hashes to forbid mixed lineage")
    first,last=s["first"],s["last"]
    need(type(first) is int and type(last) is int and 0<=first<=last,"bad scene ordinals")
    need(all(type(s[k]) is int and s[k]>0 for k in ("width","height")),"bad dimensions")
    fps=Fraction(s["fps"]);tb=Fraction(s["source_time_base"])
    need(fps>0 and tb>0 and (1/fps/tb).denominator==1 and type(s["source_first_pts"]) is int,
         "initial recipe supports exact rational CFR only; no retime")
    need(s["actor_ids"] and len(set(s["actor_ids"]))==len(s["actor_ids"]),"stable actual actors required")
    need(len(s["required_job_steps"])>=3 and len(set(s["required_job_steps"]))==len(s["required_job_steps"]) and
         all(isinstance(x,str) and x.strip() for x in s["required_job_steps"]) and
         len(s["required_log_markers"])>=3 and all(isinstance(x,str) and len(x)>=12 for x in s["required_log_markers"]),
         "actual reviewed adapter-specific build, clean reopen, render, verify log/step pins required")
    return int(1/fps/tb)


def plan(s,k,halo,anchors):
    step=validate_scope(s);first,last=s["first"],s["last"];n=last-first+1
    need(type(k) is int and 2<=k<=4 and type(halo) is int and 3<=halo<=5
         and n//k>=2*halo+1,"pilot uses 2–4 adequate contiguous cores and 3–5 halo frames")
    need(anchors and anchors==sorted(set(anchors)) and all(first<=x<=last for x in anchors),
         "source-defined common anchors required")
    if is_r5d_scope(s):need(k==2 and halo==3 and anchors==[77,90,93],"exact approved R5d two-core/halo/anchor plan required")
    labels=s["shard_labels"]
    need(isinstance(labels,list) and len(labels)==k and len(set(labels))==k and
         all(isinstance(x,str) and re.fullmatch(r"[A-Z0-9]{1,16}",x) for x in labels),
         "explicit unique approved shard labels required")
    need(isinstance(s["matrix_job_name_prefix"],str) and s["matrix_job_name_prefix"].strip() and
         re.fullmatch(r"[A-Za-z0-9_-]{1,64}",s["matrix_artifact_name_prefix"]),
         "exact approved job/artifact name prefixes required")
    rows=[];cursor=first
    for j in range(k):
        count=n//k+int(j<n%k);a=cursor;b=a+count-1;cursor=b+1
        lo=max(first,a-halo);hi=min(last,b+halo)
        extra=[x for x in anchors if x<lo or x>hi]
        label=labels[j]
        rows.append({"id":j,"label":label,"job_name":s["matrix_job_name_prefix"]+" "+label,
                     "artifact_name":s["matrix_artifact_name_prefix"]+"-"+label+"-derived",
                     "core":[a,b],"render":[lo,hi],"extra_anchor_ordinals":extra})
    need(cursor==last+1,"bad partition")
    return {"schema":SCHEMA,"status":"PLAN_ONLY_NOT_AUTHORIZED_OR_DISPATCHED","scope":s,
            "source_pts_step":step,"halo":halo,"common_anchors":anchors,"shards":rows}


def expect_plan(p):
    v=plan(p["scope"],len(p["shards"]),p["halo"],p["common_anchors"])
    need(v==p,"scope or shard plan not exact deterministic partition")
    return v


def pts_at(p,n):
    return p["scope"]["source_first_pts"]+(n-p["scope"]["first"])*p["source_pts_step"]


def finite(x):
    return type(x) in (int,float) and math.isfinite(x)


def expected_world(row,s):
    need(set(row)>=WORLD_FIELDS and all(isinstance(row[k],dict) and row[k] for k in WORLD_FIELDS),
         "actual structured world/camera/actor/prop/light/physical state needed")
    camera=row["camera"]
    need(matrix(camera["world_matrix"]) and finite(camera["lens_mm"]) and camera["lens_mm"]>0,
         "actual camera matrix/lens absent")
    actors=row["actors"];need(set(actors)==set(s["actor_ids"]),"stable actor set differs")
    for name,v in actors.items():
        joints=v["native_joint_world"]
        need(isinstance(v,dict) and v.get("native_rig_verified") is True and
             type(v["misc_id"]) is int and is_sha(v["misc_pixel_sha256"]) and
             vector(v["root_world_xyz"],3) and matrix(v["root_world_matrix"]) and
             isinstance(joints,dict) and joints and all(matrix(x) for x in joints.values()),
             "actual native actor matrices/Misc incomplete "+name)
        for side in ("left","right"):
            hand=v[side+"_hand"];foot=v[side+"_foot"]
            need(vector(hand["distal_endpoint_world_xyz"],3) and hand.get("contact_state") and
                 "prop_id" in hand and "owner" in hand and "attachment_parent" in hand,
                 "actual distinct native hand/prop contact absent "+name)
            sole=foot["evaluated_sole_xyz"];xy=foot["world_xy"];surface=foot["surface_z"];gap=foot["sole_gap_z"]
            need(vector(sole,3) and vector(xy,2) and all(math.isclose(a,b,abs_tol=1e-4) for a,b in zip(sole[:2],xy)) and
                 finite(surface) and finite(gap) and math.isclose(gap,sole[2]-surface,abs_tol=1e-4) and
                 foot["phase"] in ("PLANTED","LIFT","SWING","LAND","OTHER"),
                 "actual distinct evaluated sole/ground state absent "+name)
            if foot["phase"]=="PLANTED":
                ref=foot["plant_reference_world_xy"];drift=foot["planted_drift_xy"]
                need(vector(ref,2) and vector(drift,2) and
                     all(math.isclose(z,x-y,abs_tol=1e-4) for z,x,y in zip(drift,xy,ref)),
                     "actual planted-foot world drift arithmetic missing")
    for prop,v in row["props"].items():
        need(matrix(v["world_matrix"]) and "owner" in v and "attachment_parent" in v and v["contact_state"],
             "actual prop matrix/ownership/contact absent "+prop)
    light=row["lighting"]
    need(type(light["global_shadows"]) is bool and light["lights"] and is_sha(light["material_state_sha256"]),
         "actual scene lighting/material fingerprint absent")
    for v in light["lights"].values():
        need(matrix(v["world_matrix"]) and finite(v["energy"]) and vector(v["color"],3),
             "actual evaluated light values absent")
    phys=row["physical_state"]
    need(type(phys["unintended_collision_count"]) is int and phys["unintended_collision_count"]>=0 and
         phys["source_intentional_contact_exceptions"] is not None and
         isinstance(phys["actual_contact_witness"],dict),
         "actual physical/source intentional contact witness absent")
    return digest(row)


def stamp_check(m,p,sh,obs,root):
    s=p["scope"]
    need(m["schema"]==SCHEMA and m["provider"]=="GitHub Actions standard hosted" and
         m["status"]=="ACTUAL_SHARD_TECHNICAL_ONLY" and m["plan_sha256"]==digest(p) and
         m["shard"]==sh and m["no_private_source_native_rig_artifact"] is True and
         m["formal_source_qa_pass"] is False and m["no_cloud_pixels"] is True
         and m["source_media_accessed"] is False,"wrong provider/plan/technical scope")
    need(all(m[k]==s[k] for k in PIN_FIELDS),"shard immutable input/runtime/rig/Misc/static pin differs")
    runtime=m["runtime"]
    need(set(runtime)==RUNTIME_FIELDS and digest(runtime)==s["runtime_sha256"] and
         runtime["pixel_format"]=="rgb24" and runtime["threads"] in (1,2) and
         is_sha(runtime["cpu_model_and_flags_sha256"]),
         "actual runtime fingerprint differs")
    need(is_sha(m["fresh_native_sha256"]) and m["clean_reopen_actual"] is True and
         m["same_native_binary_claim"] is False and m["fresh_native_sha256"] not in s["prior_cloud_native_sha256"],
         "fresh distinct native lineage evidence missing or prior cloud native reused")
    need(obs["method"]=="independent actual authorized GitHub connector read" and
         obs["status"]=="completed" and obs["conclusion"]=="success" and
         obs["all_required_actual_steps_verified"] is True and
         obs["actual_pinned_input_runtime_native_receipt_reviewed"] is True and
         str(m["run_id"])==str(obs["run_id"]) and str(m["run_attempt"])==str(obs["run_attempt"]) and
         m["head_sha"]==obs["head_sha"] and is_sha(m["head_sha"],40) and
         m["job_name"]==obs["job_name"]==sh["job_name"] and m["artifact_name"]==obs["artifact_name"]==sh["artifact_name"] and
         type(obs["job_id"]) is int and obs["job_id"]>0 and type(obs["artifact_id"]) is int and obs["artifact_id"]>0,
         
         "missing independent actual hosted run/job/artifact observation")
    # Artifact numeric ID does not exist before upload; obtain that ID from the
    # independent connector and bind it to actual job upload log name, bytes and digest.
    need("artifact_id" not in m and "job_id" not in m,"do not fabricate pre-upload numeric job/artifact IDs")
    need(utc(obs["run_created_utc"])<=utc(obs["observed_utc"])<=datetime.now(timezone.utc),
         "actual observation chronology invalid")
    workflow=file_ref(root,obs["actual_workflow_file"])
    need(sha(workflow)==s["workflow_sha256"],"actual pinned workflow file differs")
    log=file_ref(root,obs["actual_job_log"]).read_text(encoding="utf-8")
    steps={x["name"]:x for x in obs["actual_job_steps"]}
    need(all(k in steps and steps[k]["status"]=="completed" and steps[k]["conclusion"]=="success"
             for k in s["required_job_steps"]) and all(x in log for x in s["required_log_markers"]),
          "actual pinned job step/log marker proof missing")
    aid=obs["artifact_id"];an=obs["artifact_name"];nbytes=obs["artifact_bytes"];zhash=obs["artifact_sha256"]
    need(f"SHA256 digest of uploaded artifact zip is {zhash}" in log and
         f"Artifact {an} has been successfully uploaded! Final size is {nbytes} bytes. Artifact ID is {aid}" in log,
         "actual independently fetched upload log does not bind exact artifact name/ID/server bytes/digest to this job")
    # Offline records cannot authenticate operator or source visuals; outside real
    # connector review is mandatory and this output never certifies identities.


def extract_shard(packet,root,temp,p,sh,approved=None):
    ref=packet["archive"];obs=json.loads(file_ref(root,packet["live_observation_receipt"]).read_text());zpath=file_ref(root,ref)
    need(obs["artifact_sha256"]==ref["sha256"] and obs["artifact_bytes"]==zpath.stat().st_size,
         "server artifact digest/size readback differs")
    names={"manifest.json","native-proof.json","render-lossless.mp4"}|{f"anchor-{n:07d}.png" for n in sh["extra_anchor_ordinals"]}
    out=temp/str(sh["id"]);out.mkdir()
    with zipfile.ZipFile(zpath) as z:
        info=z.infolist();need(len(info)==len(names) and {x.filename for x in info}==names,"strict generated-only shard artifact allowlist mismatch")
        need(sum(i.file_size for i in info)+128*1024**2<shutil.disk_usage(temp).free,"insufficient private scratch extraction headroom")
        for i in info:
            need(i.filename==Path(i.filename).name and not i.is_dir() and not stat.S_ISLNK(i.external_attr>>16)
                 and 0<i.file_size<=1024**3,"unsafe shard archive")
            with z.open(i) as f,(out/i.filename).open("xb") as dst:shutil.copyfileobj(f,dst)
    m=json.loads((out/"manifest.json").read_text());stamp_check(m,p,sh,obs,root)
    n=json.loads((out/"native-proof.json").read_text());need(sha(out/"native-proof.json")==m["native_proof_sha256"] and
         n["fresh_native_sha256"]==m["fresh_native_sha256"]==n["actual_clean_reopened_native_sha256"] and n["clean_reopen_actual"] is True
         and n["actual_required_resources_packed_resolved"] is True and is_sha(n["actual_dependency_audit_sha256"]) and
         all(n[k]==p["scope"][k] for k in ("original_rig_sha256","original_misc_sha256","static_world_sha256","adapter_sha256","world_exporter_sha256")),
         "actual same-shard native proof mismatch")
    video=out/"render-lossless.mp4";need(sha(video)==m["lossless_sha256"],"shard lossless file hash differs")
    lo,hi=sh["render"];ords=list(range(lo,hi+1));extra=sh["extra_anchor_ordinals"]
    s=p["scope"];q=probe(video);expected=[(pts_at(p,i)-pts_at(p,lo))*Fraction(s["source_time_base"]) for i in ords]
    need(q["silent"] and q["size"]==(s["width"],s["height"]) and q["elapsed"]==expected,
         "shard media clock/size/audio mismatch")
    rgb=pixel_hashes(video);frames=m["frames"];world=n["rows"]
    need(n["actual_evaluated_world_row_count"]==len(ords)+len(extra) and len(rgb)==len(ords) and [x["ordinal"] for x in frames]==ords+extra and
         [x["ordinal"] for x in world]==ords+extra,"shard actual frame/anchor coverage differs")
    verified={}
    for i,(row,w) in enumerate(zip(frames,world)):
        ordinal=row["ordinal"]
        need(row["source_pts"]==w["source_pts"]==pts_at(p,ordinal) and
             row["fresh_native_sha256"]==w["fresh_native_sha256"]==m["fresh_native_sha256"],
             "actual frame lineage/PTS differs")
        wd=expected_world(w["evaluated_world"],s)
        need(row["world_sha256"]==wd==w["world_sha256"],"actual world row digest mismatch")
        if ordinal in extra:
            png=out/f"anchor-{ordinal:07d}.png"
            need(sha(png)==row["png_sha256"],"actual generated anchor PNG bytes mismatch")
            with Image.open(png) as im:
                need(im.format=="PNG" and im.mode=="RGB" and im.size==q["size"],"generated anchor shape differs")
                rd=hashlib.sha256(im.tobytes()).hexdigest()
        else:rd=rgb[i]
        need(rd==row["rgb_sha256"],"actual decoded RGB differs from shard witness")
        verified[ordinal]=(rd,wd)
    if is_r5d_scope(s):
        need(approved is not None,"exact independent approved numeric anchors required")
        r5d_downloaded_native(n,s,approved)
    return {"video":video,"manifest":m,"observation":obs,"frames":verified,"shard":sh}


def verify_stitch(p,pack,root,temp,output):
    expect_plan(p);s=p["scope"]
    need(pack["plan_sha256"]==digest(p) and
         [x["shard_id"] for x in pack["shards"]]==[sh["id"] for sh in p["shards"]],
         "missing, duplicate or unexpected shard packet")
    need(not output.exists() and output.suffix==".mp4","fresh lossless MP4 output required")
    auth=file_ref(root,pack["actual_scope_authorization"])
    need(sha(auth)==s["authorization_basis_sha256"],"exact independently approved new matrix scope required")
    auth=json.loads(auth.read_text())
    need(auth["role"]=="root" and auth["actual_matrix_scope_authorized"] is True and
         all(auth[k]==s[k] for k in ("source_sha256","recipe_sha256","first","last","workflow_sha256","adapter_sha256","matrix_policy_sha256","runtime_recipe_sha256")),
         "remote matrix scope/recipe authorization not actual exact current")
    approved=None
    if is_r5d_scope(s):
        r5d_auth_check(auth,s,p)
        approved=r5d_approved_input(pack,root,s)
    for item in pack["shards"]:
        observation=json.loads(file_ref(root,item["live_observation_receipt"]).read_text())
        need(utc(auth["authorized_utc"])<=utc(observation["run_created_utc"]),"matrix authorization must predate run")
    remaining=(s["last"]-s["first"]+1)*s["width"]*s["height"]*3+128*1024**2
    need(remaining<shutil.disk_usage(output.parent).free,"insufficient private stitch output headroom")
    v=[extract_shard(x,root,temp,p,sh,approved) for x,sh in zip(pack["shards"],p["shards"])]
    jobs=[x["observation"]["job_id"] for x in v];arts=[x["observation"]["artifact_id"] for x in v]
    need(len(set(jobs))==len(jobs) and len(set(arts))==len(arts) and
         len({(x["manifest"]["run_id"],x["manifest"]["run_attempt"],x["manifest"]["head_sha"]) for x in v})==1,
         "must be distinct jobs/artifacts of one exact current matrix run/commit; no cloud or rerun mixing")
    observed={}
    for x in v:
        for n,h in x["frames"].items():
            need(n not in observed or observed[n]==h,"overlapping actual decoded RGB/world mismatch; single-runner fallback")
            observed[n]=h
    for a,b in zip(v,v[1:]):
        common=set(a["frames"])&set(b["frames"])
        lo=max(a["shard"]["render"][0],b["shard"]["render"][0]);hi=min(a["shard"]["render"][1],b["shard"]["render"][1])
        need(hi-lo+1>=p["halo"] and set(range(lo,hi+1))<=common,"missing adjacent overlap witness")
    need(all(all(n in x["frames"] for n in p["common_anchors"]) for x in v),"missing shared anchors")
    merged_world_sha=r5d_merged_world_check(p,observed) if is_r5d_scope(s) else None
    expected=[observed[n][0] for n in range(s["first"],s["last"]+1)]
    # Stitch only each disjoint core from decoded verified lossless RGB; exclude
    # overlap/extra anchors. No input source, no cloud pixels, no interpolation.
    tmp=output.with_name(output.stem+".pending.mp4");need(not tmp.exists(),"pending output exists")
    fps=Fraction(s["fps"]);tb=Fraction(s["source_time_base"])
    cmd=["ffmpeg","-v","error","-n","-f","rawvideo","-pix_fmt","rgb24","-s",f'{s["width"]}x{s["height"]}',
         "-framerate",str(fps),"-i","-","-an","-c:v","libx264rgb","-crf","0","-pix_fmt","rgb24","-threads","2",
         "-video_track_timescale",str(tb.denominator),str(tmp)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        for x in v:
            lo,hi=x["shard"]["render"];cl,ch=x["shard"]["core"]
            stream=stream_rgb(x["video"],(s["width"],s["height"]))
            try:
                for n,data in enumerate(stream,lo):
                    if cl<=n<=ch:
                        need(hashlib.sha256(data).hexdigest()==expected[n-s["first"]],"decode changed during stitch")
                        proc.stdin.write(data)
            finally:stream.close()
        proc.stdin.close();err=proc.stderr.read();need(proc.wait(timeout=300)==0,"lossless stitch encode failed")
        q=probe(tmp);elapsed=[(pts_at(p,n)-pts_at(p,s["first"]))*tb for n in range(s["first"],s["last"]+1)]
        need(q["silent"] and q["size"]==(s["width"],s["height"]) and q["elapsed"]==elapsed and pixel_hashes(tmp)==expected,
             "stitched decoded RGB/PTS not exact core concatenation")
        # Atomic create, never replace another output or stale attempt.
        os.link(tmp,output);tmp.unlink()
    finally:
        if not proc.stdin.closed:proc.stdin.close()
        if proc.poll() is None:proc.kill();proc.wait()
        proc.stderr.close()
        if tmp.exists():tmp.unlink() # only fresh incomplete derived temporary created above
    return {"status":"MATRIX_MEDIA_STRUCTURE_READY_NOT_SOURCE_QA_OR_FORMAL_APPROVAL",
            "plan_sha256":digest(p),"actual_master_sha256":sha(output),"frame_count":len(expected),
            "actual_core_provenance":[{"shard_id":x["shard"]["id"],"core":x["shard"]["core"],
              "job_id":x["observation"]["job_id"],"artifact_id":x["observation"]["artifact_id"],
              "actual_fresh_native_sha256":x["manifest"]["fresh_native_sha256"]} for x in v],
            "actual_decoded_core_rgb_sha256":expected,"actual_pts":[pts_at(p,n) for n in range(s["first"],s["last"]+1)],
            **({"actual_merged_full_normalized_world_sha256":merged_world_sha,"official_cloud_release_receipt_sha256":R5D_OFFICIAL["official_cloud_release_receipt_sha256"],"approved_cloud_scene_basis_sha256":R5D_OFFICIAL["approved_cloud_scene_basis_sha256"]} if merged_world_sha else {}),
            "same_native_binary_claim":False,"actual_source_visual_qa_pending":True,
            "trust_boundary":"Independent real connector logs/artifact observations and actual private whole-scene QA required; this offline helper cannot authenticate identities or art."}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("mode",choices=["plan","verify-stitch"])
    ap.add_argument("--scope",type=Path);ap.add_argument("--shards",type=int,default=2);ap.add_argument("--halo",type=int,default=3)
    ap.add_argument("--anchor",type=int,action="append",default=[]);ap.add_argument("--plan",type=Path);ap.add_argument("--packet",type=Path)
    ap.add_argument("--root",type=Path);ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--deadline-seconds",type=int,default=600)
    a=ap.parse_args()
    try:
        need(not a.output.exists(),"fresh output required")
        if a.mode=="plan":
            result=plan(json.loads(a.scope.read_text()),a.shards,a.halo,sorted(a.anchor))
            with a.output.open("x") as f:json.dump(result,f,indent=2);f.write("\n")
        else:
            p=json.loads(a.plan.read_text());pack=json.loads(a.packet.read_text())
            receipt=a.output.with_suffix(".matrix-proof.json")
            need(not receipt.exists(),"fresh proof receipt required")
            need(1<=a.deadline_seconds<=3600,"bounded local verification deadline required")
            def expired(_s,_f):raise Blocked("local verification deadline expired; no candidate")
            old=signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,a.deadline_seconds)
            try:
                with tempfile.TemporaryDirectory(prefix="jax-matrix-verify-") as d:
                    result=verify_stitch(p,pack,a.root.resolve(),Path(d),a.output)
            finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)
            with receipt.open("x") as f:json.dump(result,f,indent=2);f.write("\n")
        print(json.dumps({k:v for k,v in result.items() if k not in ("actual_decoded_core_rgb_sha256","actual_pts")},indent=2));return 0
    except (Blocked,KeyError,TypeError,ValueError,OSError,AttributeError,zipfile.BadZipFile,subprocess.SubprocessError) as exc:
        print("BLOCKED:",str(exc),file=__import__('sys').stderr);return 2


if __name__=="__main__":
    raise SystemExit(main())

"""Strict received artifacts from the specific authorized one-run SUPERHERO R5d.
No source fetch, old frame reuse, dispatch, or visual PASS authority.
The actual native normalized-row and anchor checks preserve the independently
reviewed mathematical helper used in the current hosted verifier.
"""
import hashlib,json,math
from fractions import Fraction
from check_remote_native import (need,digest,sha,file_ref,is_sha,SH_R5D_SOURCE,SH_R5D_HEAD,SH_R5D_CLOUD,SH_R5D_NATIVE,
 SH_R5D_AUTH_SHA,SH_R5D_WORKFLOW_SHA,SH_R5D_MANIFEST_SHA,SH_R5D_FULL_WORLD,SH_R5D_FILES,
 SH_R5D_PREFIX,SH_R5D_INPUTS,SH_R5D_INPUT_MANIFEST,SH_R5D_ACTORS)
from scene_matrix_recipe import expected_world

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

def check_uniform_actual(packet,root,a,r,m,raw):
    n=json.loads(a["normalized_world"].read_text())
    pins={v["repo_path"]:v["local"] for v in packet["remote"]["pinned_files"]}
    policy=json.loads(file_ref(root,pins[SH_R5D_PREFIX+"/SH-R5d-uniform-policy.json"]).read_text())
    approved_file=file_ref(root,pins[SH_R5D_PREFIX+"/matrix-approved-cloud-numeric-anchors.json"])
    need(sha(approved_file)==R5D_OFFICIAL["approved_cloud_numeric_anchor_manifest_sha256"],"wrong current uniform numeric anchor file")
    approved={q["ordinal"]:q for q in json.loads(approved_file.read_text())["anchors"]}
    need({str(k):digest(v) for k,v in approved.items()}==R5D_ANCHOR_SHA,"wrong approved numeric anchor subhashes")
    need(r["status"]=="ACTUAL_GITHUB_SINGLE_UNIFORM_R5D_FULL102_CANDIDATE_SOURCE_QA_PENDING"
         and r["actual_github"]["GITHUB_RUN_ID"]=="52882666957" and r["actual_github"]["GITHUB_SHA"]==SH_R5D_HEAD
         and r["actual_github"]["GITHUB_RUN_ATTEMPT"]=="1"
         and r["actual_authorization_basis_sha256"]==SH_R5D_AUTH_SHA
         and r["actual_workflow_sha256"]==SH_R5D_WORKFLOW_SHA and r["actual_recipe_manifest_sha256"]==SH_R5D_MANIFEST_SHA
         and r["actual_adapter_sha256"]==SH_R5D_FILES["scripts/github_runner_scene001_R5d_uniform_full.py"]
         and r["actual_uniform_policy_sha256"]==SH_R5D_FILES["SH-R5d-uniform-policy.json"]
         and r["actual_runtime_recipe_sha256"]==SH_R5D_FILES["SH-R5d-matrix-runtime-setup.txt"],
         "uniform SUPERHERO actual authorization/workflow/recipe receipt differs")
    need(r["fresh_native_sha256"]==SH_R5D_NATIVE not in policy["prior_cloud_native_sha256"]+policy["prior_hosted_native_sha256"]
         and r["historical_cloud_candidate_native_sha256"]==SH_R5D_CLOUD
         and r["same_native_binary_claim"] is False and r["mixed_cloud_pixels"] is False
         and r["mixed_prior_matrix_pixels"] is False and r["one_fresh_native_all102"] is True
         and r["source_media_accessed"] is False and r["whole_scene_source_qa_pass"] is False
         and r["no_raw_source_or_native_artifact"] is True
         and r["historical_matrix_run_not_stitched"]==52875389891 and r["historical_material_diagnostic_run"]==52879417544,
         "wrong uniform SUPERHERO fresh native/no historical stitch proof")
    need(r["all16_original_rig_fingerprint_equal"] is True and r["actual_current_required_misc_clean_reopen"] is True
         and n["clean_reopen_actual"] is True and n["actual_required_resources_packed_resolved"] is True
         and n["fresh_native_sha256"]==n["actual_clean_reopened_native_sha256"]==raw["actual_native_sha256"]==m["actual_native_sha256"]==SH_R5D_NATIVE,
         "uniform original rig/Misc clean reopen and current native identity missing")
    need(r["actual_input_manifest_sha256"]==digest(n["actual_input_manifest"])==SH_R5D_INPUT_MANIFEST
         and r["actual_runtime_sha256"]==digest(r["runtime"])
         and r["runtime"]["dependency_manifest_sha256"]==digest(n["actual_dependency_manifest"])
         and n["actual_input_manifest"]["public_upstream_commit"]=="80a4d152e7f34c38513b5b0d8279552b41dc468f"
         and n["actual_input_manifest"]["raw_cash_sha256"]==r["cash_raw_sha256"]==SH_R5D_INPUTS[("cash_raw_sha256",)]
         and n["actual_input_manifest"]["converted_cash_sha256"]==r["cash_compatible_sha256"]==SH_R5D_INPUTS[("cash_compatible_sha256",)],
         "uniform actual pinned input/runtime/CC0 proof differs")
    for k,f in (("actual_world_track","world"),("actual_normalized_native_world_track","normalized_world"),("framehash_manifest","frame_manifest")):
        need(r[k]["file"]==a[f].name and r[k]["sha256"]==sha(a[f]),"uniform actual received data file differs")
    need([x["ordinal"] for x in m["rows"]]==[x["ordinal"] for x in n["rows"]]==[x["ordinal"] for x in raw["rows"]]==list(range(102)),
         "uniform actual every ordinal required")
    need([i for b in r["actual_native_batch_receipts"] for i in b["ordinals"]]==list(range(102))
         and all(b["actual_fresh_native_sha256"]==SH_R5D_NATIVE and len(b["ordinals"])<=16 for b in r["actual_native_batch_receipts"]),
         "uniform exact one native/bounded chunk lineage differs")
    for f,(q,s,w) in enumerate(zip(m["rows"],n["rows"],raw["rows"])):
        ev=s["evaluated_world"];wd=expected_world(ev,{"actor_ids":SH_R5D_ACTORS})
        need(q["source_pts"]==s["source_pts"]==w["pts"]==f*512
             and q["actual_native_sha256"]==s["fresh_native_sha256"]==w["scene_native_sha256"]==SH_R5D_NATIVE
             and q["native_raw_png_sha256"]==w["native_raw_frame_sha256"]
             and q["actual_normalized_world_sha256"]==s["world_sha256"]==wd
             and q["native_world_json_sha256"]==hashlib.sha256(json.dumps(w,indent=2).encode()).hexdigest(),
             "uniform per-frame actual raw/normalized world/clock/native binding differs")
        need(w["camera_matrix"]==ev["camera"]["world_matrix"] and w["camera_lens"]==ev["camera"]["lens_mm"]
             and w["cash"]["world_matrix"]==ev["props"]["cash"]["world_matrix"] and w["global_shadows"]==ev["lighting"]["global_shadows"],
             "uniform raw/normalized evaluated camera/actual prop/light differs")
        for actor in SH_R5D_ACTORS:
            a0=w["actor_samples"][actor];b0=ev["actors"][actor]
            need(a0["root_world_matrix"]==b0["root_world_matrix"] and a0["misc"]==f"{actor} Misc {b0['misc_id']}"
                 and a0["rig_equivalent"]==b0["native_rig_verified"] is True
                 and all(a0[side+"_hand"]["distal_endpoint_world_xyz"]==b0[side+"_hand"]["distal_endpoint_world_xyz"]
                         and a0[side+"_foot"]["evaluated_sole_xyz"]==b0[side+"_foot"]["evaluated_sole_xyz"]
                         for side in ("left","right")),"uniform raw/normalized rig/Misc/distal world binding differs")
    full=digest([{"ordinal":x["ordinal"],"source_pts":x["source_pts"],"world_sha256":x["world_sha256"]} for x in n["rows"]])
    need(full==n["actual_full_native_clean_reopen_world_digest"]==m["actual_full_normalized_current_world_sha256"]==r["actual_full_native_clean_reopen_world_digest"]==SH_R5D_FULL_WORLD,
         "uniform actual all102 recomputed world digest differs")
    r5d_downloaded_native(n,{"actual_full_normalized_current_world_sha256":full},approved)
    need([v["ordinal"] for v in r["actual_approved_current_source_numeric_anchor_checks"]]==[77,90,93]
         and r["actual_approved_current_source_numeric_anchor_checks"]==n["actual_approved_current_source_numeric_anchor_checks"],
         "uniform approved current anchor receipt differs")

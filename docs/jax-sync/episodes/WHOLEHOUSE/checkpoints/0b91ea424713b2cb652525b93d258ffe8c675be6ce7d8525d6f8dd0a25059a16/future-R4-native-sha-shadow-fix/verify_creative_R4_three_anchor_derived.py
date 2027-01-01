"""Strict actual generated-only Creative R4 technical probe or clearly unverified quarantine.
No audio, source, native, source-aware/creative/cold/scene PASS, or new dispatch.
"""
import argparse,hashlib,json,math,os,pathlib,re,shutil
from datetime import datetime,timezone
from prepare_F7_quarantined_derived import safe_json,check_allowed_directory
from safe_generated_png_package import decoded_rgb,sha
ORD=[265,308,380]
ANCHORS=[0,20,52,93,135,160,173,185,216,247,265,279,308,339,340,364,380,395,413,440,447,452]
NATIVE="608b52b5f82250800c89b9d0e22a9aec073f3f96dbb2922e997278c91d629067"
NUMERIC="c389880b03e7f62ca9aa5fd6fc4d667a8f6866b0b72487cd39e793f4be380661"
CONTACT="c31477f69174d54ac0c3cee480e80228e675b43f095fead217425f267fcba457"
T1="eb7c24370ce515cdbc007c2974a479071d19be7bac2f712e6b82f9f0234e1ee9"
PNGS={f"Agent4-WHOLEHOUSE-Creative-R4-technical-f{n:04}.png" for n in ORD}
BASE="actual-f7-scaffold-native-build-proof.json"
BUILD="actual-current-R4-hosted-transient-native-probe-build.json"
RENDER="actual-creative-R4-hosted-three-anchor-probe.json"
PACKAGE="actual-R4-probe-generated-package-receipt.json"
NAMES=PNGS|{BASE,BUILD,RENDER,PACKAGE}
def need(ok,msg):
    if not ok:raise ValueError("R4 TECHNICAL PROBE BLOCKED: "+msg)
def yes(v):return v is True
def hex64(v):return isinstance(v,str) and bool(re.fullmatch("[0-9a-f]{64}",v))
def close(a,b,limit):
    return type(a) in (int,float) and type(b) in (int,float) and math.isfinite(a) and math.isfinite(b) and abs(a-b)<=limit
def envelope(d,docs,base_docs,workflow,auth_path):
    check_allowed_directory(d,NAMES);m=safe_json(d/PACKAGE);r=safe_json(d/RENDER);b=safe_json(d/BUILD);f=safe_json(d/BASE);a=safe_json(auth_path)
    gh=m["actual_github"];need(os.environ.get("GITHUB_ACTIONS")=="true" and gh==b["actual_github"]==r["actual_github"]==f["actual_github"],"actual GitHub producer identity missing")
    for k in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_SHA","GITHUB_WORKFLOW"):need(gh[k]==os.environ[k],"actual current run/attempt/head/workflow differs")
    need(re.fullmatch("[0-9a-f]{40}",gh["GITHUB_SHA"]) and gh["GITHUB_RUN_ID"].isdigit() and gh["GITHUB_RUN_ATTEMPT"].isdigit(),"invalid actual live run")
    need(a["status"]=="ROOT_AUTHORIZED_ONE_WHOLEHOUSE_CREATIVE_R4_THREE_ANCHOR_TECHNICAL_PROBE" and a["actual_ordinals"]==ORD and a["standard_runner_count"]==1 and yes(a["no_full_render_or_formal_scene_pass"]),"wrong exact technical scope")
    need(m["actual_public_auth_pin_sha256"]==sha(auth_path) and m["actual_authorized_workflow_sha256"]==a["workflow_sha256"]==sha(workflow) and m["actual_creative_inventory_sha256"]==a["creative_inventory_sha256"]==sha(docs/"inventory.json") and m["actual_base_F7_inventory_sha256"]==a["base_F7_inventory_sha256"]==sha(base_docs/"inventory.json"),"actual pre-run scope/inventory/workflow differs")
    need(m["actual_current_creative_numeric_sha256"]==r["actual_current_public_numeric_sha256"]==b["actual_current_public_numeric_sha256"]==a["actual_current_creative_numeric_sha256"]==NUMERIC and m["actual_anchor_expected_contact_sha256"]==r["actual_anchor_expected_contact_sha256"]==a["creative_anchor_witness_sha256"]==CONTACT,"current numeric and exact contact expectation differ")
    need(b==r["actual_new_transient_clean_native_build"],"embedded actual clean proof differs")
    native_sha=m["actual_current_hosted_native_sha256"];base=m["actual_fresh_public_F7_scaffold_sha256"]
    need(hex64(native_sha) and hex64(base) and native_sha not in (base,NATIVE) and base!=NATIVE and native_sha==b["actual_current_hosted_fresh_native_sha256"]==r["actual_current_hosted_native_sha256"] and base==b["exact_public_base_raw_native_sha256"]==f["actual_new_transient_native_sha256"]==f["actual_clean_reopened_native_sha256"],"actual different fresh base/creative native proof differs")
    need(m["actual_current_cloud_native_sha256"]==b["actual_current_cloud_native_sha256"]==r["actual_current_cloud_native_sha256"]==a["actual_current_cloud_native_sha256"]==NATIVE and b["actual_same_native_binary_claim"] is False and r["actual_same_binary_claim"] is False,"current cloud and actual hosted distinct")
    need(yes(m["no_native_source_or_audio_artifact"]) and yes(m["no_old_F7_pixels"]) and m["actual_source_cold_and_scene_PASS"] is False and yes(r["actual_no_caption_or_audio"]) and yes(f["no_native_or_source_artifact"]) and f["formal_scene_pass"] is False and yes(f["whole_scene_technical_only"]),"technical-only status not exact")
    need(set(m["actual_output_sha256"])==NAMES-{PACKAGE} and all(sha(d/k)==v and hex64(v) for k,v in m["actual_output_sha256"].items()),"generated artifact receipt SHA differs")
    rows=m["actual_frames"];original=r["rows"]
    need([q["ordinal"] for q in rows]==[q["ordinal"] for q in original]==ORD,"incorrect technical frame set")
    for n,q,v in zip(ORD,rows,original):
        name=f"Agent4-WHOLEHOUSE-Creative-R4-technical-f{n:04}.png";p=d/name
        need(q["actual_image_name"]==v["actual_image_name"]==name and q["pts"]==v["pts"]==n*1000 and q["time_base"]=="1/60000" and v["actual_current_hosted_native_sha256"]==m["actual_current_hosted_native_sha256"],"actual current ordinal/PTS/native/filename differs")
        need(q["actual_transient_raw_sha256"]==v["actual_raw_png_sha256"] and hex64(q["actual_transient_raw_sha256"]) and yes(q["raw_original_file_not_artifact"]) and yes(q["actual_raw_vs_packaged_RGB_identical"]),"actual transient renderer raw-hash binding missing")
        rgb=hashlib.sha256(decoded_rgb(p,360,640,True)).hexdigest()
        need(sha(p)==q["actual_metadata_free_packaged_png_sha256"] and p.stat().st_size==q["actual_packaged_bytes"] and rgb==q["actual_packaged_decoded_RGB_sha256"]==q["actual_raw_decoded_RGB_sha256"],"metadata-free packaged PNG hash/decoded RGB differs from actual raw")
    need(hex64(native_sha) and native_sha==m["actual_current_hosted_native_sha256"],"actual current native identity not a SHA256")
    return m,r,b,f,native_sha
def physics(docs,base_docs,b,f,r):
    need(f["actual_original_T1_object_count"]==5751 and f["actual_original_T1_fingerprint"]==b["actual_T1_original5751_fingerprint"]==T1 and yes(f["actual_original_source_rig_Misc_fingerprints_match"]) and yes(f["actual_clean_native_reopen_before_render"]),"actual approved public F7 original native/T1 missing")
    need(f["numeric_sha256"]=="2d62633b3c955588b2df5bf1a607df68489671de5040b0922a899ab07e3ff888" and f["telemetry_sha256"]=="76b9b562b7fbb715594f4f91e5fc856950f74be853123b8d6b3f787088b2199e","wrong actual prior F7 numeric/telemetry")
    need(f["public_input_identity"]["original_T1"]=="67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19" and f["public_input_identity"]["original_facepanel"]=="4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f" and len(f["public_input_identity"])==9,"original input identities missing")
    e=json.loads((base_docs/"numeric-reconstruction/original-Misc-decoded-pixel-hashes.json").read_text())["actual_required_original_Misc"]
    need(len(e)==7 and set(e)==set(f["actual_clean_reopened_Misc"]) and yes(b["actual_original_Misc_all7_verified"]),"original packed source faces incomplete")
    for k,v in e.items():
        q=f["actual_clean_reopened_Misc"][k];need(q["actual_decoded_float32_RGBA_sha256"]==v["actual_approved_original_decoded_float32_RGBA_sha256"] and yes(q["fake_user"]) and q["packed_size"]==v["actual_approved_original_packed_size"]==1779024,"exact original Misc changed")
    rig=b["actual_native_original_rig_before_R4_replay"];need(rig==b["actual_native_original_rig_clean_after_R4_replay"] and rig["actual_original_Dad_bone_count"]==9 and rig["actual_original_native_checked_item_count"]==48 and hex64(rig["actual_original_native_rest_topology_and_pivot_digest"]) and yes(rig["actual_native_original_rig_metadata_matches_verified_public_baseline"]),"actual original donor body rig/pivots/rest not preserved after R4 clean reopen")
    w=b["actual_current_anchor_matrices_before_after_clean_reopen"]
    need([q["ordinal"] for q in w]==ANCHORS and all(q["actual_matrices"]==44 and type(q["actual_world_matrix_max_abs_error"]) in (int,float) and 0<=q["actual_world_matrix_max_abs_error"]<.00008 for q in w),"actual current 22x44 clean world matrix anchor mismatch")
    need(r["actual_render_dimensions"]==[360,640] and r["actual_spp"]==8 and r["actual_render_engine"]=="BLENDER_EEVEE_NEXT" and r["actual_frame_time_base"]=="1/60000","current actual render configuration differs")
    ep=docs/"creative-numeric/public-current-R4-three-anchor-native-contact-witness.json";need(sha(ep)==CONTACT,"current contact witness SHA mismatch");E=json.loads(ep.read_text())
    need(E["actual_current_cloud_native_sha256"]==NATIVE and [v["ordinal"] for v in E["frames"]]==ORD,"exact current actual contact scope mismatch")
    for expected,actual in zip(E["frames"],r["rows"]):
        need(actual["ordinal"]==expected["ordinal"] and actual["actual_active_Misc"]==expected["actual_expected_Misc"],"actual current active Misc or ordinal differs")
        need(type(actual["actual_render_seconds"]) in (int,float) and math.isfinite(actual["actual_render_seconds"]) and actual["actual_render_seconds"]>0,"missing actual renderer duration")
        need(set(actual["actual_both_palms"])==set(expected["actual_expected_both_palms"])=={"Left","Right"},"actual both palms proof missing")
        for k,w in expected["actual_expected_both_palms"].items():
            z=actual["actual_both_palms"][k];need(yes(z["actual_current_foundation_ray_hit"]) and yes(w["actual_native_foundation_ray_hit"]) and -.018<z["actual_current_gap_m"]<.008 and close(z["actual_current_gap_m"],w["actual_signed_gap_m"],.0001),"actual foundation palm signed gap or ray differs")
        ef=expected["actual_expected_named_feet"];af=actual["actual_current_real_feet"];need(set(ef)==set(af),"actual named actor sole set differs")
        for role,feet in ef.items():
            need(set(feet)==set(af[role]),"actual actor side set differs")
            for side,ex in feet.items():
                q=af[role][side];need(q["actual_named_reference_surface"]==ex["actual_ground_surface"] and q["actual_phase"]==ex["phase"] and close(q["actual_direct_lowest_gap_m"],ex["actual_direct_lowest_true_gap_m"],.0001),"actual named support gap/phase differs")
                need(type(q["actual_world_lowest_vertex_id"]) is int and q["actual_world_lowest_vertex_id"]>=0 and len(q["actual_world_patch"])==len(ex["actual_persistent_patch_world"])==3 and all(close(a,c,.00008) for a,c in zip(q["actual_world_patch"],ex["actual_persistent_patch_world"])),"actual named foot vertex/patch differs")
                if ex["phase"]=="PLANTED":need(close(q["actual_plant_reference_drift_m"],ex["actual_named_or_patch_anchor_drift_m"],.0001) and q["actual_plant_reference_drift_m"]<=.001 and abs(q["actual_direct_lowest_gap_m"])<=.002,"actual planted drift/gap differs")
                else:need(q["actual_plant_reference_drift_m"] is None,"source nonplant recorded as plant")
        es=expected.get("actual_expected_seated_support",{});ast=actual.get("actual_current_seated_support",{});need(set(es)==set(ast),"actual named seated support set differs")
        for role,w in es.items():need(ast[role]["actual_seat_surface"]==w[1] and 0<=ast[role]["actual_contact_gap_m"]<.043 and close(ast[role]["actual_contact_gap_m"],w[0],.0001),"actual seated support gap differs")
        if "actual_expected_pan" in expected:
            x=expected["actual_expected_pan"];v=actual["actual_current_pan_contact"]
            need(type(v["actual_native_handle_overlap_triangle_count"]) is int and v["actual_native_handle_overlap_triangle_count"]>=24 and 0<=v["actual_native_dense_handle_gap_m"]<.002 and close(v["actual_native_dense_handle_gap_m"],x["expected_dense_gap_m"],.0001) and yes(v["actual_no_nonowner_pan_body_collision"]) and yes(v["actual_stove_support_ray_hit"]) and close(v["actual_stove_gap_m"],x["expected_stove_gap_m"],.0001),"actual current intended pan grip/nonowner/stove contact differs")
        else:need("actual_current_pan_contact" not in actual,"unexpected pan evidence")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--docs",type=pathlib.Path,required=True);p.add_argument("--base-docs",type=pathlib.Path,required=True);p.add_argument("--output",type=pathlib.Path,required=True);p.add_argument("--workflow",type=pathlib.Path,required=True);p.add_argument("--auth",type=pathlib.Path,required=True);p.add_argument("--mode",choices=("independent","quarantine"),required=True);p.add_argument("--quarantine",type=pathlib.Path);p.add_argument("--failed-verifier-outcome");a=p.parse_args()
    m,r,b,f,n=envelope(a.output,a.docs,a.base_docs,a.workflow,a.auth)
    ident={"actual_github":m["actual_github"],"actual_current_hosted_native_sha256":n,"actual_current_cloud_native_sha256":NATIVE,"actual_fresh_public_F7_scaffold_sha256":m["actual_fresh_public_F7_scaffold_sha256"],"actual_creative_inventory_sha256":m["actual_creative_inventory_sha256"],"actual_base_F7_inventory_sha256":m["actual_base_F7_inventory_sha256"],"actual_workflow_sha256":m["actual_authorized_workflow_sha256"],"actual_public_auth_pin_sha256":m["actual_public_auth_pin_sha256"],"actual_current_numeric_sha256":NUMERIC,"actual_expected_contact_sha256":CONTACT,"actual_verified_output_sha256":{name:sha(a.output/name) for name in sorted(NAMES)},"actual_ordinals":ORD,"actual_no_raw_source_native_audio_artifact":True,"actual_source_cold_or_scene_PASS":False}
    if a.mode=="independent":
        physics(a.docs,a.base_docs,b,f,r);need(a.quarantine is None and a.failed_verifier_outcome is None,"no quarantine on independent PASS")
        ident.update({"status":"ACTUAL THREE CURRENT CREATIVE TECHNICAL GENERATED ANCHORS INDEPENDENT STRUCTURAL VERIFICATION ONLY","actual_independent_technical_verifier_passed":True})
        (a.output/"actual-runner-identity.json").write_text(json.dumps(ident,indent=2)+"\n")
        check_allowed_directory(a.output,NAMES|{"actual-runner-identity.json"})
        print("ACTUAL CURRENT CREATIVE R4 THREE ANCHORS TECHNICAL VERIFIER COMPLETE NO SOURCE OR COLD PASS",n,flush=True)
    else:
        need(a.failed_verifier_outcome=="failure" and a.quarantine is not None and not a.quarantine.exists(),"only actual failed independent verifier and fresh quarantine")
        a.quarantine.mkdir(parents=True)
        for name in sorted(NAMES):
            shutil.copyfile(a.output/name,a.quarantine/name);need(sha(a.quarantine/name)==ident["actual_verified_output_sha256"][name],"quarantine bytes changed")
        ident.update({"status":"QUARANTINED GENERATED TECHNICAL PROBE AFTER ACTUAL INDEPENDENT VERIFIER FAILURE, NO PASS","observed_independent_verifier_outcome":a.failed_verifier_outcome,"actual_independent_technical_verifier_passed":False,"actual_quarantine_utc":datetime.now(timezone.utc).isoformat(),"do_not_release_or_mix_until_independently_checked":True})
        (a.quarantine/"QUARANTINED-TECHNICAL-OUTPUT-NOT-PASS.json").write_text(json.dumps(ident,indent=2)+"\n")
        check_allowed_directory(a.quarantine,NAMES|{"QUARANTINED-TECHNICAL-OUTPUT-NOT-PASS.json"});print("ACTUAL GENERATED-ONLY PROBE QUARANTINE READY, NO INDEPENDENT PASS",flush=True)
if __name__=="__main__":main()

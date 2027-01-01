#!/usr/bin/env python3
"""Future-only current WH Creative R4 three-range hosted technical matrix.
One same-provider run, no cloud/previous pixels, exact overlap or no assembly.
No authority, actual source-aware/cold approval, or rendering supplied by this helper.
"""
import argparse,hashlib,json,os,re,math,shutil,subprocess,tempfile,zipfile,stat
from decimal import Decimal,localcontext
from pathlib import Path
from fractions import Fraction
from PIL import Image
from prepare_F7_quarantined_derived import safe_json,check_allowed_directory
from safe_generated_png_package import decoded_rgb,sha
ORD=range(453);W,H,FPS,STEP=360,640,60,1000;TB="1/60000"
CLOUD="608b52b5f82250800c89b9d0e22a9aec073f3f96dbb2922e997278c91d629067"
NUMERIC="c389880b03e7f62ca9aa5fd6fc4d667a8f6866b0b72487cd39e793f4be380661"
EXPECTED="29a2d857227801c32e61559bdc87c3f82631827ae2d3bac5603483b5f732a41f"
BASE_INV="97d2dc1eee3e4914b5d6d955863ef5af35f63873290238a10ea4c96d49cca873"
PROBE_INV="aeb339cf5eb666acb3f67756f14a8ef458f7cf6013f76fca34c87392916465c1"
COMMON=[0,20,93,160,185,265,308,380,440,452]
CORES={"LEFT":(0,150),"MIDDLE":(151,301),"RIGHT":(302,452)}
BASE="actual-f7-scaffold-native-build-proof.json";BUILD="actual-current-R4-hosted-transient-native-probe-build.json"
GUARD="actual-full453-current-native-guard.json";PACKAGE="actual-current-R4-matrix-shard-package.json";VERIFY="actual-current-R4-matrix-shard-independent-verifier.json"
CORE="current-R4-matrix-core-lossless.mp4";WITNESS="current-R4-matrix-extra-witness-lossless.mp4"
EXPECTED_SETTINGS={"engine":"BLENDER_EEVEE_NEXT","resolution":[360,640],"spp":8,"fps":"60/1","time_base":"1/60000","global_shadows":True,"no_caption_or_audio":True}
def need(ok,msg):
    if not ok:raise ValueError("WH R4 MATRIX BLOCKED: "+msg)
def hex64(x):return isinstance(x,str) and re.fullmatch("[0-9a-f]{64}",x) is not None
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def write(p,d):
    with p.open("x") as f:json.dump(d,f,indent=2,ensure_ascii=False,allow_nan=False);f.write("\n")
def plan(label):
    a,b=CORES[label];core=list(range(a,b+1));halo=sorted(set(range(max(0,a-5),min(453,b+6)))-set(core))
    extras=sorted((set(COMMON)|set(halo))-set(core));ordinals=sorted(set(core)|set(extras))
    batches=[ordinals[i:i+12] for i in range(0,len(ordinals),12)]
    return {"schema":"WH-CREATIVE-R4-THREE-RANGE-PLAN-v1","label":label,"source_frame_count":453,"source_output_fps":60,
        "source_output_time_base":TB,"absolute_pts_step":1000,"core":core,"halo":halo,"common":COMMON,"witness_extras":extras,"actual_requested_ordinals":ordinals,"batches":batches}
def policy():
    p={x:plan(x) for x in CORES}
    need(sorted(sum((q["core"] for q in p.values()),[]))==list(ORD),"core coverage")
    return {"version":"WH-R4-THREE-RANGE-MATRIX-v1","plans":p,"planned_current_cloud_native_sha256_for_exclusion_only":CLOUD,"numeric_sha256":NUMERIC,"expected_physical_world_sha256":EXPECTED,
        "strict_cross_host_exact_static_runtime_world_physical_and_decoded_RGB_overlap":True,"no_cloud_or_probe_pixel_mix":True,"witness_clip_clock":"actual local 60fps; explicit source ordinal and absolute source PTS map","core_clip_clock":"actual absolute PTS n*1000"}
def batchname(ords):return f"batch-{ords[0]:04}-{ords[-1]:04}.json"
def packnames(p):return {BASE,BUILD,GUARD,CORE,WITNESS,*map(batchname,p["batches"])}
def cmd(args,timeout=300):
    try:return subprocess.check_output([str(a) for a in args],stderr=subprocess.PIPE,timeout=timeout)
    except subprocess.CalledProcessError as e:raise ValueError("actual media process failed: "+str(e.stderr[-1000:])) from e
def media_clock(path,ordinals,core):
    m=json.loads(cmd(["ffprobe","-v","error","-show_streams","-show_frames","-show_entries","stream=codec_type,width,height,r_frame_rate,time_base:frame=media_type,best_effort_timestamp","-of","json",path]))
    streams=m["streams"];need(len(streams)==1,"not exactly one silent video stream")
    s=streams[0];need(s["codec_type"]=="video" and (s["width"],s["height"])==(W,H) and Fraction(s["r_frame_rate"])==FPS and Fraction(s["time_base"])==Fraction(TB),"real required stream/clock fields")
    expected=[n*STEP for n in ordinals] if core else [i*STEP for i in range(len(ordinals))]
    frames=m["frames"];need(len(frames)==len(expected) and all(q["media_type"]=="video" and type(q["best_effort_timestamp"]) is int for q in frames) and [x["best_effort_timestamp"] for x in frames]==expected,"actual clock / exact count / absolute core or local witness PTS mismatch")
    return {"count":len(frames),"actual_pts":expected,"time_base":TB,"fps":60,"single_video_no_audio":True}
def video_rgb(path,count):
    s=cmd(["ffmpeg","-v","error","-threads","2","-i",path,"-map","0:v:0","-an","-fps_mode","passthrough","-pix_fmt","rgb24","-c:v","rawvideo","-threads","2","-f","framehash","-hash","sha256","-"]).decode()
    h=[x.split(",")[-1].strip() for x in s.splitlines() if x and not x.startswith("#")]
    need(len(h)==count and all(hex64(x) for x in h),"actual decoded RGB count")
    return h
def encode_clip(raw,out,ordinals,core):
    need(ordinals and not out.exists(),"fresh generated clip")
    with tempfile.TemporaryDirectory(prefix="matrix-generated-pngs-",dir=raw.parent) as t:
        p=Path(t)
        for i,n in enumerate(ordinals):
            src=raw/f"f{n:04}.png";need(src.is_file() and not src.is_symlink(),"missing generated raw frame")
            os.link(src,p/f"f{i:04}.png")
        with localcontext() as ctx:ctx.prec=32;offset=str(Decimal(ordinals[0])/Decimal(60)) if core else "0"
        cmd(["ffmpeg","-v","error","-framerate","60","-start_number","0","-i",p/"f%04d.png","-frames:v",str(len(ordinals)),"-an","-c:v","libx264rgb","-threads","2","-preset","ultrafast","-crf","0","-pix_fmt","rgb24","-fps_mode","passthrough","-video_track_timescale","60000","-movie_timescale","60000","-output_ts_offset",offset,"-avoid_negative_ts","disabled",out],timeout=600)
    return media_clock(out,ordinals,core),video_rgb(out,len(ordinals))
def expect_rows(path):
    need(sha(path)==EXPECTED,"wrong exact expected full current physical/world")
    e=safe_json(path);rows=e["actual_current_native_expected_rows_453"]
    need(e["actual_current_cloud_native_sha256"]==CLOUD and e["actual_no_source_story_text_or_source_frame_data"] is True and [x["ordinal"] for x in rows]==list(ORD),"expected actual current source-free scope")
    return rows
def physical_value_close(a,b,tol=.00008):
    if a is None or b is None:return a is b
    if isinstance(a,(bool,str)) or isinstance(b,(bool,str)):return type(a) is type(b) and a==b
    if type(a) in (int,float) and type(b) in (int,float):return math.isfinite(a) and math.isfinite(b) and abs(a-b)<tol
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(physical_value_close(x,y,tol) for x,y in zip(a,b))
    if isinstance(a,dict) and isinstance(b,dict):return set(a)==set(b) and all(physical_value_close(a[k],b[k],tol) for k in a)
    return False
def validate_physical(n,q,e):
    required={"ordinal","creative_pts"}
    mapping={"actual_opening_existing_F7_native_direct_numeric_physical":"actual_opening","actual_expected_named_feet":"actual_native_feet","actual_expected_dense_brace":"actual_dense_brace","actual_expected_both_palms":"actual_foundation_palms","actual_expected_fixed_indoor_Mom_local_root":"actual_fixed_room_Mom","actual_expected_seated_support":"actual_current_seated_support","actual_expected_pan":"actual_current_pan_contact"}
    for k,v in mapping.items():
        if k in e and (k!="actual_expected_seated_support" or e[k]):required.add(v)
    if n==423:required.add("only_exact_prior_n423_named_residual")
    need(set(q)==required and q["ordinal"]==n and q["creative_pts"]==n*1000,"typed actual physical scope/coverage/clock at "+str(n))
    if "actual_opening" in q:
        a=q["actual_opening"];w=e["actual_opening_existing_F7_native_direct_numeric_physical"]
        need(set(a)=={"actual_existing_original_native_opening_root_sole_held_prop_and_true_side_clamp_matches_current_source_numeric","actual_checked_native_roles","actual_complete_verified_numeric_by_role","actual_direct_numeric"} and a["actual_existing_original_native_opening_root_sole_held_prop_and_true_side_clamp_matches_current_source_numeric"] is True and a["actual_checked_native_roles"]==sorted(w) and physical_value_close(a["actual_complete_verified_numeric_by_role"],w),"opening actual complete source native physical rows")
        actual=a["actual_complete_verified_numeric_by_role"]
        for role,z in actual.items():
            x=a["actual_direct_numeric"][role];need(x=={"actual_root":z["actual_native_root_world"],"actual_left_foot":z["left_foot"],"actual_right_foot":z["right_foot"],"actual_distal_left":z["left_actual_native_distal_endpoint_world"],"actual_distal_right":z["right_actual_native_distal_endpoint_world"]},"opening actual narrowed direct report differs")
        need(set(a["actual_direct_numeric"])==set(w),"opening roles omitted")
        j=actual["W-JAX"]
        for side,rows in j["actual_native_side_clamp_contacts"].items():
            need(len(rows)==4 and side in ("Left","Right"),"actual named opposed side clamp regions")
            for r in rows:
                need(-.0043<r["actual_side_contact_gap_m"]<-.0034 and 0<=r["actual_native_hand_mesh_surface_nearest_distance_m"]<.00001 and r["actual_opposed_carton_surface_normal_dot_direction"]<-.95 and r["actual_source_lower_arm_distal_axis_fraction"]>=.6,"actual original side clamp true geometry")
        need(set(j["actual_native_side_clamp_contacts"])=={"Left","Right"},"both side clamps required")
        if 25<=n<=65:
            need(j["actual_named_primary_contact_ray_object"]=="WH actual child white ground support path" and abs(j["actual_named_primary_contact_ray_gap_m"])<.00003 and j["actual_named_primary_source_stance_contact_drift_m"]<.00003,"opening named planted ray/drift")
            right=j["right_foot"]["actual_lowest_sampled_true_gap"];need(right>=.0035 if n<=54 else abs(right)<.00003,"opening right true swing/plant")
            if 33<=n<=48:need(right>=.012,"opening named mid swing")
    if "actual_native_feet" in q:
        z=q["actual_native_feet"];w=e["actual_expected_named_feet"];need(set(z)==set(w),"typed actual foot role coverage")
        for role,v in w.items():
            need(set(z[role])==set(v),"actual feet sides")
            for side,t in v.items():
                a=z[role][side];need(set(a)=={"actual_named_reference_surface","actual_direct_lowest_gap_m","actual_world_lowest_vertex_id","actual_world_patch","actual_plant_reference_drift_m","actual_named_true_gap_m","actual_phase"} and a["actual_named_reference_surface"]==t["actual_ground_surface"] and a["actual_phase"]==t["phase"] and type(a["actual_world_lowest_vertex_id"]) is int and a["actual_world_lowest_vertex_id"]==t["actual_current_lowest_vertex_id"] and physical_value_close(a["actual_world_patch"],t["actual_persistent_patch_world"]) and physical_value_close(a["actual_direct_lowest_gap_m"],t["actual_direct_lowest_true_gap_m"],.0001),"actual named foot phase/surface/patch/true gap")
                if t["phase"]=="PLANTED":
                    need(physical_value_close(a["actual_named_true_gap_m"],t["actual_named_true_gap_m"],.0001) and physical_value_close(a["actual_plant_reference_drift_m"],t["actual_named_or_patch_anchor_drift_m"],.0001),"actual plant drift and named ray")
                    if n==423 and role=="Dad" and side=="left":
                        need(abs(a["actual_direct_lowest_gap_m"]-.002043123601710717)<.000005 and abs(a["actual_plant_reference_drift_m"]-.0010312831589571394)<.000005,"exact previously scoped n423 residual only")
                    else:need(a["actual_plant_reference_drift_m"]<=.001 and abs(a["actual_named_true_gap_m"])<=.002 and abs(a["actual_direct_lowest_gap_m"])<=.002,"actual planted contact")
                else:need(a["actual_named_true_gap_m"] is None and a["actual_plant_reference_drift_m"] is None,"nonplant not relabeled")
        if n==423:need(q["only_exact_prior_n423_named_residual"] is True and abs(z["Dad"]["right"]["actual_direct_lowest_gap_m"]+.0008971873233833416)<.000005,"same exact declared n423 right residual")
    if "actual_dense_brace" in q:
        a=q["actual_dense_brace"];w=e["actual_expected_dense_brace"]
        need(set(a)=={"actual_both_dense_brace","actual_named_hand_only_mesh_pairs","actual_no_nonhand_hero_overlap"} and set(a["actual_both_dense_brace"])==set(w)=={"Left","Right"} and a["actual_no_nonhand_hero_overlap"] is True,"actual brace coverage/nonhand")
        for side,t in w.items():
            z=a["actual_both_dense_brace"][side];need(set(z)=={"actual_named_target","actual_dense_gap_m","actual_native_triangle_pairs"} and z["actual_named_target"]==t["actual_named_target"] and physical_value_close(z["actual_dense_gap_m"],t["actual_dense_true_mesh_gap_m"],.0001) and type(z["actual_native_triangle_pairs"]) is int and z["actual_native_triangle_pairs"]==t["actual_intended_hand_mesh_triangle_pairs"] and (z["actual_dense_gap_m"]<.008 or z["actual_native_triangle_pairs"]>0),"actual brace real gap/pairs")
        w=e["actual_expected_named_brace_hand_house_objects"];z=a["actual_named_hand_only_mesh_pairs"];need(set(w)==set(z) and all(sorted(z[k])==sorted(w[k]) for k in w),"actual named hand-only overlap rows")
    if "actual_foundation_palms" in q:
        z=q["actual_foundation_palms"];w=e["actual_expected_both_palms"];need(set(z)==set(w)=={"Left","Right"},"both actual foundation palms")
        for k,t in w.items():
            a=z[k];need(set(a)=={"actual_current_foundation_ray_hit","actual_current_gap_m"} and a["actual_current_foundation_ray_hit"] is t["actual_native_foundation_ray_hit"] is True and physical_value_close(a["actual_current_gap_m"],t["actual_signed_gap_m"],.0001) and -.018<a["actual_current_gap_m"]<.008,"actual real foundation palm ray/gap")
    if "actual_fixed_room_Mom" in q:
        a=q["actual_fixed_room_Mom"];need(set(a)=={"actual_same_fixed_room_local_root","actual_zero_room_or_nonowner_prop_body_intersection"} and a["actual_zero_room_or_nonowner_prop_body_intersection"] is True and physical_value_close(a["actual_same_fixed_room_local_root"],e["actual_expected_fixed_indoor_Mom_local_root"]),"actual fixed room native root/nonowner contact")
    if "actual_current_seated_support" in q:
        a=q["actual_current_seated_support"];w=e["actual_expected_seated_support"];need(set(a)==set(w),"actual named seated actor set")
        for role,t in w.items():
            z=a[role];need(set(z)=={"actual_seat_surface","actual_contact_gap_m"} and z["actual_seat_surface"]==t[1] and physical_value_close(z["actual_contact_gap_m"],t[0],.0001) and 0<=z["actual_contact_gap_m"]<.043,"actual named seat real gap")
    if "actual_current_pan_contact" in q:
        a=q["actual_current_pan_contact"];w=e["actual_expected_pan"]
        need(set(a)=={"actual_native_handle_overlap_triangle_count","actual_native_dense_handle_gap_m","actual_no_nonowner_pan_body_collision","actual_zero_nonadjacent_owner_arm_body_pairs","actual_stove_support_ray_hit","actual_stove_gap_m"} and type(a["actual_native_handle_overlap_triangle_count"]) is int and a["actual_native_handle_overlap_triangle_count"]==w["expected_contact_triangle_pair_count"] and a["actual_native_handle_overlap_triangle_count"]>=24 and physical_value_close(a["actual_native_dense_handle_gap_m"],w["expected_dense_gap_m"],.0001) and 0<=a["actual_native_dense_handle_gap_m"]<.002 and a["actual_no_nonowner_pan_body_collision"] is True and a["actual_zero_nonadjacent_owner_arm_body_pairs"] is True and a["actual_stove_support_ray_hit"] is True and physical_value_close(a["actual_stove_gap_m"],w["expected_stove_gap_m"],.0001),"actual pan handle/owner/nonowner/stove physical scope")
def validate_guard(g,exp):
    native=g["actual_current_hosted_native_sha256"];need(hex64(native) and native!=CLOUD,"actual distinct fresh native")
    need(g["schema"]=="WH-CREATIVE-R4-FULL-NATIVE-GUARD-v1" and g["actual_current_cloud_native_sha256"]==CLOUD and g["actual_current_public_expected453_sha256"]==EXPECTED and g["actual_current_public_numeric_sha256"]==NUMERIC and g["actual_full453_native_pose_geometry_Misc_checks_pass"] is True and g["actual_no_source_or_native_artifact"] is True,"wrong full guard")
    static=g["actual_normalized_static_semantics"];scene=static["actual_normalized_geometry_material_mesh_UV_image_world_scene"];need(g["actual_normalized_static_semantics_sha256"]==digest(static) and scene["actual_scene_object_count"]==6343 and len(scene["actual_named_objects"])==6343 and scene["actual_named_mesh_semantics_registry_sha256"]==digest(scene["actual_named_mesh_semantics_registry"]) and scene["actual_normalized_all_objects_static_semantic_sha256"]==digest(scene["actual_named_objects"]) and scene["actual_world_render_color_settings_sha256"]==digest(scene["actual_world_render_color_settings"]),"full static semantics digests")
    for key in ("actual_material_semantic_registry","actual_image_content_semantic_registry","actual_node_graph_semantic_registry"):
        need(bool(scene[key]) and scene[key+"_sha256"]==digest(scene[key]),"actual structured material/image/node graph semantics missing")
    need(scene["actual_no_native_mesh_vertex_or_texture_bytes_in_output"] is True and len(static["actual_original_packed_Misc_hash_only"])==7,"original packed Misc/static semantic scope")
    rows=g["actual_normalized_world_rows"];need(len(rows)==453 and g["actual_normalized_world_rows_sha256"]==digest(rows),"full ordered evaluated current world digest")
    for n,(r,e) in enumerate(zip(rows,exp)):
        need(r["ordinal"]==e["ordinal"]==n and r["pts"]==n*STEP and r["actual_normalized_world_sha256"]==e["expected_canonical_current_world_pose_Misc_sha256"] and r["actual_current_active_Misc"]==e["actual_expected_Misc"] and r["actual_normalized_physical_sha256"]==digest(r["actual_independent_current_direct_physical"]) and bool(r["actual_independent_current_direct_physical"]),"actual full source-scope current physical/world row mismatch")
        validate_physical(n,r["actual_independent_current_direct_physical"],e)
        t=r["actual_independent_current_typed_world"]
        def matrix_close(a,b):
            return isinstance(a,list) and isinstance(b,list) and len(a)==len(b)==4 and all(len(x)==len(y)==4 and all(type(v) in (int,float) and type(w) in (int,float) and math.isfinite(v) and math.isfinite(w) and abs(v-w)<=.00008 for v,w in zip(x,y)) for x,y in zip(a,b))
        need(matrix_close(t["actual_active_camera_world"],e["actual_expected_camera_world"]) and matrix_close(t["actual_same_rigid_hero_world"],e["actual_expected_hero_world"]) and type(t["actual_active_camera_lens_mm"]) in (int,float) and math.isfinite(t["actual_active_camera_lens_mm"]) and t["actual_four_locked_local_light_energies"]==e["actual_expected_four_locked_local_lights"] and set(t["actual_existing_native_actor_root_matrices"])=={"DAD | R6","Jax","Brother","Mom","EdgeMover"} and all(matrix_close(v,v) for v in t["actual_existing_native_actor_root_matrices"].values()) and hex64(t["actual_all592_named_object_world_and_native_pose_component_sha256"]),"actual typed current view/actor/world/Misc/lighting mismatch")
    return native,rows
def validate_batches(d,p,g,exp,raw=None):
    native,world=validate_guard(g,exp);guardsha=sha(d/GUARD);rows={};runtime=None
    for ords in p["batches"]:
        b=safe_json(d/batchname(ords))
        need(b["schema"]=="WH-CREATIVE-R4-FULL-NATIVE-BATCH-v1" and b["actual_current_hosted_native_sha256"]==native and b["actual_current_guard_sha256"]==guardsha and b["actual_current_raw_batch_ordinals"]==ords and b["actual_render_settings"]==EXPECTED_SETTINGS and b["no_source_private_native_upload"] is True,"batch current exact provenance/settings")
        rt=b["actual_runtime_identity"];need(rt["strict_cross_host_runtime_exact_required"] is True and rt["actual_runtime_identity_sha256"]==digest(rt["actual_runtime_identity"]),"actual runtime digest missing")
        vals=rt["actual_runtime_identity"];libs=vals["actual_loaded_mapped_renderer_library_sha256_by_basename"]
        need(bool(libs) and all(hex64(v) for v in libs.values()) and hex64(vals["actual_blender_binary_sha256"]) and hex64(vals["actual_ffmpeg_binary_sha256"]) and bool(vals["actual_CPU_semantics"].get("flags")) and vals["actual_graphics_execution_mode"] in ("software","hardware") and all(vals.get("actual_GPU_"+k+"_get") for k in ("vendor","renderer","version","backend_type")),"actual renderer runtime binary/GPU/CPU mapped evidence missing")
        need(runtime is None or runtime==rt,"actual same-shard runtime differs")
        runtime=rt
        need([x["ordinal"] for x in b["actual_frames"]]==ords,"batch exact ordinal coverage")
        for q in b["actual_frames"]:
            n=q["ordinal"];w=world[n];need(n not in rows and q["absolute_pts"]==n*STEP and q["time_base"]==TB and q["actual_current_native_sha256"]==native and q["actual_normalized_world_sha256"]==w["actual_normalized_world_sha256"] and q["actual_normalized_physical_sha256"]==w["actual_normalized_physical_sha256"] and q["actual_current_active_Misc"]==w["actual_current_active_Misc"] and hex64(q["actual_raw_png_sha256"]),"frame guard/native/clock provenance")
            if raw is not None:
                f=raw/f"f{n:04}.png";need(sha(f)==q["actual_raw_png_sha256"],"actual raw original hash");rgb=hashlib.sha256(decoded_rgb(f,W,H)).hexdigest()
            else:rgb=None
            rows[n]={**q,"actual_independent_raw_decoded_RGB_sha256":rgb}
    need(sorted(rows)==p["actual_requested_ordinals"] and runtime is not None,"complete unique actual render set")
    return native,runtime,rows
def provenance(d,g,auth,p):
    b=safe_json(d/BUILD);f=safe_json(d/BASE)
    n=g["actual_current_hosted_native_sha256"];base=b["exact_public_base_raw_native_sha256"]
    need(hex64(base) and base not in (n,CLOUD) and n==b["actual_current_hosted_fresh_native_sha256"] and b["actual_current_public_numeric_sha256"]==NUMERIC and b["actual_current_cloud_native_sha256"]==CLOUD and b["actual_same_native_binary_claim"] is False and f["actual_new_transient_native_sha256"]==f["actual_clean_reopened_native_sha256"]==base,"fresh native chain")
    need(b["actual_original_Misc_all7_verified"] is True and b["actual_native_original_rig_before_R4_replay"]==b["actual_native_original_rig_clean_after_R4_replay"] and len(b["actual_current_anchor_matrices_before_after_clean_reopen"])==22 and all(x["actual_matrices"]==44 and x["actual_world_matrix_max_abs_error"]<.00008 for x in b["actual_current_anchor_matrices_before_after_clean_reopen"]),"current original donor/native anchor checks")
    need(f["actual_original_T1_object_count"]==5751 and f["actual_original_source_rig_Misc_fingerprints_match"] is True and f["actual_clean_native_reopen_before_render"] is True and f["formal_scene_pass"] is False and f["no_native_or_source_artifact"] is True,"original F7 source-free scaffold")
    need(f["actual_original_T1_fingerprint"]==b["actual_T1_original5751_fingerprint"]==g["actual_normalized_static_semantics"]["actual_original_T1_fingerprint"]=="eb7c24370ce515cdbc007c2974a479071d19be7bac2f712e6b82f9f0234e1ee9","original immutable T1 world fingerprint")
    need(f["public_input_identity"]["original_T1"]=="67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19" and f["public_input_identity"]["original_facepanel"]=="4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f" and len(f["public_input_identity"])==9,"original package input closure")
    gh=b["actual_github"];need(gh==f["actual_github"] and gh["GITHUB_RUN_ID"].isdigit() and gh["GITHUB_RUN_ATTEMPT"].isdigit() and re.fullmatch("[0-9a-f]{40}",gh["GITHUB_SHA"]),"actual GitHub input closure identity")
    need(auth["status"]=="ROOT_AUTHORIZED_ONE_WHOLEHOUSE_CREATIVE_R4_THREE_RANGE_MATRIX_TECHNICAL_ONLY" and auth["standard_runner_count"]==3 and auth["matrix_policy_sha256"]==digest(policy()) and auth["actual_current_cloud_native_sha256"]==CLOUD and auth["actual_current_creative_numeric_sha256"]==NUMERIC and auth["actual_current_expected_full453_sha256"]==EXPECTED and auth["actual_no_cloud_or_old_pixels_or_source_cold_scene_claim"] is True,"exact root future-only authorization scope")
    return gh,base
def package(raw,out,guard,build,f7,expected,auth_path,label,workflow_path):
    p=plan(label);need(not out.exists(),"fresh shard output");out.mkdir(parents=True)
    exp=expect_rows(expected);auth=safe_json(auth_path)
    for src,name in ((guard,GUARD),(build,BUILD),(f7,BASE)):shutil.copyfile(src,out/name)
    for ords in p["batches"]:
        n=batchname(ords);shutil.copyfile(raw/n,out/n)
    need({q.name for q in raw.iterdir()}=={*(f"f{i:04}.png" for i in p["actual_requested_ordinals"]),*map(batchname,p["batches"])},"unexpected raw folder scope")
    g=safe_json(out/GUARD);n,rt,rows=validate_batches(out,p,g,exp,raw);gh,base=provenance(out,g,auth,p)
    need(os.environ.get("GITHUB_ACTIONS")=="true" and all(gh[k]==os.environ[k] for k in gh) and os.environ.get("GITHUB_REPOSITORY")=="decadentnz03-svg/ro" and auth["workflow_sha256"]==sha(workflow_path),"authentic current runner/workflow identity")
    for part,name,core in ((p["core"],CORE,True),(p["witness_extras"],WITNESS,False)):
        clock,hashes=encode_clip(raw,out/name,part,core)
        need(hashes==[rows[i]["actual_independent_raw_decoded_RGB_sha256"] for i in part],"actual lossless clip vs actual raw RGB mismatch")
        for j,i in enumerate(part):rows[i].update({"actual_derived_clip":name,"actual_clip_decoded_index":j,"actual_clip_pts":clock["actual_pts"][j],"actual_absolute_source_pts":i*STEP,"actual_decoded_RGB_sha256":hashes[j]})
    names=packnames(p);need({x.name for x in out.iterdir()}==names,"exact generated-only package")
    m={"status":"ACTUAL_GENERATED_CURRENT_R4_MATRIX_SHARD_PENDING_INDEPENDENT_VERIFY_NO_SOURCE_COLD_SCENE_PASS","actual_github":gh,"actual_label":label,"actual_plan":p,"actual_plan_sha256":digest(p),"actual_matrix_policy_sha256":digest(policy()),"actual_root_hash_only_pin_sha256":sha(auth_path),"actual_workflow_sha256":sha(workflow_path),"actual_expected_full453_sha256":EXPECTED,
       "actual_current_hosted_native_sha256":n,"actual_fresh_base_scaffold_sha256":base,"actual_runtime_identity":rt,"actual_normalized_static_semantics_sha256":g["actual_normalized_static_semantics_sha256"],"actual_normalized_world_rows_sha256":g["actual_normalized_world_rows_sha256"],"actual_files":{k:{"sha256":sha(out/k),"bytes":(out/k).stat().st_size} for k in sorted(names)},"actual_rows":[rows[i] for i in p["actual_requested_ordinals"]],"actual_no_raw_native_source_audio_artifact":True,"actual_no_source_cold_scene_PASS":True}
    write(out/PACKAGE,m);safe_json(out/PACKAGE);check_allowed_directory(out,names|{PACKAGE})
    print("ACTUAL CURRENT WH R4 MATRIX GENERATED LOSSLESS CORE AND MAPPED WITNESS PACKAGE READY",label,n,flush=True)
def verify(d,expected,auth_path,label,workflow_path,live=False,summary_required=True):
    p=plan(label);names=packnames(p)|{PACKAGE}|({VERIFY} if summary_required else set())
    check_allowed_directory(d,names);m=safe_json(d/PACKAGE);g=safe_json(d/GUARD);auth=safe_json(auth_path)
    exp=expect_rows(expected);n,rt,rows=validate_batches(d,p,g,exp);gh,base=provenance(d,g,auth,p)
    need(m["status"]=="ACTUAL_GENERATED_CURRENT_R4_MATRIX_SHARD_PENDING_INDEPENDENT_VERIFY_NO_SOURCE_COLD_SCENE_PASS" and m["actual_github"]==gh and m["actual_label"]==label and m["actual_plan"]==p and m["actual_plan_sha256"]==digest(p) and m["actual_matrix_policy_sha256"]==digest(policy()) and m["actual_root_hash_only_pin_sha256"]==sha(auth_path) and m["actual_workflow_sha256"]==sha(workflow_path)==auth["workflow_sha256"] and m["actual_expected_full453_sha256"]==EXPECTED and m["actual_current_hosted_native_sha256"]==n and m["actual_fresh_base_scaffold_sha256"]==base and m["actual_runtime_identity"]==rt and m["actual_normalized_static_semantics_sha256"]==g["actual_normalized_static_semantics_sha256"] and m["actual_normalized_world_rows_sha256"]==g["actual_normalized_world_rows_sha256"] and m["actual_no_raw_native_source_audio_artifact"] is True and m["actual_no_source_cold_scene_PASS"] is True,"package identity mismatch")
    need(set(m["actual_files"])==packnames(p) and all(sha(d/k)==q["sha256"] and (d/k).stat().st_size==q["bytes"] for k,q in m["actual_files"].items()),"derived files changed")
    if live:need(os.environ.get("GITHUB_ACTIONS")=="true" and all(gh[k]==os.environ[k] for k in gh),"actual independent live run identity differs")
    need([q["ordinal"] for q in m["actual_rows"]]==p["actual_requested_ordinals"],"complete actual row order")
    rm={q["ordinal"]:q for q in m["actual_rows"]}
    for part,name,core in ((p["core"],CORE,True),(p["witness_extras"],WITNESS,False)):
        clock=media_clock(d/name,part,core);hashes=video_rgb(d/name,len(part))
        for j,i in enumerate(part):
            q=rm[i];expected_row=rows[i].copy();expected_row["actual_independent_raw_decoded_RGB_sha256"]=hashes[j];expected_row.update({"actual_derived_clip":name,"actual_clip_decoded_index":j,"actual_clip_pts":clock["actual_pts"][j],"actual_absolute_source_pts":i*STEP,"actual_decoded_RGB_sha256":hashes[j]})
            need(q==expected_row,"actual decoded independently verified core/witness/raw hash/world row mismatch")
    summary={"status":"ACTUAL_SAME_PROVIDER_SHARD_TECHNICAL_STRUCTURE_VERIFIED_NO_MERGE_SOURCE_COLD_SCENE_PASS","actual_github":gh,"actual_label":label,"actual_current_hosted_native_sha256":n,"actual_package_sha256":sha(d/PACKAGE),"actual_guard_sha256":sha(d/GUARD),"actual_runtime_identity_sha256":rt["actual_runtime_identity_sha256"],"actual_normalized_static_semantics_sha256":g["actual_normalized_static_semantics_sha256"],"actual_normalized_world_rows_sha256":g["actual_normalized_world_rows_sha256"],"actual_files_sha256":{k:sha(d/k) for k in sorted(packnames(p)|{PACKAGE})},"actual_source_cold_scene_PASS":False}
    need(hex64(n),"actual current native SHA summary not ordinal")
    if summary_required:need(safe_json(d/VERIFY)==summary,"actual historical independent summary differs")
    return m,g,summary
def independent(d,expected,auth,label,workflow):
    _,_,s=verify(d,expected,auth,label,workflow,live=True,summary_required=False);write(d/VERIFY,s)
    print("ACTUAL CURRENT WH R4 SHARD INDEPENDENT TECHNICAL STRUCTURE PASS",label,s["actual_current_hosted_native_sha256"],flush=True)

def quarantine(d,expected,auth_path,label,workflow,out,actual_failure):
    # Independent failure is retained as failed. Do not reuse failing full verifier just to upload safe package.
    p=plan(label);names=packnames(p)|{PACKAGE};check_allowed_directory(d,names)
    need(actual_failure=="failure" and not out.exists() and os.environ.get("GITHUB_ACTIONS")=="true","only actual failed independent verify, fresh quarantine")
    m=safe_json(d/PACKAGE);auth=safe_json(auth_path);g=safe_json(d/GUARD)
    need(m["actual_label"]==label and m["actual_plan"]==p and m["actual_root_hash_only_pin_sha256"]==sha(auth_path) and m["actual_workflow_sha256"]==sha(workflow)==auth["workflow_sha256"] and m["actual_current_hosted_native_sha256"]==g["actual_current_hosted_native_sha256"] and hex64(g["actual_current_hosted_native_sha256"]) and all(m["actual_github"][k]==os.environ[k] for k in m["actual_github"]) and m["actual_no_raw_native_source_audio_artifact"] is True,"quarantine package identity")
    need(set(m["actual_files"])==packnames(p) and all(sha(d/k)==x["sha256"] and (d/k).stat().st_size==x["bytes"] for k,x in m["actual_files"].items()),"quarantine exact package SHA")
    for f in (CORE,WITNESS):
        st=json.loads(cmd(["ffprobe","-v","error","-show_streams","-show_entries","stream=codec_type","-of","json",d/f]))["streams"]
        need(len(st)==1 and st[0]["codec_type"]=="video","quarantine refuses nonvideo/audio")
    for name in names-{CORE,WITNESS}:safe_json(d/name)
    out.mkdir(parents=True)
    for name in names:shutil.copyfile(d/name,out/name);need(sha(d/name)==sha(out/name),"quarantine copy changed")
    marker="QUARANTINED-TECHNICAL-SHARD-NOT-PASS.json"
    write(out/marker,{"status":"ACTUAL_GENERATED_ONLY_SHARD_QUARANTINED_AFTER_INDEPENDENT_FAILURE_NO_PASS","actual_github":m["actual_github"],"actual_label":label,"actual_package_sha256":sha(out/PACKAGE),"actual_original_files_sha256":{k:sha(out/k) for k in sorted(names)},"actual_failure_outcome":actual_failure,"actual_independent_verifier_passed":False,"actual_source_cold_scene_PASS":False})
    check_allowed_directory(out,names|{marker})

def compare_actual_shards(packets,expected,auth,workflow):
    need(set(packets)==set(CORES),"exact three separately observed current shards")
    data={label:verify(Path(path),expected,auth,label,workflow) for label,path in packets.items()}
    # Historical X-host binary serialization may differ; all actual semantics/runtimes are exact.
    reference=data["LEFT"];mr,gr,_=reference
    for label,(m,g,s) in data.items():
        need(m["actual_github"]==mr["actual_github"] and m["actual_root_hash_only_pin_sha256"]==mr["actual_root_hash_only_pin_sha256"],"different provider/run/attempt/head")
        need(g["actual_normalized_static_semantics"]==gr["actual_normalized_static_semantics"] and g["actual_normalized_static_semantics_sha256"]==gr["actual_normalized_static_semantics_sha256"],"actual cross-host complete static/mesh/material/image mismatch")
        need(g["actual_normalized_world_rows"]==gr["actual_normalized_world_rows"] and g["actual_normalized_world_rows_sha256"]==gr["actual_normalized_world_rows_sha256"],"actual cross-host all453 world/physical mismatch")
        need(m["actual_runtime_identity"]==mr["actual_runtime_identity"],"actual cross-host renderer/runtime mismatch")
    seen={};core={}
    for label,(m,g,s) in data.items():
        pl=plan(label)
        for row in m["actual_rows"]:
            n=row["ordinal"];semantic=[row["actual_decoded_RGB_sha256"],row["actual_normalized_world_sha256"],row["actual_normalized_physical_sha256"],row["actual_current_active_Misc"]]
            if n in seen:need(seen[n]==semantic,"actual overlapping decoded RGB/world/physical mismatch at "+str(n))
            else:seen[n]=semantic
            if n in pl["core"]:need(n not in core,"duplicate core");core[n]=row["actual_decoded_RGB_sha256"]
    need(sorted(core)==list(ORD),"missing exact core union")
    for a,b in (("LEFT","MIDDLE"),("MIDDLE","RIGHT"),("LEFT","RIGHT")):
        shared=set(plan(a)["actual_requested_ordinals"])&set(plan(b)["actual_requested_ordinals"])
        need(set(COMMON)<=shared and (len(shared)>=10),"common actual source-defined overlap coverage incomplete")
    return data,[core[n] for n in ORD]

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("mode",choices=["policy","pack","verify","quarantine"]);p.add_argument("--label",choices=CORES);p.add_argument("--raw",type=Path);p.add_argument("--out",type=Path);p.add_argument("--guard",type=Path);p.add_argument("--build",type=Path);p.add_argument("--base",type=Path);p.add_argument("--expected",type=Path);p.add_argument("--auth",type=Path);p.add_argument("--workflow",type=Path);p.add_argument("--quarantine",type=Path);p.add_argument("--actual-failed-verifier-outcome");a=p.parse_args()
    if a.mode=="policy":print(json.dumps(policy(),indent=2));print("policy digest",digest(policy()));return
    if a.mode=="pack":package(a.raw,a.out,a.guard,a.build,a.base,a.expected,a.auth,a.label,a.workflow)
    elif a.mode=="verify":independent(a.out,a.expected,a.auth,a.label,a.workflow)
    else:quarantine(a.out,a.expected,a.auth,a.label,a.workflow,a.quarantine,a.actual_failed_verifier_outcome)
if __name__=="__main__":main()

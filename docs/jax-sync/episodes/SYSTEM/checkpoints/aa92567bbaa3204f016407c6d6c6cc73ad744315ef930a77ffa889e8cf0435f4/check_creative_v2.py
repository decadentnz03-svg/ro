#!/usr/bin/env python3
"""Additive JAX Creative V2 native-local evidence gate, v1 draft.
This is NOT V1 or historical art-only V2, and does not authenticate the
people, assess artistic quality, or establish genuine blindness from JSON.
Actual private source, rendered media and independent human evidence required.
"""
import argparse
import hashlib
import json
import math
import sys
import subprocess
from fractions import Fraction
from pathlib import Path
from PIL import Image
from check_remote_native import Blocked,need,digest,sha,file_ref,probe,pixel_hashes,is_sha,matrix,vector,utc
from creative_v2_legacy_observed import SCHEMA as LEGACY_OBSERVED_SCHEMA, UNKNOWN as LEGACY_UNKNOWNS, validate_legacy_pr_chunk, check_exact_pr_runtime_log

SCHEMA="jax-creative-v2-local/1"
PROTOCOL_SHA="4aea1f41f7aceda5f8d05358d63cb32d4270cb605dd793f49e304b05e265bfc7"
# Initial exact current official prior source scenes only. Future episode/scene or
# provider needs explicit approved baseline adapter; no generic PASS fallback.
BASELINES={
 "PRINCIPAL_R5D_REMOTE_SCENE01":{
    "episode":"PRINCIPAL","scene_id":"SCENE01","source":"aecc03f6061811819399625638e9268feda546d54be36248199711124be41dfc","range":[0,129],"minimum_context":[0,173],
    "provider":"REMOTE_V1","native":"f86f6f502e5f29fc2f081189f8d60f36570498319188c63d4a22f7568b4ebc1a",
    "basis":"44cedb910a78241b1ca86a199672316ff5e0946ee55b3990bb4dcf7c874e12ad",
    "release":"57356447aee5bf0a22b8f7b83456a8ef17ec9380690272fe5c407241ac888c0c"},
 "SUPERHERO_R5D_CLOUD_SCENE001":{
    "episode":"SUPERHERO","scene_id":"SCENE001","source":"1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133","range":[0,101],"minimum_context":[0,105],
    "provider":"LOCAL_V1","native":"cd942f1e81a94bad3b719e9eb65bc9737321e29ac60a64273d352b7aa3b5c2dc",
    "basis":"a5a4a032c274208a543f2d553d061f7390542544703af1ac3100eb923b78d1f0",
    "release":"9e529f631e9df7bf74912d5b1acfa5762cc7b676310824ac001fe3dc34393829"}
}
SEMANTICS=("intent","actor_roles","action_meaning","prop_ownership","cause","outcome","comedy_intent")
RUBRIC=("role","intent","action_owner","cause_order","outcome_reaction","comic_incongruity")
CRITICAL={"intent","cause_order","outcome_reaction","comic_incongruity"}
COLD_Q={
 "Q1":"Who is the main character and who else reacts?",
 "Q2":"What does the character want? Does the action look intentional or accidental?",
 "Q3":"Who does what with which object? What changes?",
 "Q4":"What caused what, and who noticed?",
 "Q5":"How does anyone's understanding, emotion or response change?",
 "Q6":"What was unexpected or funny to you, if anything?",
 "Q7":"Was anything unclear, too fast, hidden, too bright/dark, or dependent on words/sound?"
}
COLD_Q_VI={
 "Q1":"Ai là nhân vật chính và ai khác phản ứng?",
 "Q2":"Nhân vật muốn gì? Hành động có vẻ cố ý hay vô tình?",
 "Q3":"Ai làm gì với vật nào? Điều gì thay đổi?",
 "Q4":"Nguyên nhân dẫn đến kết quả gì? Ai nhận ra điều đó?",
 "Q5":"Có ai thay đổi cách hiểu, thái độ hoặc cảm xúc không?",
 "Q6":"Điều gì bất ngờ hoặc buồn cười với bạn, nếu có?",
 "Q7":"Có chỗ nào khó hiểu, quá nhanh, bị che, sáng/tối quá hoặc phải cần chữ/âm thanh không?"
}
def text(x):return isinstance(x,str) and bool(x.strip())
def finite(x):return type(x) in (int,float) and math.isfinite(x)
def read(root,row):return json.loads(file_ref(root,row).read_text(encoding="utf-8"))
def ratio(x):q=Fraction(x);need(q>0,"positive rational clock required");return q
def bare(j,key):return {k:v for k,v in j.items() if k!=key}
def distinct(values):return all(text(v) for v in values) and len({v.casefold() for v in values})==len(values)

def authority(p):
    a=p["authority"]
    need(p["schema"]==SCHEMA and distinct([a["producer"],a["qa5"],a["root"]]),"wrong creative schema/authority")
    need(p["protocol_sha256"]==PROTOCOL_SHA and p["provider"]=="ACTUAL_LOCAL_CREATIVE_V2","creative protocol/provider unsupported; no legacy or remote fallback")
    return a

def confirm_baseline(p,root):
    b=p["baseline"];need(b["profile"] in BASELINES,"no approved current V1 baseline adapter for this source scene")
    z=BASELINES[b["profile"]]
    need(p["episode"]==z["episode"] and p["source"]["video"]["sha256"]==z["source"]
         and p["scene_id"]==z["scene_id"] and p["source"]["scene_range"]==z["range"] and p["source"]["context_range"][0]<=z["minimum_context"][0] and p["source"]["context_range"][1]>=z["minimum_context"][1] and b["provider"]==z["provider"]
         and b["native_sha256"]==z["native"] and b["evidence_basis_sha256"]==z["basis"]
         and b["release"]["sha256"]==z["release"],"wrong exact current V1 approved source/baseline/provider")
    file_ref(root,b["release"])
    return z

def source_media(p,root):
    s=p["source"];original=file_ref(root,s["video"]);m=probe(original);fps=ratio(s["fps"])
    n=s["frame_count"];need(n==len(m["pts"]) and m["tb"]==ratio(s["time_base"])
      and m["elapsed"]==[Fraction(i,1)/fps for i in range(n)],"actual original source clock not exact CFR")
    a,b=s["scene_range"];x,y=s["context_range"];need(0<=x<=a<=b<=y<n and (a==0 or x<a) and (b==n-1 or b<y),
       "whole source scene and adjacent actual source context required")
    rgb=pixel_hashes(original);need(len(rgb)==n,"actual original source decode incomplete")
    factor=ratio(s["slow_factor"]);need(factor>1,"source slow factor must exceed one")
    for k,f in (("context_normal_silent",Fraction(1)),("context_slow_silent",factor)):
        clip=file_ref(root,s[k]);q=probe(clip)
        need(q["silent"] and q["size"]==m["size"] and q["elapsed"]==[Fraction(i,1)/fps*f for i in range(y-x+1)]
             and pixel_hashes(clip)==rgb[x:y+1],"actual original normal/slow context not exact source decoded sequence")
    return m,fps,rgb

def plan_contract(p,root,source,fps):
    g=read(root,p["intent_graph"]);plan=read(root,p["creative_plan"]);ep=read(root,p["episode_plan"])
    graph_pin=p["intent_graph"]["sha256"];plan_pin=p["creative_plan"]["sha256"]
    a,b=p["source"]["scene_range"];need(g["source_sha256"]==p["source"]["video"]["sha256"] and g["scene_id"]==p["scene_id"]
        and g["scene_range"]==[a,b] and text(g["script_intent_lock"]),"exact private locked source event graph")
    ev=g["events"]; ids=[x["event_id"] for x in ev]
    need(ev and len(ids)==len(set(ids)) and all(text(i) for i in ids),"stable source event IDs required")
    E={x["event_id"]:x for x in ev}
    for x in ev:
        u,v=x["source_ordinals"];beat=x["source_beat_ordinal"];need(a<=u<=beat<=v<=b and x["source_pts"]==[source["pts"][u],source["pts"][v]]
           and x["source_beat_pts"]==source["pts"][beat]
           and x["status"] in ("SOURCE_VERIFIED","SOURCE_DETAIL_UNAVAILABLE")
           and all(text(x[k]) for k in SEMANTICS) and isinstance(x["depends_on"],list)
           and all(k in E and k!=x["event_id"] and E[k]["source_beat_ordinal"]<=beat for k in x["depends_on"])
           and (x["status"]=="SOURCE_VERIFIED" or text(x.get("uncertainty_reason"))),"source event meaning/actual PTS/dependency incomplete")
        if x["status"]=="SOURCE_DETAIL_UNAVAILABLE":file_ref(root,x["actual_uncertainty_evidence"])
    # Cycle safety independent of chronological equal-ordinal events.
    visited=set();active=set()
    def visit(k):
        need(k not in active,"source causal dependency cycle")
        if k in visited:return
        active.add(k)
        for j in E[k]["depends_on"]:visit(j)
        active.remove(k);visited.add(k)
    for k in ids:visit(k)
    need(plan["source_graph_sha256"]==graph_pin and plan["scene_id"]==p["scene_id"] and plan["source_sha256"]==g["source_sha256"]
         and plan["version"]=="CREATIVE_V2" and plan["source_event_not_frame_parity"] is True
         and plan["script_intent_unchanged"] is True and plan["original_rig_misc_only"] is True
         and text(plan["creative_direction"]),"creative plan must bind actual locked source meanings, not legacy frame parity")
    af,al=plan["target_range"];vf=ratio(plan["target_fps"]);vt=ratio(plan["target_time_base"]);step=Fraction(1,1)/vf/vt
    need(type(af) is int and type(al) is int and 0<=af<=al and step.denominator==1 and type(plan["target_first_pts"]) is int,
         "creative scene own exact representable rational clock required")
    mapped=plan["event_map"];need(len(mapped)==len(E) and {q["source_event_id"] for q in mapped}==set(E),
         "every original source event must be explicitly mapped")
    M={q["source_event_id"]:q for q in mapped}
    for i,q in M.items():
        u,v=q["v2_ordinals"];beat=q["v2_beat_ordinal"];need(af<=u<=beat<=v<=al and q["source_event_sha256"]==digest(E[i])
            and q["v2_pts"]==[plan["target_first_pts"]+int(step)*(u-af),plan["target_first_pts"]+int(step)*(v-af)]
            and q["v2_beat_pts"]==plan["target_first_pts"]+int(step)*(beat-af)
            and q["semantic_lock"]=={k:E[i][k] for k in SEMANTICS} and text(q["creative_change_rationale"])
            and all(M[j]["v2_beat_ordinal"]<=beat for j in E[i]["depends_on"]),
            "creative event mapping changed locked roles/ownership/intent/cause/outcome/comedy or reversed causality")
    cuts=plan["internal_cuts"];need(isinstance(cuts,list) and all(type(q["first_right_ordinal"]) is int and af<q["first_right_ordinal"]<=al
        and q["source_event_id"] in E and text(q["continuity_rationale"]) for q in cuts)
        and [q["first_right_ordinal"] for q in cuts]==sorted(set(q["first_right_ordinal"] for q in cuts))
        and (cuts or text(plan.get("no_internal_cut_reason"))),"creative camera discontinuities/continuity plan required")
    need(isinstance(plan["creative_prop_ids"],list) and all(text(k) for k in plan["creative_prop_ids"])
        and len(set(plan["creative_prop_ids"]))==len(plan["creative_prop_ids"]),"stable actual scene props must be declared")
    phy=plan["physical_policy"];need(all(finite(phy[k]) and 0<=phy[k]<1 for k in ("max_planted_absolute_gap_m","max_planted_drift_m","max_contact_gap_m"))
       and text(phy["source_or_creative_scope_reason"]),"explicit source/creative scoped actual physics tolerance policy required")
    file_ref(root,phy["actual_policy_evidence"])
    for x in plan["added_supporting_beats"]:
        u,v=x["v2_ordinals"];need(af<=u<=v<=al and x["supports_source_event_id"] in E
          and text(x["source_intent_rationale"]) and x["adds_new_cause_or_outcome"] is False,"added V2 beat introduced unrelated cause/outcome")
    r=read(root,p["original_cast_registry"]);need(r["source_sha256"]==g["source_sha256"] and r["approved_source_baseline_receipt_sha256"]==p["baseline"]["release"]["sha256"]
       and r["roles"] and plan["original_registry_sha256"]==p["original_cast_registry"]["sha256"],"approved immutable original cast and Misc registry required")
    need(ep["source_sha256"]==g["source_sha256"] and ratio(ep["target_fps"])==vf and ep["source_frame_count"]==len(source["pts"])
       and ep["target_scene_plan_sha256"]==plan_pin,"exact approved episode duration partition required")
    old=-1;new=-1;current=None;seen=set()
    for q in ep["scenes"]:
        sa,sb=q["source_range"];ta,tb=q["v2_range"]
        need(q["scene_id"] not in seen and sa==old+1<=sb and ta==new+1<=tb,"episode source/V2 timeline gap or overlap")
        seen.add(q["scene_id"]);old=sb;new=tb
        if q["scene_id"]==p["scene_id"]:current=q
    need(old==len(source["pts"])-1 and current and current["source_range"]==[a,b] and current["v2_range"]==[af,al],
         "complete episode plan and exact current scene boundaries needed")
    max_growth=Fraction(ep["authorized_max_extra_seconds"]);delta=Fraction(new+1,1)/vf-Fraction(old+1,1)/fps
    need(max_growth>=0 and delta<=max_growth and text(ep["budget_rationale"])
         and (max_growth<=10 or ep["explicit_root_exception_for_budget"] is True),
         "creative episode timing budget exceeded or not explicitly authorized")
    return g,plan,ep,r,E,M,step,delta

def role_reviews(row,people,basis,min_time,root):
    rv=row["reviews"];need(len(rv)==2 and [q["role"] for q in rv]==["qa5","root"],"ordered dual independent QA5 then root required")
    last=min_time
    for q in rv:
        need(q["reviewer_id"]==people[q["role"]] and q["decision"]=="PASS" and q["evidence_basis_sha256"]==basis
             and utc(q["reviewed_utc"])>=last and text(q["notes"]),"actual dual reviewer identity/basis/time/decision differs")
        observed=read(root,q["actual_independent_review_receipt"])
        need(all(observed.get(k)==q[k] for k in ("role","reviewer_id","decision","evidence_basis_sha256","reviewed_utc"))
             and text(observed.get("actual_review_method")),"separate actual independent reviewer receipt identity/basis/time")
        last=utc(q["reviewed_utc"])
    return last

# Actual immutable historical creative scope adapters: exact real evidence only.
# A newly approved scene, scope or provider must add a separate typed profile.
ORIGINAL_SCOPE_PROFILES={
 "PRINCIPAL_R5D_REMOTE_SCENE01":{
    "kind":"PR","scope":"46ff58fc8e115832360e2f5c5bc45810aff177dd15a5963447e59791ae47367c","start":"f47d5c774dafd01fcaf9904c5c403536940de27d57b01c741419cc75ff37f1ec",
    "qa5":"dae9010681e42fc8e592832c19ef632f34327f21dd643d0f860a4d288e58b398","root":"c1e028ceec98883933d9845f6c69f07efada0e6e2c71dfca2dc2fbb469fc41c1",
    "basis":"c17dcde2960a28d9f21dc4dcdec439d4da282998ae4332be5930122779dadb76",
    "original_intent_input":"75109eac04fdf70ff705a4a6e703e545a749f40cf801639fc71953ee85296934","original_plan_input":"d6ddd45a62226c969136841bd1dec54351c5223203e1a36078ee38def74561dd",
    "target_range":[0,213],"fps":"60"},
 "SUPERHERO_R5D_CLOUD_SCENE001":{
    "kind":"SH","scope":"a0eea151c4e5947e728d34bd974d52e7e93fc1576d0eda26b4a7eceebbf853af","start":"b1eb4faada00ea3ad2d9673bd5729ce12553022bbfb88ff2ca00aac0ff1c06e5",
    "qa5":"5cd9cf44692e2f2b88fd463055ec6c9a3db67a3aaa8311350ba03027e5a08f10","root":"425066949489f07be526e24ceba0456bc33dd50431061f550c8330796f682cf8",
    "basis":"296581d1ef5f8efbc237c745fb2a89a3177d3ba2c8e2369caabf7cc643ef70cf",
    "original_intent_input":"7619b7484cd0aced62e864e409b56d2fb32d8d1e8c4474ce3c7b902290eb092e","original_plan_input":"897a1722432263a3968e66b4e925a3a6e3136c748b76508f6d5e4d28e1c72f91",
    "target_range":[0,137],"fps":"30"}
}
def verify_original_scope(p,root,b,people,prior):
    z=ORIGINAL_SCOPE_PROFILES.get(p["baseline"]["profile"])
    need(z is not None,"no exact actual original creative scope adapter; do not substitute a later V1 release")
    need(b["original_scope_receipt"]["sha256"]==z["scope"] and b["actual_start_receipt"]["sha256"]==z["start"]
       and b["original_authorization_basis_sha256"]==z["basis"],"exact original genuine creative scope/START basis mismatch")
    normalized=b["original_scope_normalization"]
    need(normalized["original_intent_input_sha256"]==z["original_intent_input"] and normalized["original_plan_input_sha256"]==z["original_plan_input"]
      and normalized["normalization_only_no_new_retroactive_scope"] is True and text(normalized["actual_mapping_explanation"]),
      "current normalized graph/plan must describe same original authorized semantic scope; no retroactive new creative scope")
    plan=read(root,p["creative_plan"]);need(plan["target_range"]==z["target_range"] and ratio(plan["target_fps"])==ratio(z["fps"]),
        "actual prior creative scope duration differs; require newly approved explicit adapter")
    sc=read(root,b["original_scope_receipt"]);st=read(root,b["actual_start_receipt"]);baseline=BASELINES[p["baseline"]["profile"]]
    reviews={q["role"]:read(root,q["actual_review_evidence"]) for q in prior}
    for q in prior:need(q["actual_review_evidence"]["sha256"]==z[q["role"]],"exact original reviewer receipt hash differs")
    if z["kind"]=="PR":
        need(sc["schema"]=="jax-creative-V2-source-scope-proposal/1" and sc["scene_id"]==p["scene_id"] and sc["source_sha256"]==baseline["source"]
         and [sc["source_first"],sc["source_last"]]==baseline["range"] and sc["source_scene_approved_remote_release"]["sha256"]==baseline["release"]
         and sc["source_actual_intent"]["sha256"]==z["original_intent_input"] and sc["v2_episode_director_plan"]["sha256"]==z["original_plan_input"]
         and st["scope_sha256"]==z["scope"] and st["scope_basis_sha256"]==z["basis"] and st["source_actual_file_sha256"]==baseline["source"]
         and st["qa5_actual_receipt"]["sha256"]==z["qa5"] and st["root_actual_receipt"]["sha256"]==z["root"] and st["not_final_scene_pass"] is True
         and st["genuine_QA5_root_receipts_same_basis_verified"] is True and utc(st["actual_start_utc"])==utc(b["actual_start_utc"])
         and st["approved_v2_frame_count"]==z["target_range"][1]+1 and ratio(str(st["approved_fps"]))==ratio(z["fps"]),
         "actual PR creative original scoped source/start not exact")
        for q in prior:
            x=reviews[q["role"]];need(x["role"]==q["role"] and x["reviewer_id"]==people[q["role"]] and x["decision"]==q["decision"]=="PASS"
              and x["scope_file_sha256"]==z["scope"] and x["scope_basis_sha256"]==z["basis"] and x["source_original_sha256"]==baseline["source"]
              and x["official_immutable_V1_remote_native_sha256"]==baseline["native"] and x["official_immutable_V1_remote_basis_sha256"]==baseline["basis"]
              and x["scope_only"] is True and x["not_v2_scene_final"] is True and utc(x["actual_reviewed_utc"])==utc(q["actual_reviewed_utc"]),
              "actual PR original independent authority differs")
        need(reviews["root"]["actual_QA5_receipt_sha256"]==z["qa5"],"actual original QA5 first receipt not linked")
    elif z["kind"]=="SH":
        need(sc["scope_id"]==st["scope_id"]=="SUPERHERO-V2-SCENE001-BLOCKING1" and sc["authorization_basis_sha256"]==st["authorization_basis_sha256"]==z["basis"]
         and sc["exact_original_video_sha256"]==baseline["source"] and sc["original_source_scene_range"]==baseline["range"]
         and sc["V1_official_release"]["sha256"]==baseline["release"] and sc["creative_plan"]["sha256"]==z["original_plan_input"]
         and sc["private_native_implementation_handoff"]["sha256"]==z["original_intent_input"] and st["actual_proposed_scope_sha256"]==z["scope"]
         and st["actual_QA5_own_receipt_sha256"]==z["qa5"] and st["actual_root_own_receipt_sha256"]==z["root"] and st["status"]=="ACTUAL_SEPARATE_CREATIVE_BLOCKING_START_NOT_VISUAL_PASS"
         and utc(st["actual_producer_started_utc"])==utc(b["actual_start_utc"]) and st["producer"]==people["producer"]
         and [sc["V2_timeline"]["first_ordinal"],sc["V2_timeline"]["last_ordinal"]]==z["target_range"] and ratio(sc["V2_timeline"]["fps"])==ratio(z["fps"]),
         "actual SH creative original scoped source/start not exact")
        for q in prior:
            x=reviews[q["role"]];need(x["role"]==q["role"] and x["reviewer"]==people[q["role"]] and x["decision"]==q["decision"]=="PASS"
              and x["actual_proposed_scope_sha256"]==z["scope"] and x["authorization_basis_sha256"]==z["basis"] and x["V1_release_sha256"]==baseline["release"]
              and x["V1_immutable_native_sha256"]==baseline["native"] and x["V1_official_released_scene_basis"]==baseline["basis"]
              and x["scope_only_not_native_or_visual_PASS"] is True and utc(x["reviewed_utc"])==utc(q["actual_reviewed_utc"]),
              "actual SH original independent authority differs")
        need(reviews["root"]["actual_QA5_own_receipt_sha256"]==z["qa5"],"actual original QA5 first receipt not linked")
    else:need(False,"unknown production original creative scope adapter")

def scope_contract(p,root,a):
    x=read(root,p["authorization"]);b=x["basis"]
    expected={"episode":p["episode"],"scene_id":p["scene_id"],"source_sha256":p["source"]["video"]["sha256"],
       "baseline_release_sha256":p["baseline"]["release"]["sha256"],"source_graph_sha256":p["intent_graph"]["sha256"],
       "creative_plan_sha256":p["creative_plan"]["sha256"],"episode_plan_sha256":p["episode_plan"]["sha256"],
       "registry_sha256":p["original_cast_registry"]["sha256"]}
    need(all(b.get(k)==v for k,v in expected.items()),"actual creative authorization does not bind exact current source/event/plan/budget/registry")
    original_scope=file_ref(root,b["original_scope_receipt"]);original_start=file_ref(root,b["actual_start_receipt"])
    need(original_scope!=original_start,"original scope and actual start evidence must be distinct")
    start=utc(b["actual_start_utc"])
    prior=b["original_scope_reviews"];need(len(prior)==2 and [q["role"] for q in prior]==["qa5","root"],"original genuine independent authorization evidence required")
    verify_original_scope(p,root,b,a,prior)
    times=[]
    for q in prior:
        file_ref(root,q["actual_review_evidence"]);need(q["reviewer_id"]==a[q["role"]] and q["decision"]=="PASS","actual original approval identity")
        times.append(utc(q["actual_reviewed_utc"]))
    need(times[0]<=times[1]<=start,"original actual scope must precede actual start")
    mode=b["authorization_mode"];need(mode in ("NEW_SCOPE","EXISTING_ACTUAL_SCOPE_REAUDIT"),"no backdated creative start")
    reviewed=role_reviews(x,a,digest(b),times[1] if mode=="NEW_SCOPE" else start,root)
    if mode=="NEW_SCOPE":need(reviewed<=start,"scope authorization postdates actual START")
    else:need(text(b["reaudit_reason"]) and reviewed>=start,"existing candidate must explicitly retain old actual scope, no retrospective START")
    return start,reviewed

def own_media(p,root,plan,step):
    c=p["candidate"];native=file_ref(root,c["native_scene"]);nsha=sha(native);need(native.suffix==".blend" and nsha!=p["baseline"]["native_sha256"] and c["native_sha256"]==nsha,
       "current distinct actual local creative native required, not old V1 native")
    a,b=plan["target_range"];n=b-a+1;fps=ratio(plan["target_fps"])
    normal=file_ref(root,c["normal_silent_master"]);m=probe(normal);rgb=pixel_hashes(normal)
    need(m["silent"] and m["elapsed"]==[Fraction(i,1)/fps for i in range(n)] and len(rgb)==n,"current complete silent V2 master own exact clock")
    slow=file_ref(root,c["slow_silent_master"]);sm=probe(slow);fac=ratio(c["slow_factor"])
    need(fac>1 and sm["silent"] and sm["size"]==m["size"] and sm["elapsed"]==[Fraction(i,1)/fps*fac for i in range(n)]
      and pixel_hashes(slow)==rgb,"actual slow current creative clip not exact decoded V2 sequence")
    return c,nsha,m,rgb,normal

def image_rgb(p,expected_size=None):
    with Image.open(p) as im:
        if expected_size is not None:need(tuple(im.size)==tuple(expected_size),"raw native render dimensions differ")
        return hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()

def native_and_render(p,root,plan,r,M,step,c,nsha,m,rgb,started):
    wc=read(root,c["native_world_track"]);reg={q["actor_id"]:q for q in r["roles"]}
    need(len(reg)==len(r["roles"]) and all(text(k) and is_sha(v["rig_fingerprint_sha256"]) and isinstance(v["original_misc"],dict) and v["original_misc"]
         and all(str(i).isdigit() and is_sha(h) for i,h in v["original_misc"].items()) and v["original_joint_ids"] and len(set(v["original_joint_ids"]))==len(v["original_joint_ids"]) and all(text(j) for j in v["original_joint_ids"]) for k,v in reg.items()),"original stable actor registry")
    need(wc["native_sha256"]==wc["clean_reopened_native_sha256"]==nsha and wc["original_registry_sha256"]==p["original_cast_registry"]["sha256"]
         and wc["clean_reopen_actual"] is True and wc["required_resources_packed_resolved"] is True
         and wc["no_custom_rig_or_extra_face_layer"] is True,"actual original native clean reopen/rig/Misc/resources proof")
    reopen=file_ref(root,wc["actual_reopen_log"]).read_text(encoding="utf-8")
    need("Read blend" in reopen and Path(c["native_scene"]["path"]).name in reopen,"actual clean reopen log must identify exact current local native")
    need(wc["actual_actors"] and {v["actor_id"] for v in wc["actual_actors"]}==set(reg),"all actual registered roles required")
    for v in wc["actual_actors"]:
        q=reg[v["actor_id"]];need(v["original_rig_fingerprint_sha256"]==q["rig_fingerprint_sha256"] and v["required_misc_actual"]==q["original_misc"]
             and v["misc_packed_nonblank"] is True,"original rigid/joint and Misc fingerprint/pixel proof differs")
    a,b=plan["target_range"];rows=wc["rows"]
    need([q["ordinal"] for q in rows]==list(range(a,b+1)),"whole creative native every ordinal required")
    plants={};phy=plan["physical_policy"]
    for v in rows:
        i=v["ordinal"];need(v["native_sha256"]==nsha and v["pts"]==plan["target_first_pts"]+(i-a)*int(step)
            and matrix(v["camera"]["world_matrix"]) and finite(v["camera"]["lens_mm"]) and v["camera"]["lens_mm"]>0
            and v["global_shadows"] is True and v["explanatory_caption_or_overlay_visible"] is False
            and v["unintended_triangle_contacts"]==0,"actual current camera/lighting/no captions/contact/clock evidence differs")
        actors=v["actors"];need(set(actors)==set(reg) and set(v["props"])==set(plan["creative_prop_ids"]) and isinstance(v["intentional_contact_exceptions"],list),"all current native actors/props/physical state required")
        for k,q in actors.items():
            o=reg[k];need(q["rig_fingerprint_sha256"]==o["rig_fingerprint_sha256"] and matrix(q["root_world_matrix"])
                and set(q["native_joint_world"])==set(o["original_joint_ids"]) and all(matrix(z) for z in q["native_joint_world"].values())
                and str(q["misc_id"]) in o["original_misc"] and q["misc_pixel_sha256"]==o["original_misc"][str(q["misc_id"])]
                and type(q["visible"]) is bool,"stable actual native actor world/Misc/rig required")
            for side in ("left","right"):
                hand=q[side+"_hand"];foot=q[side+"_foot"]
                state=hand["contact_state"];pid=hand["prop_id"];own=hand["owner"]
                need(vector(hand["distal_endpoint_world_xyz"],3) and state in ("FREE","APPROACH","HELD","CONTACT","RELEASE","OCCLUDED","N/A")
                    and (pid is None or pid in v["props"]) and (own is None or own in actors),"actual native distal hand/prop ownership/contact missing")
                if state in ("OCCLUDED","N/A"):
                    need(text(hand["source_or_creative_exception_reason"]),"actual occluded/exception hand reason required");file_ref(root,hand["evidence"])
                if state in ("HELD","CONTACT","RELEASE"):
                    need(pid in v["props"] and (state!="HELD" or own==k==v["props"][pid]["owner"]),"actual named prop hand ownership disagrees")
                    if state=="RELEASE":
                        need(own==v["props"][pid]["owner"] and own!=k and text(hand["source_or_creative_release_cause_bound"]), "actual source/creative release owner must be free or transferred")
                    hit=hand["actual_mesh_contact"]
                    need(all(text(hit[j]) for j in ("hand_mesh","prop_mesh","measurement_method"))
                        and vector(hit["hand_surface_point_world"],3) and vector(hit["prop_surface_point_world"],3)
                        and type(hit["prop_polygon_index"]) is int and hit["prop_polygon_index"]>=0 and finite(hit["measured_closest_gap_m"])
                        and abs(math.dist(hit["hand_surface_point_world"],hit["prop_surface_point_world"])-hit["measured_closest_gap_m"])<=1e-4
                        and (0<hit["measured_closest_gap_m"] if state=="RELEASE" else 0<=hit["measured_closest_gap_m"]<=phy["max_contact_gap_m"]),
                        "actual deformed native hand/prop mesh contact and named surface gap out of authorized scope")
                if foot["phase"] in ("N/A","OTHER"):
                    need(text(foot["source_or_creative_exception_reason"]) and foot.get("evidence"),"actual foot exception evidence required")
                    file_ref(root,foot["evidence"])
                else:
                    sole=foot["evaluated_sole_xyz"];xy=foot["world_xy"]
                    need(foot["phase"] in ("PLANTED","LIFT","SWING","LAND","OTHER") and vector(sole,3) and vector(xy,2)
                        and finite(foot["surface_z"]) and finite(foot["sole_gap_z"])
                        and math.isclose(sole[2]-foot["surface_z"],foot["sole_gap_z"],abs_tol=1e-4)
                        and all(math.isclose(x,y,abs_tol=1e-4) for x,y in zip(sole[:2],xy)),"actual evaluated sole/ground world arithmetic absent")
                    if foot["phase"]=="PLANTED":
                        ray=foot["actual_sole_mesh_surface_contact"]
                        need(all(text(ray[j]) for j in ("sole_mesh","surface_mesh","measurement_method")) and vector(ray["sole_sample_world"],3)
                            and vector(ray["surface_hit_world"],3) and type(ray["surface_polygon_index"]) is int and ray["surface_polygon_index"]>=0
                            and all(math.isclose(x,y,abs_tol=1e-4) for x,y in zip(ray["sole_sample_world"],sole))
                            and math.isclose(ray["surface_hit_world"][2],foot["surface_z"],abs_tol=1e-4)
                            and all(math.isclose(x,y,abs_tol=1e-4) for x,y in zip(ray["surface_hit_world"][:2],xy))
                            and abs(foot["sole_gap_z"])<=phy["max_planted_absolute_gap_m"],
                            "actual planted evaluated sole mesh/contact ray gap exceeds scoped tolerance")
                        ref=foot["plant_reference_world_xy"];drift=foot["planted_drift_xy"]
                        need(vector(ref,2) and vector(drift,2) and all(math.isclose(x,y-z,abs_tol=1e-4) for x,y,z in zip(drift,xy,ref)),
                            "actual persistent planted-foot reference/drift absent")
                        need(math.hypot(*drift)<=phy["max_planted_drift_m"],"actual planted world drift exceeds source/creative scoped tolerance")
                        key=(k,side)
                        if key in plants:need(all(math.isclose(x,y,abs_tol=1e-4) for x,y in zip(ref,plants[key])),
                              "consecutive planted world reference reset without a real lift")
                        plants[key]=ref
                    else:plants.pop((k,side),None)
                if foot["phase"] in ("N/A","OTHER"):plants.pop((k,side),None)
        for k,vv in v["props"].items():need(text(k) and matrix(vv["world_matrix"]) and (vv["owner"] is None or vv["owner"] in actors) and text(vv["contact_state"]),"actual native prop world/contact absent")
        for x in v["intentional_contact_exceptions"]:
            need(x["source_event_id"] in M and text(x["reason"]) and x.get("evidence"),"actual authorized source/creative contact exception missing")
            file_ref(root,x["evidence"])
    # Each real saved raw frame from one current local native, exact own clock/hash, full decoded master parity.
    fr=read(root,c["actual_frame_manifest"]);need(fr["native_sha256"]==nsha and fr["provider"]=="ACTUAL_LOCAL_CREATIVE_V2"
      and fr["no_prior_or_other_provider_pixels"] is True and [q["ordinal"] for q in fr["rows"]]==list(range(a,b+1)),
       "current actual per-frame native rendered provenance incomplete or mixed")
    receipts={};last_completed=None
    expected_runtime=c["actual_render_runtime_sha256"];runtime=read(root,c["actual_render_runtime_manifest"])
    need(c["actual_render_runtime_manifest"]["sha256"]==expected_runtime and runtime["current_native_sha256"]==nsha
      and all(text(runtime[k]) for k in ("actual_blender_version","actual_render_device","actual_render_backend","actual_render_engine"))
      and is_sha(runtime["actual_renderer_executable_sha256"]) and is_sha(runtime["actual_driver_manifest_sha256"])
      and type(runtime["samples"]) is int and runtime["samples"]>0 and type(runtime["threads"]) is int and runtime["threads"]>0
      and tuple(runtime["dimensions"])==tuple(m["size"]) and ratio(runtime["fps"])==ratio(plan["target_fps"]),
      "actual renderer runtime/settings/native pin required")
    history=runtime.get("history_mode","EXACT_CURRENT_RUNTIME");need(history in ("EXACT_CURRENT_RUNTIME","CURRENT_NATIVE_BOUNDED_LEGACY_PR_R3"),"unsupported current runtime history mode")
    bounded_seen=set();admissions=[]
    if history=="CURRENT_NATIVE_BOUNDED_LEGACY_PR_R3":
        actual_log=file_ref(root,runtime["actual_current_exact_runtime_log"]).read_text(encoding="utf-8")
        observed=[json.loads(l.split(" ",1)[1]) for l in actual_log.splitlines() if l.startswith("ACTUAL_CURRENT_NATIVE_RENDER_RUNTIME_JSON ")]
        need(len(observed)==1 and digest(observed[0])==runtime["actual_current_exact_runtime_observation_sha256"]
          and runtime["current_exact_runtime_does_not_retroactively_assert_old_device_driver"] is True,
          "actual later current runtime log evidence required, no historical exact device inference")
        from creative_v2_legacy_observed import ACTUAL_PR_R3
        env_observation=read(root,runtime["actual_same_local_environment_provenance_observation"])
        need(env_observation["actual_current_native_sha256"]==nsha and set(env_observation["exact_original_receipt_sha256s"])==set(ACTUAL_PR_R3)
           and env_observation["actual_current_runtime_log_sha256"]==runtime["actual_current_exact_runtime_log"]["sha256"]
           and env_observation["same_current_private_workspace_native_and_settings_observed"] is True
           and env_observation["no_historical_driver_or_exact_utc_asserted"] is True and text(env_observation["actual_evidence_and_limits"]),
           "current actual same local native/provider/settings evidence missing; do not silently infer environment equivalence")
    for rf in fr["actual_native_chunk_receipts"]:
        chunk=read(root,rf)
        if chunk["schema"]==LEGACY_OBSERVED_SCHEMA:
            need(history=="CURRENT_NATIVE_BOUNDED_LEGACY_PR_R3" and chunk["actual_original_receipt"]["sha256"] not in bounded_seen,
                "historical bounded receipt must use explicit exact current legacy lane once")
            complete_bound=validate_legacy_pr_chunk(p,root,chunk,nsha,started,runtime)
            bounded_seen.add(chunk["actual_original_receipt"]["sha256"]);admissions.append((utc(chunk["actual_launch_interval_utc"][0]),complete_bound))
            last_completed=complete_bound if last_completed is None else max(last_completed,complete_bound)
            for q in chunk["rows"]:
                i=q["ordinal"];need(a<=i<=b and i not in receipts and q["pts"]==plan["target_first_pts"]+(i-a)*int(step),"historical current actual ordinal/PTS duplicate or mismatch")
                receipts[i]=(q,rf["sha256"])
            continue
        need(chunk["schema"]=="jax-creative-v2-current-native-chunk/1" and chunk["native_sha256"]==nsha
          and chunk["provider"]=="ACTUAL_LOCAL_CREATIVE_V2" and chunk["rows"] and chunk["actual_exit_code"]==0
          and chunk["actual_clean_reopened_native_sha256"]==nsha and chunk["actual_render_runtime_sha256"]==expected_runtime,"actual current renderer chunk native/provider wrong")
        logs=file_ref(root,chunk["actual_render_log"]).read_text(encoding="utf-8").splitlines()
        if history=="CURRENT_NATIVE_BOUNDED_LEGACY_PR_R3":check_exact_pr_runtime_log(chunk,root,runtime,nsha,"\n".join(logs))
        loaded=chunk["actual_loaded_native_log_path"];need(text(loaded) and Path(loaded).name==Path(c["native_scene"]["path"]).name
          and any("Read blend" in l and loaded in l for l in logs) and any(nsha in l and "ACTUAL" in l and "NATIVE" in l.upper() for l in logs),
          "actual current loaded native identity in render log missing")
        complete=utc(chunk["actual_render_completed_utc"])
        need(started<=utc(chunk["actual_render_started_utc"])<=complete,"current actual chunk completion chronology")
        admissions.append((utc(chunk["actual_render_started_utc"]),complete))
        last_completed=complete if last_completed is None else max(last_completed,complete)
        for q in chunk["rows"]:
            i=q["ordinal"];raw=file_ref(root,q["actual_raw_frame"])
            need(type(i) is int and a<=i<=b and i not in receipts and q["pts"]==plan["target_first_pts"]+(i-a)*int(step)
              and q["native_sha256"]==nsha and Path(q["actual_saved_log_path"]).name==raw.name
              and (q["actual_saved_log_path"]==str(raw) or (q["actual_saved_log_path"]==str(q["actual_raw_frame"]["path"])) or (text(chunk.get("original_output_path_relocation_reason")) and str(Path(q["actual_saved_log_path"]).parent)==chunk["actual_original_output_directory"]))
              and any("Saved:" in l and q["actual_saved_log_path"]==l.split("Saved:",1)[1].strip().strip("'\"") for l in logs)
              and image_rgb(raw,m["size"])==q["raw_rgb_sha256"],"actual current raw/PTS/decoded render save receipt mismatch")
            receipts[i]=(q,rf["sha256"])
    need(sorted(receipts)==list(range(a,b+1)),"actual current chunk receipt coverage incomplete")
    for i,(f,w) in enumerate(zip(fr["rows"],rows)):
        q,rs=receipts[f["ordinal"]]
        need(f["native_sha256"]==nsha and f["pts"]==w["pts"]==q["pts"] and f["raw_file_sha256"]==q["actual_raw_frame"]["sha256"]
          and f["actual_render_receipt_sha256"]==rs and f["actual_world_row_sha256"]==digest(w)
          and f["raw_rgb_sha256"]==q["raw_rgb_sha256"]==rgb[i],"current master raw RGB/world/native/clock/frame origin differs")
    # Every mapped causal moment has actual evaluated native evidence, including new camera/blocking.
    em=read(root,c["actual_event_witness"]);need(em["source_graph_sha256"]==p["intent_graph"]["sha256"] and em["creative_plan_sha256"]==p["creative_plan"]["sha256"]
       and em["native_sha256"]==nsha and [q["source_event_id"] for q in em["events"]]==list(M),"actual mapped creative event evidence incomplete")
    for q in em["events"]:
        u,v=M[q["source_event_id"]]["v2_ordinals"];edge=q["actual_key_ordinals"];need(edge and edge==sorted(set(edge))
          and min(edge)==u and max(edge)==v and M[q["source_event_id"]]["v2_beat_ordinal"] in edge and all(u<=i<=v for i in edge)
          and q["actual_world_row_sha256s"]==[digest(rows[i-a]) for i in edge] and q["actual_render_rgb_sha256s"]==[rgb[i-a] for i in edge]
          and text(q["actual_native_action_contact_story_observation"]),"actual native event chronology/world/RGB witness mismatch")
    # Only complete-scene progression is gated; compare both sides of internal creative cuts at the new V2 clock.
    cut=read(root,c["actual_internal_cut_evidence"])
    need(cut["native_sha256"]==nsha and cut["creative_plan_sha256"]==p["creative_plan"]["sha256"]
       and [q["first_right_ordinal"] for q in cut["cuts"]]==[q["first_right_ordinal"] for q in plan["internal_cuts"]],
       "actual internal creative cut evidence incomplete or stale")
    for rec,cp in zip(cut["cuts"],plan["internal_cuts"]):
        i=rec["first_right_ordinal"];left=rec["left_ordinals"];right=rec["right_ordinals"]
        need(left==list(range(i-len(left),i)) and right==list(range(i,i+len(right)))
          and min(3,i-a)<=len(left)<=min(5,i-a) and min(3,b-i+1)<=len(right)<=min(5,b-i+1)
          and rec["source_event_id"]==cp["source_event_id"]
          and rec["actual_render_rgb_sha256s"]==[rgb[j-a] for j in left+right]
          and rec["actual_world_row_sha256s"]==[digest(rows[j-a]) for j in left+right]
          and all(text(rec[k]) for k in ("actual_camera_and_gaze","actual_hand_foot_continuity","actual_prop_ownership_and_causal_state")),
          "actual current internal cut edge/world/RGB/continuity evidence mismatch")
    need(a==0 and cut["inbound_status"]=="NOT_APPLICABLE_INITIAL_SCENE", "later creative scene needs a separate verified approved predecessor and actual inbound boundary route")
    if history=="CURRENT_NATIVE_BOUNDED_LEGACY_PR_R3":
        from creative_v2_legacy_observed import ACTUAL_PR_R3
        need(bounded_seen==set(ACTUAL_PR_R3) and all(x[1]<=y[0] for x,y in zip(sorted(admissions),sorted(admissions)[1:])) and last_completed==utc(c["actual_final_render_latest_completion_bound_utc"])
          and c["actual_historical_completion_bound_not_exact"] is True,"exact four historical current receipts and conservative final completion bound required")
        # The future exact current chunks still retain their real exact times/device.
    else:
        need(not bounded_seen and last_completed==utc(c["actual_final_render_completed_utc"]), "exact current final rendered chunk completion required")
    return wc,fr

def failure_witness(failed,root,oldnative):
    r=read(root,failed["actual_readback_witness"]);log=file_ref(root,r["actual_readback_log"]).read_text(encoding="utf-8")
    return (r["actual_previous_native_sha256"]==sha(oldnative) and r["actual_ordinal"]==failed["ordinal"] and r["actual_pts"]==failed["pts"]
      and r["actual_failed_measurement"]==failed["actual_failed_measurement"] and isinstance(r["actual_measurement_values"],dict) and bool(r["actual_measurement_values"])
      and "Read blend" in log and oldnative.name in log and sha(oldnative) in log and "ACTUAL" in log)

def issue_contract(p,root,nsha,E,plan,started):
    jj=read(root,p["issues"]);need(jj["current_native_sha256"]==nsha and isinstance(jj["issues"],list),"current scoped issue register")
    issues=jj["issues"];need(len({v["issue_id"] for v in issues})==len(issues),"duplicate issues")
    if not issues:need(text(jj.get("actual_no_issue_reason")),"no issue inventory rationale")
    people=p["authority"];frames={q["ordinal"]:q for q in read(root,p["candidate"]["actual_frame_manifest"])["rows"]}
    mapping={q["source_event_id"]:q for q in plan["event_map"]};last=started
    for v in issues:
        need(v["status"]=="RESOLVED" and v["source_event_id"] in E and v["current_native_sha256"]==nsha and text(v["actual_resolution"]),
          "open material issue or stale current event/native")
        before=file_ref(root,v["before"]);after=file_ref(root,v["after"])
        i=v["current_actual_event_ordinal"];u,w=mapping[v["source_event_id"]]["v2_ordinals"]
        need(v["before"]["sha256"]!=v["after"]["sha256"] and u<=i<=w and v["current_actual_render_rgb_sha256"]==frames[i]["raw_rgb_sha256"]
             and v["current_actual_world_row_sha256"]==frames[i]["actual_world_row_sha256"]
             and image_rgb(after)==frames[i]["raw_rgb_sha256"] and v["before_actual_event_ordinal"]==i
             and v["before_actual_pts"]==frames[i]["pts"] and is_sha(v["before_actual_native_sha256"]) and v["before_actual_native_sha256"]!=nsha,
             "issue actual before/after not current mapped event/world/render proof")
        origin=read(root,v["before_actual_origin_receipt"])
        need(origin["actual_native_sha256"]==v["before_actual_native_sha256"] and origin["ordinal"]==i and origin["pts"]==frames[i]["pts"]
            and origin["source_event_id"]==v["source_event_id"] and origin["before_evidence_sha256"]==v["before"]["sha256"]
            and utc(origin["actual_observed_utc"])<=utc(v["reported_utc"]),
            "actual prior issue origin native, event, ordinal and timestamp mismatch")
        oldnative=file_ref(root,origin["actual_previous_native"]);need(oldnative.suffix==".blend" and sha(oldnative)==v["before_actual_native_sha256"],"actual prior issue native identity mismatch")
        if v["before_kind"]=="RENDERED_IMAGE":
            oldlog=file_ref(root,origin["actual_previous_render_log"]).read_text(encoding="utf-8").splitlines()
            path=origin["actual_prior_saved_path"]
            need(Path(path).name==before.name and any("Saved:" in l and path==l.split("Saved:",1)[1].strip().strip("'\"") for l in oldlog)
                and any("ACTUAL" in l and "NATIVE" in l.upper() and v["before_actual_native_sha256"] in l for l in oldlog)
                and image_rgb(before)==origin["actual_prior_raw_rgb_sha256"]==v["before_actual_render_rgb_sha256"],
                "prior issue actual rendered native/log/image origin not exact")
        elif v["before_kind"]=="NATIVE_PHYSICAL_FAIL":
            failed=read(root,v["before"])
            # Genuine pre-render failure from the previous native. No fake prior rendered frame or still.
            need(failed["actual_native_sha256"]==v["before_actual_native_sha256"] and failed["ordinal"]==i and failed["pts"]==frames[i]["pts"]
              and failed["source_event_id"]==v["source_event_id"] and failed["actual_native_physical_failure"] is True
              and failed["prior_render_exists"] is False and text(failed["actual_failed_measurement"])
              and failed["actual_readback_witness"] and failure_witness(failed,root,oldnative),"prior issue actual native physical failure proof missing")
        else:need(False,"unsupported actual before evidence type")
        basis=digest(bare(v,"retests"));ret=v["retests"];last=max(last,role_reviews({"reviews":ret},people,basis,max(started,utc(v["reported_utc"])),root))
    return last

def final_render_safe_boundary(p,root):
    c=p["candidate"];rw=read(root,c["actual_render_runtime_manifest"])
    return utc(c["actual_final_render_latest_completion_bound_utc"] if rw.get("history_mode")=="CURRENT_NATIVE_BOUNDED_LEGACY_PR_R3" else c["actual_final_render_completed_utc"])

def cold_contract(p,root,normal,plan,E,a,started):
    c=read(root,p["cold_review"]);viewer=c["viewer_id"];need(distinct([viewer,a["producer"],a["qa5"],a["root"]]),"genuine separate cold viewer required, not source-aware/producers")
    clip=file_ref(root,c["actual_viewed_clip"]);need(sha(clip)==sha(normal),"cold viewer must watch exact current actual 1x silent master")
    need(c["actual_playback_1x"] is True and c["audio_off"] is True and c["explanatory_captions_hidden"] is True
         and c["viewing_method"]=="real_player" and c["source_unexposed"] is True and c["prior_frames_or_overview_seen"] is False
         and c["expected_answers_or_script_seen"] is False and c["not_producer_or_source_aware"] is True,
         "genuine unexposed actual 1x silent/no-caption viewer attestation required")
    raw=read(root,c["raw_answers"]);need(raw["viewer_id"]==viewer and raw["actual_clip_sha256"]==sha(normal) and raw["questions"] in (COLD_Q,COLD_Q_VI)
         and set(raw["answers"])==set(COLD_Q) and all(text(v) for v in raw["answers"].values()),"neutral exact Q1–Q7 raw answers on current clip required")
    att=read(root,c["actual_cold_viewer_attestation"]);watch=read(root,c["actual_viewing_receipt"])
    need(att["viewer_id"]==viewer and att["actual_clip_sha256"]==sha(normal)
      and att["source_unexposed"] is True and att["prior_frames_or_overview_seen"] is False
      and att["expected_answers_or_script_seen"] is False and att["not_producer_or_source_aware"] is True,
      "separate actual cold viewer exposure attestation required")
    begin=utc(watch["actual_play_start_utc"]);viewed=utc(c["actual_viewed_utc"]);ans=utc(raw["raw_answers_locked_utc"])
    need(watch["viewer_id"]==viewer and watch["actual_clip_sha256"]==sha(normal) and watch["actual_watched_entire_scene"] is True
        and watch["audio_off"] is True and watch["explanatory_captions_hidden"] is True and Fraction(watch["playback_speed"])==1
        and watch["viewing_method"]=="real_player" and watch["no_replay_before_answers"] is True
        and started<=begin and utc(att["actual_attested_utc"])<=begin<viewed==utc(watch["actual_play_end_utc"])<=ans,
        "actual full first-pass cold viewer watching attestation or chronology differs")
    need((viewed-begin).total_seconds()+0.25>=float(Fraction(plan["target_range"][1]-plan["target_range"][0]+1,1)/ratio(plan["target_fps"])),
        "actual first-pass viewing time shorter than complete 1x creative scene")
    score=read(root,c["source_aware_scoring_after_reveal"]);reveal=utc(score["expected_reveal_utc"]);scored=utc(score["actual_scored_utc"])
    need(started<=final_render_safe_boundary(p,root)<=begin and viewed<=ans<reveal<=scored and score["raw_answers_sha256"]==c["raw_answers"]["sha256"]
      and score["actual_clip_sha256"]==sha(normal) and score["source_graph_sha256"]==p["intent_graph"]["sha256"]
      and score["scorer_id"]==a["qa5"] and score["scorer_id"]!=viewer,"cold raw answers must be immutable before expected reveal; separate source-aware scorer")
    values=score["rubric"];need(set(values)==set(RUBRIC),"six actual rubric criteria")
    n=0
    for k,v in values.items():
        need(type(v["score"]) is int and 0<=v["score"]<=2 and text(v["reason"])
            and v["actual_question_ids"] and set(v["actual_question_ids"])<=set(COLD_Q)
            and v["source_event_ids"] and set(v["source_event_ids"])<=set(E),"cold rubric reason/actual answer/source event binding required")
        need(k not in CRITICAL or v["score"]==2,"critical cold meaning/action/cause/outcome/comedy not understood")
        n+=v["score"]
    need(n>=10 and type(score["humor"]) is int and 2<=score["humor"]<=3 and score["material_misunderstanding"] is False,
        "cold comprehension or humor not accepted; revise scene, not captions/audio")
    return scored

def technical(p,root):
    a=authority(p);base=confirm_baseline(p,root);source,fps,_=source_media(p,root)
    graph,plan,ep,registry,E,M,step,delta=plan_contract(p,root,source,fps);start,scope_review=scope_contract(p,root,a)
    c,nsha,m,rgb,normal=own_media(p,root,plan,step);native_and_render(p,root,plan,registry,M,step,c,nsha,m,rgb,start)
    return {"authority":a,"graph":graph,"plan":plan,"event_index":E,"candidate_native_sha256":nsha,
      "normal":normal,"actual_frames":len(rgb),"episode_planned_delta_seconds":str(delta),"actual_started_utc":start,"scope_reviewed_utc":scope_review}

def final(p,root,t):
    c=p["candidate"];a=t["authority"];last_retest=issue_contract(p,root,t["candidate_native_sha256"],t["event_index"],t["plan"],t["actual_started_utc"])
    cold_time=cold_contract(p,root,t["normal"],t["plan"],t["event_index"],a,t["actual_started_utc"])
    basis=digest(bare(p,"reviews"));reviews=p["reviews"]
    needed={"source_video":p["source"]["video"]["sha256"],"source_context_normal":p["source"]["context_normal_silent"]["sha256"],
       "source_context_slow":p["source"]["context_slow_silent"]["sha256"],"source_intent_graph":p["intent_graph"]["sha256"],
       "creative_plan":p["creative_plan"]["sha256"],"episode_plan":p["episode_plan"]["sha256"],"native_scene":c["native_scene"]["sha256"],
       "current_world":c["native_world_track"]["sha256"],"actual_frames":c["actual_frame_manifest"]["sha256"],
       "current_normal":c["normal_silent_master"]["sha256"],"current_slow":c["slow_silent_master"]["sha256"],
       "actual_event_witness":c["actual_event_witness"]["sha256"],"actual_internal_cuts":c["actual_internal_cut_evidence"]["sha256"],"current_issues":p["issues"]["sha256"],"cold_review":p["cold_review"]["sha256"]}
    legacy=read(root,c["actual_render_runtime_manifest"]).get("history_mode")=="CURRENT_NATIVE_BOUNDED_LEGACY_PR_R3"
    if legacy:needed["actual_runtime_manifest"]=c["actual_render_runtime_manifest"]["sha256"]
    for v in reviews:
        if legacy:
            need(v["actual_legacy_bounded_provenance_acknowledged"] is True and tuple(v["actual_historical_runtime_unknown_fields"])==LEGACY_UNKNOWNS
                and text(v["actual_legacy_current_same_native_raw_log_evidence_review"]),"actual independent reviewers must explicitly acknowledge historical unknown fields, not fabricated device/time")
        need(v["evidence_hashes"]==needed and v["actual_source_aware"] is True and v["actual_full_normal_slow_chronological_scene_review"] is True
             and v["actual_physics_native_rig_misc_and_event_intent_review"] is True and v["actual_cold_result_review"] is True
             and v["actual_no_caption_or_audio_rescue"] is True and not v["open_issues"],"actual whole current source-aware/cold review evidence differs")
    role_reviews(p,a,basis,max(cold_time,last_retest,t["scope_reviewed_utc"],t["actual_started_utc"]),root)
    return basis

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("mode",choices=["technical","final"])
    ap.add_argument("--packet",type=Path,required=True);ap.add_argument("--root",type=Path,required=True);z=ap.parse_args()
    try:
        root=z.root.resolve();p=json.loads(z.packet.read_text(encoding="utf-8"));t=technical(p,root)
        r={"status":"CREATIVE_V2_TECHNICAL_EVIDENCE_STRUCTURE_PASS_NOT_VISUAL_APPROVAL","native_sha256":t["candidate_native_sha256"],
           "actual_frames":t["actual_frames"],"episode_planned_delta_seconds":t["episode_planned_delta_seconds"]}
        if z.mode=="final":
            r.update(status="CREATIVE_V2_EVIDENCE_AND_DUAL_REVIEW_STRUCTURE_PASS_NOT_AUTOMATED_VISUAL_JUDGMENT",
                     evidence_basis_sha256=final(p,root,t))
        print(json.dumps(r,indent=2));print("Trust boundary: real native/render receipts, source-aware independent QA5/root and actual unexposed viewer must be authentic; code cannot authenticate people, cognitive exposure or artistry.",file=sys.stderr)
        return 0
    except (Blocked,ValueError,KeyError,TypeError,OSError,ArithmeticError,subprocess.SubprocessError) as e:
        print("BLOCKED:",e,file=sys.stderr);return 2

if __name__=="__main__":sys.exit(main())

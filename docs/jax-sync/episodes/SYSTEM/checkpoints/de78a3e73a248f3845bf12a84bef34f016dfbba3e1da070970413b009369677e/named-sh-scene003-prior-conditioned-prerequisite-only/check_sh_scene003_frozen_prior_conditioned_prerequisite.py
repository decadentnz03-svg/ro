#!/usr/bin/env python3
"""Named actual source-only SH Scene003 prerequisite through genuine frozen prior Scene002.
Prior material companion applies solely to the original previous Scene002 scope; no current
source/native/asset bypass, no BUILD authorization or START or actual scene approval.
"""
from pathlib import Path
import argparse,copy,hashlib,importlib,json,sys,subprocess

PRIOR_COMPANION="f78c447c0d3df2eecc79454171a9b5ac424ab6b88f88c6f6b5d102d524f6d20b"
EP="SUPERHERO";SC="SUPERHERO-SCENE003"
OLD=("SUPERHERO-V1-SCENE002-R3g-ACTUAL-FULL-DUAL-WHOLE-AND-INBOUND-PENDING-FINAL-CANONICAL.json","546b8e531449b351dcb63f25058106b412c573fdbfe280c4f01b415be52af9b8")
RELEASE=("scene002/qa-R3g-cloud-current/actual-final-scene002-current-R3g-official-conditioned-release-receipt.json","0ba7d7d3c206b7a3ca286f112b0e0a20e5985a497cd4be227c77e21671436de7")
GATE=("scene002/actual-current-source-material-revalidation-private/ACTUAL-current-material-conditioned-SCENE002-final-scene-f78c447c-execution-receipt.json","442e226d260e87ac58928946fe05090a78b68b17c32023782935cf101379e469")
LOG="b3ceb41173cbccb5fbbc8f4d515f13896adfb46bf6b6effcaaffd2460f7a4f8b"
WHOLE="c9922521f845310a0b2146ba3635416003aab6e9970b0fe67cd91ad93fa9f438"
INBOUND="4b1c54e7e76ad13e67e0a7aa5d80751ff083133a2ff232048472e9597b9966a9"
DRAFT=("SUPERHERO-V1-SCENE003-current-source-only-DRAFT-R3-exact-distinct-prior-authored-reuse-not-authorized.json","54d28af370bb9e37206c49a4c5a378bdded05b376d616330db9a1ad90f6d1418")
INTERMEDIATE=("SUPERHERO-V1-SCENE003-current-source-only-DRAFT-R3-global-partition-immutable-not-authorized.json","51142ea4e5da65daf20c2f0dd2264717f9c127e2d34298954bb6b32cf73af561")
SPEC="b3c3aeeacfbc16b0766d56ec56974346addde8862475b8181ac413c6b944727d"
SOURCE_SHEET="92c8d709138af8cfdbc15c7d080d25765c326c616318f8ea0836f515e59a7211"
QA=("scene003/ACTUAL-QA5-independent-SCENE003-R3-distinct-authored-reuse-source-only-material-delta-receipt.json","7cf6241f0d497e40a4a4aa898045822741d2ad5c3d2c45b05fdf38a77a3174be")
ROOT=("scene003/ACTUAL-ROOT-independent-SCENE003-R3-distinct-authored-reuse-source-only-material-delta-receipt.json","5e01a8ca40019889473e0cb92e394a5afa6c86a19ecc0906b09859f2bdb3ad4c")
OLD_QA=("scene003/ACTUAL-QA5-independent-SCENE003-R3-original-source-only-direction-material-Misc-preflight-receipt.json","d1e65e4f5149d44d6655b6060c7367dda6d53cf8f2447659749a324316f6de56")
OLD_ROOT=("scene003/ACTUAL-ROOT-independent-SCENE003-R3-original-source-only-direction-material-Misc-preflight-receipt.json","644d609a0d6e628279910c5d03e94eb573c04830dc0d73cecfcafc57496f5552")
REUSE={
 "SH3-REUSE-BANK":("SH2-BANK",33,"617e6eaa6e485350212460f28e8729f941e7e3120be04b09e0797023f2457d9f"),
 "SH3-REUSE-CITY":("SH2-CITY",405,"2d785734208717a5f2d3c094bb735f608e7cc96cec07a714dff27bf0ec009004"),
 "SH3-REUSE-CONFETTI":("SH2-FX",12,"bd6a0289de9bd219e346203dbc59aa22c654a58ca7b4760bce6ab46584148b07")
}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(p):return json.loads(p.read_text())
def pair(x):return {"path":x[0],"sha256":x[1]}
def bare(x):return {k:x[k] for k in ("path","sha256")}
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def load_prior(path,canonical):
    path=path.resolve();need(sha(path)==PRIOR_COMPANION,"exact prior material-only companion bytes mismatch")
    sys.path.insert(0,str(path.parent))
    a=importlib.import_module("check_current_sh_scene02_material_revalidation")
    need(Path(a.__file__).resolve()==path,"prior scoped companion import path differs")
    return a,a.load_canonical(canonical)

def verify_ledger_change(a,c,old,inter,new):
    need(new["episode"]==EP and new["source"]["video"]["sha256"]==a.SOURCE and new["authority"]==old["authority"]
         and c.basis(c.scene_preflight_record(new))==a.PREFLIGHT,"current original global/source authority changed")
    need(new["scenes"][:2]==old["scenes"][:2] and new["shots"][:15]==old["shots"][:15]
         and new["assets"][:len(old["assets"])]==old["assets"] and all(new[k]==old[k] for k in ("cuts","issues","scene_boundaries")),"prior official records or original asset prefix changed")
    need(set(new)==set(old)==set(inter) and all(new[k]==old[k] for k in new if k not in ("assets","shots","scenes")),"noncurrent global/prior ledger changed")
    need(len(new["scenes"])==len(old["scenes"]) and len(new["shots"])==len(old["shots"]) and new["scenes"][:2]+new["scenes"][3:]==old["scenes"][:2]+old["scenes"][3:],"noncurrent scene changed")
    now=new["scenes"][2]
    need((now["id"],now["first"],now["last"],now["lead_in"],now["payoff"])==(SC,250,393,{"first":246,"last":249},{"first":394,"last":397})
         and now["intent_sheet"]["sha256"]==SOURCE_SHEET and not now["v1_attempts"] and not now["v2_attempts"] and now["v1"] is None and now["v2"] is None
         and all(v is None for s in new["shots"] if s["id"] in now["shot_ids"] for v in (s["v1"],s["v2"])),"wrong exact source-only new scene/range/authority")
    need(c.basis(c.scene_record(new,new["scenes"][1],"V1"))==WHOLE and c.basis(c.scene_spec_record(new,now))==SPEC,"prior current whole/current source spec changed")
    boundary=next(x for x in new["scene_boundaries"] if x["version"]=="V1" and x["right_scene"]==new["scenes"][1]["id"])
    need(c.basis(c.boundary_record(new,boundary))==INBOUND,"previous source inbound signed basis changed")
    # Exact asset-only delta from already directly reviewed source and exact literal-corrected draft.
    need(new["scenes"]==inter["scenes"] and all(new[k]==inter[k] for k in new if k not in ("assets","shots")) and new["assets"][:len(inter["assets"])]==inter["assets"] and len(new["assets"])==len(inter["assets"])+3,"new source-only reuse delta exceeds current approved shape")
    changed=[];replace={v[0]:k for k,v in REUSE.items()}
    for x,y in zip(inter["shots"],new["shots"]):
        if x!=y:
            z=copy.deepcopy(x);z["asset_ids"]=[replace.get(k,k) for k in x["asset_ids"]]
            need(z==y,"new shot delta not exact current asset ID substitutions")
            changed.append(x["id"])
    need(changed==["SUPERHERO-S019","SUPERHERO-S020","SUPERHERO-S022"],"new source-only three shot asset delta")
    used={k for sh in new["shots"] if sh["id"] in now["shot_ids"] for k in sh["asset_ids"]}
    need(set(REUSE)<=used and not used.intersection(a.COUNTS),"missing prior historical asset alias inherited by current scene")

def verify_prior_and_new(a,c,root,new):
    old=load(a.read_ref(root,pair(OLD)));inter=load(a.read_ref(root,pair(INTERMEDIATE)))
    verify_ledger_change(a,c,old,inter,new)
    rel=load(a.read_ref(root,pair(RELEASE)));gate=load(a.read_ref(root,pair(GATE)))
    need((rel["episode"],rel["scene_id"],rel["version"],rel["actual_gate_exit_code"])==(EP,"SUPERHERO-SCENE002","V1",0)
         and bare(rel["actual_root_and_QA5_signed_final_ledger"])==pair(OLD) and rel["actual_final_whole_basis_sha256"]==WHOLE and rel["actual_final_inbound_basis_sha256"]==INBOUND
         and bare(rel["actual_final_conditioned_checker_receipt"])==pair(GATE) and rel["actual_final_conditioned_checker_log"]["sha256"]==LOG
         and rel["historical_missing_document_exact_hash_equivalence_claim"] is False and rel["actual_source_revalidation_covers_only_exact_approved_current_four_asset_materials_and_source_manifest"] is True
         and rel["next_scene_not_automatically_authorized"] is True and rel["no_scene003_native_started"] is True,"actual prior exact official release scope")
    need(gate["actual_gate_exit_code"]==0 and gate["actual_scene_gate_structural_pass"] is True and gate["exact_adapter_sha256"]==PRIOR_COMPANION and gate["actual_final_dual_signed_ledger_sha256"]==OLD[1] and gate["actual_whole_basis_sha256"]==WHOLE and gate["actual_inbound_basis_sha256"]==INBOUND and gate["actual_log"]["sha256"]==LOG,"actual prior conditioned gate did not pass")
    for r in a.byte_refs(rel):a.read_ref(root,r)
    need("SCENE STRUCTURE/MEDIA/TIMING CHECKS PASS" in a.read_ref(root,gate["actual_log"]).read_text(),"actual prior gate log did not pass")
    # Re-read exact prior current material-only scope on the actual frozen final ledger (not expanded current asset list).
    material,original=a.current_material(c,root,old);a.bind_final_media(root,old,material)
    # New independently approved source-only delta and original source direction preflight reviews.
    prevqa=load(a.read_ref(root,pair(OLD_QA)));prevroot=load(a.read_ref(root,pair(OLD_ROOT)))
    need(prevqa["role"]=="qa5" and prevqa["reviewer"]==new["authority"]["qa5"] and prevqa["decision"]=="PASS_SOURCE_ONLY_DIRECTION_AND_PREFLIGHT"
         and prevqa["actual_exact_current_source_intent"]["sha256"]==SOURCE_SHEET and prevqa["actual_no_current_scene003_native_or_attempt_or_START"] is True and prevqa["formal_BUILD1_or_native_or_scene_PASS"] is False
         and prevroot["role"]=="root" and prevroot["reviewer"]==new["authority"]["root"] and prevroot["decision"]=="PASS_SOURCE_ONLY_DIRECTION_AND_PREFLIGHT" and prevroot["actual_current_source_intent"]["sha256"]==SOURCE_SHEET and prevroot["actual_exact_current_source_only_draft"]["sha256"]==INTERMEDIATE[1] and prevroot["actual_QA5_source_only_preflight_receipt"]["sha256"]==OLD_QA[1]
         and prevroot["actual_no_current_scene003_native_or_attempt_or_START"] is True and prevroot["formal_BUILD1_or_native_or_scene_PASS"] is False,"genuine source-only direction proof changed")
    for r in [*a.byte_refs(prevqa),*a.byte_refs(prevroot)]:a.read_ref(root,r)
    q=load(a.read_ref(root,pair(QA)));rr=load(a.read_ref(root,pair(ROOT)))
    for role,record in (("qa5",q),("root",rr)):
        need(record["role"]==role and record["reviewer"]==new["authority"][role] and record["decision"]=="PASS" and bare(record["actual_new_source_only_draft"])==pair(DRAFT) and record["actual_current_source_spec_basis_sha256"]==SPEC and record["actual_global_preflight_basis_sha256"]==a.PREFLIGHT and record["actual_previous_whole_scene_basis_sha256"]==WHOLE and record["actual_current_unchanged_source_sheet"]["sha256"]==SOURCE_SHEET and record["actual_prior_official_release"]["sha256"]==RELEASE[1] and record["actual_prior_official_conditioned_gate"]["sha256"]==GATE[1] and record["exact_old20_asset_prefix_preserved"] is True and record["no_historical_equivalence"] is True and record["no_native_import_or_edit"] is True and record["no_BUILD_START_or_whole_scene_release"] is True,"genuine current source-only reuse delta receipt")
        for x in a.byte_refs(record):a.read_ref(root,x)
    need(rr["actual_QA5_delta_receipt_sha256"]==QA[1] and rr["actual_root_source_only_direction_receipt_sha256"]==OLD_ROOT[1] and rr["actual_utc"]>=q["actual_utc"],"current genuine independent delta chronology")
    sheet=load(a.read_ref(root,new["scenes"][2]["intent_sheet"]));prior=sheet["approved_previous_scene_frozen_base"]
    need(prior["prior_exact_signed_ledger"]==pair(OLD) and prior["prior_release"]==pair(RELEASE) and prior["actual_prior_native_sha256"]==a.NATIVE and prior["prior_whole_basis"]==WHOLE and prior["prior_inbound_basis"]==INBOUND,"exact current source sheet prior lineage")
    prior_manifest=load(a.read_ref(root,material["fresh_current_canonical_source_manifest"]))
    current_manifest=load(a.read_ref(root,sheet["source_context"]["frames"]))
    pm={x["ordinal"]:x for x in prior_manifest["rows"]};cm={x["ordinal"]:x for x in current_manifest["rows"]}
    need(list(cm)==list(range(246,398)) and len(pm)==156,"current exact source partition")
    for i in range(246,250):
        need(pm[i]["source"]["sha256"]==cm[i]["source"]["sha256"] and pm[i]["source_pts"]==cm[i]["source_pts"] and pm[i]["elapsed"]==cm[i]["elapsed"],"prior original source edge differs")
        a.read_ref(root,pm[i]["source"]);a.read_ref(root,cm[i]["source"])
    catalog=load(a.read_ref(root,material["actual_native_current_catalog_and_source_anchor_map"]))
    assets={v["id"]:v for v in new["assets"]};old_assets={v["id"]:v for v in old["assets"]}
    for newid,(oldid,count,pin) in REUSE.items():
        asset=assets[newid];need(asset["origin"]=="authored" and asset["download_or_model"]["sha256"]==pin,"new current distinct reuse record identity")
        w=load(a.read_ref(root,asset["download_or_model"]))
        need(w["current_episode"]==EP and w["current_source_scene"]==SC and w["current_new_asset_id"]==newid and w["prior_immutable_old_asset_id"]==oldid and w["prior_original_old_asset_record_unchanged"]==old_assets[oldid] and w["historical_original_asset_doc_not_reconstructed"] is True and w["actual_prior_official_release"]["sha256"]==RELEASE[1] and w["actual_prior_conditioned_official_final_gate"]["sha256"]==GATE[1] and w["actual_prior_exact_signed_ledger"]["sha256"]==OLD[1] and w["actual_prior_whole_scene_basis"]==WHOLE and w["actual_exact_prior_current_native"]["sha256"]==a.NATIVE and w["actual_prior_current_authored_native_catalog"]["sha256"]==a.CATALOG,"actual distinct current reused resource scope")
        for x in a.byte_refs(w):a.read_ref(root,x)
        oldcat=catalog["authored_asset_ids"][oldid];names=w["actual_current_reuse_selected_named_objects"]
        need(w["prior_actual_catalog_named_object_count"]==oldcat["count"] and w["prior_actual_catalog_objects_digest_sha256"]==oldcat["objects_digest_sha256"] and len(set(names))==len(names)==count and set(names)<=set(oldcat["actual_named_objects"]) and digest({n:catalog["actual_objects"][n] for n in names})==w["actual_current_reuse_selected_object_records_sha256"],"actual current selected prior native catalog subset changed")
        for x in w["actual_current_source_original_ordinals_and_bytes"]:
            i=x["ordinal"];need(250<=i<=393 and bare(x["source"])==cm[i]["source"],"current reuse source original frame not exact current context");a.read_ref(root,x["source"])
    return material,original

def main():
    import jsonschema
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("ledger",type=Path);p.add_argument("--canonical-directory",type=Path,required=True);p.add_argument("--prior-companion",type=Path,required=True)
    args=p.parse_args();root=args.ledger.resolve().parent
    need(args.ledger.name==DRAFT[0] and sha(args.ledger)==DRAFT[1],"only exact currently dual source-only reviewed Scene003 draft; no start or final modes")
    a,c=load_prior(args.prior_companion,args.canonical_directory)
    new=load(args.ledger);schema=load(args.canonical_directory/"scene_ledger.schema.json")
    jsonschema.Draft202012Validator(schema,format_checker=jsonschema.FormatChecker()).validate(new)
    material,original=verify_prior_and_new(a,c,root,new)
    # Same original prior material gate class; asset substitution stays active only during prior Scene002 spec.
    # Current Scene003 actual source/asset checks and prior whole/inbound remain unchanged canonical.
    g=a.build_gate(c,new,root,material,original);g.preflight();prior=g.prerequisites("V1",SC)
    print(json.dumps({"status":"ACTUAL_CURRENT_SH_SCENE003_PREREQUISITES_STRUCTURAL_PASS_ONLY","scene_id":SC,"scene_first":250,"scene_last":393,"scene_spec_basis_sha256":SPEC,"original_prior_whole_basis":WHOLE,"original_prior_inbound_basis":INBOUND,"actual_current_source_only_draft_sha256":DRAFT[1],"prerequisites":prior,"actual_BUILD_START_or_native_or_scene_PASS":False,"historical_missing_document_equivalence_claim":False},ensure_ascii=False,indent=2))

if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,subprocess.SubprocessError) as e:
        print("BLOCKED: "+str(e),file=sys.stderr);sys.exit(2)

#!/usr/bin/env python3
"""Named V1 Scene002 recovery companion; never reconstruct unavailable historical bytes."""
import argparse
import copy
import hashlib
import importlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

CANONICAL = {
    "check_scene_ledger.py": "d290256f8af4bba40b9e9636098268fbf86f7367b3e444c4d3703d8264c1930c",
    "check_ledger.py": "568d651f8cd240fa42d3aa792fd563378db7a7af8efaf4f34b8f056285ce5500",
    "scene_ledger.schema.json": "274aef8dcfefbd111ecc4ed76294050a8be6accfed96b34fd31b488f050b474a",
}
EPISODE, SCENE = "SUPERHERO", "SUPERHERO-SCENE002"
START_LEDGER = ("SUPERHERO-V1-SCENE002-actual-START-ledger.json",
                "9a21426f3d82b8e25e28945602053f41d73fa433c63cde09f72e1c159e24a64e")
SOURCE = "1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133"
SOURCE_SHEET = "7ee1d0e30f555a5fc4020e4af359881597f8f126477b5208189fbf130a9898f5"
SCOPE = "872df8ef1e58cf2ac08c30d76045d9aaa73c2d53babd3d68c3f8efbf11cd5c34"
START = "491df29f34a66914c5e52fda3b30fddc7dc5bc50f89287a9d98d5fd71c2d4338"
NATIVE = "5b4bea8e52515414a740862c1c263635eda2d4d876fe13b90a29bedae9cb2f9b"
PRIOR_RELEASE = "9e529f631e9df7bf74912d5b1acfa5762cc7b676310824ac001fe3dc34393829"
PREFLIGHT = "7e7bb3437611915ba7d12d384d254b4841fec2e1b1b45a24167b89b3d3131615"
PRIOR_BASIS = "a5a4a032c274208a543f2d553d061f7390542544703af1ac3100eb923b78d1f0"
SPEC = "d45b6e1e088cbc4e3304d1bc94e68ca55ad0144e087958a04705f147e7d55c19"
DIRECTORY = "scene002/actual-current-source-material-revalidation-private/"
CANDIDATE = (DIRECTORY + "actual-current-source-material-complete-revalidation-candidate-UNREVIEWED.json",
             "6cb932601f6b06e281676495137d8ba623238aa6c6536559b4de9b1ecb8be438")
REVIEWS = {
    "root": (DIRECTORY+"ACTUAL-ROOT-independent-current-source-material-revalidation-receipt.json",
             "5d35b3445957370a93207755dbc01f0e887f945661e2df04c95dae0ef41d2c78"),
    "qa5": (DIRECTORY+"ACTUAL-QA5-independent-current-source-material-revalidation-receipt.json",
            "315eca38bd0bff3059710433cff644001a307e15a53976c776cdfd9d2b92c1d1")
}
CATALOG = "eebb3160707bae427a68d628a75da7aa5d25aada1ce04e287fb54f0e6d71c0e6"
MEDIA = ("scene002/qa-R3g-cloud-current/actual-media-ready.json",
         "a5a0f5fcaaeb57d30f37ffb940c2c8c48f1fc7bcb19aeb4ccf2193ae812ee538")
FRESH_MANIFEST = "09230ed679244a6feefea1db1f91ada898b5fc32c4ae566e30d689dfbed13760"
OLD_ENV = ("scene002/scene002-authored-environment-plan.json",
           "94a9887785538ef5b492a79656e3e3eaeeede438b2dbce70d3545099181b2b39")
OLD_MANIFEST = ("private-source/scene002-context/scene002-source-context-exact-manifest.json",
                "db845e79e7c3c5ffa5694b79ecf6866d4cf854910eea56a51871bf2600aca51b")
COUNTS = {"SH2-BANK":33,"SH2-CITY":405,"SH2-POLICE-CAR":27,"SH2-FX":45}
ANCHORS = [102,110,116,132,145,150,158,171,182,183,198,199,216,225,249]

def need(ok, msg):
    if not ok: raise ValueError(msg)

def sha(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def ref(pair):
    return {"path":pair[0],"sha256":pair[1]}

def bare(r):
    return {k:r[k] for k in ("path","sha256")}

def read_ref(root, record):
    p=(root/record["path"]).resolve()
    need(not Path(record["path"]).is_absolute() and p.is_relative_to(root)
         and p.is_file(), "missing/out-of-scope actual evidence: "+record["path"])
    need(sha(p)==record["sha256"], "actual evidence hash changed: "+record["path"])
    if "bytes" in record:
        need(type(record["bytes"]) is int and p.stat().st_size==record["bytes"],
             "actual evidence size changed: "+record["path"])
    return p

def byte_refs(x):
    if isinstance(x,dict):
        if {"path","sha256","bytes"}<=x.keys(): yield x
        else:
            for v in x.values(): yield from byte_refs(v)
    elif isinstance(x,list):
        for v in x: yield from byte_refs(v)

def verify_absence(root,r):
    p=root/r["path"]
    need(not Path(r["path"]).is_absolute() and p.resolve().is_relative_to(root)
         and not p.exists() and not p.is_symlink(),
         "historical unavailable path unexpectedly present: "+r["path"])

def load_canonical(d):
    d=d.resolve()
    for f,h in CANONICAL.items(): need(sha(d/f)==h, "canonical checker/schema pin mismatched: "+f)
    sys.path.insert(0,str(d))
    c=importlib.import_module("check_scene_ledger")
    need(Path(c.__file__).resolve()==d/"check_scene_ledger.py" and
         Path(sys.modules["check_ledger"].__file__).resolve()==d/"check_ledger.py",
         "canonical import resolved outside exact pinned directory")
    return c

def bind_scope(c, ledger, original):
    need(ledger["episode"]==EPISODE and ledger["source"]["video"]["sha256"]==SOURCE,
         "wrong episode/source")
    need(ledger["authority"]==original["authority"],"review authority changed")
    need(c.basis(c.scene_preflight_record(ledger))==PREFLIGHT,"global preflight changed")
    need(ledger["assets"]==original["assets"],"original asset records changed")
    old,now=original["scenes"],ledger["scenes"]
    need(len(now)==len(old) and now[1]["id"]==SCENE and now[1]["first"]==102
         and now[1]["last"]==249 and now[1]["intent_sheet"]["sha256"]==SOURCE_SHEET,
         "wrong scene range/source sheet")
    need(c.basis(c.scene_record(ledger,now[0],"V1"))==PRIOR_BASIS,
         "previous official Scene001 record changed")
    need(c.basis(c.scene_spec_record(ledger,now[1]))==SPEC,"current signed source spec changed")
    need(now[1]["v1_attempts"]==old[1]["v1_attempts"] and len(now[1]["v1_attempts"])==1,
         "original current START history changed")
    attempt=now[1]["v1_attempts"][0]
    need(attempt["receipt"]["sha256"]==START and attempt["authorization"]["scope_evidence"]["sha256"]==SCOPE
         and attempt["attempt_started_utc"]==old[1]["v1_attempts"][0]["attempt_started_utc"],
         "original START/scope identity changed")

def current_material(c, root, ledger):
    original=json.loads(read_ref(root,ref(START_LEDGER)).read_text())
    bind_scope(c,ledger,original)
    m=json.loads(read_ref(root,ref(CANDIDATE)).read_text())
    need((m["episode"],m["scene_id"],m["version"],m["first"],m["last"])==
         (EPISODE,SCENE,"V1",102,249) and m["current_actual_raw_frame_count_at_report"]==148
         and m["all_cited_current_native_render_anchors_available"] is True
         and m["historical_no_original_hash_equivalence_claim"] is True
         and m["current_source_revalidation_not_scene_PASS_or_START"] is True,
         "wrong material candidate scope")
    expected={
        "actual_source_exact":SOURCE,
        "actual_original_authorized_source_intent_sheet_unchanged":SOURCE_SHEET,
        "actual_old_genuine_signed_START_ledger_unchanged":START_LEDGER[1],
        "actual_old_genuine_scope_request_unchanged":SCOPE,
        "actual_old_genuine_START_receipt_unchanged":START,
        "actual_old_scene001_release_exact":PRIOR_RELEASE,
        "actual_current_native":NATIVE,
        "actual_native_current_catalog_and_source_anchor_map":CATALOG,
        "fresh_current_canonical_source_manifest":FRESH_MANIFEST,
    }
    for k,h in expected.items(): need(m[k]["sha256"]==h,"material candidate binding changed: "+k)
    records=list(byte_refs(m)); uniq={(r["path"],r["sha256"],r["bytes"]):r for r in records}
    need(len(records)==144 and len(uniq)==111,"actual reviewed byte-bearing evidence set changed")
    for r in uniq.values(): read_ref(root,r)
    lost=m["historical_old_original_source_docs_loss_mapping21"]
    need(len(lost)==21 and len({x["historical_original_reference"]["path"] for x in lost})==21
         and sum(x.get("new_actual_reference") is not None for x in lost)==20,
         "historical missing evidence set changed")
    for x in lost: verify_absence(root,x["historical_original_reference"])
    need(ref(OLD_ENV) in [x["historical_original_reference"] for x in lost]
         and ref(OLD_MANIFEST) in [x["historical_original_reference"] for x in lost],
         "exact two scoped missing references not disclosed")
    # Preserve the nine reported old-path world cases; this does not substitute their historical SHA.
    nine=m["historical_9_prior_same_path_different_world_refs_preserved_without_overwrite"]
    need(len(nine)==9,"old mismatch disclosure changed")
    for r in nine:
        need(r["observed"]!=r["sha256"],"old world mismatch no longer accurately disclosed")
        read_ref(root,{"path":r["path"],"sha256":r["observed"]})
    reviewers=set()
    created=datetime.fromisoformat(m["created_actual_utc"])
    for role,pin in REVIEWS.items():
        q=json.loads(read_ref(root,ref(pin)).read_text())
        need(q["role"]==role and q["reviewer"]==ledger["authority"][role] and
             q["decision"]=="PASS" and q["scope_only"] is True and
             q["formal_scene_PASS"] is False and q["fresh_gate_approved_or_run"] is False and
             q["historical_hash_equivalence_claim"] is False and
             q["actual_current_material_candidate_sha256"]==q["candidate_sha256"]==CANDIDATE[1]
             and q["actual_candidate_path"]==CANDIDATE[0]
             and q["actual_current_native_sha256"]==NATIVE
             and q["actual_original_source_sha256"]==SOURCE
             and q["actual_old_genuine_scope_request_sha256"]==SCOPE
             and q["actual_old_genuine_START_ledger_sha256"]==START_LEDGER[1]
             and q["actual_fresh_current_canonical_source_manifest_sha256"]==FRESH_MANIFEST
             and q["actual_verified_byte_bearing_refs"]==144 and q["actual_unique_refs"]==111
             and q["actual_original_missing_reference_count"]==21
             and q["actual_original_missing_refs_still_absent"] is True
             and sorted(q["actual_source_native_ordinals_directly_viewed"])==ANCHORS
             and set(q["actual_verified_four_authored_asset_counts"])==set(COUNTS)
             and datetime.fromisoformat(q["actual_utc"])>=created
             and q["actual_utc"]==q["utc"],"wrong independent current material-only receipt: "+role)
        reviewers.add(q["reviewer"])
    need(len(reviewers)==2 and ledger["authority"]["producer"] not in reviewers,
         "material reviews not independent")
    catalog=json.loads(read_ref(root,m["actual_native_current_catalog_and_source_anchor_map"]).read_text())
    manifest=json.loads(read_ref(root,m["fresh_current_canonical_source_manifest"]).read_text())
    need(catalog["actual_native_exact"]==m["actual_current_native"]
         and catalog["actual_original_author_builder"]==m["actual_original_author_builder_surviving_exact"]
         and catalog["actual_all16_original_rig_fingerprints_equal"] is True
         and len(catalog["actual_original_rig_fingerprints"])==16
         and len(catalog["actual_required_original_misc_images_packed_decoded"])==12
         and not catalog["actual_unpacked_external_images"],"actual native/catalog constraints failed")
    need((manifest["source_sha256"],manifest["scene_id"],manifest["first"],manifest["last"])==
         (SOURCE,SCENE,98,253) and [r["ordinal"] for r in manifest["rows"]]==list(range(98,254)),
         "fresh source manifest scope changed")
    manifest_rows={r["ordinal"]:r for r in manifest["rows"]}
    anchors=catalog["actual_anchor_evaluated_world"]
    need([x["ordinal"] for x in anchors]==ANCHORS and all(x["pts"]==x["ordinal"]*512 for x in anchors),
         "actual current catalog anchor clock differs")
    four=m["actual_unchanged_current_four_authored_asset_material_revalidation"]
    old_assets={a["id"]:a for a in original["assets"]}
    need(set(four)==set(COUNTS)==set(catalog["authored_asset_ids"]),"four exact authored ids changed")
    for ident,count in COUNTS.items():
        row=four[ident]; data=row["exact_current_actual_authored_asset_catalog"]
        need(row["exact_old_authorized_asset_record"]==old_assets[ident]
             and old_assets[ident]["download_or_model"]==ref(OLD_ENV)
             and old_assets[ident]["origin"]=="authored"
             and data==catalog["authored_asset_ids"][ident]
             and count==data["count"]==len(set(data["actual_named_objects"]))
             and set(row["required_named"])<=set(data["actual_named_objects"])<=set(catalog["actual_objects"]),
             "current authored source asset proof differs: "+ident)
        frames=row["source_native_frames"]
        need([x["ordinal"] for x in frames]==row["ordinals"] and set(row["ordinals"])<=set(ANCHORS),
             "actual source/native anchor set changed")
        for f in frames:
            i=f["ordinal"]; need(f["pts"]==i*512 and f["actual_current_native_catalog_ordinal"]==i
               and bare(f["actual_source"])==manifest_rows[i]["source"]
               and f["status"]=="ACTUAL CURRENT RENDER SOURCE EVIDENCE",
               "actual current source anchor identity changed")
    licensed=m["actual_original_current_licensed_small_assets_unchanged"]
    need(len(licensed)==6 and len({x["id"] for x in licensed})==6
         and all(x["old_authorized_record"]==old_assets[x["id"]]
                 and bare(x["actual_original_exact_license_and_raw_input"])==old_assets[x["id"]]["download_or_model"]
                 and bare(x["actual_original_license_ref"])==old_assets[x["id"]]["license_proof"]
                 for x in licensed),"six original licensed assets changed")
    return m,original

def bind_final_media(root,ledger,material):
    # Prevent reusing this reviewed recovery scope with another native/video.
    media=json.loads(read_ref(root,ref(MEDIA)).read_text())
    proof=ledger["scenes"][1]["v1"]
    need(proof is not None and media["scene_id"]==SCENE and media["source_sha256"]==SOURCE
         and media["native_scene"]["sha256"]==NATIVE and media["exact_count"]==148
         and media["source_rgb_and_output_rgb_checked"] is True
         and media["actual_formal_scene_PASS"] is False,
         "current exact actual scene media receipt mismatch")
    need(proof["native_scene"]==media["native_scene"],"final proof native differs from exact current actual native")
    read_ref(root,proof["native_scene"])
    for k in ("scene_pairs","full_scene_render","normal_silent_comparison","slow_comparison"):
        need(proof[k]==media[k],"final scene not the exact materially reviewed current media: "+k)
        read_ref(root,media[k])
    lineage=json.loads(read_ref(root,media["actual_uniform_raw_lineage"]).read_text())
    need(lineage["native_sha256"]==NATIVE and [q["ordinal"] for q in lineage["rows"]]==list(range(102,250)),
         "wrong current exact native raw lineage")
    receipts={(r["path"],r["sha256"]) for r in lineage["actual_batch_receipts"]}
    need(len(receipts)==13,"wrong actual current batch receipt set")
    for r in lineage["actual_batch_receipts"]:read_ref(root,r)
    rows={r["ordinal"]:r for r in lineage["rows"]}
    for i,r in rows.items():
        need(r["native_sha256"]==NATIVE and r["source_pts"]==i*512
             and (r["genuine_batch_receipt"]["path"],r["genuine_batch_receipt"]["sha256"]) in receipts,
             "wrong current native/frame/receipt identity")
        read_ref(root,r["raw"]);read_ref(root,r["actual_world"])
    for x in material["actual_unchanged_current_four_authored_asset_material_revalidation"].values():
        for f in x["source_native_frames"]:
            r=rows[f["ordinal"]]
            need(bare(f["actual_current_raw"])==r["raw"] and bare(f["actual_current_world"])==r["actual_world"],
                 "reviewed actual anchor not in exact current final lineage")
    # Canonical scene() still independently verifies whole media decoded RGB/clock, current phase/action,
    # dual review, issues, exact source, internal cuts and prior/current inbound.

def evidence_asset(a, original_assets, active_scene, material):
    # Return None for every other asset/scene; never general path substitution.
    if active_scene!=SCENE or a["id"] not in COUNTS:return None
    need(a==original_assets[a["id"]] and a["download_or_model"]==ref(OLD_ENV),"exact authored record changed")
    result=copy.deepcopy(a)
    result["download_or_model"]=bare(material["actual_native_current_catalog_and_source_anchor_map"])
    need(result["download_or_model"]["sha256"]==CATALOG,"fresh catalog pin changed")
    return result

def evidence_context(scene,sheet,original_sheet,material):
    if scene["id"]!=SCENE:return None
    need(scene["intent_sheet"]["sha256"]==SOURCE_SHEET and sheet==original_sheet
         and sheet["source_context"]["frames"]==ref(OLD_MANIFEST),"exact original context sheet changed")
    new=copy.deepcopy(sheet)
    new["source_context"]["frames"]=bare(material["fresh_current_canonical_source_manifest"])
    need(new["source_context"]["frames"]["sha256"]==FRESH_MANIFEST,"fresh manifest pin changed")
    return new

def build_gate(c, ledger, root, m, original):
    original_assets={a["id"]:a for a in original["assets"]}
    original_sheet=json.loads(read_ref(root,m["actual_original_authorized_source_intent_sheet_unchanged"]).read_text())
    class MaterialGate(c.SceneGate):
        def __init__(self,l,r):
            super().__init__(l,r);self.active_scene=None
        def validate_scene_spec(self,scene):
            previous=self.active_scene
            try:
                self.active_scene=scene["id"]
                return super().validate_scene_spec(scene)
            finally:self.active_scene=previous
        def asset(self,a):
            current=evidence_asset(a,original_assets,self.active_scene,m)
            return super().asset(a if current is None else current)
        def check_source_context(self,scene,sheet):
            current=evidence_context(scene,sheet,original_sheet,m)
            return super().check_source_context(scene,sheet if current is None else current)
    return MaterialGate(ledger,root)

def main():
    import jsonschema
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger",type=Path);p.add_argument("--canonical-directory",type=Path,required=True)
    p.add_argument("--mode",choices=("prerequisites","scene"),required=True)
    args=p.parse_args()
    c=load_canonical(args.canonical_directory)
    root=args.ledger.resolve().parent;ledger=json.loads(args.ledger.read_text())
    schema=json.loads((args.canonical_directory/"scene_ledger.schema.json").read_text())
    jsonschema.Draft202012Validator(schema,format_checker=jsonschema.FormatChecker()).validate(ledger)
    m,original=current_material(c,root,ledger)
    g=build_gate(c,ledger,root,m,original);g.preflight()
    if args.mode=="prerequisites":
        current=g.prerequisites("V1",SCENE)
        print(json.dumps({"status":"CURRENT_MATERIAL_REVALIDATION_PREREQUISITES_STRUCTURAL_PASS_ONLY",
             "original_start_unchanged":START,"scene_spec_basis_sha256":SPEC,"prerequisites":current,
             "current_material_candidate_sha256":CANDIDATE[1],"historical_equivalence_claim":False,
             "formal_scene_pass":False},ensure_ascii=False,indent=2))
    else:
        bind_final_media(root,ledger,m)
        g.scenes("V1",SCENE)
        print("SCENE STRUCTURE/MEDIA/TIMING CHECKS PASS; exact current reviewed material companion only, actual intent/visual/reviewer authenticity remain human; original START unchanged")

if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,subprocess.SubprocessError) as exc:
        print("BLOCKED: "+str(exc),file=sys.stderr);sys.exit(2)

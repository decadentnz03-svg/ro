#!/usr/bin/env python3
"""Specific provider-aware bridge for actual PRINCIPAL Scene01 remote release -> Scene02 local V1.
No modification of canonical historical gate, no disguised local Scene01 proof, no dispatch.
Private exact evidence and actual independent reviewer authentication remain human responsibilities.
"""
import argparse, hashlib, json, math, sys, tempfile, zipfile, importlib
from pathlib import Path, PurePosixPath
from fractions import Fraction
from datetime import datetime
import jsonschema

CANONICAL_PINS={
 "check_scene_ledger.py":"d290256f8af4bba40b9e9636098268fbf86f7367b3e444c4d3703d8264c1930c",
 "check_ledger.py":"568d651f8cd240fa42d3aa792fd563378db7a7af8efaf4f34b8f056285ce5500",
 "scene_ledger.schema.json":"274aef8dcfefbd111ecc4ed76294050a8be6accfed96b34fd31b488f050b474a"}
EPISODE="PRINCIPAL-RECOVERY-20261230"
REMOTE_ID="remote-scene:"+EPISODE+":V1:SCENE01"
SOURCE="aecc03f6061811819399625638e9268feda546d54be36248199711124be41dfc"
RELEASE="57356447aee5bf0a22b8f7b83456a8ef17ec9380690272fe5c407241ac888c0c"
PACKET="3ae2789b2dc63334ed400321649838025946a133a454182aa707fd6a66592882"
REMOTE_BASIS="44cedb910a78241b1ca86a199672316ff5e0946ee55b3990bb4dcf7c874e12ad"
REMOTE_CHECKER="36f009ee3a48656dc10308b02bab86ae55e262337e7e0ef5a89a38144e36d6a7"
REMOTE_CHECKER_LOG="1d5feadb4fb82c1c1f6fdeda6b0d9c49d47b7e1d711ffe721be68fea910075ec"
REMOTE_NATIVE="f86f6f502e5f29fc2f081189f8d60f36570498319188c63d4a22f7568b4ebc1a"
REMOTE_ARTIFACT="ad5d6dae562204f417698f7525fe0e55a098bb5c6480cc1c078fce68e7e9f896"
REMOTE_MASTER="0d37778b149167dce9fd5bf8b156ae7dace565f39e7f4ba26c897ce20352d46c"
REMOTE_FRAME_MANIFEST="d7b92819fd67be1fe04868dbf6958c8c94d144f48a1d52ddca8b3f372610ac5a"
REMOTE_PAIR_INDEX="4bd6e52b3f51cd56689257d9fbab9c72c928be206de91eba6ba24eff4459f48f"
CLOUD_NATIVE="025f9316a5334715908e51168ca15afa4014f7782fc928d8e48e9b039912af8c"
CLOUD_READBACK="bdf39a6756ab9881b3efdeaa4ef20175aeff0faeed3f2ad9b78f002604a9dcb6"
CLOUD_EXCLUSION="e8fbbc0c7f5d652b4b2ddddf615b8d879cc4fcedba726713a031dfa19b1a2b39"

def need(ok,why):
    if not ok:raise ValueError(why)

def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def digest(j):
    return hashlib.sha256(json.dumps(j,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def load(p):
    return json.loads(p.read_text(encoding="utf-8"))

def file_ref(root,ref,expected=None):
    need(isinstance(ref,dict) and {"path","sha256"}<=set(ref),"private evidence file ref required")
    rel=PurePosixPath(ref["path"]);p=root/rel
    need(not rel.is_absolute() and rel.as_posix()==ref["path"] and all(k not in (".","..") for k in rel.parts)
         and p.resolve().is_relative_to(root.resolve()) and p.is_file()
         and not any((root/PurePosixPath(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1)),
         "private evidence must be a regular ledger-contained path")
    needed=sha(p)
    need(needed==ref["sha256"] and (expected is None or needed==expected) and
         ("bytes" not in ref or p.stat().st_size==ref["bytes"]),"private exact evidence bytes differ")
    return p

def check_current_scope(l,b):
    need(b["schema"]=="jax-pr-scene2-remote-predecessor/1" and b["episode"]==EPISODE==l["episode"]
         and b["version"]=="V1" and b["scene_id"]=="SCENE02" and l["source"]["video"]["sha256"]==SOURCE,
         "wrong specific PR Scene02 V1 remote-predecessor scope")
    need(b["editable_base_use"]=="DISTINCT_PRIVATE_CAST_ENVIRONMENT_BASE_ONLY"
         and b["same_native_binary_claim"] is False and b["local_predecessor_scene_complete"] is False
         and b["remote_master_only_predecessor"] is True,
         "prior remote and private local editable base must stay distinct; no local prior approval")
    a,z=l["scenes"][:2]
    need((a["id"],a["first"],a["last"],z["id"],z["first"],z["last"])==("SCENE01",0,129,"SCENE02",130,274)
         and z["lead_in"]=={"first":86,"last":129} and z["payoff"]=={"first":275,"last":318},
         "current signed canonical source partition changed")
    need(a["v1"] is None or a["v1"].get("status")!="PASS","cannot combine a fabricated local predecessor approval with remote bridge")

def check_release_identity(release,packet,authority):
    need(release["status"]=="OFFICIAL_REMOTE_ACTUAL_DUAL_INDEPENDENT_SOURCE_SCENE_PASS"
         and release["actual_final_checker_exit"]==0 and release["actual_final_checker_status"]=="REMOTE_EVIDENCE_AND_DUAL_REVIEW_STRUCTURE_PASS"
         and release["actual_checker_sha256"]==REMOTE_CHECKER and release["actual_checker_protocol"]=="principal-r5d-full/1"
         and release["actual_formal_evidence_basis_sha256"]==REMOTE_BASIS and release["actual_dual_signed_packet_sha256"]==PACKET
         and release["actual_remote_fresh_native_sha256"]==REMOTE_NATIVE and release["actual_remote_artifact_sha256"]==REMOTE_ARTIFACT
         and release["source_sha256"]==SOURCE and (release["source_first"],release["source_last"],release["actual_remote_full_native_frame_count"])==(0,129,130)
         and release["separate_cloud_actual_R5d_native_sha256"]==CLOUD_NATIVE and release["separate_cloud_actual_65_frames_natural_boundary_stop"] is True
         and release["separate_cloud_is_not_complete_or_mixed"] is True,"wrong actual official predecessor release")
    need(digest({k:v for k,v in packet.items() if k!="reviews"})==REMOTE_BASIS,"remote signed packet basis changed")
    s=packet["scope"];rm=packet["remote"]
    need((s["episode"],s["scene_id"],s["version"],s["first"],s["last"],s["source_sha256"],s["source_time_base"])==
         ("PRINCIPAL","SCENE01","V1",0,129,SOURCE,"1/15360")
         and rm["run_id"]==52878194283 and rm["artifact_id"]==18296450974 and rm["artifact"]["sha256"]==REMOTE_ARTIFACT
         and rm["fresh_native_sha256"]==REMOTE_NATIVE and rm["artifact_protocol"]=="principal-r5d-full/1"
         and packet["producer_id"]==authority["producer"] and packet["reviewer_ids"]=={"qa5":authority["qa5"],"root":authority["root"]},
         "wrong remote predecessor identity/provider/official author roles")
    rv={q["role"]:q for q in packet["reviews"]}
    need(len(packet["reviews"])==2 and set(rv)=={"qa5","root"} and authority["qa5"]!=authority["root"]!=authority["producer"]!=authority["qa5"],
         "actual independent dual remote roles required")
    out={"record_id":REMOTE_ID,"basis_sha256":REMOTE_BASIS}
    for role,key in (("qa5","qa5_pass"),("root","root_pass")):
        q=rv[role]
        need(q["reviewer_id"]==authority[role] and q["decision"]=="PASS" and q["evidence_basis_sha256"]==REMOTE_BASIS
             and q["fresh_native_sha256"]==REMOTE_NATIVE and q["actual_normal_slow_and_chronology_review"] is True
             and q["actual_context_chronology_review"] is True and q["actual_preview_review"] is True and not q["open_issues"],
             "actual approved remote review wrong source/native/basis/issues")
        out[key]={"reviewer":q["reviewer_id"],"role":role,"utc":q["reviewed_utc"],"decision":"PASS",
                  "basis_sha256":REMOTE_BASIS,"notes":"Actual independent remote predecessor review translated from its authentic signed packet, not local native approval. Exact remote basis and UTC retained."}
    need(datetime.fromisoformat(out["qa5_pass"]["utc"].replace("Z","+00:00"))<=datetime.fromisoformat(out["root_pass"]["utc"].replace("Z","+00:00")),"remote root predates QA5")
    return out,rv

def verify_predecessor(g,b,c):
    # c is the exact existing canonical module. Source/global preflight has already
    # been checked by the actual entrypoint; do not synthesize any local PASS.
    root=g.root;check_current_scope(g.l,b)
    release=load(file_ref(root,b["prior_release"],RELEASE))
    p=load(file_ref(root,release["files"]["dual_signed_packet"],PACKET))
    snap,rv=check_release_identity(release,p,g.authority)
    for role in ("qa5","root"):
        own=load(file_ref(root,release["files"][role+"_own_review"]))
        live=load(file_ref(root,release["files"][role+"_own_live"]))
        need(own==rv[role] and digest(live)==own["live_observation_sha256"] and live["role"]==role
             and live["reviewer_id"]==g.authority[role] and live["artifact"]["digest"]=="sha256:"+REMOTE_ARTIFACT
             and live["artifact"]["id"]==18296450974 and live["run"]["id"]==52878194283,
             "exact authentic prior signed remote/live review evidence differs")
    log=file_ref(root,release["files"]["actual_final_checker_log"],REMOTE_CHECKER_LOG).read_text()
    result=json.loads(log[log.index("{"):])
    need(result=={"status":"REMOTE_EVIDENCE_AND_DUAL_REVIEW_STRUCTURE_PASS","fresh_native_sha256":REMOTE_NATIVE,
                 "frames":130,"observer_roles":["qa5","root"],"evidence_basis_sha256":REMOTE_BASIS},
         "actual prior checker completion proof differs")
    for role in ("dual_12_issue_retests","source_full_producer_actual_review"):
        file_ref(root,release["files"][role])
    # Distinct private editable scene is only a verified original cast/environment base.
    native=file_ref(root,b["editable_equivalent_native"],CLOUD_NATIVE)
    need(native.suffix==".blend","editable equivalent is not actual native scene")
    native_read=load(file_ref(root,b["editable_equivalent_actual_readback"],CLOUD_READBACK))
    need(native_read["native_checkpoint_sha256"]==CLOUD_NATIVE!=REMOTE_NATIVE and native_read["source_sha256"]==SOURCE
         and native_read["source_frames"]==130 and native_read["not_approval"] is True
         and len(native_read["native_original_body_rig_diff"])==12
         and all(q["topology_exact"] and q["pivot_exact"] and q["parent_exact"] for q in native_read["native_original_body_rig_diff"])
         and len(native_read["required_packed_native_misc_actual"])==4
         and all(v["packed"] and v["nonblank"] for v in native_read["required_packed_native_misc_actual"])
         and native_read["actual_current_unintended_triangle_contacts"]==0,
         "actual distinct editable original native/rig/Misc proof missing")
    # Prior cloud65 real pixels are exclusion-only, never solved Scene01.
    old=load(file_ref(root,b["partial_cloud_pixel_exclusion_index"],CLOUD_EXCLUSION))
    need(old["native_sha256"]==CLOUD_NATIVE and old["source_sha256"]==SOURCE and old["actual_frame_count"]==65
         and old["not_scene_pass"] is True and len(old["rows"])==65,"wrong incomplete cloud exclusion index")
    cloud=set()
    for x in old["rows"]:
        need(0<=x["ordinal"]<=129 and g.image(x["frame"])==x["decoded_rgb_sha256"],"prior incomplete cloud exclusion pixel mismatch")
        cloud.add(x["decoded_rgb_sha256"])
    for x in old["render_receipts"]:file_ref(root,x)
    # Exact remote actual artifact/master, full 130 decoded pixels and real PTS.
    artifact=file_ref(root,p["remote"]["artifact"],REMOTE_ARTIFACT);layout=p["remote"]["layout"]
    with zipfile.ZipFile(artifact) as z, tempfile.TemporaryDirectory(prefix="pr-prior-exact-master-") as tmp:
        need(set(z.namelist())==set(layout.values()) and len(z.infolist())==len(layout)
             and all("/" not in i.filename and not i.is_dir() for i in z.infolist()),"remote prior actual artifact layout differs")
        master=Path(tmp)/layout["master"]
        with z.open(layout["master"]) as f,master.open("xb") as o:
            while chunk:=f.read(1<<20):o.write(chunk)
        mb=z.read(layout["frame_manifest"])
        need(sha(master)==REMOTE_MASTER and hashlib.sha256(mb).hexdigest()==REMOTE_FRAME_MANIFEST,"remote prior exact actual master/frame manifest differs")
        manifest=json.loads(mb);fr=manifest["actual_frames"]
        pixels=c.decoded_pixel_hashes(master);timing=c.media_timeline(master)
        need(not timing["has_audio"] and timing["elapsed"]==[Fraction(i,60) for i in range(130)]
             and len(pixels)==130 and [x["ordinal"] for x in fr]==list(range(130))
             and manifest["actual_reconstructed_native_sha256"]==REMOTE_NATIVE
             and pixels==[v["actual_render_decoded_rgb_sha256"] for v in fr]
             and [v["source_pts_numeric"] for v in fr]==[i*256 for i in range(130)],
             "remote prior original approved decoded master/clock changed")
    pair=load(file_ref(root,release["files"]["actual_130_source_pair_index"],REMOTE_PAIR_INDEX))
    rows=pair["rows"]
    need(pair["remote_fresh_native_sha256"]==REMOTE_NATIVE and pair["source_sha256"]==SOURCE
         and pair["actual_artifact_sha256"]==REMOTE_ARTIFACT and [v["ordinal"] for v in rows]==list(range(130)),
         "actual signed prior pair index changed")
    original=g.pixels(g.l["source"]["video"])
    for i in range(125,130):
        v=rows[i]
        need(v["actual_runner_native_sha256"]==REMOTE_NATIVE and v["actual_lossless_master_sha256"]==REMOTE_MASTER
             and v["actual_GH_decoded_rgb_sha256"]==pixels[i] and v["source_pts"]==g.frames[i]["pts"]
             and g.image(v["source"],True)==original[i] and g.image(v["render"])==pixels[i],
             "prior remote source/decode actual inbound left edge 125–129 differs")
    # Genuine remote pair rows for later cut checking only; no local scene/shot PASS objects.
    return {"snapshot":snap,"prior_rows":rows,"remote_pixels":set(pixels),"excluded_cloud_pixels":cloud}

def verify_current_scope_link(scope,bridge_ref):
    need(scope.get("remote_predecessor_bridge")==bridge_ref,"current signed Scene02 scope does not bind exact private remote predecessor bridge")

def boundary_identity(cut,proof,right_scene_record_basis,right_native_sha):
    need(cut["left_scene"]=="SCENE01" and cut["right_scene"]=="SCENE02" and cut["version"]=="V1"
         and cut["left_shot"]=="P02" and cut["right_shot"]=="P03"
         and cut["left_scene_basis_sha256"]==REMOTE_BASIS and cut["right_scene_basis_sha256"]==right_scene_record_basis
         and cut["before"]==list(range(125,130)) and cut["after"]==list(range(130,135)),
         "inbound boundary must bind exact remote prior and current local scene bases/5+5 actual edges")
    li=proof["provider_lineage"]
    need(li=={"left_provider":"ACTUAL_OFFICIAL_GITHUB_REMOTE_R5D","left_remote_native_sha256":REMOTE_NATIVE,
              "left_remote_master_sha256":REMOTE_MASTER,"right_provider":"ACTUAL_CURRENT_LOCAL_SCENE02",
              "right_current_native_sha256":right_native_sha,"mixed_prior_pixels":False}
         and right_native_sha not in (REMOTE_NATIVE,CLOUD_NATIVE),"actual cross-provider boundary lineage wrong or prior native impersonation")

def validate_local_lineage(g,current,proof,prior):
    native=current["native_scene"];native_path=g.file(native)
    need(native_path.suffix==".blend" and native["sha256"] not in (REMOTE_NATIVE,CLOUD_NATIVE),"Scene02 current native must be new distinct saved actual native")
    li=load(file_ref(g.root,proof["actual_local_frame_lineage"]))
    need(li["scene_id"]=="SCENE02" and li["version"]=="V1" and li["provider"]=="ACTUAL_CURRENT_LOCAL_SCENE02"
         and li["native_scene_sha256"]==native["sha256"] and li["mixed_prior_pixels"] is False
         and li["actual_render_receipts"],"actual local scene02 full render lineage/receipts required")
    actual={}
    for ref in li["actual_render_receipts"]:
        chunk=load(file_ref(g.root,ref))
        need(chunk["status"]=="ACTUAL_CURRENT_LOCAL_SCENE02_NATIVE_CHUNK" and chunk["scene_id"]=="SCENE02"
             and chunk["version"]=="V1" and chunk["provider"]=="ACTUAL_CURRENT_LOCAL_SCENE02"
             and chunk["native_scene_sha256"]==native["sha256"] and chunk["rows"],
             "current scene02 actual typed native render chunk receipt missing/stale")
        logfile=file_ref(g.root,chunk["actual_render_log"]);lines=logfile.read_text(encoding="utf-8").splitlines()
        need(any("Saved:" in line for line in lines),"actual current native chunk render save log missing")
        for row in chunk["rows"]:
            f=row["ordinal"];raw=file_ref(g.root,row["actual_raw_frame"])
            need(type(f) is int and 130<=f<=274 and f not in actual and row["source_pts"]==f*256
                 and row["native_scene_sha256"]==native["sha256"]
                 and g.image(row["actual_raw_frame"])==row["actual_raw_decoded_rgb_sha256"]
                 and any("Saved:" in line and raw.name in line for line in lines),
                 "actual typed chunk raw/native/ordinal/PTS/render-save log mismatch")
            actual[f]=(row,ref["sha256"])
    need(sorted(actual)==list(range(130,275)),"actual typed native chunk receipts must cover exact145 ordinals")
    expected=g.scene_rows[("V1","SCENE02")];rows=li["rows"]
    need([x["ordinal"] for x in rows]==list(range(130,275)) and len(expected)==145,"actual current local145 ordinal lineage missing")
    excluded=prior["remote_pixels"]|prior["excluded_cloud_pixels"]
    for w,v in zip(rows,expected):
        rgb=g.image(v["render"]);raw,receipt_sha=actual[w["ordinal"]]
        need(w["ordinal"]==v["ordinal"] and w["source_pts"]==v["source_pts"]==raw["source_pts"]
             and w["native_scene_sha256"]==native["sha256"]==raw["native_scene_sha256"]
             and w["actual_render_receipt_sha256"]==receipt_sha and w["raw_frame_sha256"]==raw["actual_raw_frame"]["sha256"]
             and w["render_sha256"]==v["render"]["sha256"] and w["decoded_rgb_sha256"]==rgb==raw["actual_raw_decoded_rgb_sha256"]
             and rgb not in excluded,
             "local Scene02 render lineage differs or exact prior provider pixel reused")

def make_gate(c,l,root,b,bridge_ref):
    class RemotePredecessorGate(c.SceneGate):
        def __init__(self):
            super().__init__(l,root);self.prior=None
        def load_remote(self):
            if self.prior is None:
                self.prior=verify_predecessor(self,b,c)
                # Only genuine approved remote edge evidence, used by canonical cut/issue checks.
                for sid in self.l["scenes"][0]["shot_ids"]:
                    self.pair_rows[("V1",sid)]=[q for q in self.prior["prior_rows"] if q["shot_id"]==sid]
            return self.prior
        def prerequisite_ids(self,version,index):
            need((version,index)==("V1",1),"specific current Scene02 only; canonical legacy modes use original entry point")
            ids=super().prerequisite_ids(version,index);ids["previous_scene"]=REMOTE_ID;return ids
        def context(self,version,index):
            need((version,index)==("V1",1),"only specific local Scene02 bridge authorized")
            rr=self.load_remote()
            return {"preflight":c.approval_snapshot(c.scene_preflight_record(self.l),self.prerequisite_ids(version,index)["preflight"]),
                    "v1_delivery":None,"previous_scene":rr["snapshot"],"previous_inbound_boundary":None}
        def historical_prerequisite_time(self,auth):
            need((auth["version"],auth["scene_index"],auth["scene_id"])==("V1",1,"SCENE02"),"wrong local current history scope")
            p=auth["prerequisites"];ids=self.prerequisite_ids("V1",1)
            need(set(p)==set(ids) and p["v1_delivery"] is None and p["previous_inbound_boundary"] is None
                 and p["previous_scene"]==self.load_remote()["snapshot"],"typed exact prior remote prerequisite receipt differs")
            return max(c.snapshot_time(p["preflight"],ids["preflight"],self.authority),
                       c.snapshot_time(p["previous_scene"],REMOTE_ID,self.authority))
        def prerequisites(self,version,scene_id):
            need((version,scene_id)==("V1","SCENE02") and version in self.authorized_after,
                 "current local Scene02 preflight only")
            # This checks all original source context 86..318 with real PTS and actual source clips.
            self.validate_scene_spec(self.scene_ids[scene_id]);self.load_remote()
            return self.context(version,1)
        def attempts(self,scene,version,current,pending_allowed=False):
            need((scene["id"],version)==("SCENE02","V1"),"only exact Scene02 attempts")
            for a in scene["v1_attempts"]:
                scope=self.read(a["authorization"]["scope_evidence"])
                verify_current_scope_link(scope,bridge_ref)
            return super().attempts(scene,version,current,pending_allowed)
        def final_scene2(self):
            current=self.scene_ids["SCENE02"];left=self.scene_ids["SCENE01"]
            rr=self.load_remote();prereq=self.prerequisites("V1","SCENE02")
            local_pass=self.scene(current,"V1",prereq)
            cut=self.boundary_for(left,current,"V1");proof=self.read(cut["proof"])
            basis2=c.basis(c.scene_record(self.l,current,"V1"))
            boundary_identity(cut,proof,basis2,current["v1"]["native_scene"]["sha256"])
            validate_local_lineage(self,current["v1"],proof,rr)
            self.cut_evidence(cut,self.shot_ids[left["shot_ids"][-1]],self.shot_ids[current["shot_ids"][0]],"V1")
            qa,root=self.signed(c.boundary_record(self.l,cut),"actual cross-provider inbound boundary")
            prior_pass=c.stamp_utc(rr["snapshot"]["root_pass"]["utc"],"official remote root")
            need(qa>=max(prior_pass,local_pass),"inbound review cannot predate remote prior and local Scene02 full actual PASS")
            return root
    return RemotePredecessorGate()

def load_canonical(directory):
    for n,h in CANONICAL_PINS.items():need(sha(directory/n)==h,"canonical exact existing source checker pin differs: "+n)
    sys.path.insert(0,str(directory))
    return importlib.import_module("check_scene_ledger")

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("ledger",type=Path);a.add_argument("--canonical-dir",type=Path,required=True)
    a.add_argument("--bridge",type=Path,required=True);a.add_argument("--mode",choices=["prerequisites","start-scene","scene"],required=True)
    z=a.parse_args();root=z.ledger.resolve().parent;bridge=z.bridge.resolve()
    need(bridge.is_relative_to(root),"private bridge must live under existing ledger")
    ref={"path":str(bridge.relative_to(root)),"sha256":sha(bridge)}
    b=load(bridge);l=load(z.ledger);c=load_canonical(z.canonical_dir.resolve())
    jsonschema.Draft202012Validator(load(z.canonical_dir/"scene_ledger.schema.json"),format_checker=jsonschema.FormatChecker()).validate(l)
    check_current_scope(l,b)
    g=make_gate(c,l,root,b,ref);g.preflight()
    if z.mode=="prerequisites":
        current=g.prerequisites("V1","SCENE02");s=g.scene_ids["SCENE02"]
        print(json.dumps({"prerequisites":current,"scene_spec_basis_sha256":c.basis(c.scene_spec_record(l,s)),
          "scene_id":"SCENE02","scene_first":130,"scene_last":274,"shot_ids":s["shot_ids"],"remote_predecessor_bridge":ref,
          "prior_provider":"ACTUAL_OFFICIAL_REMOTE","current_provider":"LOCAL_NEW_NATIVE","inbound_pending_after_both_full_scenes":True},indent=2));return
    if z.mode=="start-scene":
        attempt=g.start_scene("V1","SCENE02")
        print("AUTHORIZED CURRENT LOCAL SCENE02 WITH EXACT REMOTE PREDECESSOR ONLY; "+("record actual START receipt when work begins" if attempt["last"] is None else "continue existing current signed attempt"));return
    g.final_scene2();print("ACTUAL LOCAL SCENE02 STRUCTURE/MEDIA PLUS EXACT REMOTE PREDECESSOR INBOUND BOUNDARY PASS; reviewer authenticity/visual quality remain human.")
if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,zipfile.BadZipFile,jsonschema.ValidationError) as exc:
        print("BLOCKED:",exc,file=sys.stderr);sys.exit(2)

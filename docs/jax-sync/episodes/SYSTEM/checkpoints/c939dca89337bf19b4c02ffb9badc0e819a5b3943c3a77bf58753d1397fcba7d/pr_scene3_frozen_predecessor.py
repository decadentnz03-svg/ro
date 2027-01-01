#!/usr/bin/env python3
"""Narrow Scene03 V1 prerequisite/START bridge to already OFFICIAL Scene02.
Only exact frozen prior release; private media/receipts stay private.
Canonical current native, source and attempt checks unchanged. No scene/final mode.
"""
import argparse,json,sys
from datetime import datetime
from pathlib import Path
from fractions import Fraction
import jsonschema
import pr_scene2_remote_predecessor as prior

EPISODE=prior.EPISODE
SOURCE=prior.SOURCE
RELEASE="b4326b7e84a49b3d9f6108d84536d319ec5c8622200df051b5c0e5982a469631"
FROZEN_LEDGER="00f0951aff4949baf824106ff4728abcf7fa87062c7de25aab46cdf216c8f24f"
FINAL_LOG="e4bcc9e738089b90571eec27de625fc8a56590cc6d0e09caca310ebe1a0b8367"
SCENE02_BASIS="c0a5b176e3c74ec657c3a891124ff677df9a3321dbb578a5caa1495e1d300c1b"
INBOUND_BASIS="f9d45ab7e426881bc76b77776bd272fe48b6a8e62a5db944aefc3f787e3f0415"
SCENE03_SPEC="9c087f367d484c58e474438ba40f13b06dd76ff44d7e3207e3d530930fa7f27a"
SHEET="24766eb51a256555900ead023a4661a85eacb9e5a5928538e94b443141bbcb6b"
APPROVED_NATIVE="2b533cc548fe893c291028b70db34c4c6d3c108c5ac04d22da0c4cff49d43408"
MASTER="2472defc993a1ab91d67a1616a5264ee519da0703dde30af0d6bf0dae02c2532"
BRIDGE="f32f601fb103a9b721e47a4cb132aeb38c86f0fd599033f0850f5fb3d6e86c0d"
COMPANIONS={"pr_scene2_remote_predecessor.py":"06bec2ffc62c4bf563e89e0511bcd17dcf19a0a14f009cab52741e1471a19104",
 "pr_scene2_source_context_rehydration.py":"2d8c7d82466c1e1a437b07ab9ca502110cc7caf578fb121922d8cb7fc67dfea8",
 "pr_scene2_old_exclusion_rehydration.py":"ea9c65c6236a257c7a719715dbeb51f50961c244422757a653bae05a88c1d514"}
EQUIVALENCE={
 "actual_source_context_equivalence_verification":"bb2b4905cdd448ff65716d6898d28aabef02a5d712ff26cf92da155c16db5975",
 "actual_old_partial65_exclusion_equivalence_verification":"6863ffbfa8d3c688449d3ea9bf514e9dd35a844fc077040c446504f6cb9b1223"}
REVIEW_PINS={"whole":{"qa5":"4e2f4bf137233a0cbbf617ac5ce5dc436eca0c69f7e5ec35b2c2be96ad147533","root":"fcd04e6aa39e5c4103f841b7d7a56c9583241938dfcc5f6bde3825a217fd09d4"},
 "boundary":{"qa5":"33327ca8cbbdcab18b4ee84b4527f5b661619b0d67082fed79980474ad0234d1","root":"3151d714aa49bcf336adc584a7e8fa4c5b70c81bfe4ebf6614e13bb408846140"}}
EQUIV_REVIEW_PINS={"d93b8ec2233a8ee7057f79cabaadf0dfbb5ebab6a5285a006814374f69e2b39c",
 "9683230b759fbff729d05eabef56ca81f5995f53577088e4686d775804a6c5ed",
 "30cabe7d5f2c99638116ecd81a5b68ee34aa66c3e212d2e49d26b6c27e3ea1f9",
 "436d74e737918d94bd41f82dc746fa095f0468001b4692850bf18720887e7608"}
need=prior.need
def hrecord(root,r,pin=None):
    return prior.load(prior.file_ref(root,r,pin))
def local_ref(root,path):
    p=path.resolve();need(p.is_relative_to(root) and p.is_file(),"exact private project-contained receipt required")
    ref={"path":p.relative_to(root).as_posix(),"sha256":prior.sha(p)}
    prior.file_ref(root,ref)
    return ref
def exact_current_scope(c,l,old,mode):
    need(l["episode"]==old["episode"]==EPISODE and l["source"]["video"]["sha256"]==SOURCE,"exact current source/episode required")
    need(set(l)==set(old) and all(l[k]==old[k] for k in old if k not in ("scenes","shots")),"global/prior records changed")
    need(len(l["scenes"])==len(old["scenes"]) and len(l["shots"])==len(old["shots"]),"source partition changed")
    need(all(x==y for i,(x,y) in enumerate(zip(l["scenes"],old["scenes"])) if i!=2)
         and all(x==y for i,(x,y) in enumerate(zip(l["shots"],old["shots"])) if i not in (4,5,6)),
         "older approved or other scene/shot records changed")
    s=l["scenes"][2];z=old["scenes"][2]
    need((s["id"],s["first"],s["last"],s["shot_ids"],s["lead_in"],s["payoff"])==
         ("SCENE03",275,466,["P05","P06","P07"],{"first":231,"last":274},{"first":467,"last":510}),
         "only exact Scene03 source partition supported")
    need(all(s[k]==z[k] for k in z if k not in ("intent_sheet","v1_attempts"))
         and s["intent_sheet"]["sha256"]==SHEET and s["v1"] is None and s["v2"] is None,
         "only current source plan/current BUILD attempt may differ; no scene PASS")
    need(all(q[k]==p[k] for q,p in zip(l["shots"][4:7],old["shots"][4:7])
             for k in ("id","first","last","v1","v2")),"current shots must still be source prep only")
    need(c.basis(c.scene_preflight_record(l))==c.basis(c.scene_preflight_record(old)) and
         c.basis(c.scene_spec_record(l,s))==SCENE03_SPEC,"exact global preflight/current new source basis differs")
    need(old["scenes"][0]["v1"] is None and old["scenes"][1]["v1"]["status"]=="PASS","no invented previous local Scene01")
    if mode=="prerequisites":need(not s["v1_attempts"],"fresh source-only prerequisite, no attempt")
    else:
        need(len(s["v1_attempts"])==1 and s["v1_attempts"][0]["authorization"]["mode"]=="BUILD",
             "exact first current Scene03 BUILD attempt required")
    return s
def verify_release(c,root,release_ref):
    r=hrecord(root,release_ref,RELEASE)
    need(r["actual_exit_code"]==0 and r["episode"]==EPISODE and r["scene_id"]=="SCENE02" and r["version"]=="V1"
         and r["source_sha256"]==SOURCE and r["actual_source_ordinals"]==[130,274] and r["actual_frame_count"]==145
         and r["actual_official_scene_basis_sha256"]==SCENE02_BASIS and r["actual_official_inbound_basis_sha256"]==INBOUND_BASIS
         and r["actual_previous_approved_remote_basis_sha256"]==prior.REMOTE_BASIS
         and r["actual_previous_scene1_local_not_passed"] is True and r["actual_prior_remote_and_local_current_distinct_provider_no_pixel_mix"] is True
         and r["source_old_original_missing_mux_and_index_SHA_not_fabricated"] is True and r["all_current_5_issue_retests_authentic_dual"] is True,
         "wrong exact official previous Scene02 typed release")
    # Every original release member is individually rehashed; no replacement or inference from missing data.
    need(len(r["files"])==33 and len({x["path"] for x in r["files"]})==33,"previous release member inventory differs")
    for ref in r["files"]:prior.file_ref(root,ref)
    need({Path(x["path"]).name:x["sha256"] for x in r["actual_checker_exact_files"]}=={**prior.CANONICAL_PINS,**COMPANIONS},
         "exact originally executed canonical and typed companion pins differ")
    for v in r["actual_checker_exact_files"]:prior.file_ref(root,v)
    need(prior.sha(Path(prior.__file__))==COMPANIONS["pr_scene2_remote_predecessor.py"],"loaded prior bridge bytes differ")
    log=prior.file_ref(root,r["actual_final_checker_log"],FINAL_LOG).read_text()
    need(log=="ACTUAL LOCAL SCENE02 PINNED CANONICAL + EXACT REMOTE PREDECESSOR + SOURCE-ONLY REHYDRATION EQUIVALENCE BRIDGE PASS; authentic independent review retained.\nACTUAL EXACT OLD INCOMPLETE65 PIXEL EXCLUSION EQUIVALENCE ALSO VERIFIED; NO PRIOR LOCAL PASS OR REUSE\n",
         "exact officially executed prior checker output differs")
    old=hrecord(root,r["actual_final_dual_ledger"],FROZEN_LEDGER)
    need(prior.file_ref(root,r["actual_current_native"],APPROVED_NATIVE).suffix==".blend","previous approved local native missing")
    master=prior.file_ref(root,r["actual_lossless_RGB_master"],MASTER);mt=c.media_timeline(master)
    need(not mt["has_audio"] and mt["elapsed"]==[Fraction(i,60) for i in range(145)],"previous actual approved lossless clock changed")
    for k,h in EQUIVALENCE.items():hrecord(root,r[k],h)
    authority=old["authority"]
    scene=c.scene_record(old,old["scenes"][1],"V1")
    cut=next(x for x in old["scene_boundaries"] if (x["left_scene"],x["right_scene"],x["version"])==("SCENE01","SCENE02","V1"))
    boundary=c.boundary_record(old,cut)
    need(c.basis(scene)==SCENE02_BASIS and c.basis(boundary)==INBOUND_BASIS and cut["left_scene_basis_sha256"]==prior.REMOTE_BASIS
         and cut["right_scene_basis_sha256"]==SCENE02_BASIS,"prior exact official bases differ")
    sc_times=c.signed(scene,"frozen prior scene2",authority);bd_times=c.signed(boundary,"frozen prior inbound1→2",authority)
    need(sc_times[1]<=bd_times[0]<=bd_times[1]<=c.stamp_utc(r["actual_release_frozen_recorded_utc"],"actual prior release freeze"),
         "prior actual approvals not chronological")
    reviews={x["sha256"]:hrecord(root,x) for x in r["actual_current_genuine_independent_review_receipts"]}
    need(set(reviews)==set(h for v in REVIEW_PINS.values() for h in v.values())|EQUIV_REVIEW_PINS,
         "exact prior independent receipts missing")
    for kind,record in (("whole",scene),("boundary",boundary)):
        for role,field in (("qa5","qa5_review"),("root","review")):
            own=reviews[REVIEW_PINS[kind][role]]
            need(own["reviewer"]==authority[role] and own["role"]==role and own["review"]==record[field]
                 and own["actual_utc"]==record[field]["utc"],"prior own genuine independent receipt differs")
    # Check prior Scene01 actual official remote chain using unchanged narrow identity checker.
    a=old["scenes"][1]["v1_attempts"][-1]["authorization"];scope=hrecord(root,a["scope_evidence"])
    b=hrecord(root,scope["remote_predecessor_bridge"],BRIDGE);prior.check_current_scope(old,b)
    remote=hrecord(root,b["prior_release"],prior.RELEASE);packet=hrecord(root,remote["files"]["dual_signed_packet"],prior.PACKET)
    snap,remote_reviews=prior.check_release_identity(remote,packet,authority)
    need(a["prerequisites"]["previous_scene"]==snap and a["prerequisites"]["previous_inbound_boundary"] is None,
         "prior Scene02 actual start not bound to exact previous official remote")
    for role in ("qa5","root"):
        own=hrecord(root,remote["files"][role+"_own_review"]);live=hrecord(root,remote["files"][role+"_own_live"])
        need(own==remote_reviews[role] and prior.digest(live)==own["live_observation_sha256"] and live["role"]==role
             and live["reviewer_id"]==authority[role] and live["artifact"]["digest"]=="sha256:"+prior.REMOTE_ARTIFACT,
             "original independent official remote live/own evidence differs")
    prior.file_ref(root,remote["files"]["actual_final_checker_log"],prior.REMOTE_CHECKER_LOG)
    prior.file_ref(root,packet["remote"]["artifact"],prior.REMOTE_ARTIFACT)
    need(c.snapshot_time(snap,prior.REMOTE_ID,authority)<=c.stamp_utc(a["qa5_review"]["utc"],"old Scene02 BUILD QA5"),
         "actual prior Scene02 BUILD predates original remote release")
    return old
def make_gate(c,l,root,release_ref,old,mode):
    s=exact_current_scope(c,l,old,mode)
    class FrozenPriorGate(c.SceneGate):
        def prerequisites(self,version,scene_id):
            need((version,scene_id)==("V1","SCENE03") and version in self.authorized_after,"only current Scene03 prerequisites")
            self.validate_scene_spec(s)
            # Canonical snapshot of genuine previous local Scene02 plus its typed inbound boundary.
            current=self.context(version,2)
            need(current["previous_scene"]["basis_sha256"]==SCENE02_BASIS and current["previous_inbound_boundary"]["basis_sha256"]==INBOUND_BASIS,
                 "wrong previous scene/inbound basis")
            return current
        def attempts(self,scene,version,current,pending_allowed=False):
            need(scene["id"]=="SCENE03" and version=="V1","only exact current Scene03 attempt")
            for a in scene["v1_attempts"]:
                scope=self.read(a["authorization"]["scope_evidence"])
                need(scope.get("official_previous_scene02_frozen_release")==release_ref,
                     "current signed scope must bind exact previous official release")
            return super().attempts(scene,version,current,pending_allowed)
    return FrozenPriorGate(l,root)
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("ledger",type=Path);a.add_argument("--canonical-dir",type=Path,required=True)
    a.add_argument("--prior-frozen-release",type=Path,required=True);a.add_argument("--mode",choices=("prerequisites","start-scene"),required=True);z=a.parse_args()
    root=z.ledger.resolve().parent;ref=local_ref(root,z.prior_frozen_release);c=prior.load_canonical(z.canonical_dir.resolve());l=prior.load(z.ledger.resolve())
    jsonschema.Draft202012Validator(prior.load(z.canonical_dir/"scene_ledger.schema.json"),format_checker=jsonschema.FormatChecker()).validate(l)
    old=verify_release(c,root,ref);g=make_gate(c,l,root,ref,old,z.mode);g.preflight()
    if z.mode=="prerequisites":
        current=g.prerequisites("V1","SCENE03")
        print(json.dumps({"prerequisites":current,"scene_spec_basis_sha256":SCENE03_SPEC,"scene_id":"SCENE03","scene_first":275,"scene_last":466,
          "shot_ids":["P05","P06","P07"],"official_previous_scene02_frozen_release":ref,"current_source_context_checked":True,"no_actual_start":True},indent=2));return
    attempt=g.start_scene("V1","SCENE03")
    print("AUTHORIZED CURRENT SCENE03 WITH EXACT FROZEN OFFICIAL SCENE02/INBOUND AND PRIOR OFFICIAL REMOTE SCENE01; "+("record actual START receipt when work begins" if attempt["last"] is None else "continue exact existing START; no change"))
if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,jsonschema.ValidationError) as e:
        print("BLOCKED:",e,file=sys.stderr);sys.exit(2)

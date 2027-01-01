#!/usr/bin/env python3
"""Exact old incomplete PRINCIPAL cloud65 exclusion rehydration, not old scene PASS.
Works only in conjunction with exact reviewed source-context and typed-prior wrappers.
"""
import argparse,hashlib,inspect,json,re,sys
from pathlib import Path
from datetime import datetime,timezone
import jsonschema
import pr_scene2_remote_predecessor as prior
import pr_scene2_source_context_rehydration as source
SOURCE_PIN="2d8c7d82466c1e1a437b07ab9ca502110cc7caf578fb121922d8cb7fc67dfea8"
OLD_BLOCK_PIN="23452484b268c63416139d1cb616d66cd0e3525bfa06c41b55f948b6dfcf6f3e"
Q="production/SCENE01/"
REF=source.ref
PROOF=REF(Q+"R5d-actual-restored-all65-old-incomplete-cloud-EXCLUSION-EVIDENCE-NOT-ORIGINAL-INDEX.json","5ed064d87357a9ad42bcdbff386c7d44a93a11a98bddc5281425be81bce56ce8")
OLD=REF(Q+"R5d-actual-65-incomplete-cloud-pixel-exclusion-index.json",prior.CLOUD_EXCLUSION)
NATIVE=REF(Q+"scene01-native-R5d-waypoint-clipper.blend",prior.CLOUD_NATIVE)
READBACK=REF(Q+"R5d-waypoint-anchor-native-readback.json",prior.CLOUD_READBACK)
BUILD=REF(Q+"actual-start-receipt-BUILD1.json","566c9a536645005880dc611aeab420da04c9607094c09b632c0fe5c122a5c989")
ANCHOR=REF(Q+"R5d-waypoint-anchor/actual-R5d-anchor-triad-index.json","12b95afee7090980955d1bbad148d4d899d8a4f1598a62b9326d248e3ebfd498")
ANCHOR_LOG=REF(Q+"R5d-waypoint-audit-anchor.log","7ae74a0d3c6f6acb43c61b5fb2bb37514910598f4c75efa23cb96dfdd289e0d3")
DIAG=REF(Q+"R5d-fresh-current-runtime-diagnostic-new-seeds-receipt.json","151465a8d23b24721ca8372488d5ac986bb1590dd18e9fc831fc519d9741e06f")
DIAG_LOG=REF(Q+"R4b-R5d-same-current-runtime-late-witness.log","9c4325b44dd4616edde63a4063a9c1e3c28aab2e4c96420671884cbd1240d3d5")
RECEIPTS=[
"dc8e93f0e9c06184dd8c2711f860ef23c8bb96228258ba48397d5ae154cbe4f4",
"24c0ebc30a4c068e72986f57ce25005b386d0cb5c0e2be1bae5f389ff2ff82ee",
"83da3404d83bab19123f3a339b71f8cb4d519aa1bfa095223cf4bab2f169f353",
"5f0a233cb80d7af3cd48b51f720c2e01226b511671b05993d5419ab4511dc616",
"b660eaf778b5eebe0fea1f81ba5d1ff100047cc554f00b7ca6e2cb300716a37c",
"c98e8e0b8d6360d17c0a8ade48d01879c330f7b05dba8bb5b92de8fe5e80cfd6",
"ff720bdc42fd215be0f961af4f734aa34dbdf89038821dc927d988daa3652eb9"]
LOGS=[
"8ae1b11a01bb19e6741c6adc96ba6297af08824dd73919d52673c11755fdce56",
"0f626720f5eeb24b118faff8d8973b46113560d9891b5da5681b699a4896c297",
"dcece361cc29201d7823a5480c7061ff43cb4264a7888beb3656455cb0236f8e",
"4441e6744906ff673105e0da60be1cc54e447ac21c281c508828c5d7ec8ceeb3",
"70ecc6bdfb1ee339a4643dab88af4ce6a92b6c93abe0d82787985c9f4ad66cc0",
"6eac7b1280478a89cec44c10b67c7f0164463aa8cdcfef9ce42520d629ef66b4",
"7a00ba3aab178a949a73302e7f63cf43765e53f867a956a1087d024cfdddf66b"]
ORDINALS=list(range(58))+[71,72,73,74,79,100,129]
SEEDS=[0,38,71,72,73,74,79,100,129]
need=prior.need
def file(root,r):return prior.file_ref(root,r,r["sha256"])
def read(root,r):return prior.load(file(root,r))
def utc(s):
 t=datetime.fromisoformat(s.replace("Z","+00:00"));need(t.tzinfo is not None and t.utcoffset() is not None,"genuine explicit review time required");return t.astimezone(timezone.utc)

def verified_old_exclusion(g,b,c):
 root=g.root;prior.check_current_scope(g.l,b)
 need(b["partial_cloud_pixel_exclusion_index"]==OLD and source.fixed_ref(root,root/source.BRIDGE["path"])==source.BRIDGE,"original typed bridge/exclusion ref differs")
 old=root/OLD["path"];need(not old.exists() and not old.is_symlink(),"original exclusion exists or path ambiguous: use exact original bridge if recovered, no override")
 j=read(root,PROOF)
 need(j["original_expected_exclusion_index_sha256"]==OLD["sha256"] and j["old_actual_native_sha256"]==prior.CLOUD_NATIVE and j["old_partial_exclusion_only"] is True,"old restored exclusion scope not exact")
 need(file(root,NATIVE).suffix==".blend","missing exact old editable native")
 r=read(root,READBACK);need(r["source_sha256"]==prior.SOURCE and r["native_checkpoint_sha256"]==prior.CLOUD_NATIVE and r["not_approval"] is True,"old native/source identity mismatch")
 build=read(root,BUILD);need(build["authorization"]["scene_id"]=="SCENE01" and build["authorization"]["version"]=="V1","old original attempt source identity mismatch")
 # All original exact archived members listed by the independently recovered actual proof, no fake index.
 ar={}
 for x in j["actual_original_archive_refs_restored"]:
  need(x["actual_archive_member_exact"] is True and x["actual_original_archive"].endswith(".zip"),"wrong original archive membership")
  p=REF(x["path"],x["sha256"]);file(root,p)
  need(p["path"] not in ar or ar[p["path"]]==p["sha256"],"contradictory original archived refs")
  ar[p["path"]]=p["sha256"]
 recovered=j["actual_restored_65_original_raw_RGB"];need([x["ordinal"] for x in recovered]==ORDINALS and len(recovered)==65,"exact old 65 observed ordinal coverage differs")
 rows={x["ordinal"]:x for x in recovered};seen=set()
 def raw(ordinal,rawsha,rgb=None,rawbytes=None):
  q=rows[ordinal];expected=REF(Q+f"R5d-waypoint-full/f{ordinal:04d}.png",rawsha);need(q["old_incomplete_cloud_raw"]==expected,"old raw exact SHA/path differs")
  path=file(root,expected);pixel=g.image(expected)
  need(pixel==q["old_actual_raw_decoded_rgb_sha256"] and (rgb is None or pixel==rgb) and (rawbytes is None or path.stat().st_size==rawbytes) and g.frames[ordinal]["pts"]==ordinal*256,"old actual native raw/RGB/clock receipt differs")
  need(ordinal not in seen,"old duplicate frame");seen.add(ordinal);return pixel
 def log_marker(log,scope,ordinal,rawsha,path):
  need(f"ACTUAL_NATIVE_SCENE01_RENDER {scope} {ordinal} {rawsha}" in log.splitlines(),"old actual per-frame marker absent")
  hits=[x for x in log.splitlines() if x.startswith("Saved: ") and x[7:].strip().strip("'\"").replace("\\","/").endswith("/"+path)]
  need(len(hits)==1,"old actual saved filename/path receipt absent")
 receipts=[REF(Q+f"R5d-waypoint-full-actual-chunk{i:02d}-private-receipt.json",h) for i,h in enumerate(RECEIPTS,1)]
 need(j["actual_original_7_eight_frame_render_receipt_refs"]==receipts,"original seven receipt refs differ")
 for k,(rr,lh) in enumerate(zip(receipts,LOGS),1):
  y=read(root,rr);logref=REF(Q+f"R5d-waypoint-full-current-chunk{k:02d}.log",lh);log=file(root,logref).read_text()
  need(ar[rr["path"]]==rr["sha256"] and ar[logref["path"]]==lh and y["actual_native_sha256"]==prior.CLOUD_NATIVE and y["actual_scene_rig_source_receipt_sha256"]==BUILD["sha256"] and y["actual_render_log_sha256"]==lh and y["render_provider"]=="same cloud native R5d" and y["old_R4b_raw_reuse"] is False and y["source_QA_pending"] is True and y["current_actual_raw_total"]==[15,25,33,41,49,57,65][k-1] and len(y["actual_current_batch_frames"])==8,"original actual eight-frame batch receipt mismatch")
  need("scene01-native-R5d-waypoint-clipper.blend" in log and "Blender quit" in log,"old native batch clean logged render missing")
  for x in y["actual_current_batch_frames"]:
   f=x["ordinal"];need(x["source_pts"]==f*256 and f not in SEEDS,"wrong old batch source clock or seed overlap")
   path=rows[f]["old_incomplete_cloud_raw"]["path"];need(ar[path]==x["actual_raw_sha256"],"old archived raw not anchored")
   log_marker(log,"R5d-waypoint-full",f,x["actual_raw_sha256"],path)
   raw(f,x["actual_raw_sha256"],x["actual_RGB_sha256"],x["actual_raw_bytes"])
 a=read(root,ANCHOR);al=file(root,ANCHOR_LOG).read_text()
 need(a["actual_native_sha256"]==prior.CLOUD_NATIVE and a["actual_native_readback_sha256"]==prior.CLOUD_READBACK and a["not_formal_PASS"] is True and "scene01-native-R5d-waypoint-clipper.blend" in al and "Blender quit" in al,"old authentic original seven-anchor scope")
 aa={x["ordinal"]:x for x in a["actual_anchors"]};need(sorted(aa)==SEEDS[:7],"wrong original seven seed ordinals")
 d=read(root,DIAG);dl=file(root,DIAG_LOG).read_text();needle="scene01-native-R5d-waypoint-clipper.blend"
 need(d["old_raw_reuse"] is False and d["not_source_approval"] is True and d["current_total_actual_raw"]==17 and needle in dl and "ACTUAL_SAME_RUNTIME_WITNESS_END" in dl,"old late diagnostic exact source not actual")
 # Only the actual fresh R5d log segment; original R4b witness is never counted as a seed.
 dl=dl[dl.index(needle):]
 dd={x["ordinal"]:x for x in d["actual_same_current_native_render_seed_only"]};need(sorted(dd)==SEEDS[7:],"wrong two diagnostic seeds")
 seeds=j["actual_original_seeds_nine"];need([x["ordinal"] for x in seeds]==SEEDS,"old seeds incomplete")
 for x in seeds:
  f=x["ordinal"];v=aa[f] if f in aa else dd[f];sh=v["actual_R5d"] if f in aa else v["actual_raw_sha256"];tag="R5d-waypoint-anchor" if f in aa else "R5d-fresh-runtime-late-witness";path=Q+f"{tag}/f{f:04d}.png"
  need(x["actual_original_seed_source_path"]==path and x["restored_old_full_raw_path"]==Q+f"R5d-waypoint-full/f{f:04d}.png" and x["sha256"]==ar[path]==sh and v["source_pts"]==f*256,"old exact seed origin/raw/clock differs")
  orig=REF(path,sh);file(root,orig);log_marker(al if f in aa else dl,tag,f,sh,path)
  rgb=None if f in aa else v["actual_RGB_sha256"]
  if f in dd:need(v["actual_same_current_R5d_native_sha256"]==prior.CLOUD_NATIVE,"wrong diagnostic native")
  need(raw(f,sh,rgb)==g.image(orig),"restored exact seed RGB differs")
 need(seen==set(ORDINALS) and len(seen)==65,"old excluded pixel coverage incomplete")
 track=[{"ordinal":i,"source_pts":i*256,"raw_sha256":rows[i]["old_incomplete_cloud_raw"]["sha256"],"decoded_rgb_sha256":rows[i]["old_actual_raw_decoded_rgb_sha256"]} for i in ORDINALS]
 return {"schema":"jax-pr-scene2-old-cloud65-exclusion-equivalence/1","original_typed_bridge":source.BRIDGE,"original_old_unavailable_index":OLD,"actual_old_65_rehydration_proof":PROOF,"original_native":NATIVE,"original_native_readback":READBACK,"actual_original_source":source.VIDEO,"original_render_receipts":receipts+[ANCHOR,DIAG],"actual_65_original_raw_RGB_PTS_log_verified":True,"actual_old_ordinals":ORDINALS,"actual_old_exclusion_track_sha256":prior.digest(track),"actual_excluded_RGB_set_sha256":prior.digest(sorted({x["decoded_rgb_sha256"] for x in track})),"no_historical_index_rewrite_or_prior_local_scene_approval":True,"only_exclusion_no_reuse":True},set(x["decoded_rgb_sha256"] for x in track)

def review_accept(g,verified,vr_ref,vr,qa5,rootr):
 need(set(vr)=={"basis","actual_checked_utc"} and vr["basis"]==verified,"reviewed actual old exclusion verification differs")
 prev=utc(vr["actual_checked_utc"])
 for role,r in (("qa5",qa5),("root",rootr)):
  need(r["status"]=="ACTUAL_OLD_LOCAL65_EXCLUSION_EQUIVALENCE_ACCEPT" and r["role"]==role and r["reviewer"]==g.l["authority"][role] and r["decision"]=="PASS" and r["actual_old_exclusion_verification"]==vr_ref and r["actual_all65_original_raw_RGB_PTS_logs_reviewed"] is True and r["old_original_index_unavailable_and_preserved"] is True and r["no_prior_local_scene_approval_or_reuse"] is True and r["notes"].strip(),"genuine independent source-native exclusion review required")
  t=utc(r["reviewed_utc"]);need(prev<=t<=datetime.now(timezone.utc),"actual exclusion approval chronology differs");prev=t
 need(qa5["reviewer"]!=rootr["reviewer"],"distinct independent reviews required")

def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("ledger",type=Path);a.add_argument("--project-root",type=Path,required=True);a.add_argument("--canonical-dir",type=Path,required=True);a.add_argument("--mode",choices=["verify-exclusion","scene"],required=True);a.add_argument("--exclusion-verification",type=Path,required=True);a.add_argument("--exclusion-qa5",type=Path);a.add_argument("--exclusion-root",type=Path);a.add_argument("--source-verification",type=Path);a.add_argument("--source-qa5",type=Path);a.add_argument("--source-root",type=Path);z=a.parse_args()
 root=z.project_root.resolve();ledger=z.ledger.resolve();need(ledger.is_relative_to(root) and ledger.is_file(),"private exact local ledger")
 need(prior.sha(Path(prior.__file__))==source.PIN and prior.sha(Path(source.__file__))==SOURCE_PIN,"exact unchanged canonical source-only/prior bridge dependencies required")
 if z.mode=="verify-exclusion":
  l=prior.load(ledger);b=read(root,source.BRIDGE);c=prior.load_canonical(z.canonical_dir.resolve());jsonschema.Draft202012Validator(prior.load(z.canonical_dir/"scene_ledger.schema.json"),format_checker=jsonschema.FormatChecker()).validate(l);prior.check_current_scope(l,b)
  g=prior.make_gate(c,l,root,b,source.BRIDGE);g.source();v,pixels=verified_old_exclusion(g,b,c);target=z.exclusion_verification.resolve();need(target.is_relative_to(root) and not target.exists(),"fresh private exact actual exclusion verification required")
  target.write_text(json.dumps({"basis":v,"actual_checked_utc":datetime.now(timezone.utc).isoformat()},indent=2)+"\n");print("ACTUAL ALL65 OLD CLOUD RAW/RGB/PTS/LOG EXCLUSION VERIFIED ONLY; NOT A PRIOR SCENE PASS",prior.sha(target),len(pixels),flush=True);return
 need(all((z.exclusion_qa5,z.exclusion_root,z.source_verification,z.source_qa5,z.source_root)),"both source-context and old-exclusion genuine acceptance required")
 vr_ref=source.fixed_ref(root,z.exclusion_verification);vr=read(root,vr_ref);qa=read(root,source.fixed_ref(root,z.exclusion_qa5));rt=read(root,source.fixed_ref(root,z.exclusion_root))
 # Preserve every other literal check in the exact original verify_predecessor function.
 original=inspect.getsource(prior.verify_predecessor)
 a0=original.index("    # Prior cloud65 real pixels are exclusion-only");b0=original.index("    # Exact remote actual artifact/master",a0)
 need(hashlib.sha256(original[a0:b0].encode()).hexdigest()==OLD_BLOCK_PIN,"exact old incomplete-cloud-only check block differs")
 def exclusion_only(g,b,c):
  v,pixels=verified_old_exclusion(g,b,c);review_accept(g,v,vr_ref,vr,qa,rt);return pixels
 patched=original[:a0]+"    cloud = exclusion_only(g,b,c)\n"+original[b0:]
 ns=dict(prior.__dict__);ns["exclusion_only"]=exclusion_only;exec(compile(patched,"<exact-original-predecessor-only-old-exclusion-block-adapter>","exec"),ns)
 prior.verify_predecessor=ns["verify_predecessor"]
 sys.argv=[sys.argv[0],str(ledger),"--project-root",str(root),"--canonical-dir",str(z.canonical_dir),"--mode","scene","--verification",str(z.source_verification),"--qa5-review",str(z.source_qa5),"--root-review",str(z.source_root)]
 source.main();print("ACTUAL EXACT OLD INCOMPLETE65 PIXEL EXCLUSION EQUIVALENCE ALSO VERIFIED; NO PRIOR LOCAL PASS OR REUSE",flush=True)
if __name__=="__main__":
 try:main()
 except (ValueError,KeyError,TypeError,OSError,ArithmeticError,jsonschema.ValidationError) as e:print("BLOCKED:",e,file=sys.stderr);sys.exit(2)

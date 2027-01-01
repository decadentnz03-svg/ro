#!/usr/bin/env python3
"""Exact PRINCIPAL V1 SCENE02 final-only source context rehydration companion.

Original canonical and accepted provider predecessor bridge are hashed and unchanged.
No historical old container fabricated, no changed source/native/authority/scene basis.
"""
import argparse,copy,hashlib,json,sys,types
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction
import jsonschema
import pr_scene2_remote_predecessor as prior

PIN="06bec2ffc62c4bf563e89e0511bcd17dcf19a0a14f009cab52741e1471a19104"
EP=prior.EPISODE
Q="research/SCENE02-source-only/"
def ref(path,sha):return {"path":path,"sha256":sha}
VIDEO=ref("source/PRINCIPAL-original.mp4",prior.SOURCE)
SHEET=ref(Q+"SCENE02-source-intent-ACTUAL.json","341e39a6e0bf952f816bd101a6897ce9f9c9be9dcac8b4a95a4bc66e04c68b1c")
MANIFEST=ref(Q+"canonical-source-context-f86-318-manifest.json","1ff4f74ca50de4434ac02cbbf8aeb61fae21fa95d5d855b683ed8034483dffb1")
HISTORIC=ref(Q+"SCENE02-V1-actual-source-scope-proposal-await-authority.json","722588ff41b4a3aa00bcad39167c3197c0727e719fedf38d8ab41178901ce113")
SCOPE=ref(Q+"SCENE02-V1-source-scope-WITH-REMOTE-BRIDGE-AWAIT-QA5-ROOT.json","ec68deb7a7fd7da2675ba973ae6b629d811db0f7aed76d8ffb4e3c5e7f2443fc")
BRIDGE=ref(Q+"SCENE02-REMOTE-PREDECESSOR-BRIDGE-PRIVATE.json","f32f601fb103a9b721e47a4cb132aeb38c86f0fd599033f0850f5fb3d6e86c0d")
START=ref("production/SCENE02/ACTUAL-SCENE02-BUILD1-START-RECEIPT.json","6b873a7f3146024d0cfb6b17d8d15a9170157951dbcc52f60e6c1ffd71805853")
START_GATE=ref("production/SCENE02/ACTUAL-SCENE02-START-GATE-EXECUTION-RECEIPT.json","93176a1e2ed72792f5e768b1423bb727f980440cc13aed3e8ae36ba2cc37bf3a")
SPEC="d31e8bb185fc228702876af3d7ad1e36b4975af2f772b0c5130886814e06b1e5"
EQUIV=ref(Q+"ACTUAL-REHYDRATED-source-context-movies-equivalence-PRIVATE.json","d71b572ba2c82e50e359ff3618abd0404944ad3bd830f5e6673f85ac5d8e50fc")
OLD_NORMAL=ref(Q+"source-f86-318-silent-60.mp4","bb9f52918161b078d50094c26f50e79f64b2134e4339a968e96187f7463f3554")
OLD_SLOW=ref(Q+"source-f86-318-silent-15.mp4","20791c036e71a4b5fd883d0db8da8a63d76b4553eaff514a48296a4245db1101")
NEW_NORMAL=ref(Q+"ACTUAL-REHYDRATED-original-context-f86-318-silent-60.mp4","6e4da70873cf00ede079a50cf386f8b2b8a6b69e435b8e0fb92d3615442c1923")
NEW_SLOW=ref(Q+"ACTUAL-REHYDRATED-original-context-f86-318-silent-15.mp4","2861f6e6a41b3727055e88dd3db0b2ffbf28f98f6fae37d1cf6374f67e7bdcfe")
need=prior.need
def load_ref(root,r):return prior.load(prior.file_ref(root,r,r["sha256"]))
def fixed_ref(root,p):
 p=p.resolve();need(p.is_relative_to(root) and p.is_file(),"review evidence must be below exact private project root")
 return ref(str(p.relative_to(root)),prior.sha(p))
def utc(s):return datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(timezone.utc)
def scope_identity(c,l,scene,sheet,proof,original_scope,typed_scope,start,root=None):
 need(l["episode"]==EP and l["source"]["video"]==VIDEO and scene["id"]=="SCENE02" and (scene["first"],scene["last"],scene["lead_in"],scene["payoff"],scene["shot_ids"])==(130,274,{"first":86,"last":129},{"first":275,"last":318},["P03","P04"]),"only exact PRINCIPAL V1 Scene02 source context")
 need(scene["intent_sheet"]==SHEET and c.basis(c.scene_spec_record(l,scene))==SPEC,"immutable signed original scene specification differs")
 expected={"frames":MANIFEST,"normal_silent_clip":OLD_NORMAL,"slow_silent_clip":OLD_SLOW,"slow_factor":"4"}
 need(sheet["source_context"]==expected and sheet["source_sha256"]==prior.SOURCE and sheet["scene_id"]=="SCENE02","original signed source sheet/old refs differ")
 for s in (original_scope,typed_scope):
  need(s["source_sha256"]==prior.SOURCE and s["scene_id"]=="SCENE02" and s["version"]=="V1" and s["source_intent"]==SHEET and s["exact_current_source_context"]==MANIFEST and s["exact_silent_normal"]==OLD_NORMAL and s["exact_silent_quarter"]==OLD_SLOW,"historical source scope references differ")
 need(typed_scope["remote_predecessor_bridge"]==BRIDGE,"remote predecessor scope not exact")
 need(len(scene["v1_attempts"])==1,"only original single genuine Scene02 V1 BUILD1 scope")
 at=scene["v1_attempts"][0];need(at["receipt"]==START and c.attempt_receipt(at)==start and at["authorization"]["scope_evidence"]==SCOPE and at["authorization"]["scene_spec_basis_sha256"]==SPEC and at["authorization"]["mode"]=="BUILD" and at["attempt_started_utc"]=="2026-12-31T02:50:15.557421Z","original genuine START/authority not unchanged")
 need(proof["source_original"]==VIDEO and proof["exact_prior_original_source_context_manifest"]==MANIFEST and proof["historic_original_scope"]==HISTORIC and proof["actual_233_original_PNG_bytes_and_RGB_exact_for_all_older_rows"] is True and proof["no_forged_historic_ref_or_gate"] is True,"wrong actual rehydration evidence")
 for k,old,new,step in (("exact_silent_normal",OLD_NORMAL,NEW_NORMAL,1000),("exact_silent_quarter",OLD_SLOW,NEW_SLOW,4000)):
  r=proof["actual_current_rehydrated_source_clips"][k]
  need(r["historic_exact_omitted_container"]==old and r["actual_rederived_new_container"]==new and old["sha256"]!=new["sha256"] and r["actual_clock_timebase"]=="1/60000" and r["actual_pts"]==[i*step for i in range(233)] and r["decoded_RGB_all233_original_exact_previously_verified"] is True,"wrong exact new source-only container or PTS")
 if root is not None:
  for r in (OLD_NORMAL,OLD_SLOW):
   p=root/r["path"];need(not p.exists() and not p.is_symlink(),"historical exact source context exists or path ambiguous; use original checker if exact restored, do not override changed file")
 return expected

def rehydrated_sheet(sheet,expected):
 need(sheet["source_context"]==expected,"context override only two exact old source refs")
 x=copy.deepcopy(sheet);x["source_context"]["normal_silent_clip"]=NEW_NORMAL;x["source_context"]["slow_silent_clip"]=NEW_SLOW
 return x

def validate_context(c,g,scene,sheet,root,original_check):
 original=load_ref(root,HISTORIC);typed=load_ref(root,SCOPE);start=load_ref(root,START);proof=load_ref(root,EQUIV)
 prior.file_ref(root,BRIDGE);prior.file_ref(root,START_GATE);need(sheet==load_ref(root,SHEET),"transient source sheet not original exact")
 expected=scope_identity(c,g.l,scene,sheet,proof,original,typed,start,root)
 m=load_ref(root,MANIFEST);rows=m["rows"]
 need(m["source_sha256"]==prior.SOURCE and m["scene_id"]=="SCENE02" and (m["first"],m["last"])==(86,318) and [q["ordinal"] for q in rows]==list(range(86,319)) and m["source_pts_measured_original_timebase"]=="1/15360","exact original 233 row manifest scope")
 need(g.l["source"]["width"]==1080 and g.l["source"]["height"]==1920 and g.timebase==Fraction(1,15360),"original source dimensions/clock differs")
 # Canonical actual full source decode kept; exact old PNG bytes via its file() and decoded RGB from actual original.
 transient=rehydrated_sheet(sheet,expected)
 original_check(scene,transient)
 actual=g.pixels(VIDEO)
 need(len(actual)==2352,"original source frame count differs")
 for q in rows:
  i=q["ordinal"];need(q["source_pts"]==g.frames[i]["pts"]==i*256 and Fraction(q["elapsed"])==Fraction(i,60) and q["actual_source_rgb_sha256"]==g.image(q["source"],True)==actual[i],"historical exact original source row RGB/PTS differs")
 for new,step in ((NEW_NORMAL,1000),(NEW_SLOW,4000)):
  p=g.probe(new);need(p["time_base"]==Fraction(1,60000) and p["pts"]==[i*step for i in range(233)] and p["size"]==(1080,1920) and not p["has_audio"] and g.pixels(new)==actual[86:319],"new actual exact lossless source RGB and own clock mismatch")
 need(g.l["scenes"][1]["intent_sheet"]==SHEET and sheet["source_context"]==expected and c.basis(c.scene_spec_record(g.l,scene))==SPEC,"historical source sheet or authority was mutated")
 return {"schema":"jax-pr-scene2-original-source-context-equivalence/1","episode":EP,"scene_id":"SCENE02","version":"V1","source_context_ordinals":[86,318],"source_context_frame_count":233,"source_original":VIDEO,"original_signed_intent_sheet":SHEET,"original_context_manifest":MANIFEST,"original_scope":HISTORIC,"typed_original_scope":SCOPE,"original_start":START,"original_start_gate_receipt":START_GATE,"original_scene_spec_basis_sha256":SPEC,"original_remote_predecessor_bridge":BRIDGE,"actual_rehydration_proof":EQUIV,"historical_old_normal_unavailable":OLD_NORMAL,"historical_old_quarter_unavailable":OLD_SLOW,"actual_new_normal":NEW_NORMAL,"actual_new_quarter":NEW_SLOW,"actual_original_source_PNG_RGB_PTS_all233_verified":True,"actual_new_normal_and_quarter_decoded_RGB_PTS_exact":True,"actual_source_context_decoded_RGB_track_sha256":prior.digest(actual[86:319]),"source_original_clock":"1/15360","new_normal_clock":"1/60000 f*1000","new_quarter_clock":"1/60000 f*4000","no_historical_ref_or_START_change":True,"only_source_context_read_equivalence_not_scene_PASS":True}

def check_reviews(g,verified,basis,vr,qa5,rootr):
 need(set(vr)=={"basis","actual_checked_utc"} and vr["basis"]==verified,"actual reviewed source context verification body changed")
 t=utc(vr["actual_checked_utc"]);need(t>=utc("2026-12-31T23:19:11.646436+00:00"),"review verification cannot predate actual rehydration")
 prev=t
 for role,r in (("qa5",qa5),("root",rootr)):
  need(r["status"]=="ACTUAL_SOURCE_ONLY_CONTEXT_EQUIVALENCE_ACCEPT" and r["role"]==role and r["reviewer"]==g.l["authority"][role] and r["decision"]=="PASS" and r["actual_source_context_verification"]==basis and r["actual_original_and_new_context_RGB_PTS_reviewed"] is True and r["old_container_refs_unavailable_and_preserved"] is True and r["no_new_START_or_scene_approval"] is True and isinstance(r["notes"],str) and r["notes"].strip(),"genuine independent source-context review required")
  t=utc(r["reviewed_utc"]);need(prev<=t<=datetime.now(timezone.utc),"source-only independent review chronology differs");prev=t
 need(qa5["reviewer"]!=rootr["reviewer"]!="","distinct review roles")

def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("ledger",type=Path);a.add_argument("--project-root",type=Path,required=True);a.add_argument("--canonical-dir",type=Path,required=True);a.add_argument("--mode",choices=["verify-source-context","scene"],required=True);a.add_argument("--verification",type=Path,required=True);a.add_argument("--qa5-review",type=Path);a.add_argument("--root-review",type=Path);z=a.parse_args()
 root=z.project_root.resolve();ledger=z.ledger.resolve();need(ledger.is_relative_to(root) and ledger.is_file(),"private exact ledger must be under project root")
 need(prior.sha(Path(prior.__file__))==PIN,"unchanged exact typed predecessor bridge required")
 l=prior.load(ledger);b=load_ref(root,BRIDGE);c=prior.load_canonical(z.canonical_dir.resolve());jsonschema.Draft202012Validator(prior.load(z.canonical_dir/"scene_ledger.schema.json"),format_checker=jsonschema.FormatChecker()).validate(l);prior.check_current_scope(l,b)
 g=prior.make_gate(c,l,root,b,BRIDGE);s=g.scene_ids["SCENE02"];sheet=load_ref(root,SHEET);old=g.check_source_context
 if z.mode=="verify-source-context":
  need(z.qa5_review is None and z.root_review is None,"source-only technical verification does not issue independent approval")
  g.source();verified=validate_context(c,g,s,sheet,root,old)
  output=z.verification.resolve();need(output.is_relative_to(root) and not output.exists(),"fresh private actual verification record required")
  output.write_text(json.dumps({"basis":verified,"actual_checked_utc":datetime.now(timezone.utc).isoformat()},indent=2)+"\n")
  print("ACTUAL EXACT 233 SOURCE PNG/RGB/PTS + NEW SILENT NORMAL/QUARTER EQUIVALENCE VERIFIED; NOT SCENE PASS",prior.sha(output),flush=True);return
 need(z.qa5_review is not None and z.root_review is not None,"actual independent QA5 and root source-only receipts required")
 vr_ref=fixed_ref(root,z.verification);vr=load_ref(root,vr_ref);qr=fixed_ref(root,z.qa5_review);rr=fixed_ref(root,z.root_review);qa5=load_ref(root,qr);rootr=load_ref(root,rr)
 def actual_context_override(self,scene,current_sheet):
  verified=validate_context(c,self,scene,current_sheet,root,old);check_reviews(self,verified,vr_ref,vr,qa5,rootr)
 g.check_source_context=types.MethodType(actual_context_override,g)
 g.preflight();g.final_scene2()
 print("ACTUAL LOCAL SCENE02 PINNED CANONICAL + EXACT REMOTE PREDECESSOR + SOURCE-ONLY REHYDRATION EQUIVALENCE BRIDGE PASS; authentic independent review retained.",flush=True)
if __name__=="__main__":
 try:main()
 except (ValueError,KeyError,TypeError,OSError,ArithmeticError,jsonschema.ValidationError) as e:print("BLOCKED:",str(e),file=sys.stderr);sys.exit(2)

from pathlib import Path
import json,hashlib,sys
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'qa/scene-v2')]
from check_scene_ledger import SceneGate,basis,scene_spec_record
def ref(p):
 p=Path(p)
 if not p.is_absolute():p=P/p
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return {'path':str(p.relative_to(P)),'sha256':h}
p=P/'scene-ledger-recovery-R2.json';d=json.loads(p.read_text());g=SceneGate(d,P)
# No attempt unless official current independent global prerequisites and native cast dual approval are verified.
g.preflight()
sid=d['scenes'][0]['id'];s=d['scenes'][0];assert not s['v1_attempts'] and not s['v1']
pr=g.prerequisites('V1',sid);spec=basis(scene_spec_record(d,s))
S=P/'episode/SCENE01-recovery';S.mkdir(parents=True,exist_ok=True)
scope={'status':'NEW whole-scene recovery BUILD scope proposal (unsigned, no actual START)','episode':'FIRSTWORD','source_clock':{'source':d['source']['video'],'exact_pts':d['source']['pts_manifest'],'source_range':[0,251],'fps':60,'frames':252,'duration':'21/5'},'scope_scene_id':sid,'scene_index':0,'internal_angles':s['shot_ids'],'source_intent_sheet':s['intent_sheet'],'source_recovery_camera':ref('preflight/SCENE01-source-camera-recovery-notes.json'),'source_camera_measurements':[ref('source/S002-source-notes.json'),ref('source/S003-source-notes.json'),ref('source/scene01-context/scene01-source-camera-landmarks.json')],'source_prop_measured_track':ref('source/scene01-context/scene01-source-prop-pixel-track.json'),'native_cast_new_dual_proof':d['preflight']['cast_rig_misc_audit'],'native_cast_checkpoint':ref('preflight/FIRSTWORD-cast-R2.blend'),'map_input_audit':d['preflight']['map_base_audit'],'verified_assets':d['preflight']['asset_audit'],'historical_visual_witness_only':[ref('historical-recovered/FIRSTWORD-old-actual-FE-visual-only.jpg'),ref('historical-recovered/FIRSTWORD-S001-S002-actual-native-silent.mp4'),ref('historical-recovered/FIRSTWORD-S001-S002-actual-source-render-muted.mp4')],'historical_scene_ledger_archive':ref('historical-recovered/scene-ledger.json'),'historical_native_not_retained':'Cloud removed old original native F/E and incomplete joint scene, previous raw pair and START receipts unavailable. New BUILD all252, no prior exact native bytes retained, no old authorization carried. Historical render visuals are only reference.',
'actual_scope':'Reconstruct source family yard, self-build hero facade/house/chair/floor/pad/curb and road; keep exact complete original T1 immutable in original scene/file and append episode-only copy; use verified actual free CC0 web, bird, slide. Current stable native gray Tank Rebo Dad black Pal and original R6 joints, native stepped Misc packed. All five camera ranges built jointly from source world/action, source relative projection and exact captions, bird/web and near hand slide release/contact source timeline, stable actors/ground/joints. Native real shadows natural lighting no global grade. No source soundtrack, no unrelated props or new geometry controls. Whole current scene only f0–251, do not build f252 onward. Source set and chair are new production outputs to author inside scope; actual native evidence before scene approval, no claim pre-existing model. Source silhouette deviations from new cast checked at phone scale. No individual formal shot gates. Review all actual 252 source/native full frames, exact PTS, normal and half speed, internal cuts and contact/performance. Native checkpoint, scripts and receipt private durable backup before heavy rendering; fair shared flock, no public media or restricted assets.',
'prerequisites':pr,'scene_spec_basis_sha256':spec}
sp=S/'BUILD1-scope-recovery.json';sp.write_text(json.dumps(scope,indent=2,ensure_ascii=False)+'\n')
a={'episode':d['episode'],'scene_id':sid,'scene_first':s['first'],'scene_last':s['last'],'shot_ids':s['shot_ids'],'version':'V1','attempt_index':1,'produced_by':d['authority']['producer'],'mode':'BUILD','prior_receipt_sha256':None,'prerequisites':pr,'scope_reason':'Recover after actual cloud data loss: fresh native whole scene BUILD all252 exact original source, no previous native retained; scene-specific real architecture/props/action proof. Not historical attempt reuse.','scope_evidence':ref(sp),'retained_from':None,'qa5_review':None,'review':None,'scene_index':0,'scene_spec_basis_sha256':spec}
s['v1_attempts']=[{'authorization':a,'attempt_started_utc':None,'voided_utc':None,'void_reason':None,'receipt':None}]
p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
print('UNSIGNED NEW SCENE SCOPE',basis(a),'scope',ref(sp),'ledger',ref(p),'spec',spec)

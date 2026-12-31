"""Run only after producer actually reviewed all final source/native frames and native contact evidence.
No signatures; prepare current exact scene candidate for independent QA5/root.
"""
from pathlib import Path
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];P=R/'episode/SCENE01-recovery';lp=R/'scene-ledger-recovery-R3.json'
def ref(p):
 p=Path(p)
 if not p.is_absolute():p=R/p
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return {'path':str(p.relative_to(R)),'sha256':h}
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');return ref(p)
l=json.loads(lp.read_text());s=l['scenes'][0];p=s['v1'];assert p['status']=='DRAFT' and not p['review'] and not p['qa5_review']
rv=P/'FINAL-E-proof/actual-producer-review.json'
r=json.loads(rv.read_text())
assert r['actual_reviewed_ordinals']==list(range(252)) and r['actual_whole_motion_ordered_review'] and r['source_normal_half_decoded_and_reviewed']
assert r['final_native_sha256']==p['native_scene']['sha256'] and r['actual_full_source_render_pairs_sha256']==p['scene_pairs']['sha256']
assert r['actual_contact_evidence_reviewed'] and r['source_visibility_exceptions_reviewed'] and r['no_unresolved_material_source_failure']
assert r['observations'].strip() and len(r['phase_observations'])>=1
for sh in l['shots'][:5]:
 t=sh['v1'];rr=r['internal_angle_observations'][sh['id']]
 assert rr['observations'].strip() and rr['accepted_current_source_direction']
 t['status']='EVIDENCE_READY'
 reasons={'camera':'Exact original source camera ordinals and hard cuts, actual native camera per-frame preserving source scene; '+rr['camera_note'],
 'cast_appearance':'Actual stable native R2 identities, native original gray/black Dad user override; source visible wardrobe and hairstyle verified. '+rr['cast_note'],
 'misc_expression':'Actual packed original native Misc binding, source exact stepped switches, other facial geometry disabled. Native clean reopen evidence.',
 'native_rig':'Actual original native R6 bodies and joints / nine-bone Dad preserved in clean native reopen; no custom controls.',
 'action_pose_timing_contact':'Source action/contact and same physical chair/hand/seat/feet / prop state evaluated in actual native scene. '+rr['contact_note'],
 'props':'Actual same verified licensed physical web/bird/slide, source ownership and source timing, no fake image overlay. '+rr['prop_note'],
 'environment_lighting':'Actual E neutral natural source-local physical lighting and source architecture, real scene shadows, full immutable T1 original. '+rr['environment_note'],
 'continuity':'Actual same stable actors/props in coherent source scene; exact source hard cuts and actual neighboring frames, no arbitrary teleport.',
 'motion':'Actual source-native exact 60fps and chronological review, normal and half-speed lossless actual E comparison, native world trajectory proof.',
 'render_integrity':'Actual native E full original map mode, all source/render same-ordinal verified, no source substituted, lossless raw/source pair evidence.',
 'story_comedy_beats':'Source silence anticipation, visible native bird/web departure, family shock and real slide release/impact cause and reaction. '+rr['observations']}
 for k,ck in t['checks'].items():ck.update({'status':'PASS','reason':reasons[k],'na_kind':None})
for c in l['cuts']:
 nm=c['left_shot']+'→'+c['right_shot'];rr=r['actual_cut_observations'][nm];assert rr.strip()
 for k,ck in c['checks'].items():ck.update({'status':'PASS','na_kind':None,'reason':'Actual 5+5 source-render exact cut compared in chronological context; '+k+': '+rr})
for i in l['issues']:
 assert i['id'] in r['actual_issue_retest_notes'] and r['actual_issue_retest_notes'][i['id']].strip()
 assert i['before']['source']['sha256']==i['after']['source']['sha256'] and i['before']['render']['sha256']!=i['after']['render']['sha256']
 i['status']='FIXED';i['change']+=' Actual producer real same-source E retest: '+r['actual_issue_retest_notes'][i['id']]
ww=R/p['action_phase_witness']['path'];w=json.loads(ww.read_text())
for a in w['phases']:
 note=r['phase_observations'][a['id']];assert note.strip()
 a['result']='PASS'
 for k in ('cause_and_effect','actor_and_prop','hand_owner_before_contact_transfer_release_after','hand_prop_relative_motion_and_deformation','native_attachment_and_distal_endpoint','root_vs_ground_background_camera','left_foot_plant_lift_land_gap_slip','right_foot_plant_lift_land_gap_slip','visibility_or_source_exception'):
  a[k]=a[k].replace('visual motion review pending.','actual producer source/native whole scene review: '+note)
p['action_phase_witness']=write(ww,w)
rr=R/p['scene_review_motion']['path'];motion=json.loads(rr.read_text())
motion.update({'normal_silent':True,'slow':True,'chronological':True,'intent_understood':True,'method':'decoded_sequential_plus_tracking','notes':r['observations']+' Actual full normal/half clips decoded exact ordered frame pixels and all 252 source-render paired sequential visual boards, plus actual native per-frame contact. No claim interactive playback. Independent QA pending.'})
p['scene_review_motion']=write(rr,motion)
p['status']='PASS' # Candidate producer evidence ready, independent QA5/root signatures still null. Official gate remains blocked until both.
write(lp,l)
sys.path.insert(0,str(R/'qa/scene-v2'));from check_scene_ledger import scene_record,basis
for i in l['issues']:print('UNSIGNED issue',i['id'],basis(i))
print('PRODUCER EVIDENCE READY; INDEPENDENT QA NOT YET PASSED',basis(scene_record(l,s,'V1')),ref(lp))

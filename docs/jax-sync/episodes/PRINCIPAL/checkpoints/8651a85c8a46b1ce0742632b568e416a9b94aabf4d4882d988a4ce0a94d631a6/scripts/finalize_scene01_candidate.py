"""Assemble current actual whole scene candidate AFTER explicit producer source/normal/slow review.
Produces unsigned issue retests and unsigned scene candidate only; QA5/root stamps must be authentic.
No source video/music published, no separate formal camera-angle approvals.
"""
from pathlib import Path
import json,hashlib,sys,math
from fractions import Fraction
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';sys.path.insert(0,str(P/'qa'))
from check_scene_ledger import PHASE_FIELDS,scene_record
from check_ledger import basis
TAG=sys.argv[1];D=O/f'{TAG}-actual-proof';N=O/f'{TAG}-native-readback.json';M=O/f'scene01-native-{TAG}.blend';REVIEW=D/'producer-actual-review.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':p.relative_to(P).as_posix(),'sha256':sha(p)}
def write(n,v):
 p=D/n;assert not p.exists(),p;p.write_text(json.dumps(v,indent=2)+'\n');return p
L=json.loads((P/'scene-ledger-recovery.json').read_text());sc=L['scenes'][0];src=L['source']['video']['sha256'];a=sc['v1_attempts'][-1];producer=L['authority']['producer'];q=json.loads(REVIEW.read_text())
assert q['actual_all_130_source_render_pairs_inspected'] and q['normal_silent'] and q['slow'] and q['chronological'] and q['intent_understood'] and q['no_unintended_material_action_collision_error'] and q['producer']==producer
assert q['method'] in ('real_player','decoded_sequential_plus_tracking') and q['notes'].strip() and q['accepted_actual_native']==sha(M)
inv=json.loads((D/'actual-proof-inventory.json').read_text());assert inv['actual_pixel_binding_verified'] and inv['actual_native_sha256']==sha(M) and inv['actual_all_frame_count']==130
assert q['normal_sha256']==sha(P/inv['normal_silent_comparison']['path']) and q['slow_sha256']==sha(P/inv['slow_comparison']['path']) and q['pairs_sha256']==sha(D/'scene-pairs.json')
actual=json.loads(N.read_text());rows=actual['actual_current_all_frames'];pairs=json.loads((D/'scene-pairs.json').read_text())['rows'];ph=json.loads((P/'research/SCENE01-source-intent.json').read_text())['phases'];assert len(rows)==len(pairs)==130
# Check producer authored actual accepted phase observations, never auto-derive visual approval from still metadata.
assert set(q['phase_notes'])=={p['id'] for p in ph} and all(v.strip() for v in q['phase_notes'].values())
assert set(q['issue_retests'])=={i['id'] for i in L['issues'] if i['scene_id']=='SCENE01'} and all(v.strip() for v in q['issue_retests'].values())
tracks={k:[] for k in ('hand_prop_track','native_attachment_distal_endpoint','root_vs_camera_world_track','left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy','phase_motion')}
source_foot_visible_until={'JAX':{'Left':28,'Right':28},'MOM':{'Left':-1,'Right':24}} # Actual original early seated feet/standing right foot; later source crop, near-side Jax obscures Mom other foot.
def obs(id,visibility,reason,**kw):return {'actor_id':id,'visibility':visibility,'reason':reason,**kw}
for p in ph:
 for i in range(p['first'],p['last']+1):
  n=rows[i];pr=pairs[i];common={'phase_id':p['id'],'ordinal':i,'source_pts':n['source_pts'],'source_sha256':pr['source']['sha256'],'render_sha256':pr['render']['sha256']};assert n['ordinal']==i
  jphase='stretched attached' if i<79 else 'released exactly now, blob remains' if i==79 else 'arm lowers without tether' if i<90 else 'released original hand no gum contact'
  jf='Source native left distal cuff visible or partially framed; no assertion of separate fingers.' if i<79 else 'Source native arm releases/lowers; gum blob remains until hair detachment.'
  jstate=obs('JAX','VISIBLE',jf,hand='LEFT' if i<90 else 'NONE',owner='JAX cuff and original hair' if i<79 else 'original hair blob only',prop_id='P-GUM',contact_state=jphase,relative_motion='Same actual native cuff track; original tether ends at cuff' if i<79 else 'No retained tail; arm lowers then rests',deformation_state='Actual tapered strand attached' if i<79 else 'Separate strand hidden, no tail flight')
  mstate=obs('MOM','VISIBLE' if i<=72 or i>=97 else 'OCCLUDED_IN_SOURCE','Actual source raised trimmer clear before pivot and rear-crown clipper after hair clears; hidden by source hair/head during middle pivot.' if 73<=i<97 else 'Source native held clipper/grip visible; no transfer.',hand='LEFT',owner='MOM',prop_id='P-CLIPPER',contact_state='same native continuous grip',relative_motion='held near face before pivot; same rear crown after pivot',deformation_state='solid clipper, original eight silver comb teeth')
  tracks['hand_prop_track'].append(dict(common,actor_samples=[jstate,mstate]))
  tracks['native_attachment_distal_endpoint'].append(dict(common,actor_samples=[obs('JAX','VISIBLE',jf,prop_parent='original hair assembly' if i<97 else 'detached original hair+blob assembly',attachment_state=jphase,distal_endpoint_world_xyz=n['JAX_cuff_world']),obs('MOM',mstate['visibility'],mstate['reason'],prop_parent='Mom Left Arm native joint',attachment_state='native clipper grip constant; evaluated gap '+str(n['clipper_grip_gap']),distal_endpoint_world_xyz=n['MOM_native_distal_grip'])]))
  tracks['root_vs_camera_world_track'].append(dict(common,actor_samples=[obs('JAX','VISIBLE','Source seated stable body and fixed kitchen landmarks; actor head visible in both source angles.',root_world_xyz=n['JAX_root'],ground_landmark_world_xyz=n['actual_source_projection']['JAX_seat_world'],camera_world_xyz=n['camera_world'],movement_note='Seated source actor root stable, native camera push and hard f72 cut, not actor rescaling.'),obs('MOM','VISIBLE','Source standing behind/right, turns f73 while same kitchen and source camera retained.',root_world_xyz=n['MOM_root'],ground_landmark_world_xyz=[0,0,n['actual_source_projection']['floor_surface_z']],camera_world_xyz=n['camera_world'],movement_note='Actual native standing root with same source floor z; f73 pivot; rear crown grip follows native existing shoulder.')]))
  for side,tk in [('Left','left_foot_eval_sole_gap_world_xy'),('Right','right_foot_eval_sole_gap_world_xy')]:
   ls=[]
   for id in ('JAX','MOM'):
    v=n['feet_actual_sole_world'][id][side];z=n['actual_source_projection']['floor_surface_z'];vis=i<=source_foot_visible_until[id][side]
    state='OTHER' if id=='JAX' or i>72 else 'PLANTED';kwargs={'phase':state,'evaluated_sole_xyz':v,'world_xy':v[:2],'surface_z':z,'sole_gap_z':v[2]-z}
    if state=='PLANTED':old=rows[0]['feet_actual_sole_world'][id][side][:2];kwargs.update(plant_reference_world_xy=old,planted_drift_xy=[a-b for a,b in zip(v[:2],old)])
    ls.append(obs(id,'VISIBLE' if vis else 'OCCLUDED_IN_SOURCE','Source early seated hanging sole or standing sole visible; evaluated native contact measured.' if vis else 'Source camera push/reverse crop or foreground seated body obscures this sole; actual native numeric evaluated proof still included, no inferred visible foot action.',**kwargs))
   tracks[tk].append(dict(common,actor_samples=ls))
  tracks['phase_motion'].append(dict(common,actor_samples=[obs(id,'VISIBLE','Source whole-sequence and actual paired motion evaluated.',motion_note=q['phase_notes'][p['id']]) for id in ('JAX','MOM')]))
trk=write('actual-action-tracks.json',{'scene_id':'SCENE01','source_sha256':src,'version':'V1','tracks':tracks})
wit=[]
for p in ph:
 rr=rows[p['first']:p['last']+1];g=[n['tail_endpoint_gap'] for n in rr if n['tail_endpoint_gap'] is not None];notes={k:p[k] for k in PHASE_FIELDS};notes['cause_and_effect']+=' | Actual producer scene comparison: '+q['phase_notes'][p['id']];notes['native_attachment_and_distal_endpoint']+=f' | Actual max cuff gap {max(g) if g else "released"}; actual max clipper grip gap {max(x["clipper_grip_gap"] for x in rr)}; evaluated source/native proof.'
 wit.append({'id':p['id'],'result':'PASS',**notes,'key_pairs':[{'ordinal':i,'source_sha256':pairs[i]['source']['sha256'],'render_sha256':pairs[i]['render']['sha256']} for i in p['key_ordinals']],'evidence':{k:ref(trk) for k in tracks}})
w=write('actual-action-phase-witness.json',{'source_sha256':src,'scene_id':'SCENE01','version':'V1','phases':wit})
# All current producer check notes explicit, actual files verified. Reviewers independently verify final basis.
def check(reason,evidence):return {'status':'PASS','reason':reason,'na_kind':None,'evidence':evidence}
assert set(q['internal_checks'])=={'camera','cast_appearance','misc_expression','native_rig','action_pose_timing_contact','props','environment_lighting','continuity','motion','render_integrity','story_comedy_beats'}
for shot in L['shots'][:2]:
 sid=shot['id'];lo,hi=shot['first'],shot['last'];key={lo,hi}
 for p in shot['critical_beats']:key.update((p['before'],p['beat'],p['after']))
 for k in ('setup','reaction','hold','payoff'):
  p=shot['comedy'][k]
  if p:key.update((p['first'],p['last']))
 refs={'camera':ref(N),'cast_appearance':ref(D/f'{sid}-pairs.json'),'misc_expression':ref(D/f'{sid}-misc.json'),'native_rig':ref(N),'action_pose_timing_contact':ref(trk),'props':ref(N),'environment_lighting':ref(D/f'{sid}-pairs.json'),'continuity':ref(D/'P01-P02-internal-cut.json'),'motion':ref(D/f'{sid}-source-native-1x-lossless.mp4'),'render_integrity':ref(D/f'{sid}-pairs.json'),'story_comedy_beats':ref(w)}
 ver={'rig':'native exact original R6 '+sha(N),'hair_outfit':'actual stable dual R3 cast + same JAX hair-bald assembly','camera':TAG+' exact source '+sid+' camera','pose':TAG+' evaluated native source world trajectory','timeline':'exact original 60fps source 256/15360 PTS','map_props':TAG+' source authored kitchen and original 4 approved props','misc':'actual native Misc116→77→102, Mom24'}
 shot['v1']={'status':'EVIDENCE_READY','produced_by':producer,'pairs':ref(D/f'{sid}-pairs.json'),'motion_comparison':ref(D/f'{sid}-source-native-1x-lossless.mp4'),'misc_switches':ref(D/f'{sid}-misc.json'),'native_rig_proof':ref(N),'key_ordinals':sorted(key),'version_ids':ver,'checkpoint':ref(M),'checks':{k:check(q['internal_checks'][k],refs[k]) for k in refs},'landmark_pose_track':ref(N),'physical_contact_state':ref(trk),'interpolation_witness':ref(w)}
cutproof=ref(D/'P01-P02-internal-cut.json');assert set(q['internal_cut_checks'])=={'gaze','hands','feet','prop','pose','placement','camera','story_continuity'}
L['cuts']=[c for c in L['cuts'] if not(c['left_shot']=='P01' and c['right_shot']=='P02' and c['version']=='V1')]
L['cuts'].append({'left_shot':'P01','right_shot':'P02','version':'V1','before':list(range(67,72)),'after':list(range(72,77)),'short_edge_reason':'Not a short edge; exact five source/render frames each side.','checks':{k:check(v,cutproof) for k,v in q['internal_cut_checks'].items()},'proof':cutproof,'produced_by':producer})
for issue in L['issues']:
 if issue['scene_id']!='SCENE01':continue
 i=issue['before']['ordinal'];p=pairs[i];issue['after']={'ordinal':i,'source_pts':p['source_pts'],'elapsed':p['source_elapsed'],'source':p['source'],'render':p['render'],'paired_view':p['paired_view']};issue['change']=q['issue_retests'][issue['id']];issue['status']='FIXED';issue['qa5_review']=None;issue['review']=None
sc['v1']={'status':'PASS','produced_by':producer,'started_utc':a['attempt_started_utc'],'scene_pairs':ref(D/'scene-pairs.json'),'native_scene':ref(M),'checkpoint':ref(M),'full_scene_render':inv['full_scene_render'],'normal_silent_comparison':inv['normal_silent_comparison'],'slow_comparison':inv['slow_comparison'],'slow_factor':'4','action_phase_witness':ref(w),'scene_review_motion':ref(REVIEW),'qa5_review':None,'review':None}
# Do not mutate previous signed immutable source/authorization receipts; emit a proposed exact candidate.
ledger=D/'scene-ledger-unsigned-candidate.json';assert not ledger.exists();ledger.write_text(json.dumps(L,indent=2)+'\n')
print('ACTUAL UNSIGNED CANDIDATE',sha(ledger),'exact scene basis (changes after issue reviews)',basis(scene_record(L,sc,'V1')),flush=True)
for i in L['issues']:
 if i['scene_id']=='SCENE01':print(i['id'],basis(i))

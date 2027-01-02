"""SANITIZED DOCS RECOVERY RECIPE ONLY. Requires separately authorized private local source/native inputs. This script cannot approve its own result."""
"""Create actual current-cloud-native semantic phase data; no scene approval or old native substitution.
Requires completed private exact source/actual current cloud media-ready for the supplied run.
"""
import sys,json,hashlib,pathlib
E=pathlib.Path(__file__).resolve().parents[1];N=E/'scene001';OUT=N/'qa-R5d-cloud';sys.path.insert(0,str(E/'qa-scene-v2'));import check_scene_ledger as g
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def ev(p):return dict(path=str(pathlib.Path(p).relative_to(E)),sha256=sha(pathlib.Path(p)))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');return p
def read(ref):
 p=E/ref['path'];assert sha(p)==ref['sha256'];return json.loads(p.read_text())
media=json.loads((OUT/'actual-media-ready.json').read_text());assert media['exact_count']==102 and media['source_rgb_and_output_rgb_checked'] and media['native_scene']
pairs=read(media['scene_pairs']);rows=pairs['rows'];world=read(media['actual_world'])['rows'];src=pairs['source_sha256'];sc={'id':pairs['scene_id']}
ph=json.loads((E/'source-spec/SCENE001-recovery-source-intent-sheet.json').read_text())['phases'];assert len(world)==len(rows)==102
# Keep unchanged original phase schema, explicitly attach observed current source head-look correction to motion row rather than editing historical signed source spec.
tracks={k:[] for k in ['hand_prop_track','native_attachment_distal_endpoint','root_vs_camera_world_track','left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy','phase_motion']}
# Persistent actual planted reference across descriptive phase boundaries, no reset merely on phase change.
plant={}
for phase in ph:
 first,last=phase['first'],phase['last']
 for f in range(first,last+1):
  w=world[f];row=rows[f]
  for kind,trows in tracks.items():
   samples=[]
   for role in phase['actor_ids']:
    a=w['actor_samples'][role];o=dict(actor_id=role,visibility='VISIBLE',reason='Actual current source actor/native observation')
    portrait=role=='Hero' and 16<=f<=53
    fan_crop=role in ['BlondeFan','BlueFan'] and 67<=f<=84
    if portrait:
     if kind in ('hand_prop_track','native_attachment_distal_endpoint','left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy'):
      o.update(visibility='NOT_APPLICABLE',reason='Source visible only fixed physical Hero portrait, not live Hero limb/sole; actual scene separate display and live body.');samples.append(o);continue
     o['reason']='Source static physical display of same native Hero head/Misc130, not live body travel.'
    if fan_crop and kind in ('hand_prop_track','native_attachment_distal_endpoint','left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy'):
     o.update(visibility='OCCLUDED_IN_SOURCE',reason='Source cropped surrounding fan support at edge; original detail not visible, native actual static source placement tracked.');samples.append(o);continue
    if kind=='hand_prop_track':
     if role=='Hero':
      held=f>=93;cash=f>=85;hand='LEFT' if cash else 'BOTH' if f>=67 and f<=84 else 'NONE'
      state=('Actual real tilted cash lower-mesh to native upper-hand triangle contacts measured; source first catch at93 and held through101.' if held else 'Source cash airborne/initial cropped, no actor-held contact before93.' if cash else 'Native static inward square palms, no held prop; source piano passes behind and never hits Hero.' if 67<=f<=84 else 'Native arms down, no held source prop.')
      o.update(hand=hand,owner='Hero' if held else None,prop_id='SH-CASH' if cash else None,contact_state=state,relative_motion=str({'cash_world_matrix':w['cash']['world_matrix'],'left_native_distal':a['left_hand']['distal_endpoint_world_xyz'],'actual_triangular_underside_support':w['cash'].get('actual_triangular_underside_support')}) if cash else 'Source original stationary palms/actual native pose world sample.',deformation_state='Native hard R6 original body. Source small cash donor unchanged geometry and physical support; no invented fingers.')
     elif role=='Statue':o.update(hand='NONE',owner=None,prop_id=None,contact_state='Source inanimate rigid gold sculpture, no live prop grip.',relative_motion='Actual static original native sculpture world matrix retained.',deformation_state='Static original native geometry, no face changes.')
     else:
      q=w['actual_native_placard_grips'].get(role);o.update(hand='RIGHT',owner=role,prop_id=role+' source placard',contact_state='Source actual existing native arm grip-linked placard.',relative_motion=str(q),deformation_state='Rigid source simple placard, no substituted object or limb.')
    elif kind=='native_attachment_distal_endpoint':
     side='left_hand' if role=='Hero' else 'right_hand';p=a[side]
     o.update(distal_endpoint_world_xyz=p['distal_endpoint_world_xyz'],prop_parent=(w['actual_native_placard_grips'].get(role,{}).get('actual_parent') if role not in ('Hero','Statue') else None),attachment_state=('Actual measured source native physical cash support (world keyed/contact, no fake wrist parent)' if role=='Hero' and f>=93 else 'Original source native hand/arm distal endpoint and actual prop state; '+str(w['actual_native_placard_grips'].get(role,''))))
    elif kind=='root_vs_camera_world_track':
     xyz=[w['portrait']['world_matrix'][i][3] for i in range(3)] if portrait else a['root_world_xyz']
     o.update(root_world_xyz=xyz,ground_landmark_world_xyz=w['ground_landmark_world_xyz'],camera_world_xyz=w['camera_world_xyz'],movement_note='Actual static physical display, live actor source body omitted.' if portrait else 'Actual native stable world root; apparent screen movement comes from source camera, original arm/head actions tracked separately.')
    elif kind in ('left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy'):
     side='left_foot' if kind.startswith('left') else 'right_foot';feet=a[side];xyz=feet['evaluated_sole_xyz'];xy=xyz[:2]
     # Source-cropped soles are explicit exception while actual physical native ground is still measured.
     source_occluded=(role=='Hero' and (55<=f<=66 or f>=88)) or (role=='Statue' and 16<=f<=101)
     if source_occluded:
      o.update(visibility='OCCLUDED_IN_SOURCE',reason='Source soles cropped; actual evaluated native sole/ground still retained from actual world proof.',evaluated_sole_xyz=xyz,surface_z=feet['surface_z'],sole_gap_z=feet['gap'],world_xy=xy);samples.append(o);continue
     ref=plant.setdefault((role,kind),xy)
     o.update(phase='PLANTED',evaluated_sole_xyz=xyz,world_xy=xy,surface_z=feet['surface_z'],sole_gap_z=feet['gap'],plant_reference_world_xy=ref,planted_drift_xy=[xy[i]-ref[i] for i in (0,1)])
    else:o.update(motion_note=('Actual ordered physical display and static source sculpture, source camera motion only.' if portrait else 'Actual native world pose/root/prop/ground, exact source cue '+phase['cause_and_effect']),actual_root=a['root_world_xyz'],actual_misc=a['misc'],actual_head_world_matrix=a['parts']['Head']['world_matrix'],actual_piano_state=w['piano']['root_world_xyz'],actual_cash_state=w['cash']['visible'],source_head_turn_correction_scope=('Existing native Head yaw only f59–63, source worried look f60–62, guard f58/f64; current same-provider R5d noncash world equivalence verified; independent actual whole-scene review pending.' if role=='Hero' and 54<=f<=66 else None))
    samples.append(o)
   trows.append(dict(phase_id=phase['id'],ordinal=f,source_pts=row['source_pts'],source_sha256=row['source']['sha256'],render_sha256=row['render']['sha256'],actor_samples=samples))
trk=save(OUT/'actual-source-phase-tracks.json',dict(source_sha256=src,scene_id=sc['id'],version='V1',tracks=tracks))
witness=[]
for p in ph:
 w={k:p[k] for k in g.PHASE_FIELDS};w.update(id=p['id'],result='EVIDENCE_READY_NOT_VISUAL_PASS',evidence={k:ev(trk) for k in tracks},key_pairs=[dict(ordinal=f,source_sha256=rows[f]['source']['sha256'],render_sha256=rows[f]['render']['sha256']) for f in p['key_ordinals']]);witness.append(w)
wf=save(OUT/'actual-action-phase-witness.json',dict(source_sha256=src,scene_id=sc['id'],version='V1',phases=witness,notes='Actual current cloud native world-state track bound exact source/actual native pixel pairs; producer and QA5/root visual review pending; no formal PASS.'))

from math import hypot
summary={}
for name in ['left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy']:
 samples=[x for r in tracks[name] for x in r['actor_samples'] if x.get('visibility')=='VISIBLE' and x.get('phase')=='PLANTED'];summary[name]={'actual_visible_planted_samples':len(samples),'max_abs_sole_gap_z':max(abs(x['sole_gap_z']) for x in samples),'max_xy_drift':max(hypot(*x['planted_drift_xy']) for x in samples)}
pre=[{'ordinal':f,'rays':world[f]['cash']['actual_triangular_underside_support']['actual_close_surface_samples'],'source_cash_visible':world[f]['cash']['visible'],'projected_bbox':world[f]['cash']['actual_projected_bbox']} for f in range(85,93)]
post=[{'ordinal':f,'rays':world[f]['cash']['actual_triangular_underside_support']['actual_close_surface_samples'],'gap':world[f]['cash']['actual_triangular_underside_support']['actual_min_surface_gap']} for f in range(93,102)]
piano=[{'ordinal':f,'root_z':world[f]['piano']['root_world_xyz'][2],'main_foot_z':world[f]['piano']['main_foot_z'],'minimum_named_visible_fragment_z':min([x['min_z'] for n,x in world[f]['piano']['main_named_meshes'].items() if 'FRAGMENT' in n and x['visible']] or [99.]),'physical_clearance_hero_y':world[f]['piano']['physical_clearance_hero_y']} for f in range(79,102)]
summary.update(source_cash_precontact=pre,source_cash_held_contact=post,source_piano_floor_named_support=piano,source_head_pose_before_after_ref=media.get('source_head_turn_issue_witness',ev(N/'current-source-head-turn-spec-R5c.json')),note='Numeric diagnostic only; actual video and exact source visual/action review determine materiality. Do not infer hidden source anatomy or claim whole scene PASS.')
u=save(OUT/'cloud-actual-phase-diagnostics.json',summary);print('ACTUAL remote semantic phase data ready',sha(trk),sha(wf),sha(u))
# Companion current-cloud-native normalized actual track (current cloud context uses current private native .blend and exact raw reuse lineage).
remote_sha=media['native_scene']['sha256'];source_rgb=json.loads((E/'private-source/scene001-context/scene001-source-context-decoded-rgb-sha.json').read_text())['decoded_rgb_sha256'];normal=[]
def canonical_digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
for f,w in enumerate(world):
 phase=next(p for p in ph if p['first']<=f<=p['last']);visibility={};actions={};contact_obs={}
 for role in phase['actor_ids']:
  a=w['actor_samples'][role];portrait=(role=='Hero' and 16<=f<=53);fan_crop=role in ('BlondeFan','BlueFan') and 67<=f<=84
  vis='PHYSICAL_DISPLAY_ONLY' if portrait else 'CROPPED_SOURCE_SUPPORTING_ACTOR' if fan_crop else 'ACTUAL_SOURCE_VISIBLE_STATIC_SCULPTURE' if role=='Statue' else 'SOURCE_VISIBLE_ACTOR'
  visibility[role]={'source_role_visibility':vis,'source_live_hands':'N/A_PHYSICAL_DISPLAY' if portrait else 'OCCLUDED' if fan_crop else 'STATIC_SCULPTURE' if role=='Statue' else 'SOURCE_VISIBLE_OR_CROPPED_PER_PHASE','source_feet':'N/A_PHYSICAL_DISPLAY' if portrait else 'OCCLUDED_IN_SOURCE' if fan_crop or (role=='Hero' and (55<=f<=66 or f>=88)) or (role=='Statue' and f>=16) else 'SOURCE_VISIBLE_OR_STATIC_SUPPORT'}
  actions[role]={'actual_root_world':a['root_world_xyz'],'actual_native_stepped_misc':a['misc'],'actual_head_matrix':a['parts']['Head']['world_matrix'],'actual_left_arm_matrix':a['parts']['Left Arm']['world_matrix'],'actual_right_arm_matrix':a['parts']['Right Arm']['world_matrix'],'rig_equivalent':a['rig_equivalent']}
  contact_obs[role]={'actual_left_hand':a['left_hand'],'actual_right_hand':a['right_hand'],'actual_left_foot':a['left_foot'],'actual_right_foot':a['right_foot']}
 normalized={'ordinal':f,'source_pts':rows[f]['source_pts'],'source_rgb_sha256':source_rgb[f],'render_rgb_sha256':hashlib.sha256(__import__('PIL.Image',fromlist=['Image']).open(E/rows[f]['render']['path']).convert('RGB').tobytes()).hexdigest(),'actual_current_cloud_world_row_basis_sha256':canonical_digest(w),'phase_id':phase['id'],'source_visibility':visibility,'action_state':{'original_source_intent':phase['cause_and_effect'],'actual_actors':actions,'source_head_turn_in_current_scope':(59<=f<=63),'source_head_turn_detail':'Existing Hero Head source look f60–62 returns at f63, actual accepted only after visual compare.' if 54<=f<=66 else None},'contact_state':{'actual_actor_surfaces':contact_obs,'actual_native_sign_grips':w['actual_native_placard_grips'],'physical_piano_main_support':w['piano']['main_foot_z'],'actual_piano_hero_y_clearance':w['piano']['physical_clearance_hero_y'],'actual_cash_triangular_underside_support':w['cash'].get('actual_triangular_underside_support')},'camera_state':{'actual_camera_world_xyz':w['camera_world_xyz'],'actual_camera_matrix':w['camera_matrix'],'actual_lens_mm':w['camera_lens'],'source_ground_landmark_world':w['ground_landmark_world_xyz'],'source_hard_cut':f in (16,29,54,67,85),'source_original_quick_push':f in (55,86,87,88,89)},'prop_state':{'actual_static_portrait':w['portrait'],'actual_native_cash':w['cash'],'actual_piano':w['piano'],'actual_source_papers':w['source_paper_world'],'actual_source_dust':w['actual_source_dust_world'],'actual_shadows_enabled':w['global_shadows']}}
 # Explicit canonical phase-actor samples use the actual per-kind source-visible/occluded records above.
 kind_map={'hand_prop':'hand_prop_track','native_attachment':'native_attachment_distal_endpoint','root_vs_camera':'root_vs_camera_world_track','left_foot':'left_foot_eval_sole_gap_world_xy','right_foot':'right_foot_eval_sole_gap_world_xy'}
 def sample(kind,role):
  r=tracks[kind][f];assert r['ordinal']==f and r['phase_id']==phase['id'];return next(x for x in r['actor_samples'] if x['actor_id']==role)
 normalized['actor_samples']={}
 for role in phase['actor_ids']:
  portrait=role=='Hero' and 16<=f<=53;fan_crop=role in ('BlondeFan','BlueFan') and 67<=f<=84
  why='Source visible fixed physical display of same Hero identity; no live source limbs. Nested hand/foot explicitly N/A.' if portrait else 'Supporting actor partly visible at source edge; hands/feet source-occluded as nested tracks.' if fan_crop else 'Source visible inanimate static statue; actual native statue support distinguished from live actor.' if role=='Statue' else 'Source-visible stable actual native role, original pose/action; cropped details explicitly marked nested.'
  row={'visibility':'VISIBLE','reason':why,**{key:sample(kind,role) for key,kind in kind_map.items()},'motion_note':sample('phase_motion',role)['motion_note']}
  # Source actor visibility cannot be used to invent a cropped limb or reset plant reference mid stance.
  normalized['actor_samples'][role]=row
 normal.append(normalized)
np=save(OUT/'cloud-normalized-source-phase-track.json',{'scene_id':sc['id'],'source_sha256':src,'fresh_native_sha256':remote_sha,'rows':normal});print('ACTUAL remote normalized companion source phase track',sha(np))

# Exact current companion source intent (derived additive interpretation, historical source spec kept byte-identical).
old_intent=E/'source-spec/SCENE001-recovery-source-intent-sheet.json';source_intent=json.loads(old_intent.read_text());source_intent['historical_source_intent_sha256']=sha(old_intent);source_intent['current_source_head_turn_correction']=ev(N/'current-source-head-turn-spec-R5c.json');source_intent['current_cloud_native_sha256']=remote_sha
for pp in source_intent['phases']:
 if pp['id']=='S004-denial':
  pp['key_ordinals']=sorted(set(pp['key_ordinals']+[58,59,60,61,63,64]));pp['cause_and_effect']+=' Source worried Hero begins a brief look f59, head turns screen left f60–62 and starts returning f63, frontal f64, with body/zipper and original native rig still planted; R5c corrects only original Head yaw.'
assert [f for q in source_intent['phases'] for f in range(q['first'],q['last']+1)]==list(range(102))
assert [f for q in source_intent['shots'] for f in range(q['first'],q['last']+1)]==list(range(102))
intent_path=save(OUT/'cloud-current-source-scene-intent.json',source_intent)
source_cut_notes={16:'Original hard cut public crowd/live Hero to same physical raised Hero portrait and statue in same plaza.',29:'Original hard cut raised billboard to statue low angle, same static statue/portrait and source confetti.',54:'Original hard cut public statue to live worried Hero Misc16, same plaza/static display; f55 exact quick push, no invented blend.',67:'Original hard cut worried Hero to same native grinning Hero Misc130 raised palms; original planted root/props/source close-up may hide feet.',85:'Original hard cut settled piano near-miss to lucky cash entry, same actual piano grounded and impact dust across cut. Source live Misc139, source left arm raise/cash contact later.'}
cutrows=[]
def cut_frame(f):
 n=normal[f];w=world[f];return {'ordinal':f,'source_pts':n['source_pts'],'source_rgb_sha256':n['source_rgb_sha256'],'render_rgb_sha256':n['render_rgb_sha256'],'source_png_sha256':rows[f]['source']['sha256'],'render_png_sha256':rows[f]['render']['sha256'],'actual_current_cloud_world_row_basis_sha256':n['actual_current_cloud_world_row_basis_sha256'],'actual_source_native_pair':rows[f]['paired_view'],'source_visibility':n['source_visibility'],'actor_samples':n['actor_samples'],'gaze_state':{k:v['actual_head_matrix'] for k,v in n['action_state']['actual_actors'].items()},'camera_state':n['camera_state'],'prop_state':n['prop_state'],'contact_state':n['contact_state']}
for left,right in zip(source_intent['shots'][:5],source_intent['shots'][1:6]):
 f=right['first'];before=list(range(left['last']-3,left['last']+1));after=list(range(f,f+4));cutrows.append({'left_shot':left['id'],'right_shot':right['id'],'source_cut_ordinal':f,'source_cut_pts':rows[f]['source_pts'],'before':[cut_frame(k) for k in before],'after':[cut_frame(k) for k in after],'source_expected_continuity':source_cut_notes[f],'checks':{k:{'status':'ACTUAL_EVIDENCE_READY_VISUAL_QA_PENDING','notes':source_cut_notes[f]+' Actual same ordinal source-render proof, native actor/prop state and source visibility exceptions retained.'} for k in ['gaze','hands','feet','prop','pose','placement','camera','story_continuity']},'actual_full_normal_1x':media['normal_silent_comparison'],'actual_full_slow':media['slow_comparison']})
cutp=save(OUT/'cloud-current-internal-cuts-continuity.json',{'episode':'SUPERHERO','scene_id':sc['id'],'source_sha256':src,'fresh_native_sha256':remote_sha,'source_scene_intent':ev(intent_path),'cuts':cutrows,'status':'CURRENT_ACTUAL_EVIDENCE_READY_NOT_VISUAL_PASS'})
print('ACTUAL current source intent and 5 internal cuts complete, no PASS',sha(intent_path),sha(cutp))

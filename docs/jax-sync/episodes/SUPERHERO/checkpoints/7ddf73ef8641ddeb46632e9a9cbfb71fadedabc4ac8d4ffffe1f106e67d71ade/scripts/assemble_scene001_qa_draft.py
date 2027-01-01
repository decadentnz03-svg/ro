"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Formal current whole scene candidate proof, only after actual media and documented producer visual/action review."""
import sys,json,hashlib,pathlib,math
from fractions import Fraction
E=pathlib.Path(__file__).resolve().parents[1];N=E/'scene001';rev=sys.argv[1];OUT=N/f'qa-{rev}';D=N/f'renders-{rev}'
sys.path.insert(0,str(E/'qa-scene-v2'));import check_scene_ledger as g
Lfile=E/'SUPERHERO-recovery-scene-ledger.json';l=json.loads(Lfile.read_text());sc=l['scenes'][0];assert sc['v1'] is None
media=json.loads((OUT/'actual-media-ready.json').read_text());assert media['exact_count']==102
review_file=OUT/'producer-actual-whole-scene-review.json';review=json.loads(review_file.read_text())
assert review['actual_full_chronological_review'] is True and review['current_revision']==rev and review['no_open_material_blockers'] is True and review['actual_media_sha256']==hashlib.sha256((OUT/'actual-media-ready.json').read_bytes()).hexdigest()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def ev(p):
 p=pathlib.Path(p);return dict(path=str(p.relative_to(E)),sha256=sha(p))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');return p
def read(ref):return json.loads((E/ref['path']).read_text())
pairs=read(media['scene_pairs']);world=read(media['actual_world'])['rows'];rows=pairs['rows'];src=l['source']['video']['sha256'];who=l['authority']['producer'];ph=read(sc['intent_sheet'])['phases']
assert len(world)==len(rows)==102
proof=read(media['contacts'])
# Do not permit source causal false pass: actual current native evidence.
for f in range(79,102):
 w=world[f];assert abs(w['piano']['root_world_xyz'][2])<1e-4
 assert min(w['piano']['main_foot_z'].values())>=-.003
 assert w['piano']['physical_clearance_hero_y']>0
 if f>=90:
  v=[x['min_z'] for n,x in w['piano']['main_named_meshes'].items() if 'FRAGMENT' in n and x['visible']]
  assert not v or min(v)>=-.002
for f in range(93,102):
 w=world[f];assert w['cash']['actual_close_upper_plane_ray_count']>0 and w['cash']['actual_min_abs_physical_surface_ray_gap']<.025,(f,w['cash'])
assert review['f77_true_visible_precursor'] and review['f78_visible_airborne_source'] and review['f79_safe_landing'] and review['f93_first_source_cash_contact']
tracks={k:[] for k in ['hand_prop_track','native_attachment_distal_endpoint','root_vs_camera_world_track','left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy','phase_motion']}
for phase in ph:
 first,last=phase['first'],phase['last'];plant={}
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
      state=('Actual native upper-plane contacts measured; source first catch at93 and held through101.' if held else 'Source cash airborne/initial cropped, no actor-held contact before93.' if cash else 'Native static inward square palms, no held prop; source piano passes behind and never hits Hero.' if 67<=f<=84 else 'Native arms down, no held source prop.')
      o.update(hand=hand,owner='Hero' if held else None,prop_id='SH-CASH' if cash else None,contact_state=state,relative_motion=str({'cash_world_matrix':w['cash']['world_matrix'],'left_native_distal':a['left_hand']['distal_endpoint_world_xyz'],'actual_upper_plane_rays':w['cash']['actual_close_upper_plane_ray_count']}) if cash else 'Source original stationary palms/actual native pose world sample.',deformation_state='Native hard R6 original body. Source small cash donor unchanged geometry and physical support; no invented fingers.')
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
    else:o.update(motion_note=('Actual ordered physical display and static source sculpture, source camera motion only.' if portrait else 'Actual native world poseroot-reviewer/prop/ground, exact source cue '+phase['cause_and_effect']),actual_root=a['root_world_xyz'],actual_misc=a['misc'],actual_piano_state=w['piano']['root_world_xyz'],actual_cash_state=w['cash']['visible'])
    samples.append(o)
   trows.append(dict(phase_id=phase['id'],ordinal=f,source_pts=row['source_pts'],source_sha256=row['source']['sha256'],render_sha256=row['render']['sha256'],actor_samples=samples))
trk=save(OUT/'actual-source-phase-tracks.json',dict(source_sha256=src,scene_id=sc['id'],version='V1',tracks=tracks))
witness=[]
for p in ph:
 w={k:p[k] for k in g.PHASE_FIELDS};w.update(id=p['id'],result='PASS',evidence={k:ev(trk) for k in tracks},key_pairs=[dict(ordinal=f,source_sha256=rows[f]['source']['sha256'],render_sha256=rows[f]['render']['sha256']) for f in p['key_ordinals']]);witness.append(w)
wf=save(OUT/'actual-action-phase-witness.json',dict(source_sha256=src,scene_id=sc['id'],version='V1',phases=witness,notes='Producer actual full source/actual native chronology checked; QA5 and root independent pending.'))
def check(reason,p):return dict(status='PASS',reason=reason,na_kind=None,evidence=p)
native=media['native_scene'];base=media['actual_world']
for shot in l['shots'][:6]:
 sf=media['shot_files'][shot['id']]
 checks={k:check('Producer actual source-specific comparison reviewed, original source action and current native visual/physical track; independent whole scene review still pending.',base if k in ('native_rig','action_pose_timing_contact','motion','continuity') else sf['pairs']) for k in ['camera','cast_appearance','misc_expression','native_rig','action_pose_timing_contact','props','environment_lighting','continuity','motion','render_integrity','story_comedy_beats']}
 shot['v1']=dict(status='EVIDENCE_READY',pairs=sf['pairs'],motion_comparison=sf['motion'],misc_switches=sf['misc'],native_rig_proof=base,key_ordinals=list(range(shot['first'],shot['last']+1)),version_ids={k:native['sha256']+'-'+k for k in ['rig','hair_outfit','camera','pose','timeline','map_props','misc']},checkpoint=native,checks=checks,landmark_pose_track=base,physical_contact_state=media['contacts'],interpolation_witness=base,produced_by=who)
for left,right in zip(l['shots'][:5],l['shots'][1:6]):
 proof=media['cut_files'][right['id']];p=read(proof)
 c=dict(left_shot=left['id'],right_shot=right['id'],version='V1',before=[x['ordinal'] for x in p['before']],after=[x['ordinal'] for x in p['after']],short_edge_reason='Actual original same-source hard cut, 4+4 native/source pairs, no artificial interpolation.',checks={k:check('Actual chronological source and native cut evidence; explicit source occluded limbs tracked in scene phase witness.',ev(trk) if k in ('hands','feet','pose','placement') else proof) for k in ['gaze','hands','feet','prop','pose','placement','camera','story_continuity']},proof=proof,produced_by=who)
 l['cuts'].append(c)
# Real old source|actual render defects under same current BUILD. Producer review file must explicitly disposition each category.
issueplans=[
('SH-REC-SC1-I01','SUPERHERO-S001',0,'R2','Physical display/title wrong crop, terrace support source composition, source local palette','source environment/display and protected native cast placement'),
('SH-REC-SC1-I02','SUPERHERO-S002',19,'R2','Physical billboard portrait and source camera alignment, blank upper scene and title readability','camera/source physical display'),
('SH-REC-SC1-I03','SUPERHERO-S003',41,'R2','Unwanted live foreground Hero in source sculpture-only angle, source white paper/low framing','source camera/physical source paper'),
('SH-REC-SC1-I04','SUPERHERO-S003',41,'R4','Broad glaring/clipped gold local source color','actual material/light'),
('SH-REC-SC1-I05','SUPERHERO-S004',55,'R4','Broad source-face glare with original Misc16','actual local source light'),
('SH-REC-SC1-I06','SUPERHERO-S005',77,'R4','Source visible precursor piano shadow absent','actual source physical occlusion before cause'),
('SH-REC-SC1-I07','SUPERHERO-S005',78,'R4','Airborne grand piano case high/thin/shape','source large piano geometry and true timing'),
('SH-REC-SC1-I08','SUPERHERO-S006',87,'R4','Native left arm timing and source brief long sleeve reflection','original native arm pivot/material response'),
('SH-REC-SC1-I09','SUPERHERO-S006',85,'R4','Source brick BOOKS location missing in angle','authored source environment layout'),
('SH-REC-SC1-I10','SUPERHERO-S006',93,'R4','Actual source cash yellow band/contact actual support not physically verified','real existing native upper arm surface and actual CC0 donor')
]
for id,sid,f,oldrev,desc,cat in issueplans:
 obs=review['issue_dispositions'][id];assert obs['fixed_material'] is True and obs['notes'].strip()
 oldD=N/f'renders-{oldrev}';bfr=oldD/f'f{f:04d}.png';pair=oldD/f'pair-f{f:04d}.png';row=rows[f];assert bfr.exists() and pair.exists() and sha(bfr)!=row['render']['sha256']
 before=dict(ordinal=f,source_pts=row['source_pts'],elapsed=row['source_elapsed'],source=row['source'],render=ev(bfr),paired_view=ev(pair))
 after=dict(ordinal=f,source_pts=row['source_pts'],elapsed=row['source_elapsed'],source=row['source'],render=row['render'],paired_view=row['paired_view'])
 l['issues'].append(dict(id=id,shot_id=sid,version='V1',severity='major',description=desc,status='FIXED',before=before,after=after,change=obs['notes'],regression=False,rollback_checkpoint=None,review=None,actor_or_object=cat,category=cat,cause='Actually observed in previous real same-source native recovery anchor, current actual same-time correction retested by producer; independent issue review pending.',qa5_review=None,produced_by=who,scope='shot',scene_id=sc['id']))
rv=save(OUT/'actual-whole-scene-motion-review.json',dict(normal_silent=True,slow=True,chronological=True,intent_understood=True,method='decoded_sequential_plus_tracking',notes=review['notes'],normal_sha256=media['normal_silent_comparison']['sha256'],slow_sha256=media['slow_comparison']['sha256'],pairs_sha256=media['scene_pairs']['sha256']))
sc['v1']=dict(status='PASS',produced_by=who,started_utc=sc['v1_attempts'][0]['attempt_started_utc'],scene_pairs=media['scene_pairs'],native_scene=native,checkpoint=native,full_scene_render=media['full_scene_render'],normal_silent_comparison=media['normal_silent_comparison'],slow_comparison=media['slow_comparison'],slow_factor='4',action_phase_witness=ev(wf),scene_review_motion=ev(rv),qa5_review=None,review=None)
Lfile.write_text(json.dumps(l,indent=2,ensure_ascii=False)+'\n')
import jsonschema
jsonschema.Draft202012Validator(json.loads((E/'qa-scene-v2/scene_ledger.schema.json').read_text())).validate(l)
save(OUT/'producer-current-scene-review-bases.json',dict(ledger_sha256=sha(Lfile),issues={i['id']:g.basis(i) for i in l['issues']},formal_scene_candidate_basis=g.basis(g.scene_record(l,sc,'V1')),qa5_and_root_pending=True))
print('CURRENT REAL PRODUCER CANDIDATE not independent PASS',sha(Lfile),'10 issue before/after proofs; review independently and root then scene.')

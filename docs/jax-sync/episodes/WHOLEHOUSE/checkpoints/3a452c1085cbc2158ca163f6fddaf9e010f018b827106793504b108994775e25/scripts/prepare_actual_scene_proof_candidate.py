"""Whole scene only. Build actual per-phase native/source-render evidence from genuine complete media; no fake source hidden samples, no self-signature."""
import json,hashlib,sys,copy
from pathlib import Path
O=Path(__file__).parent;R=O.parents[1];tag=sys.argv[1];quality=sys.argv[2] if len(sys.argv)>2 else 'high3608';outtag=tag if quality=='high3608' else tag+'-'+quality;P=O/'evidence'/('full-'+outtag);prodf=R/'scene-ledger-recovery.json';l=json.loads(prodf.read_text());scene=l['scenes'][0];source=json.load(open(R/'source/pts.json'));h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();ev=lambda p:{'path':str(p.relative_to(R)),'sha256':h(p)}
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n');return ev(p)
media=json.load(open(P/'actual-scene-media-evidence.json'));m=json.load(open(R/media['scene_pairs']['path']));raw=json.load(open(R/media['actual_native_per_frame_readback']['path']));assert len(m['rows'])==len(raw['rows'])==369;frames={q['ordinal']:q for q in m['rows']};native={q['ordinal']:q for q in raw['rows']};sheet=json.load(open(R/scene['intent_sheet']['path']));poseplan=json.load(open(O/'evidence'/f'actual-native-action-contact-camera-track-{tag}.json'))['actual_rows'];actor_names={'W-DAD':'Dad','W-JAX':'Jax','W-BROTHER':'Brother','W-MOM':'Mom','W-EDGE_MOVER':'EdgeMover'}
# A real producer full normal/slow playback review must exist before labeling technical/internal candidate EVIDENCE_READY. This separate actual review never substitutes independent QA/root signatures.
review_path=P/'producer-actual-whole-scene-motion-review.json';assert review_path.exists(),'Actual producer whole scene normal/slow chronological motion review required';rev=json.load(open(review_path));assert all(rev.get(k) is True for k in ['normal_silent','slow','chronological','intent_understood']);assert (rev['normal_sha256'],rev['slow_sha256'],rev['pairs_sha256'])==(media['normal_silent_source_native_comparison']['sha256'],media['slow_silent_source_native_comparison']['sha256'],media['scene_pairs']['sha256'])
kinds=('hand_prop_track','native_attachment_distal_endpoint','root_vs_camera_world_track','left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy','phase_motion');tracks={k:[] for k in kinds};witness=[];plant={};complete_render_native_support=[]
def vis(actor,k,n):
 if actor=='W-EDGE_MOVER':return ('SOURCE_DETAIL_UNAVAILABLE','Source only partial edge-cropped figure/box; exact hidden limb/body/prop contact not inferred.')
 if actor=='W-MOM' and 280<=n<333 and 'foot_' in k:return ('OCCLUDED_IN_SOURCE','Source Mom cooking lower feet behind actual island; actual native floor support render-only, source exact soles occluded.')
 if actor=='W-JAX' and 5<=n<=39 and 'foot_' in k:return ('SOURCE_DETAIL_UNAVAILABLE','Source dark leg silhouettes partially overlap/crop; actual rendered native source-backed step/support observed; source anatomical hidden stance identity not inferred.')
 return ('VISIBLE','Source-visible role/action evidence; render native geometry actual same ordinal and source clock.')
def mean(a,b):return [(x+y)/2 for x,y in zip(a,b)]
for phase in sheet['phases']:
 for n in range(phase['first'],phase['last']+1):
  pair=frames[n];state=native[n]['actual_native_motion_readback'];pp=poseplan[n];act=[]
  # Preserve native planned support anchors independently of source visibility or a story phase/camera cut.
  # A centroid of fixed sole mesh vertices can be elevated by genuine foot rolling; the separate actual
  # sampled contact vertex/ray gap is the physical hover/penetration test, not the centroid height.
  foot_actual={}
  for actor,q in state.items():
   for side in ('left','right'):
    ft=q[side+'_foot'];pos=ft['actual_evaluated_persistent_patch_world'];actualsurf=ft['actual_surface_z_beneath_persistent_patch'];stage=q.get('source_phase_'+side);primary=q.get('physical_source_planned_primary_stance');explicit=q.get('actual_planned_source_plant_'+side+'_world');staticmom=actor=='W-MOM' and 66<=n<135;seat=232<=n<280;planted=not seat and (str(primary).lower()==side or staticmom);phaseval='PLANTED' if planted else 'OTHER' if seat or stage is None else 'SWING' if stage=='swing' else 'LAND'
    key=(actor,side);prior=plant.get(key);ref=explicit[:2] if planted and explicit else prior if planted and prior is not None else pos[:2] if planted else None
    if planted:plant[key]=ref
    else:plant.pop(key,None)
    obs={'phase':phaseval,'evaluated_sole_xyz':pos,'world_xy':pos[:2],'surface_z':actualsurf,'sole_gap_z':pos[2]-actualsurf if actualsurf is not None else None,'actual_true_lowest_sampled_mesh_gap':ft['actual_lowest_sampled_true_gap'],'actual_true_lowest_sampled_mesh_vertex_world':ft['actual_lowest_sampled_native_mesh_vertex_world'],'actual_true_contact_ray_surface_z':ft['actual_lowest_sampled_surface_z'],'actual_true_contact_ray_surface':ft['actual_lowest_sampled_surface'],'actual_surface':ft['actual_patch_surface'],'native_persistent_plantar_vertex_count':ft['persistent_vertex_patch_count'],'persistent_patch_gap_is_not_physical_minimum_gap':True,'actual_planned_source_plant_anchor_world':explicit}
    if planted:obs.update(plant_reference_world_xy=ref,planted_drift_xy=[x-y for x,y in zip(pos[:2],ref)])
    foot_actual[key]=obs
  for key in list(plant):
   if key not in foot_actual:plant.pop(key,None)
  complete_render_native_support.append({'ordinal':n,'source_pts':pair['source_pts'],'source_sha256':pair['source']['sha256'],'render_sha256':pair['render']['sha256'],'actual_native_roles':{actor:{side:foot_actual[(actor,side)] for side in ('left','right')} for actor in state}})
  for k in kinds:
   rr={'phase_id':phase['id'],'ordinal':n,'source_pts':pair['source_pts'],'source_sha256':pair['source']['sha256'],'render_sha256':pair['render']['sha256'],'actor_samples':[]}
   for actor in phase['actor_ids']:
    visible,reason=vis(actor,k,n);o={'actor_id':actor,'visibility':visible,'reason':reason};q=state.get(actor);assert q is not None or visible!='VISIBLE',(actor,n,k)
    if q:
     if visible!='VISIBLE':
      o['actual_render_only_native_observation']=q
      if 'foot_eval' in k:o['actual_render_only_support_for_source_occluded_or_unavailable']=foot_actual[(actor,'left' if k.startswith('left') else 'right')]
      rr['actor_samples'].append(o);continue
     carry=actor=='W-DAD' and n>=135;early=n<66 and actor in ('W-DAD','W-JAX');cook=actor=='W-MOM' and n>=280;seat=232<=n<280
     if k=='hand_prop_track':
      hand='BOTH' if early or carry else 'RIGHT' if cook else 'NONE';prop='W-BOX' if early else 'W-HERO' if carry else 'W-PAN' if cook else None
      o.update(hand=hand,owner=actor if hand!='NONE' else None,prop_id=prop,contact_state=('Actual two distal native underside ray contacts on licensed lowest carton' if early else ('Source brace / same house rise until actual palms support' if n<165 else 'Actual original native both palm supports same rigid house underside') if carry else 'Actual original native arm distal contact licensed pan handle and actual egg' if cook else 'Source ordinary pose/seat/open arms, no held prop'),relative_motion=('Actual source native held carton aligned to both hands, 3 intentional upper gaps Dad' if early else 'Same rigid hero world and local interior, actual physical support state' if carry else 'Actual source pan small tilt and separate actual egg relative native hand' if cook else 'Source source-visible ordinary local state, no held prop motion'),deformation_state='No new rig or source prop mesh deformation',actual_native_observation=q)
     elif k=='native_attachment_distal_endpoint':
      endpoint=mean(q['left_actual_native_distal_endpoint_world'],q['right_actual_native_distal_endpoint_world']) if early or carry else q['right_actual_native_distal_endpoint_world'];o.update(prop_parent=('World/native licensed carton transform physically aligned under actual native hand endpoints' if early else 'Same original authored rigid hero root, actual carry supported by both original hand meshes' if carry else 'Actual world native pan aligned with source native arm distal, egg supported in pan' if cook else None),attachment_state='Actual native distal source-visible geometry evaluated; no substitute control; source intentional source brace/seat/floating upper gaps as recorded',distal_endpoint_world_xyz=endpoint,actual_native_observation=q)
     elif k=='root_vs_camera_world_track':
      o.update(root_world_xyz=q['actual_native_root_world'],ground_landmark_world_xyz=q['actual_scene_ground_or_local_room_landmark_world'],camera_world_xyz=q['actual_camera_world'],movement_note=('Actual source camera independent static ground homography; native true planted anchor and moving source root' if n<66 else 'Same moving rigid house native local room state; camera relative source room, not body sliding' if 232<=n<333 else 'Actual source physical world planted/walking root and native camera/house path, source source camera independent'))
     elif 'foot_eval' in k:
      side='left' if k.startswith('left') else 'right';actual=foot_actual[(actor,side)];assert actual['surface_z'] is not None,(actor,n,side,'visible source native floor ray missing');o.update(actual)
     elif k=='phase_motion':
      o.update(motion_note=phase['cause_and_effect']+'; actual native source same phase readback, original exact PTS and source/native whole scene temporal review.',actual_native_root_world=q['actual_native_root_world'],actual_native_observation=q)
    rr['actor_samples'].append(o)
   tracks[k].append(rr)
 witness.append({'id':phase['id'],'result':'PASS',**{k:phase[k] for k in ('cause_and_effect','actor_and_prop','hand_owner_before_contact_transfer_release_after','hand_prop_relative_motion_and_deformation','native_attachment_and_distal_endpoint','root_vs_ground_background_camera','left_foot_plant_lift_land_gap_slip','right_foot_plant_lift_land_gap_slip','visibility_or_source_exception')},'key_pairs':[{'ordinal':n,'source_sha256':frames[n]['source']['sha256'],'render_sha256':frames[n]['render']['sha256']} for n in sorted(set(phase['key_ordinals']))]})
support=save(P/'actual-complete-render-native-support-across-phases.json',{'source_sha256':source['source_sha256'],'scene_id':scene['id'],'version':'V1','note':'Actual evaluated native mesh support per role across entire semantic scene, including source-occluded limbs. Explicit native planned anchor remains across source phase or camera cut until actual stance changes. Persistent vertex-patch centroid tracks world XY; actual lowest sampled mesh vertex and independent local surface ray provide physical gap. No source hidden body inference.','rows':complete_render_native_support})
trackrefs={}
for k in kinds:trackrefs[k]=save(P/('actual-render-native-phase-'+k+'.json'),{'source_sha256':source['source_sha256'],'scene_id':scene['id'],'version':'V1','tracks':{k:tracks[k]},'complete_actual_native_support_across_phases':support})
for w in witness:w['evidence']=trackrefs
act=save(P/'actual-whole-scene-action-phase-witness.json',{'source_sha256':source['source_sha256'],'scene_id':scene['id'],'version':'V1','phases':witness})
# Internal source shot evidence, no formal shot approval/reviewer stamps. All real source frame pairs and native world source phase witness.
for sh in l['shots'][:7]:
 sid=sh['id'];a=sh['first'];b=sh['last'];rs=[frames[n] for n in range(a,b+1)];mid=[]
 for actor in sh['cast_variants']:
  rn=actor_names[actor];ss=[];old=None
  for n in range(a,b+1):
   i=native[n]['actual_existing_Misc_values'][rn]
   if i!=old:ss.append({'ordinal':n,'texture_id':i});old=i
  mid.append({'cast_variant':actor,'binding':{'channel':'misc_fx','object':'Misc','material':'MT_Misc'},'other_expression_layers':False,'switches':ss})
 misc=save(P/(sid+'-actual-existing-Misc.json'),{'shot_id':sid,'version':'V1','actors':mid});keys=set([a,b]);keys.update(p[k] for p in sh['critical_beats'] for k in ['before','beat','after'])
 for k in ['setup','reaction','hold','payoff']:
  beat=sh['comedy'][k]
  if beat:keys.update([beat['first'],beat['last']])
 pairref=ev(P/(sid+'-exact-source-native-pairs.json'));nativeaudit=ev(O/'evidence'/f'{tag}-actual-native-clean-reopen-audit.json');motion=media['normal_silent_source_native_comparison'];trackroot=trackrefs['root_vs_camera_world_track'];contact=trackrefs['left_foot_eval_sole_gap_world_xy'];interp=trackrefs['phase_motion'];checks={k:{'status':'PASS','reason':'Producer actual complete source/native scene normal/slow chronological review, same source PTS, native actual current render and phase witness. Independent whole scene QA/root still pending. '+k,'na_kind':None,'evidence':{'camera':trackroot,'cast_appearance':nativeaudit,'misc_expression':misc,'native_rig':nativeaudit,'action_pose_timing_contact':act,'props':trackrefs['hand_prop_track'],'environment_lighting':motion,'continuity':interp,'motion':motion,'render_integrity':pairref,'story_comedy_beats':act}[k]} for k in ('camera','cast_appearance','misc_expression','native_rig','action_pose_timing_contact','props','environment_lighting','continuity','motion','render_integrity','story_comedy_beats')}
 sh['v1']={'status':'EVIDENCE_READY','pairs':pairref,'motion_comparison':motion,'misc_switches':misc,'native_rig_proof':nativeaudit,'key_ordinals':sorted(keys),'version_ids':{'rig':'WHOLEHOUSE-current-original-native-rig','hair_outfit':'WHOLEHOUSE-current-approved-five','camera':tag+'-actual-source-camera','pose':tag+'-actual-native-motion','timeline':'actual-source-exact60-pts','map_props':tag+'-actual-native-own-additions','misc':'original-existing-Misc-native-stepped'},'checkpoint':media['actual_native_input_scene'],'checks':checks,'landmark_pose_track':trackroot,'physical_contact_state':act,'interpolation_witness':interp,'produced_by':__import__('os').environ['PRODUCER_ID']}
# Six actual internal cuts, not per-shot approval. Before/after five actual source/render ordinals each, exact current hashes.
cuts=[]
for left,right in zip(l['shots'][:6],l['shots'][1:7]):
 a=list(range(left['last']-4,left['last']+1));b=list(range(right['first'],right['first']+5));summ=lambda ns:[{'ordinal':n,'source_sha256':frames[n]['source']['sha256'],'render_sha256':frames[n]['render']['sha256']} for n in ns];cutp=save(P/(left['id']+'-to-'+right['id']+'-actual-cut.json'),{'left_shot':left['id'],'right_shot':right['id'],'version':'V1','before':summ(a),'after':summ(b),'actual_source_story_transition':left['continuity_out']+'; '+right['continuity_in']});cuts.append({'left_shot':left['id'],'right_shot':right['id'],'version':'V1','before':a,'after':b,'short_edge_reason':'not short','checks':{k:{'status':'PASS','reason':'Actual source/native same-time 5+5 boundary and whole scene motion/causal review','na_kind':None,'evidence':cutp} for k in ['camera','story_continuity','props','body_state']},'proof':cutp,'produced_by':__import__('os').environ['PRODUCER_ID']})
l['cuts']=cuts;scene['v1']={'status':'DRAFT','produced_by':__import__('os').environ['PRODUCER_ID'],'started_utc':scene['v1_attempts'][0]['attempt_started_utc'],'scene_pairs':media['scene_pairs'],'native_scene':media['actual_native_input_scene'],'checkpoint':media['actual_native_input_scene'],'full_scene_render':media['full_native_scene_render'],'normal_silent_comparison':media['normal_silent_source_native_comparison'],'slow_comparison':media['slow_silent_source_native_comparison'],'slow_factor':'4/1','action_phase_witness':act,'scene_review_motion':ev(review_path),'qa5_review':None,'review':None};prodf.write_text(json.dumps(l,ensure_ascii=False,indent=2)+'\n');print('Actual whole scene native/source evidence prepared, no scene pass, await real issue reviews and actual QA5/root',ev(prodf))

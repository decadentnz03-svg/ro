"""Independent native-readback witness generation; actual evaluated source-scene world points, no scene edits."""
import bpy as b,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'episode/SCENE01-recovery'
arg=sys.argv[sys.argv.index('--')+1:];v=arg[0];S=next(s for s in b.data.scenes if s.name.startswith('FIRSTWORD | SCENE01 recovery'));b.context.window.scene=S
native=P/f'FIRSTWORD-SCENE01-native-{v}.blend'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dg(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def raw_object(o):
 mats=[m.name if m else None for m in getattr(o.data,'materials',[])]
 row=[o.name,o.type,o.parent.name if o.parent else None,o.parent_type,o.parent_bone,[round(float(x),7) for x in o.location],[round(float(x),7) for x in o.rotation_euler],[round(float(x),7) for x in o.rotation_quaternion],[round(float(x),7) for x in o.scale],[[round(float(x),7) for x in a] for a in o.matrix_parent_inverse],mats]
 if o.type=='MESH':row.append(dg([[[round(float(x),7) for x in v.co] for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons]]))
 return row
base=b.data.scenes['Scene'];actualbase={o.name:dg(raw_object(o)) for o in base.objects}
prev=json.load(open(P/f'scene-{v}-map-preservation.json'))
assert len(actualbase)==5751 and dg(actualbase)==prev['raw_rest_before_sha256']
roots={r:b.data.objects['DAD | R6' if r=='Dad' else r] for r in ['Dad','Jax','Mom','Brother']}
def meshfp(o):return dg({'verts':[[round(float(x),7) for x in a.co] for a in o.data.vertices],'faces':[list(p.vertices) for p in o.data.polygons]})
rig={}
for r,root in roots.items():
 before=json.load(open(R/f'preflight/cast_turnarounds-R2/{r}-rig.json'))['actual_after'];m=before['mesh_fp'];same={n:(meshfp(b.data.objects[n])==h) for n,h in m.items()}
 assert all(same.values()),(r,[n for n,h in same.items() if not h])
 if r=='Dad':
  bones=[{'name':x.name,'parent':x.parent.name if x.parent else None,'rest':[[round(float(y),7) for y in a] for a in x.matrix_local]} for x in root.data.bones]
  assert bones==before['bones'];same_pivots=True
 else:
  actual={o.name:(list(o.location),o.parent.name if o.parent else None) for o in root.children if o.type=='EMPTY'}
  same_pivots=all(actual[x['name']]==(x['location'],x['parent']) for x in before['joints']);assert same_pivots
 rig[r]={'same_native_body_mesh_geometry':same,'same_original_bones_or_joint_rest':same_pivots,'native_root':root.name,'native_scale':list(root.scale)}
def actual_points(o,deps):
 z=o.evaluated_get(deps);me=z.to_mesh()
 pts=np.array([tuple(z.matrix_world@a.co) for a in me.vertices],dtype=float)
 z.to_mesh_clear();return pts
def bbox(o,deps):
 z=o.evaluated_get(deps);pts=np.array([tuple(z.matrix_world@Vector(x)) for x in z.bound_box]);return [pts.min(0).tolist(),pts.max(0).tolist()]
def distal(r,s):
 j=b.data.objects[r+' '+s+' Arm'];return j.matrix_world@Vector((-.5 if s=='Left' else .5,0,-1.5))
props={k:next(o for o in S.objects if o.name.startswith('FW actual CC0 '+p)) for k,p in [('slide','Mint slide'),('web','Quaternius cobweb'),('bird','Blue Chick')]}
pad=next(o for o in S.objects if o.name=='FW bounded family pale pad')
lawn=next(o for o in S.objects if o.name=='FW source granular lawn lot')
seat=next(o for o in S.objects if o.name=='FW real maroon chair seat')
rails=[o for o in S.objects if o.name.startswith('FW chair real hand rail')]
original_author=json.load(open(P/f'scene-{v}-native-prop-track.json'))['rows'];jax_target=np.array(original_author[0]['chair_rail_target'])
jaxside=min(['Left','Right'],key=lambda r:(distal('Jax',r)-Vector(jax_target)).length);momside=original_author[0]['actual_native_Mom_grip_side']
# Temporary local CPU readback view layer skip original forest (not a render, no save). Need no map object transform change.
lc=S.view_layers[0].layer_collection.children.get('T0 FACETED FOREST')
if lc:lc.exclude=True
rows=[];startfoot={}
# Actual source self-authored architecture and canonical original houses nearby, not supporting floor/furniture.
arch=[o for o in S.objects if o.type=='MESH' and ((o.name.startswith('FW ') and any(k in o.name.lower() for k in ['wall','roof','window','pane','door','gable','timber','pillar','foundation','inset'])) or (o.name.startswith('T1 H') and any(k in o.name for k in ['wall_shell','roof_shell','structural_column','foundation'])))]
def is_ancestor(o,root):
 while o:
  if o==root:return True
  o=o.parent
 return False
actor_meshes={r:[o for o in S.objects if o.type=='MESH' and not o.hide_render and is_ancestor(o,root)] for r,root in roots.items()}
b.context.view_layer.update();deps0=b.context.evaluated_depsgraph_get()
archboxes={o.name:np.asarray(bbox(o,deps0)) for o in arch}
def combined_role_bbox(role,deps):
 boxes=np.array([bbox(o,deps) for o in actor_meshes[role]])
 return np.array([boxes[:,0].min(0),boxes[:,1].max(0)])

for f in range(252):
 S.frame_set(f);b.context.view_layer.update();deps=b.context.evaluated_depsgraph_get()
 pad_box=np.array(bbox(pad,deps));lawn_box=np.array(bbox(lawn,deps));seat_box=np.array(bbox(seat,deps))
 feet={}
 for role in ['Jax','Mom','Brother']:
  feet[role]={};support=lawn_box if role=='Jax' else pad_box
  for side in ['Left','Right']:
   o=b.data.objects[role+' | '+side+' Leg'];pts=actual_points(o,deps);low=pts[:,2].min();bottom=pts[pts[:,2]<=low+.005];cent=bottom.mean(0);k=f'{role}-{side}'
   if k not in startfoot:startfoot[k]=cent.copy()
   inside=bool((cent[:2]>=support[0,:2]-.005).all() and (cent[:2]<=support[1,:2]+.005).all())
   feet[role][side]={'actual_contact_mesh':o.name,'actual_bottom_support_points':bottom.tolist(),'actual_distal_contact_centroid':cent.tolist(),'support_object':lawn.name if role=='Jax' else pad.name,'support_z':float(support[1,2]),'gap':float(low-support[1,2]),'support_footprint_inside':inside,'world_xy_plant_slip_since_scene_start':float(np.linalg.norm(cent[:2]-startfoot[k][:2]))}
 # Native seated Dad foot endpoint: actual front-most distal sole region, not falsely planted on lawn.
 feet['Dad']={}
 for side in ('Left','Right'):
  o=b.data.objects[side+' Leg | sculpt'];pts=actual_points(o,deps)
  near=pts[pts[:,1]<=pts[:,1].min()+.10]
  low=near[:,2].min();bottom=near[near[:,2]<=low+.014];cent=bottom.mean(0)
  feet['Dad'][side]={'actual_contact_mesh':o.name,'actual_distal_contact_centroid':cent.tolist(),'support_object':lawn.name,'support_z':float(lawn_box[1,2]),'gap':float(cent[2]-lawn_box[1,2]),'source_seated_not_floor_plant':True,'actual_near_toe_points':bottom.tolist()}
 seat_contacts={}
 for on in ['Torso | sculpt','Left Leg | sculpt','Right Leg | sculpt']:
  pts=actual_points(b.data.objects[on],deps);within=pts[((pts[:,:2]>=seat_box[0,:2]-.025)&(pts[:,:2]<=seat_box[1,:2]+.025)).all(1)]
  if len(within):seat_contacts[on]={'within_seat_XY_vertex_count':len(within),'lowest_world_z':float(within[:,2].min()),'seat_top_z':float(seat_box[1,2]),'actual_seat_gap_or_intersection':float(within[:,2].min()-seat_box[1,2])}
 dad_arm=roots['Dad'];hand_endpoints={'Dad':{side:list(dad_arm.matrix_world@dad_arm.pose.bones[side+' Hand'].tail) for side in ('Left','Right')}}
 for r in ('Jax','Mom','Brother'):hand_endpoints[r]={side:list(distal(r,side)) for side in ('Left','Right')}
 native_head_points={r:list(Vector(np.mean(np.asarray(bbox(b.data.objects['R6 | Head' if r=='Dad' else r+' | Head'],deps)),axis=0))) for r in roots}
 actor_world_bboxes={r:combined_role_bbox(r,deps) for r in roots}
 candidates=[]
 for role,bb in actor_world_bboxes.items():
  for nm,ob in archboxes.items():
   over=np.minimum(bb[1],ob[1])-np.maximum(bb[0],ob[0])
   if (over>.002).all():candidates.append({'role':role,'architecture':nm,'AABB_overlap_xyz':over.tolist()})
 pp={name:{'native_object':o.name,'actual_parent_object':o.parent.name if o.parent else None,'actual_matrix_world':[list(x) for x in o.matrix_world],'actual_bounds':bbox(o,deps)} for name,o in props.items()}
 grip=props['slide'].matrix_world@Vector((0,.43,0));hand=distal('Mom',momside);webz=actual_points(props['web'],deps)[:,2].min();slidez=actual_points(props['slide'],deps)[:,2].min();birdz=actual_points(props['bird'],deps)[:,2].min()
 jg=float(np.linalg.norm(np.array(distal('Jax',jaxside))-jax_target))
 row={'ordinal':f,'source_pts':f*256,'native_actor_world_roots':{r:list(o.location) for r,o in roots.items()},'native_foot_contacts':feet,'actual_Jax_distal':list(distal('Jax',jaxside)),'actual_rail_target':jax_target.tolist(),'actual_Jax_rail_gap_m':jg,'actual_Mom_distal':list(hand),'actual_slide_grip_point':list(grip),'actual_hand_slide_gap_m':float((grip-hand).length),'slide_owner':'Mom native near-arm' if f<=221 else 'world / free' if f<=228 else 'source pad','actual_slide_ground_gap_m':float(slidez-pad_box[1,2]),'actual_web_ground_gap_m':float(webz-lawn_box[1,2]),'actual_bird_bottom_z':float(birdz),'physical_props':pp,'chair_seat_bounds':seat_box.tolist(),'camera_world':list(S.camera.location),'camera_lens':S.camera.data.lens,'native_hand_endpoints':hand_endpoints,'native_head_world_xyz':native_head_points,'actual_Dad_seat_contact_candidates':seat_contacts,'actual_architecture_AABB_candidates':candidates}
 rows.append(row)
if lc:lc.exclude=False
result={'native_actual_sha256':sha(native),'canonical_T1_actual_saved_reopen_raw_rest_sha256':dg(actualbase),'canonical_T1_objects':len(actualbase),'canonical_raw_rest_equal':True,'native_current_rig_actual':rig,'jax_near_native_arm':jaxside,'mom_near_native_arm':momside,'actual_full_scene_fps':60,'actual_single_frame_Jax_rail_BVH':json.load(open(P/f'scene-{v}-actual-Jax-rail-surface-probe.json')),'actual_Jax_target_offset_not_surface_gap':True,'actual_source_range':[0,251],'actual_native_contact_rows':rows,
 'summary':{'max_actual_Jax_rail_gap_m':max(x['actual_Jax_rail_gap_m'] for x in rows),'max_held_Mom_slide_contact_gap_m':max(x['actual_hand_slide_gap_m'] for x in rows[:222]),'source_release_222_actual_hand_gap':rows[222]['actual_hand_slide_gap_m'],'source_first_pad_229_gap':rows[229]['actual_slide_ground_gap_m'],'source_flat_230_gap':rows[230]['actual_slide_ground_gap_m'],'source_web_first_lawn186_gap':rows[186]['actual_web_ground_gap_m'],'actual_standing_per_foot_max_gap_m':max(abs(y['gap']) for x in rows for role,z in x['native_foot_contacts'].items() if role!='Dad' for y in z.values()),'actual_standing_per_foot_max_slip_m':max(y['world_xy_plant_slip_since_scene_start'] for x in rows for role,z in x['native_foot_contacts'].items() if role!='Dad' for y in z.values()),'architecture_AABB_candidate_count':sum(len(x['actual_architecture_AABB_candidates']) for x in rows),'all_actual_feet_in_support_footprint':all(y['support_footprint_inside'] for x in rows for role,z in x['native_foot_contacts'].items() if role!='Dad' for y in z.values())},
 'scope':'Actual native readback world contact diagnostics, not standalone visual PASS. Source actual full frame/playback and contact close witnesses independent; candidate intentional chair support and source small-prop overlaps visually assessed separately.'}
(P/f'scene-{v}-actual-native-readback-contact.json').write_text(json.dumps(result,indent=2))
print('ACTUAL native readback summary',result['summary'])

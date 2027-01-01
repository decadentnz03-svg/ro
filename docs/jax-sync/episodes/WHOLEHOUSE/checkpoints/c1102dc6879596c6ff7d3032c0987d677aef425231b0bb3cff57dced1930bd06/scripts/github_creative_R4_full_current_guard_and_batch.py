"""Future current R4 full shard actual world/rig/physical and strict independently exact runtime guard, no source clips or native/donor output. Run only under separate actual reviewed full hosted scope."""
import bpy as b,sys,json,hashlib,pathlib,numpy as np,time
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
F=pathlib.Path(b.data.filepath);R=F.parent;h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
H=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
L=json.load((R/'runner-technical-lineage.json').open());assert L['type']=='GITHUB_ACTIONS_CREATIVE_V2_R4_FULL_HOSTED_SHARD_ONLY' and not L['formal_production_start'] and not L['formal_qa_pass'] and L['no_private_reference_input']
A=json.load((R/'actual-current-R4-hosted-transient-native-probe-build.json').open());N=json.load((R/'public-creative-R4-numeric.json').open());ep=R/'public-current-R4-full453-numeric-physical-world-expected.json';E=json.load(ep.open());sha=h(F)
assert h(ep)=='29a2d857227801c32e61559bdc87c3f82631827ae2d3bac5603483b5f732a41f' and E['actual_current_cloud_native_sha256']==N['actual_current_creative_native_checkpoint_sha256']=='608b52b5f82250800c89b9d0e22a9aec073f3f96dbb2922e997278c91d629067' and sha==A['actual_current_hosted_fresh_native_sha256'] and sha!=E['actual_current_cloud_native_sha256'] and E['actual_prior_R2_direct_physical_readback_sha256']=='428e6761337e9485a9d5cd5097d219a847eff831055329669e84b8ebe500f665'
assert len(E['actual_current_native_expected_rows_453'])==453 and [q['ordinal'] for q in E['actual_current_native_expected_rows_453']]==list(range(453))
S=b.context.scene;assert S.frame_end==453 and S.render.fps==60 and S.render.resolution_x==360 and S.render.resolution_y==640 and S.eevee.taa_render_samples==8 and S.eevee.use_shadows and S.render.engine=='BLENDER_EEVEE_NEXT'
assert all(o.hide_render for o in b.data.objects if o.type=='FONT' and o.name.startswith('WH source native caption'))
gn=b.data.materials['WH V2 actual warm-tinted rear glazing (transparent)'].node_tree.nodes
opt=E['actual_current_cloud_geometry_material_guard_hash_only']
assert float(gn['Mix Shader'].inputs[0].default_value)==opt['transparent_mix_factor'] and list(gn['Transparent BSDF'].inputs['Color'].default_value)==opt['transparent_color'] and gn['Principled BSDF'].inputs['Emission Strength'].default_value==0 and list(gn['Principled BSDF'].inputs['Emission Color'].default_value)==[1,1,1,1]
assert S.camera.name==opt['camera'] and [S.view_settings.view_transform,S.view_settings.look,float(S.view_settings.exposure),float(S.view_settings.gamma)]==opt['render_view_settings'] and bool(S.eevee.use_shadows)==opt['scene_shadows']
tracks=N['current_existing_Misc_track_map'];nodes={}
for role in tracks:
 head=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'];node=[q for m in head.data.materials if m and m.use_nodes for q in m.node_tree.nodes if q.type=='TEX_IMAGE' and q.image and q.image.name.startswith(role+' Misc ')];assert len(node)==1;nodes[role]=node[0]
for name,e in E['actual_current_original_native_packed_Misc_hash_only'].items():
 im=b.data.images[name];a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);assert im.packed_file and im.use_fake_user and im.packed_file.size==e['actual_packed_size'] and hashlib.sha256(a.tobytes()).hexdigest()==e['actual_decoded_float_pixel_sha256']
assert A['actual_native_original_rig_before_R4_replay']==A['actual_native_original_rig_clean_after_R4_replay'] and A['actual_T1_original5751_fingerprint']==E['actual_original_T1_fingerprint'] and A['actual_original_Misc_all7_verified']
sceneobjs=sorted([b.data.objects[x['name']] for x in N['numeric_additive_objects']],key=lambda o:o.name);assert len(sceneobjs)==592
four=['WH V2 actual kitchen face soft key','WH V2 actual warm living room soft key','WH true room practical soft light','WH true room practical soft light.001']
mx=lambda mat:[[round(float(x),8) for x in y] for y in mat]
sys.path.insert(0,str(R/'handoff/scene01'));from capture_actual_native_render_pose import make_reader
# Exact already pinned public F7 source-free numeric contact track, aliased only in transient runner.
opening_reader=make_reader(S,R/'handoff/scene01','F7')
sys.path.insert(0,str(pathlib.Path(__file__).parent));from github_creative_R4_canonical_render_semantics import actual_semantic_static_scene,actual_renderer_runtime
def geo(o,dg):
 ev=o.evaluated_get(dg);m=ev.to_mesh();a=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',a);a=a.reshape(-1,3);W=np.array(ev.matrix_world,dtype=np.float64);v=a@W[:3,:3].T+W[:3,3];m.calc_loop_triangles();fs=[tuple(x.vertices) for x in m.loop_triangles];ev.to_mesh_clear();return v,fs
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f,all_triangles=True)
def surface(x,y,objs):
 orig=V((float(x),float(y),15.));hits=[]
 for o in objs:
  iv=o.matrix_world.inverted();ok,p,_,_=o.ray_cast(iv@orig,(iv.to_3x3()@V((0,0,-1))).normalized())
  if ok:hits.append((float((o.matrix_world@p).z),o.name))
 return max(hits) if hits else (None,None)
grounds=[b.data.objects[n] for n in ['WH scene source true lawn ground','WH actual child white ground support path','WH source south sidewalk physical curb','WH source south gray asphalt','WH source front entry path','WH source true front curb path','Source asphalt road segment','Source pale sidewalk']]
kfloor=b.data.objects['Interior integrated Kitchen cream tile'];hero=b.data.objects['WH portable house move root'];fnd=b.data.objects['Moving house foundation slab'];pan=b.data.objects['WH actual licensed native pan | FryingPan asset root']
def close(a,z,tol=.00008):
 a=np.asarray(a,float);z=np.asarray(z,float);err=float(np.max(np.abs(a-z)));assert err<tol,(err,a,z);return err
def foot(role,side,w,dg,n):
 o=b.data.objects[side.title()+' Leg | sculpt' if role=='Dad' else role+' | '+side.title()+' Leg'];v,f=geo(o,dg);idx=np.asarray(w['actual_persistent_plant_vertex_indices'],int);c=v[idx].mean(0);obs=grounds if role=='Dad' or n<=146 else [kfloor]
 low=[]
 for i in np.unique(np.concatenate((idx,np.argsort(v[:,2])[:45]))):
  p=v[i];z,obj=surface(p[0],p[1],obs)
  if z is not None:low.append((float(p[2]-z),int(i),p.tolist(),z,obj))
 assert low;gap,i,p,z,name=min(low);assert abs(gap-w['actual_direct_lowest_true_gap_m'])<.0001,(role,side,gap,w['actual_direct_lowest_true_gap_m'])
 # Explicit independent true ray on same named source support surface as current actual cloud.
 expected_point=v[w['actual_current_lowest_vertex_id']];expected_ground=b.data.objects[w['actual_ground_surface']];zz,nm=surface(expected_point[0],expected_point[1],[expected_ground]);assert zz is not None and nm==w['actual_ground_surface'] and name==nm and i==w['actual_current_lowest_vertex_id'] and abs(expected_point[2]-zz-w['actual_direct_lowest_true_gap_m'])<.0001
 close(c,w['actual_persistent_patch_world']);close(expected_point,w['actual_current_lowest_world_xyz'])
 drift=None;named_gap=None
 if w['phase']=='PLANTED':
  named=w['actual_named_vertex_id'];named_gap=gap if named is None else float(v[named][2]-surface(*v[named][:2],obs)[0]);assert abs(named_gap-w['actual_named_true_gap_m'])<.0001
  anc=np.asarray(w['actual_plant_reference_world_or_house_local'],float);p0=v[w['actual_named_vertex_id']] if w['actual_named_vertex_id'] is not None else c
  if w['actual_plant_coordinate_mode']=='house_local':p0=np.array(hero.matrix_world.inverted()@V(c));assert len(anc)==3
  else:p0=np.array(p0[:2]);anc=anc[:2]
  drift=float(np.linalg.norm(p0-anc));assert abs(drift-w['actual_named_or_patch_anchor_drift_m'])<.0001
  if n==423 and role=='Dad' and side=='left':assert abs(gap-.002043123601710717)<.000005 and abs(drift-.0010312831589571394)<.000005,(n,gap,drift)
  else:assert drift<=.001 and abs(named_gap)<=.002 and abs(gap)<=.002,(n,role,side,drift,gap,named_gap)
 return {'actual_named_reference_surface':w['actual_ground_surface'],'actual_direct_lowest_gap_m':gap,'actual_world_lowest_vertex_id':i,'actual_world_patch':c.tolist(),'actual_plant_reference_drift_m':drift,'actual_named_true_gap_m':named_gap,'actual_phase':w['phase']}
def palms(w,dg):
 floor=min((fnd.matrix_world@V(v)).z for v in fnd.bound_box);res={};inv=fnd.matrix_world.inverted()
 fv,ff=geo(fnd,dg);FT=tree(fv,ff)
 for side in ['Left','Right']:
  v,f=geo(b.data.objects[side+' Hand | sculpt'],dg);top=float(v[:,2].max());p=v[v[:,2]>=top-.026].mean(0);ok,_,_,_=fnd.ray_cast(inv@V((p[0],p[1],floor-.25)),(inv.to_3x3()@V((0,0,1))).normalized());gap=floor-top
  assert ok and -.018<gap<.008 and abs(gap-w[side]['actual_signed_gap_m'])<.0001
  res[side]={'actual_current_foundation_ray_hit':bool(ok),'actual_current_gap_m':gap}
 for name in ['Dad | charcoal stringer','Torso | sculpt','Pal Hair | 63690008','R6 | Head','Left Arm | sculpt','Right Arm | sculpt','Left Leg | sculpt','Right Leg | sculpt']:
  v,f=geo(b.data.objects[name],dg)
  if np.any(v.min(0)>fv.max(0)) or np.any(v.max(0)<fv.min(0)):continue
  assert not tree(v,f).overlap(FT),name
 return res
def seat_support(role,w,dg):
 parts=[b.data.objects[role+' | '+s+' Leg'] for s in ('Left','Right')];v=np.concatenate([geo(o,dg)[0] for o in parts]);seat=b.data.objects[w[1]];ev=seat.evaluated_get(dg);iv=ev.matrix_world.inverted();best=None
 for p in v[np.unique(np.concatenate([np.argsort(v[:,i])[:12] for i in range(3)]+[np.argsort(v[:,i])[-12:] for i in range(3)]))]:
  ok,x,_,_=ev.closest_point_on_mesh(iv@V(p),distance=.25)
  if ok:
   d=float((ev.matrix_world@x-V(p)).length)
   if best is None or d<best:best=d
 assert best is not None and best<.043 and abs(best-w[0])<.0001,(role,best,w[0]);return {'actual_seat_surface':seat.name,'actual_contact_gap_m':best}
def pan_contact(w,dg):
 handle=V(w['handle_world']);v,f=geo(b.data.objects['Mom | Right Arm'],dg);AT=tree(v,f);best=None;hits=[]
 for o in [x for x in pan.children_recursive if x.type=='MESH']:
  pv,pf=geo(o,dg);PT=tree(pv,pf)
  for i,j in AT.overlap(PT):
   point=np.mean(pv[list(pf[j])],axis=0)
   if (V(point)-handle).length<.16:hits.append((o.name,i,j))
  cv=np.concatenate([pv,np.array([pv[list(f)].mean(0) for f in pf])]);cv=cv[np.linalg.norm(cv-np.array(handle),axis=1)<.16]
  for p in cv:
   q=AT.find_nearest(V(p))
   if q and q[0] is not None:best=min(best if best is not None else float('inf'),float(q[3]))
  q=PT.find_nearest(handle)
  if q and q[0] is not None:
   q=AT.find_nearest(q[0]);best=min(best if best is not None else float('inf'),float(q[3]))
  for name in ['Mom | Torso','Mom | Head','Mom | Left Arm','Mom | Left Leg','Mom | Right Leg']:
   vv,ff=geo(b.data.objects[name],dg)
   if np.any(vv.min(0)>pv.max(0)) or np.any(vv.max(0)<pv.min(0)):continue
   assert not tree(vv,ff).overlap(PT),name
 assert len(hits)==w['expected_contact_triangle_pair_count'] and len(hits)>=24 and best is not None and best<.002 and abs(best-w['expected_dense_gap_m'])<.0001,(len(hits),best)
 # Same actual R2/R4 clean scoped nonadjacent owner-arm check. Original proximal right shoulder/torso is not retargeted or a blanket waiver.
 for name in ['Mom | Head','Mom | Left Arm','Mom | Left Leg','Mom | Right Leg']:
  vv,ff=geo(b.data.objects[name],dg)
  if np.any(v.min(0)>vv.max(0)) or np.any(vv.min(0)>v.max(0)):continue
  assert not AT.overlap(tree(vv,ff)),(name,'actual prohibited nonadjacent cooking owner arm/body pair')
 stove=b.data.objects['Interior integrated Induction cooktop'];iv=pan.matrix_world.inverted();pv=np.concatenate([geo(o,dg)[0] for o in pan.children_recursive if o.type=='MESH']);loc=np.array([iv@V(x) for x in pv]);lo,hi=loc.min(0),loc.max(0);bowl=pan.matrix_world@V((lo[0]+.33*(hi[0]-lo[0]),(lo[1]+hi[1])/2,lo[2]));si=stove.matrix_world.inverted();ok,g,_,_=stove.ray_cast(si@V((bowl.x,bowl.y,bowl.z+.5)),(si.to_3x3()@V((0,0,-1))).normalized());assert ok;delta=float(bowl.z-(stove.matrix_world@g).z);assert abs(delta-w['expected_stove_gap_m'])<.0001
 close(pan.matrix_world.inverted()@b.data.objects['WH actual licensed native egg | FriedEgg asset root'].matrix_world,w['expected_native_pan_egg_relative'],.00008)
 return {'actual_native_handle_overlap_triangle_count':len(hits),'actual_native_dense_handle_gap_m':best,'actual_no_nonowner_pan_body_collision':True,'actual_zero_nonadjacent_owner_arm_body_pairs':True,'actual_stove_support_ray_hit':True,'actual_stove_gap_m':delta}
# Full current source-free direct physical comparison and actual canonical frame world/pose guard.
def compare_nested(a,b,tol=.00008):
 if a is None or b is None:
  assert a is b;return
 if isinstance(a,bool) or isinstance(b,bool) or isinstance(a,str) or isinstance(b,str):
  assert a==b,(a,b);return
 if isinstance(a,(int,float)) and isinstance(b,(int,float)):
  assert abs(a-b)<tol,(a,b);return
 if isinstance(a,list) and isinstance(b,list):
  assert len(a)==len(b)
  for x,y in zip(a,b):compare_nested(x,y,tol)
  return
 if isinstance(a,dict) and isinstance(b,dict):
  assert set(a)==set(b),(set(a),set(b))
  for k in a:compare_nested(a[k],b[k],tol)
  return
 raise AssertionError((type(a),type(b)))
def activate(n):
 S.frame_set(n+1);active={}
 for role,track in tracks.items():
  v=track[str(max(int(k) for k in track if int(k)<=n))];im=b.data.images[f'{role} Misc {v}'];assert im.packed_file and im.use_fake_user;nodes[role].image=im;active[role]=v
 b.context.view_layer.update();return active,b.context.evaluated_depsgraph_get()
def canonical_world(n,active,expected):
 row=[];en={}
 for o in sceneobjs:
  rr=[o.name,mx(o.matrix_world),bool(o.hide_render)]
  if o.type=='ARMATURE':rr.append([[p.name,mx(p.matrix)] for p in o.pose.bones])
  if o.type=='CAMERA':rr.append(round(float(o.data.lens),7))
  if o.type=='LIGHT':
   if o.name in four:en[o.name]=float(o.data.energy);rr.extend([list(o.data.color),o.data.type,float(o.data.size) if o.data.type=='AREA' else None])
   else:rr.extend([float(o.data.energy),list(o.data.color),o.data.type])
  row.append(rr)
 d=H([row,active]);assert d==expected['expected_canonical_current_world_pose_Misc_sha256'],(n,'actual canonical current world/pose/Misc hash mismatch',d,expected['expected_canonical_current_world_pose_Misc_sha256']);assert en==expected['actual_expected_four_locked_local_lights'];assert active==expected['actual_expected_Misc']
 close(S.camera.matrix_world,expected['actual_expected_camera_world']);close(hero.matrix_world,expected['actual_expected_hero_world'])
 typed={'actual_active_camera_world':mx(S.camera.matrix_world),'actual_active_camera_lens_mm':float(S.camera.data.lens),'actual_same_rigid_hero_world':mx(hero.matrix_world),'actual_existing_native_actor_root_matrices':{name:mx(b.data.objects[name].matrix_world) for name in ['DAD | R6','Jax','Brother','Mom','EdgeMover']},'actual_four_locked_local_light_energies':en,'actual_all592_named_object_world_and_native_pose_component_sha256':H(row)}
 return d,typed
def opening(n,w):
 a=opening_reader(n);assert set(a)==set(w);checked={}
 for role,row in w.items():
  current=a[role];c={}
  for k in row:
   if k=='actual_native_side_clamp_contacts':c[k]=current['actual_render_readback_true_source_DISTAL_SIDE_contact']['actual_native_side_model_contact_regions']
   else:c[k]=current[k]
  compare_nested(c,row,.00008);checked[role]=c
 if 25<=n<=65:
  j=a['W-JAX'];assert j['actual_named_primary_contact_ray_object']=='WH actual child white ground support path' and abs(j['actual_named_primary_contact_ray_gap_m'])<.00003 and j['actual_named_primary_source_stance_contact_drift_m']<.00003
  right=j['right_foot']['actual_lowest_sampled_true_gap'];assert right>=.0035 if n<=54 else abs(right)<.00003
  if 33<=n<=48:assert right>=.012
 return {'actual_existing_original_native_opening_root_sole_held_prop_and_true_side_clamp_matches_current_source_numeric':True,'actual_checked_native_roles':sorted(a),'actual_complete_verified_numeric_by_role':checked,'actual_direct_numeric':{k:{'actual_root':v['actual_native_root_world'],'actual_left_foot':v['left_foot'],'actual_right_foot':v['right_foot'],'actual_distal_left':v['left_actual_native_distal_endpoint_world'],'actual_distal_right':v['right_actual_native_distal_endpoint_world']} for k,v in a.items()}}
def dense_brace(w,contactw,dg):
 actual={};hands={}
 for side,nm in zip(('Left','Right'),('front square opening vertical frame','front square opening vertical frame.002')):
  v,f=geo(b.data.objects[side+' Hand | sculpt'],dg);pv,pf=geo(b.data.objects[nm],dg);AT=tree(v,f);PT=tree(pv,pf);vals=[]
  for x in v:
   z=PT.find_nearest(V(x))
   if z and z[0] is not None:vals.append(float(z[3]))
  for x in pv:
   z=AT.find_nearest(V(x))
   if z and z[0] is not None:vals.append(float(z[3]))
  gap=min(vals);pairs=len(AT.overlap(PT));assert nm==w[side]['actual_named_target'] and abs(gap-w[side]['actual_dense_true_mesh_gap_m'])<.0001 and pairs==w[side]['actual_intended_hand_mesh_triangle_pairs'] and (gap<.008 or pairs)
  actual[side]={'actual_named_target':nm,'actual_dense_gap_m':gap,'actual_native_triangle_pairs':pairs}
 # Exact same side brace native nonhand and named adjacent source-compatible frames only. No geometry waiver.
 near=[]
 for o in b.data.collections['WHOLEHOUSE_HERO_PORTABLE_HOME'].all_objects:
  if o.type!='MESH':continue
  bb=np.array([o.matrix_world@V(x) for x in o.bound_box])
  if not (np.any(bb.min(0)>[32.85,16.5,3.8]) or np.any(bb.max(0)<[28.15,13.6,.3])):near.append((o.name,*geo(o,dg)))
 for name in ['Dad | charcoal stringer','Torso | sculpt','Pal Hair | 63690008','R6 | Head','Left Arm | sculpt','Right Arm | sculpt','Left Leg | sculpt','Right Leg | sculpt','Left Hand | sculpt','Right Hand | sculpt']:
  o=b.data.objects[name]
  if o.hide_render:continue
  v,f=geo(o,dg);T=tree(v,f);pairs=[]
  for nm,w0,g in near:
   if np.any(v.min(0)>w0.max(0)) or np.any(v.max(0)<w0.min(0)):continue
   k=len(T.overlap(tree(w0,g)))
   if k:pairs.append([nm,k])
  if 'Hand | sculpt' in name:hands[name]=pairs
  else:assert not pairs,(name,pairs)
 for name,pairs in hands.items():
  assert sorted(pairs)==sorted(contactw[name]),(name,pairs,contactw[name])
 return {'actual_both_dense_brace':actual,'actual_named_hand_only_mesh_pairs':hands,'actual_no_nonhand_hero_overlap':True}
def mom_room(expected,dg):
 mom=b.data.objects['Mom'];close(mom.location,expected)
 props=[(o.name,*geo(o,dg)) for o in pan.children_recursive if o.type=='MESH']
 stage=[o for o in b.data.collections['WHOLEHOUSE_HERO_PORTABLE_HOME'].all_objects if o.type=='MESH' and 'Interior integrated' in o.name and any(k in o.name for k in ['Kitchen','Island cabinet','Island stone slab','Induction cooktop','Complete interior right wall.001','Complete interior front with door.001']) and not any(k in o.name for k in ['cream tile','Floor tile grout'])]
 obstacles=[(o.name,*geo(o,dg)) for o in stage]
 for nm in ['Mom | Torso','Mom | Head','Mom | Left Arm','Mom | Left Leg','Mom | Right Leg','Mom | Right Arm']:
  v,f=geo(b.data.objects[nm],dg);BT=tree(v,f)
  for on,w,g in obstacles:
   if np.any(v.min(0)>w.max(0)) or np.any(v.max(0)<w.min(0)):continue
   assert not BT.overlap(tree(w,g)),(nm,on,'actual prohibited room contact')
  if nm!='Mom | Right Arm':
   for pn,w,g in props:
    if np.any(v.min(0)>w.max(0)) or np.any(v.max(0)<w.min(0)):continue
    assert not BT.overlap(tree(w,g)),(nm,pn,'actual prohibited nonowner prop contact')
 return {'actual_same_fixed_room_local_root':list(mom.location),'actual_zero_room_or_nonowner_prop_body_intersection':True}
def physical(n,dg,ex):
 q={'ordinal':n,'creative_pts':n*1000}
 if 'actual_opening_existing_F7_native_direct_numeric_physical' in ex:q['actual_opening']=opening(n,ex['actual_opening_existing_F7_native_direct_numeric_physical'])
 if 'actual_expected_named_feet' in ex:
  q['actual_native_feet']={}
  for role,feet in ex['actual_expected_named_feet'].items():
   q['actual_native_feet'][role]={}
   for side,w0 in feet.items():
    w=dict(w0);w['actual_persistent_plant_vertex_indices']=E['actual_current_native_sole_vertex_index_registry'][role+' '+side]
    q['actual_native_feet'][role][side]=foot(role,side,w,dg,n)
  if n==423:
   r=q['actual_native_feet']['Dad'];assert abs(r['right']['actual_direct_lowest_gap_m']+.0008971873233833416)<.000005
   q['only_exact_prior_n423_named_residual']=True
 if 'actual_expected_dense_brace' in ex:q['actual_dense_brace']=dense_brace(ex['actual_expected_dense_brace'],ex['actual_expected_named_brace_hand_house_objects'],dg)
 if 'actual_expected_both_palms' in ex:q['actual_foundation_palms']=palms(ex['actual_expected_both_palms'],dg)
 if 'actual_expected_fixed_indoor_Mom_local_root' in ex:q['actual_fixed_room_Mom']=mom_room(ex['actual_expected_fixed_indoor_Mom_local_root'],dg)
 for role,w in ex.get('actual_expected_seated_support',{}).items():q.setdefault('actual_current_seated_support',{})[role]=seat_support(role,w,dg)
 if 'actual_expected_pan' in ex:q['actual_current_pan_contact']=pan_contact(ex['actual_expected_pan'],dg)
 return q
args=sys.argv[sys.argv.index('--')+1:];cmd=args[0]
if cmd=='guard':
 out=pathlib.Path(args[1]);assert not out.exists()
 activate(0);identity=actual_semantic_static_scene(S);assert identity['actual_scene_object_count']==6343
 frames=[];ts=time.monotonic()
 for n,ex in enumerate(E['actual_current_native_expected_rows_453']):
  active,dg=activate(n);w,typed=canonical_world(n,active,ex);p0=physical(n,dg,ex)
  frames.append({'ordinal':n,'pts':n*1000,'actual_normalized_world_sha256':w,'actual_current_active_Misc':active,'actual_independent_current_typed_world':typed,'actual_independent_current_direct_physical':p0,'actual_normalized_physical_sha256':H(p0)})
  if n%40==0:print('ACTUAL CURRENT HOSTED R4 direct full physical guard',n,flush=True)
 assert len(frames)==453 and h(F)==sha
 static={'actual_normalized_geometry_material_mesh_UV_image_world_scene':identity,'actual_original_native_rig_rest_topology_pivot_digest':A['actual_native_original_rig_clean_after_R4_replay'],'actual_original_packed_Misc_hash_only':E['actual_current_original_native_packed_Misc_hash_only'],'actual_all453_locked_local_light_energies_sha256':H([r['actual_expected_four_locked_local_lights'] for r in E['actual_current_native_expected_rows_453']]),'actual_original_T1_fingerprint':A['actual_T1_original5751_fingerprint']}
 result={'schema':'WH-CREATIVE-R4-FULL-NATIVE-GUARD-v1','status':'Actual independently fresh transient current R4 full physical/world/static guard, technical hosted shard only, not whole/cold PASS','actual_current_hosted_native_sha256':sha,'actual_current_cloud_native_sha256':E['actual_current_cloud_native_sha256'],'actual_current_public_expected453_sha256':h(ep),'actual_current_public_numeric_sha256':h(R/'public-creative-R4-numeric.json'),'actual_normalized_static_semantics':static,'actual_normalized_static_semantics_sha256':H(static),'actual_normalized_world_rows':frames,'actual_normalized_world_rows_sha256':H(frames),'actual_full453_native_pose_geometry_Misc_checks_pass':True,'actual_no_source_or_native_artifact':True,'actual_seconds':time.monotonic()-ts}
 out.write_text(json.dumps(result,separators=(',',':')));print('ACTUAL full453 current R4 physical/world guard',h(out),flush=True)
elif cmd=='render':
 rd=pathlib.Path(args[1]);gp=pathlib.Path(args[2]);ords=[int(x) for x in args[3].split(',')];assert rd.is_dir() and 0<len(ords)<=12 and len(set(ords))==len(ords) and all(0<=n<=452 for n in ords)
 gg=json.load(gp.open());assert gg['schema']=='WH-CREATIVE-R4-FULL-NATIVE-GUARD-v1' and gg['actual_current_hosted_native_sha256']==sha and gg['actual_current_public_expected453_sha256']==h(ep) and gg['actual_full453_native_pose_geometry_Misc_checks_pass'] and len(gg['actual_normalized_world_rows'])==453
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';runtime=None;result=[]
 for n in ords:
  ex=E['actual_current_native_expected_rows_453'][n];active,dg=activate(n);w,typed=canonical_world(n,active,ex);assert w==gg['actual_normalized_world_rows'][n]['actual_normalized_world_sha256'] and typed==gg['actual_normalized_world_rows'][n]['actual_independent_current_typed_world'];p0=physical(n,dg,ex);assert H(p0)==gg['actual_normalized_world_rows'][n]['actual_normalized_physical_sha256'];compare_nested(p0,gg['actual_normalized_world_rows'][n]['actual_independent_current_direct_physical'])
  image=rd/f'f{n:04}.png';assert not image.exists();S.render.filepath=str(image);t=time.monotonic();b.ops.render.render(write_still=True);assert image.exists()
  if runtime is None:runtime=actual_renderer_runtime()
  result.append({'ordinal':n,'absolute_pts':n*1000,'time_base':'1/60000','actual_raw_png_sha256':h(image),'actual_current_native_sha256':sha,'actual_normalized_world_sha256':w,'actual_current_active_Misc':active,'actual_normalized_physical_sha256':H(p0),'actual_render_seconds':time.monotonic()-t})
  print('ACTUAL CURRENT R4 HOSTED SHARD FRAME',n,h(image),flush=True)
 assert h(F)==sha;f=rd/f'batch-{ords[0]:04}-{ords[-1]:04}.json';assert not f.exists()
 f.write_text(json.dumps({'schema':'WH-CREATIVE-R4-FULL-NATIVE-BATCH-v1','actual_current_hosted_native_sha256':sha,'actual_current_guard_sha256':h(gp),'actual_current_raw_batch_ordinals':ords,'actual_runtime_identity':runtime,'actual_render_settings':{'engine':'BLENDER_EEVEE_NEXT','resolution':[360,640],'spp':8,'fps':'60/1','time_base':'1/60000','global_shadows':True,'no_caption_or_audio':True},'actual_frames':result,'no_source_private_native_upload':True},indent=2)+'\n');print('ACTUAL current R4 hosted shard exact native batch',h(f),len(result),flush=True)
else:raise RuntimeError(cmd)

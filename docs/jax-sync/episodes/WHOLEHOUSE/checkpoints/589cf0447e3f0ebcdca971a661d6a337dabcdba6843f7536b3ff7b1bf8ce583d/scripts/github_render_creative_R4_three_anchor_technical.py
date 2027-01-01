"""Actual current creative R4 three-anchor technical-only render and direct geometry/rig/Misc/clock proof. No source video or pixels, no public native, no formal scene or cold-view approval."""
import bpy as b,sys,json,hashlib,pathlib,numpy as np,time
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
F=pathlib.Path(b.data.filepath);R=F.parent;h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
L=json.load((R/'runner-technical-lineage.json').open());assert L['type']=='GITHUB_ACTIONS_CREATIVE_V2_R4_TECHNICAL_ANCHORS_ONLY' and L['actual_ordinals']==[265,308,380] and not L['formal_production_start'] and not L['formal_qa_pass'] and L['no_private_reference_input']
A=json.load((R/'actual-current-R4-hosted-transient-native-probe-build.json').open());N=json.load((R/'public-creative-R4-numeric.json').open());E=json.load((R/'public-current-R4-three-anchor-native-contact-witness.json').open())
sha=h(F);assert sha==A['actual_current_hosted_fresh_native_sha256'] and sha!=N['actual_current_creative_native_checkpoint_sha256']
assert E['actual_current_cloud_native_sha256']==N['actual_current_creative_native_checkpoint_sha256'] and E['actual_cloud_prior_physical_readback_sha256']=='428e6761337e9485a9d5cd5097d219a847eff831055329669e84b8ebe500f665'
out=pathlib.Path(sys.argv[-1]);assert out.is_dir()
S=b.context.scene;assert S.frame_end==453 and S.render.fps==60 and S.render.resolution_x==360 and S.render.resolution_y==640 and S.eevee.taa_render_samples==8 and S.eevee.use_shadows and S.render.engine=='BLENDER_EEVEE_NEXT'
assert all(o.hide_render for o in b.data.objects if o.type=='FONT' and o.name.startswith('WH source native caption'))
assert b.data.materials['WH V2 actual warm-tinted rear glazing (transparent)'].node_tree.nodes['Mix Shader'].inputs[0].default_value>.81999 and b.data.materials['WH V2 actual warm-tinted rear glazing (transparent)'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value==0
tracks=N['current_existing_Misc_track_map'];nodes={}
for role in tracks:
 head=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'];node=[q for m in head.data.materials if m and m.use_nodes for q in m.node_tree.nodes if q.type=='TEX_IMAGE' and q.image and q.image.name.startswith(role+' Misc ')];assert len(node)==1;nodes[role]=node[0]
for name,e in json.load((R/'actual-f7-fresh-native-build-proof.json').open())['actual_clean_reopened_Misc'].items():
 im=b.data.images[name];a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);assert im.packed_file and im.use_fake_user and im.packed_file.size==e['packed_size'] and hashlib.sha256(a.tobytes()).hexdigest()==e['actual_decoded_float32_RGBA_sha256']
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
def foot(role,side,w,dg):
 o=b.data.objects[side.title()+' Leg | sculpt' if role=='Dad' else role+' | '+side.title()+' Leg'];v,f=geo(o,dg);idx=np.asarray(w['actual_persistent_plant_vertex_indices'],int);c=v[idx].mean(0);obs=grounds if role=='Dad' else [kfloor]
 low=[]
 for i in np.unique(np.concatenate((idx,np.argsort(v[:,2])[:45]))):
  p=v[i];z,obj=surface(p[0],p[1],obs)
  if z is not None:low.append((float(p[2]-z),int(i),p.tolist(),z,obj))
 assert low;gap,i,p,z,name=min(low);assert abs(gap-w['actual_direct_lowest_true_gap_m'])<.0001,(role,side,gap,w['actual_direct_lowest_true_gap_m'])
 # Explicit independent true ray on same named source support surface as current actual cloud.
 expected_point=v[w['actual_current_lowest_vertex_id']];expected_ground=b.data.objects[w['actual_ground_surface']];zz,nm=surface(expected_point[0],expected_point[1],[expected_ground]);assert zz is not None and abs(expected_point[2]-zz-w['actual_direct_lowest_true_gap_m'])<.0001
 close(c,w['actual_persistent_patch_world']);close(expected_point,w['actual_current_lowest_world_xyz'])
 drift=None
 if w['phase']=='PLANTED':
  anc=np.asarray(w['actual_plant_reference_world_or_house_local'],float);p0=v[w['actual_named_vertex_id']] if w['actual_named_vertex_id'] is not None else c
  if w['actual_plant_coordinate_mode']=='house_local':p0=np.array(hero.matrix_world.inverted()@V(c));assert len(anc)==3
  else:p0=np.array(p0[:2]);anc=anc[:2]
  drift=float(np.linalg.norm(p0-anc));assert drift<=.001 and abs(drift-w['actual_named_or_patch_anchor_drift_m'])<.0001 and abs(gap)<=.002,(role,side,drift,gap)
 return {'actual_named_reference_surface':w['actual_ground_surface'],'actual_direct_lowest_gap_m':gap,'actual_world_lowest_vertex_id':i,'actual_world_patch':c.tolist(),'actual_plant_reference_drift_m':drift,'actual_phase':w['phase']}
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
 assert len(hits)>=24 and best is not None and best<.002 and abs(best-w['expected_dense_gap_m'])<.0001,(len(hits),best)
 stove=b.data.objects['Interior integrated Induction cooktop'];iv=pan.matrix_world.inverted();pv=np.concatenate([geo(o,dg)[0] for o in pan.children_recursive if o.type=='MESH']);loc=np.array([iv@V(x) for x in pv]);lo,hi=loc.min(0),loc.max(0);bowl=pan.matrix_world@V((lo[0]+.33*(hi[0]-lo[0]),(lo[1]+hi[1])/2,lo[2]));si=stove.matrix_world.inverted();ok,g,_,_=stove.ray_cast(si@V((bowl.x,bowl.y,bowl.z+.5)),(si.to_3x3()@V((0,0,-1))).normalized());assert ok;delta=float(bowl.z-(stove.matrix_world@g).z);assert abs(delta-w['expected_stove_gap_m'])<.0001
 return {'actual_native_handle_overlap_triangle_count':len(hits),'actual_native_dense_handle_gap_m':best,'actual_no_nonowner_pan_body_collision':True,'actual_stove_support_ray_hit':True,'actual_stove_gap_m':delta}
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';rows=[]
for ex in E['frames']:
 n=ex['ordinal'];S.frame_set(n+1);active={}
 for role,t in tracks.items():
  v=t[str(max(int(k) for k in t if int(k)<=n))];im=b.data.images[f'{role} Misc {v}'];assert im.packed_file and im.use_fake_user;nodes[role].image=im;active[role]=v
 assert active==ex['actual_expected_Misc'];b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
 close(S.camera.matrix_world,ex['actual_expected_camera_world']);close(hero.matrix_world,ex['actual_expected_hero_world'])
 proof={'ordinal':n,'pts':n*1000,'actual_active_Misc':active,'actual_current_real_feet':{},'actual_both_palms':palms(ex['actual_expected_both_palms'],dg)}
 for role,feet in ex['actual_expected_named_feet'].items():proof['actual_current_real_feet'][role]={s:foot(role,s,w,dg) for s,w in feet.items()}
 for role,w in ex.get('actual_expected_seated_support',{}).items():proof.setdefault('actual_current_seated_support',{})[role]=seat_support(role,w,dg)
 if 'actual_expected_pan' in ex:proof['actual_current_pan_contact']=pan_contact(ex['actual_expected_pan'],dg)
 t=time.monotonic();p=out/f'Agent4-WHOLEHOUSE-Creative-R4-technical-f{n:04}.png';S.render.filepath=str(p);b.ops.render.render(write_still=True);assert p.exists();proof.update({'actual_raw_png_sha256':h(p),'actual_current_hosted_native_sha256':sha,'actual_render_seconds':time.monotonic()-t,'actual_image_name':p.name});rows.append(proof);print('ACTUAL CREATIVE R4 HOSTED TECHNICAL',n,h(p),flush=True)
assert [r['ordinal'] for r in rows]==[265,308,380] and h(F)==sha
(out/'actual-creative-R4-hosted-three-anchor-probe.json').write_text(json.dumps({'status':'Actual separate hosted technical only, current source-aware visual independent comparison pending, no scene/cold PASSED','actual_current_cloud_native_sha256':N['actual_current_creative_native_checkpoint_sha256'],'actual_current_hosted_native_sha256':sha,'actual_same_binary_claim':False,'actual_current_public_numeric_sha256':h(R/'public-creative-R4-numeric.json'),'actual_anchor_expected_contact_sha256':h(R/'public-current-R4-three-anchor-native-contact-witness.json'),'actual_new_transient_clean_native_build':A,'actual_github':L['actual_github'],'actual_render_dimensions':[360,640],'actual_spp':8,'actual_render_engine':S.render.engine,'actual_frame_time_base':'1/60000','actual_no_caption_or_audio':True,'rows':rows},indent=2)+'\n')

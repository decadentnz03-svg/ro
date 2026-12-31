"""Actual render-frame native evaluated world contact and root/camera/prop readback. Source hidden detail not inferred."""
from pathlib import Path
import bpy as b,json,numpy as np
from mathutils import Vector as V
def make_reader(S,O,tag):
 src=json.load(open(O/'evidence'/f'actual-native-action-camera-track-{tag}.json')) if (O/'evidence'/f'actual-native-action-camera-track-{tag}.json').exists() else json.load(open(O/'evidence'/f'actual-native-action-contact-camera-track-{tag}.json'))
 f7_mode=(tag=='F7' or src.get('actual_F7_source_side_grip_mode') is True);
 I=src['actual_sole_persistent_vertex_indices'];planned=src['actual_rows'];roles={'Dad':'W-DAD','Jax':'W-JAX','Brother':'W-BROTHER','Mom':'W-MOM','EdgeMover':'W-EDGE_MOVER'};actors={n:b.data.objects['DAD | R6' if n=='Dad' else n] for n in roles};grounds=[b.data.objects[n] for n in ['WH scene source true lawn ground','WH actual child white ground support path','WH source south sidewalk physical curb','WH source south gray asphalt','WH source front entry path','WH source true front curb path','Source asphalt road segment','Source pale sidewalk']]
 floor_l=b.data.objects.get('Interior integrated Wood floor');floor_k=b.data.objects.get('Interior integrated Kitchen cream tile');hr=b.data.objects['WH portable house move root'];living=b.data.objects['Integrated Living room asset root'];kitchen=b.data.objects['Integrated Kitchen asset root'];pan=b.data.objects['WH actual licensed native pan | FryingPan asset root'];egg=b.data.objects['WH actual licensed native egg | FriedEgg asset root']
 props={'Dad':b.data.objects['WH source carton Dad 0 | MovingBox asset root'],'Jax':b.data.objects['WH source Jax carton | MovingBox asset root'],'EdgeMover':b.data.objects['WH source edge carton | MovingBox asset root']}
 def evmesh(o):
  dg=b.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();a=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',a);a=a.reshape(-1,3);W=np.array(e.matrix_world,dtype=np.float64);v=a@W[:3,:3].T+W[:3,3];e.to_mesh_clear();return v
 def actual_surface(x,y,obs):
  z=V((float(x),float(y),14));hits=[]
  for g in obs:
   if g is None:continue
   inv=g.matrix_world.inverted();ok,p,_,_=g.ray_cast(inv@z,(inv.to_3x3()@V((0,0,-1))).normalized())
   if ok:
    w=g.matrix_world@p;hits.append((float(w.z),g.name))
  return max(hits) if hits else (None,None)
 def hand(n,side):
  o=b.data.objects[side+' Hand | sculpt' if n=='Dad' else n+' | '+side+' Arm'];a=evmesh(o)
  if n=='Dad':
   z=float(a[:,2].max());p=a[a[:,2]>=z-.026];return list(p.mean(0)),z
  j=b.data.objects[n+' '+side+' Arm'].matrix_world.translation;dd=np.linalg.norm(a-np.array(j),axis=1);p=a[dd>=dd.max()-.075];z=float(p[:,2].max());u=p[p[:,2]>=z-.027];return list(u.mean(0)),z
 def foot(n,side,obs):
  o=b.data.objects[side+' Leg | sculpt' if n=='Dad' else n+' | '+side+' Leg'];a=evmesh(o);idx=np.asarray(I[n+' '+side],int);c=a[idx].mean(0);surface,sname=actual_surface(c[0],c[1],obs);k=np.argpartition(a[:,2],min(len(a)-1,35))[:min(len(a),35)];vals=[]
  for i in (range(len(a)) if f7_mode and n=='Jax' else np.unique(np.concatenate((idx,k)))):
   x,y,z=a[i];g,name=actual_surface(x,y,obs)
   if g is not None:vals.append((float(z-g),int(i),list(a[i]),float(g),name))
  low=min(vals,key=lambda v:v[0]) if vals else None
  return {'actual_evaluated_persistent_patch_world':list(c),'actual_surface_z_beneath_persistent_patch':surface,'actual_patch_surface':sname,'actual_patch_gap_z':float(c[2]-surface) if surface is not None else None,'actual_lowest_sampled_native_mesh_vertex_world':low[2] if low else None,'actual_lowest_sampled_true_gap':low[0] if low else None,'actual_lowest_sampled_surface_z':low[3] if low else None,'actual_lowest_sampled_surface':low[4] if low else None,'persistent_vertex_patch_count':len(idx)}
 def actual_F7_side_grip(plan):
  # F7 approved source-intent opposed true distal side grip, NOT original underside representation. Re-read actual native surfaces at every rendered ordinal.
  actor=actors['Jax'];held=plan['held_jax'];assert held['actual_source_intent_same_shape_carton_opposed_distal_SIDE_grip'] and held['actual_native_both_distal_model_underside_contacts'] is False;out={};boxparts=[q for q in props['Jax'].children_recursive if q.type=='MESH' and 'freight handling' not in q.name];dg=b.context.evaluated_depsgraph_get()
  for side,rows in held['actual_native_both_distal_model_side_region_contacts'].items():
   sign=1 if side=='Left' else -1;direction=actor.matrix_world.to_quaternion()@V((sign,0,0));hand=b.data.objects['Jax | '+side+' Arm'].evaluated_get(dg);inv=hand.matrix_world.inverted();rr=[]
   for row in rows:
    p=V(row['actual_distal_native_mesh_contact_world']);ok,q,_,_=hand.closest_point_on_mesh(inv@p,distance=.02);assert ok;nearest=(hand.matrix_world@q-p).length;assert nearest<.000035,(side,'actual render native hand contact point drift',nearest);st=p-direction*.2;hits=[]
    for o in boxparts:
     z=o.evaluated_get(dg);iv=z.matrix_world.inverted();ok,h,nn,_=z.ray_cast(iv@st,(iv.to_3x3()@direction).normalized());
     if ok:hits.append((z.matrix_world@h,(z.matrix_world.to_3x3().inverted().transposed()@nn).normalized()))
    assert hits,(side,'actual render source side clamp missing carton surface');h,nn=min(hits,key=lambda x:(x[0]-st).dot(direction));gap=(h-p).dot(direction);op=nn.dot(direction);assert -.02004<=gap<=.00304 and op<-.34,(side,'actual render source side grip contact invalid',gap,op);rr.append({'actual_distal_native_surface_point_world':list(p),'actual_native_hand_mesh_surface_nearest_distance_m':nearest,'actual_model_side_contact_surface_world':list(h),'actual_side_contact_gap_m':gap,'actual_opposed_carton_surface_normal_dot_direction':op,'actual_source_lower_arm_distal_axis_fraction':row['actual_source_distal_arm_axis_fraction']})
   out[side]=rr
  return {'source_intent':'opposed native distal source-side clamp; no underneath palm support claimed','actual_native_side_model_contact_regions':out,'actual_scope_specific_contact_proof_sha256':held['actual_source_lower_arm_intentional_limited_overlap_proof_sha256']}
 def capture(n):
  plan=planned[n];active=plan['source_visibility'];ans={}
  for name,on in active.items():
   if not on:continue
   o=actors[name];obs=[floor_l] if 232<=n<280 else [floor_k] if 280<=n<333 else grounds;landmark=list(living.matrix_world.translation if 232<=n<280 else kitchen.matrix_world.translation if 280<=n<333 else V((31,11,.171)));r={'stable_role_id':roles[name],'actual_native_root_world':list(o.matrix_world.translation),'actual_camera_world':list(S.camera.matrix_world.translation),'actual_scene_ground_or_local_room_landmark_world':landmark,'left_foot':foot(name,'Left',obs),'right_foot':foot(name,'Right',obs)}
   for s in ('Left','Right'):
    point,z=hand(name,s);r[s.lower()+'_actual_native_distal_endpoint_world']=point;r[s.lower()+'_native_distal_top_z']=z
   if n<66 and name in props:
    r['actual_gripped_prop_world_matrix']=[[float(x) for x in t] for t in props[name].matrix_world]
    if f7_mode and name=='Jax':r['actual_render_readback_true_source_DISTAL_SIDE_contact']=actual_F7_side_grip(plan)
    else:r['actual_authored_true_model_underside_contact']=plan.get('held_dad' if name=='Dad' else 'held_jax' if name=='Jax' else 'edge_visible_crop_held')
   if name=='Dad' and n>=135:r['actual_same_rigid_hero_world_matrix']=[[float(x) for x in t] for t in hr.matrix_world];r['actual_source_native_hand_hero_support']=plan.get('actual_house')
   if name=='Mom' and 280<=n<333:r['actual_pan_world_matrix']=[[float(x) for x in t] for t in pan.matrix_world];r['actual_egg_world_matrix']=[[float(x) for x in t] for t in egg.matrix_world];r['actual_source_pan_native_handle_contact']=plan.get('cooking')
   if 232<=n<333:r['actual_same_house_local_actor_root']=list(hr.matrix_world.inverted()@o.matrix_world.translation)
   q=plan['native_physical'].get(name,{});r['physical_source_planned_primary_stance']=q.get('primary_stance');r['actual_planned_source_plant_left_world']=q.get('left',{}).get('plant_anchor_world');r['actual_planned_source_plant_right_world']=q.get('right',{}).get('plant_anchor_world');r['source_phase_left']=q.get('left_phase');r['source_phase_right']=q.get('right_phase')
   if f7_mode and name=='Jax' and 25<=n<=65:
    actualplan=q['left'];cid=actualplan['actual_named_primary_true_contact_vertex_ID'];v=evmesh(b.data.objects['Jax | Left Leg'])[cid];surf,sname=actual_surface(v[0],v[1],obs);expected=actualplan['actual_named_primary_true_contact_world_xyz'];drift=float(np.linalg.norm(v[:2]-np.array(expected)[:2]));assert drift<.00003;r['actual_true_named_primary_contact_vertex_ID']=cid;r['actual_true_named_primary_contact_world']=list(v);r['actual_named_primary_source_stance_contact_drift_m']=drift;r['actual_named_primary_contact_ray_gap_m']=float(v[2]-surf);r['actual_named_primary_contact_ray_object']=sname;r['actual_source_primary_support_phase']=q.get('actual_source_primary_support_phase');r['actual_source_secondary_motion_phase']=q.get('actual_source_secondary_motion_phase')
   ans[roles[name]]=r
  return ans
 return capture

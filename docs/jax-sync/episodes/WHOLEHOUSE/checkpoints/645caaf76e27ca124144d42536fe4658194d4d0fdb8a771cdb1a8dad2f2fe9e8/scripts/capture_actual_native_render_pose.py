"""Actual render-frame native evaluated world contact and root/camera/prop readback. Source hidden detail not inferred."""
from pathlib import Path
import bpy as b,json,numpy as np
from mathutils import Vector as V
def make_reader(S,O,tag):
 src=json.load(open(O/'evidence'/f'actual-native-action-camera-track-{tag}.json')) if (O/'evidence'/f'actual-native-action-camera-track-{tag}.json').exists() else json.load(open(O/'evidence'/f'actual-native-action-contact-camera-track-{tag}.json'))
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
  for i in np.unique(np.concatenate((idx,k))):
   x,y,z=a[i];g,name=actual_surface(x,y,obs)
   if g is not None:vals.append((float(z-g),int(i),list(a[i]),float(g),name))
  low=min(vals,key=lambda v:v[0]) if vals else None
  return {'actual_evaluated_persistent_patch_world':list(c),'actual_surface_z_beneath_persistent_patch':surface,'actual_patch_surface':sname,'actual_patch_gap_z':float(c[2]-surface) if surface is not None else None,'actual_lowest_sampled_native_mesh_vertex_world':low[2] if low else None,'actual_lowest_sampled_true_gap':low[0] if low else None,'actual_lowest_sampled_surface_z':low[3] if low else None,'actual_lowest_sampled_surface':low[4] if low else None,'persistent_vertex_patch_count':len(idx)}
 def capture(n):
  plan=planned[n];active=plan['source_visibility'];ans={}
  for name,on in active.items():
   if not on:continue
   o=actors[name];obs=[floor_l] if 232<=n<280 else [floor_k] if 280<=n<333 else grounds;landmark=list(living.matrix_world.translation if 232<=n<280 else kitchen.matrix_world.translation if 280<=n<333 else V((31,11,.171)));r={'stable_role_id':roles[name],'actual_native_root_world':list(o.matrix_world.translation),'actual_camera_world':list(S.camera.matrix_world.translation),'actual_scene_ground_or_local_room_landmark_world':landmark,'left_foot':foot(name,'Left',obs),'right_foot':foot(name,'Right',obs)}
   for s in ('Left','Right'):
    point,z=hand(name,s);r[s.lower()+'_actual_native_distal_endpoint_world']=point;r[s.lower()+'_native_distal_top_z']=z
   if n<66 and name in props:r['actual_gripped_prop_world_matrix']=[[float(x) for x in t] for t in props[name].matrix_world];r['actual_authored_true_model_underside_contact']=plan.get('held_dad' if name=='Dad' else 'held_jax' if name=='Jax' else 'edge_visible_crop_held')
   if name=='Dad' and n>=135:r['actual_same_rigid_hero_world_matrix']=[[float(x) for x in t] for t in hr.matrix_world];r['actual_source_native_hand_hero_support']=plan.get('actual_house')
   if name=='Mom' and 280<=n<333:r['actual_pan_world_matrix']=[[float(x) for x in t] for t in pan.matrix_world];r['actual_egg_world_matrix']=[[float(x) for x in t] for t in egg.matrix_world];r['actual_source_pan_native_handle_contact']=plan.get('cooking')
   if 232<=n<333:r['actual_same_house_local_actor_root']=list(hr.matrix_world.inverted()@o.matrix_world.translation)
   q=plan['native_physical'].get(name,{});r['physical_source_planned_primary_stance']=q.get('primary_stance');r['actual_planned_source_plant_left_world']=q.get('left',{}).get('plant_anchor_world');r['actual_planned_source_plant_right_world']=q.get('right',{}).get('plant_anchor_world');r['source_phase_left']=q.get('left_phase');r['source_phase_right']=q.get('right_phase')
   ans[roles[name]]=r
  return ans
 return capture

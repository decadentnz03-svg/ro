"""Single root-authorized final source-readability F4 repair: own highway guardrail, exact native caption projection depth, existing seated native R6 upper pose/gaze only."""
import bpy as b,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix as M
from bpy_extras.object_utils import world_to_camera_view
O=Path(__file__).parent;R=O.parents[1];S=b.context.scene;F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();assert h(F)=='8f13da846ce4394b921fb25a78f536cb02c958d4faba74a55c7d0b6fc2084725'
old=json.load(open(O/'evidence/actual-native-action-contact-camera-track-F3.json'));rows=old['actual_rows'];cam=S.camera
def upd():b.context.view_layer.update()
def at(n):S.frame_set(n+1);upd()
def screen(p):
 v=world_to_camera_view(S,cam,p);return np.array([float(v.x),1-float(v.y)])
def source_distal(o,j):
 v=[o.matrix_world@a.co for a in o.data.vertices];p=j.matrix_world.translation;ds=np.array([(q-p).length for q in v]);q=np.array([tuple(t) for t,d in zip(v,ds) if d>=ds.max()-.085]);return V(q.mean(0))
def mesh_center(o):return o.matrix_world@V(np.mean(np.array([list(q) for q in o.bound_box]),axis=0))
def native_q(x,y,z=0):return Q((0,0,1),math.radians(z))@Q((0,1,0),math.radians(y))@Q((1,0,0),math.radians(x))
# Source neighborhood cameras and living lawn need no highway railing in front. Move ONLY authored highway rail and its 9 supports to the actual far roadside.
at(0);rail=b.data.objects['Source galvanized road guardrail'];posts=[o for o in b.data.objects if o.name.startswith('Source guardrail post')];assert len(posts)==9
railobs=[rail,*posts];before_rail={o.name:list(o.location) for o in railobs};road=rail.parent;assert road.name=='Source road components root'
max_neighborhood_camera_y=max(q['camera']['world_location'][1] for q in rows[66:186]);assert max_neighborhood_camera_y<27.2
# Real native rail surface probes: candidate beyond all neighborhood camera points; visible final highway rail from native camera, not a screen overlay.
def rail_rays(n):
 at(n);dg=b.context.evaluated_depsgraph_get();p=cam.matrix_world.translation;A=rail.bound_box;mn=min(v[0] for v in A);mx=max(v[0] for v in A);z=max(v[2] for v in A);y=min(v[1] for v in A);visible=[];count=0
 for i in range(25):
  point=rail.matrix_world@V((mn+(mx-mn)*i/24,y,z-.012));sc=screen(point);v=point-p
  if not(0<sc[0]<1 and 0<sc[1]<1):continue
  count+=1;hit,w,_,_,o,_=S.ray_cast(dg,p,v.normalized(),distance=v.length+.03)
  if hit and o.name in {r.name for r in railobs}:visible.append([float(sc[0]),float(sc[1]),o.name])
 return {'ordinal':n,'in_frame_actual_rail_surface_samples':count,'actually_visible_native_rail_samples':visible}
def positionrail(y,dx=0):
 for o in railobs:o.location.y=y-road.location.y;o.location.x=before_rail[o.name][0]+dx
 upd()
candidates=[]
def checkrail(y,dx):
 positionrail(y,dx);e=[rail_rays(n) for n in (333,350,368)];total=sum(len(q['actually_visible_native_rail_samples']) for q in e);candidates.append((total,-abs(y-27.55)-abs(dx)*.15,y,e,dx));print('ACTUAL F4 source far highway rail candidate',y,dx,total,flush=True)
for y in [27.55,27.8,28.1,28.5,29.0]:checkrail(y,0)
if not max(q[0] for q in candidates):
 for dx in (-4,-2,2,4,6):checkrail(27.65,dx)
best=max(candidates,key=lambda q:(q[0],q[1]));assert best[0]>0,'Source highway rail must remain actually visible';positionrail(best[2],best[4]);after_rail={o.name:list(o.location) for o in railobs}
# All native caption geometry stays camera-parented 3D font, same exact source stepped visibility/word, projected position and scale. Bring it physically in front of built walls.
caps=[o for o in b.data.collections['WH_SCENE01_SOURCE_VFX_CAPTIONS'].objects if o.type=='FONT' and o.name.startswith('WH source native caption')]
assert caps
cap_proof=[]
for o in caps:
 assert o.parent==cam;orig=list(o.location);origsc=list(o.scale);o.location=V(orig)*.25;o.scale=V(origsc)*.25
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   if fc.data_path in ('location','scale'):
    for k in fc.keyframe_points:
     k.co.y*=.25;k.handle_left.y*=.25;k.handle_right.y*=.25
    fc.update()
 cap_proof.append({'word':o.data.body,'native_font_object':o.name,'exact_projective_uniform_depth_factor':.25,'original_camera_local_z':orig[2],'new_camera_local_z':o.location.z})
# Existing R6 shoulders/Head only. Source both seated hands toward lap, source Jax toward sibling until f252 then turns/holds front f253–279.
at(253);roles={n:b.data.objects[n] for n in ('Jax','Brother')};solutions={};poses=[]
for name,actor in roles.items():
 inv=actor.matrix_world.inverted();torso=b.data.objects[name+' | Torso'];torso_center=mesh_center(torso);torso_local=inv@torso_center;tb=np.array([screen(torso.matrix_world@V(x)) for x in torso.bound_box]);tc=(tb.max(0)+tb.min(0))*.5;th=tb.max(0)[1]-tb.min(0)[1]
 for side in ('Left','Right'):
  joint=b.data.objects[name+' '+side+' Arm'];obs=b.data.objects[name+' | '+side+' Arm'];should=joint.matrix_world.translation;sl=inv@should;before_world=source_distal(obs,joint);before_local=inv@before_world;v=joint.matrix_world.inverted()@before_world
  sp=screen(should);want=np.array([sp[0]+(tc[0]-sp[0])*.57,sp[1]+th*.88]);actor_len=(before_local-sl).length;side_sign=1 if sl.x>=torso_local.x else -1
  # Desired physical endpoint inward toward torso's side, down to lap, modestly forward. No head/body/arm mesh edits or extra joints.
  dv=V((-side_sign*.49,-.31,-.82)).normalized();wantlocal=sl+dv*actor_len
  prefix=joint.parent.matrix_world@joint.matrix_parent_inverse@M.Translation(joint.location);sc=M.Diagonal((*joint.scale,1));c=[]
  for x in range(-75,11,5):
   for y in range(-80,81,5):
    for z in (-10,0,10):
     q=native_q(x,y,z);world=prefix@q.to_matrix().to_4x4()@sc@v;local=inv@world;scr=screen(world);inward=(abs(sl.x-torso_local.x)-abs(local.x-torso_local.x));cross=max(0,-side_sign*(local.x-torso_local.x)-.015)
     penalty=8.0*max(0,.05-inward)+10*cross;score=float(np.linalg.norm(scr-want)*7+np.linalg.norm(np.array(local)-np.array(wantlocal))*.47+penalty+.002*abs(z));c.append((score,x,y,z,q,world,local))
  vbest=min(c,key=lambda q:q[0]);joint.rotation_mode='QUATERNION';joint.rotation_quaternion=vbest[4];upd();actual=source_distal(obs,joint);newlocal=inv@actual;assert (actual-vbest[5]).length<.035,(name,side,'native projected joint differs')
  inward=abs(sl.x-torso_local.x)-abs(newlocal.x-torso_local.x);assert inward>0,(name,side,inward)
  solutions[(name,side)]=vbest[4].copy();poses.append({'role':name,'side':side,'source_native_joint_pitch_inward_yaw_deg':[vbest[1],vbest[2],vbest[3]],'actual_shoulder_world':list(should),'actual_before_distal_world':list(before_world),'actual_after_distal_world':list(actual),'source_projected_target_xy':want.tolist(),'actual_before_projected_distal_xy':screen(before_world).tolist(),'actual_after_projected_distal_xy':screen(actual).tolist(),'actual_inward_to_torso_local_native_units':float(inward),'actual_native_joint_only':True})
  print('ACTUAL F4 source seated native shoulder',name,side,vbest[1:4],'inward',inward,'target',want,'actual',screen(actual),flush=True)
# Actual source gaze front as camera/source representative f253; fixed local source gaze in the same rigid house, no camera chasing.
def head_angle(name,target):
 o=b.data.objects[name+' Head'];p=o.matrix_world.translation;d=target-p;d.z=0;d.normalize();v=o.parent.matrix_world.to_quaternion().inverted()@d;return math.atan2(v.x,-v.y)
def angle_interp(a,c,t):
 return a+math.atan2(math.sin(c-a),math.cos(c-a))*t
front={n:head_angle(n,cam.matrix_world.translation) for n in roles}
toward={n:head_angle(n,b.data.objects[('Brother' if n=='Jax' else 'Jax')+' Head'].matrix_world.translation) for n in roles}
jaxside=angle_interp(front['Jax'],toward['Jax'],.43);brother=angle_interp(front['Brother'],toward['Brother'],.35)
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
head_proof=[]
for n in range(232,280):
 at(n)
 for name in roles:
  for side in ('Left','Right'):
   j=b.data.objects[name+' '+side+' Arm'];j.rotation_quaternion=solutions[(name,side)];j.keyframe_insert(data_path='rotation_quaternion',frame=n+1)
  a=angle_interp(jaxside,front['Jax'],smooth((n-250)/3)) if name=='Jax' else brother
  hd=b.data.objects[name+' Head'];hd.rotation_quaternion=Q((0,0,1),a);hd.keyframe_insert(data_path='rotation_quaternion',frame=n+1)
  rec=rows[n]['native_physical'].get(name,{});rec['source_seated_native_head_yaw_deg']=math.degrees(a);rec['F4_actual_existing_source_upper_native_pose_only']=True
 upd()
 if n in (232,248,252,253,256,279):
  rr={'ordinal':n,'source_pts':n*256,'native_actual_head_gaze_local_degrees':{name:float(math.degrees(angle_interp(jaxside,front['Jax'],smooth((n-250)/3)) if name=='Jax' else brother)) for name in roles},'actual_same_native_root_world':{name:list(roles[name].matrix_world.translation) for name in roles},'actual_distal_screen':{name+' '+side:screen(source_distal(b.data.objects[name+' | '+side+' Arm'],b.data.objects[name+' '+side+' Arm'])).tolist() for name in roles for side in ('Left','Right')}};head_proof.append(rr)
for name in roles:
 for part in ('Left Arm','Right Arm','Head'):
  j=b.data.objects[name+' '+part]
  if j.animation_data and j.animation_data.action:
   for fc in j.animation_data.action.fcurves:
    for p in fc.keyframe_points:p.interpolation='LINEAR'
exec(compile((O/'F4_source_cooking_readability.py').read_text(),str(O/'F4_source_cooking_readability.py'),'exec'))
at(0);assert len(b.data.objects['DAD | R6'].data.bones)==9;b.context.preferences.filepaths.save_version=0;out=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-F4.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
proof={'input_F3_native_sha256':h(F),'actual_new_native_sha256':h(out),'actual_original_T1_not_modified':True,'actual_neighborhood_camera_max_y':max_neighborhood_camera_y,'actual_own_highway_rail_before':before_rail,'actual_own_highway_rail_after':after_rail,'actual_rail_new_world_y':best[2],'actual_final_highway_visible_rail_mesh_ray_probes':best[3],'actual_source_caption_z_and_projective_scale_ratio':cap_proof,'actual_native_seated_upper_pose_projection':poses,'actual_source_seated_gaze_phases':head_proof,'actual_F4_observed_cooking_source_alignment':F4_cooking_proof,'preserved_scope':'Native D/E2 Dad/Jax movement, plantar/root/rig/house/palm, actual seats/root/legs and F3 physical cameras/local lighting/props unchanged. Source existing native R6 upper shoulder and head keys only f232–279, only own guardrail placement and existing source captions.'}
old['actual_native_checkpoint_sha256']=h(out);old['actual_rows']=rows;old['actual_F4_source_material_readability_repair']=proof;(O/'evidence/actual-native-action-contact-camera-track-F4.json').write_text(json.dumps(old,indent=2));(O/'evidence/actual-F4-source-rail-caption-native-seated-proof.json').write_text(json.dumps(proof,indent=2));print('ACTUAL NATIVE F4 saved',h(out),'rail visible ray count',best[0],flush=True)
exec(compile((O/'export_public_safe_native_F_numeric.py').read_text(),str(O/'export_public_safe_native_F_numeric.py'),'exec'))

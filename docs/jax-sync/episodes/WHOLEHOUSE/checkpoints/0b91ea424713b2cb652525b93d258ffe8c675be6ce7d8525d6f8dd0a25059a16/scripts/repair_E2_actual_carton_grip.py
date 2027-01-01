"""Actual E source physical carton grip correction only. Original native existing joints, actual model underside mesh ray. No leg/root/camera/palette/house change."""
import bpy as b,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
O=Path(__file__).parent;R=O.parents[1];S=b.context.scene;F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();assert h(F)==__import__('os').environ['NATIVE_SCENE_INPUT_SHA256'];E=json.load(open(O/'evidence/actual-native-action-contact-camera-track-E.json'));rows=E['actual_rows']
actors={n:b.data.objects['DAD | R6' if n=='Dad' else n] for n in ['Dad','Jax','Brother','Mom','EdgeMover']};cam=S.camera;cartons=[b.data.objects[f'WH source carton Dad {j} | MovingBox asset root'] for j in range(4)];child=b.data.objects['WH source Jax carton | MovingBox asset root'];edge=b.data.objects['WH source edge carton | MovingBox asset root'];exec(compile((O/'native_physical_motion.py').read_text().split('# Actual physical ray objects')[0],str(O/'native_physical_motion.py'),'exec'))
def palm(n,side):
 o=handmesh(n,side);v=verts(o)
 if n=='Dad':z=float(v[:,2].max());a=v[v[:,2]>=z-.026];return V(a.mean(0)),z
 j=joint_wmatrix(n,side+' Arm').translation;dd=np.linalg.norm(v-np.array(j),axis=1);tip=v[dd>=dd.max()-.075];z=float(tip[:,2].max());a=tip[tip[:,2]>=z-.027];return V(a.mean(0)),z
def native_pose_Dad(x,inn,hy,hp):
 for side,sg in [('Left',-1),('Right',1)]:native_euler('Dad',side+' Arm',x=x,y=sg*inn);set_joint('Dad',side+' Hand',Q((0,1,0),math.radians(sg*hy))@Q((1,0,0),math.radians(hp)))
 update()
def hands(n):
 pl,zl=palm(n,'Left');pr,zr=palm(n,'Right');return pl,pr,zl,zr
def all_bounds(root):
 vv=[]
 for o in root.children_recursive:
  if o.type=='MESH':vv.append(verts(o))
 a=np.concatenate(vv);return V(a.min(0)),V(a.max(0))
def align_actual(root,bottom,width):
 # Actual evaluated world mesh footprint and support bottom, not inferred from stale parent matrices.
 root.rotation_mode='QUATERNION';root.rotation_quaternion=Q();update();lo,hi=all_bounds(root);fac=width/max(.001,hi.x-lo.x);root.scale=tuple(float(s)*fac for s in root.scale);update();lo,hi=all_bounds(root);center=V(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));root.location+=V(bottom)-center;update();lo,hi=all_bounds(root);return lo,hi
def underside(root,xy,ref):
 hits=[];p=V((xy.x,xy.y,ref-.24));direction=V((0,0,1))
 for o in root.children_recursive:
  if o.type!='MESH' or 'freight handling' in o.name:continue
  iv=o.matrix_world.inverted();ok,q,no,fi=o.ray_cast(iv@p,(iv.to_3x3()@direction).normalized())
  if ok:
   v=o.matrix_world@q
   if v.z>=p.z-.0001:hits.append(v)
 if not hits:return None
 return min(hits,key=lambda p:p.z)
# Actual source f0 camera source bottom waist and source forward physical grip.
S.frame_set(1);update();cand=[]
for x in [-32,-24,-16,-8,0,8]:
 for inn in [20,28,36,44,52]:
  for hy in [50,72,88]:
   for hp in [-18,0,18]:
    native_pose_Dad(x,inn,hy,hp);l,r,zl,zr=hands('Dad');m=(l+r)*.5;target=V((m.x,m.y-.13,(zl+zr)*.5-.008));p=world_to_camera_view(S,cam,target);span=abs(l.x-r.x);forward=actors['Dad'].matrix_world.translation.y-target.y;score=6*abs(p.y-.434)+1.3*abs(p.x-.326)+4*max(0,span-.50)+4*max(0,.35-forward)+.015*abs(zl-zr)+.0005*abs(x+16)+.0005*abs(hp);cand.append((score,x,inn,hy,hp,float(p.x),float(p.y),span,forward))
best=min(cand);print('E2 ACTUAL source lower forward grip native arm/hand candidate',best,flush=True)
def actual_hold(n,roots,width,forward_offset,f):
 pl,pr,zl,zr=hands(n);m=(pl+pr)*.5;root=roots[0];besthit=None
 for offset in [forward_offset,forward_offset-.03,forward_offset+.03,.085,.055,.025,0]:
  pp=V((m.x,m.y-offset,(zl+zr)*.5-.008));lo,hi=align_actual(root,pp,width);ql=underside(root,pl,zl);qr=underside(root,pr,zr)
  if ql is not None and qr is not None:besthit=(pp,ql,qr,lo,hi);break
 if besthit is None:raise RuntimeError(('native actual box underside both palm rays failed',n,f,list(pl),list(pr),width))
 pp,ql,qr,lo,hi=besthit;dz=((zl+zr)-(ql.z+qr.z))*.5-.006;root.location.z+=dz;update();lo,hi=all_bounds(root);ql=underside(root,pl,zl);qr=underside(root,pr,zr);assert ql is not None and qr is not None
 gaps=[float(ql.z-zl),float(qr.z-zr)];xyoutside=[max(0,lo.x-p.x,p.x-hi.x,lo.y-p.y,p.y-hi.y) for p in (pl,pr)];previous_top=hi.z;source_bottom=V(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));boxes=[]
 for j,o in enumerate(roots[1:],1):
  center=source_bottom+V(([0,.022,-.027,.015][j],.012*j,0));center.z=previous_top+.12;l2,h2=align_actual(o,center,width);boxes.append({'actual_gap_m':float(l2.z-previous_top),'actual_model_lower_world':list(l2),'actual_model_upper_world':list(h2)});previous_top=h2.z
 for o in roots:
  for kk in ['location','rotation_quaternion','scale']:o.keyframe_insert(data_path=kk,frame=f)
 return {'palms_actual_left_world':list(pl),'palms_actual_right_world':list(pr),'native_actual_palm_top_z':[zl,zr],'actual_native_model_left_underside_ray_contact_world':list(ql),'actual_native_model_right_underside_ray_contact_world':list(qr),'actual_palm_box_underside_gap_m':gaps,'actual_palm_xy_outside_native_carton_footprint_m':xyoutside,'source_true_held_lowest_box_bottom_world':list(source_bottom),'native_held_carton_actual_uniform_width_m':width,'native_held_box_bottom_minus_palm_top_m':[source_bottom.z-zl,source_bottom.z-zr],'intentional_positive_upper_gaps_m':[float(q['actual_gap_m']) for q in boxes],'actual_native_model_world_lowest_box_bounds':[list(lo),list(hi)],'actual_three_native_upper_models':boxes,'actual_native_both_distal_rays_hit_true_model':True}
contact=[]
for n in range(66):
 f=n+1;S.frame_set(f);update();native_pose_Dad(best[1],best[2],best[3],best[4])
 for side in ('Left','Right'):
  rig_joint('Dad',side+' Arm').keyframe_insert(data_path='rotation_quaternion',frame=f);rig_joint('Dad',side+' Hand').keyframe_insert(data_path='rotation_quaternion',frame=f)
 dad=actual_hold('Dad',cartons,.54,.13,f);jax=actual_hold('Jax',[child],.49,.09,f);ed=actual_hold('EdgeMover',[edge],.46,.075,f);rows[n]['held_dad']=dad;rows[n]['held_jax']=jax;rows[n]['edge_visible_crop_held']=ed;contact.append({'ordinal':n,'Dad':dad,'Jax':jax})
 if n%12==0 or n==65:print('ACTUAL E2 true native model underside rays',n,dad['actual_palm_box_underside_gap_m'],dad['actual_palm_xy_outside_native_carton_footprint_m'],jax['actual_palm_box_underside_gap_m'],flush=True)
for ac in b.data.actions:
 for fc in ac.fcurves:
  mode='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
  for p in fc.keyframe_points:p.interpolation=mode
S.frame_set(1);update();assert h(F)==__import__('os').environ['NATIVE_SCENE_INPUT_SHA256'];b.context.preferences.filepaths.save_version=0;out=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-E2.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);E['actual_native_checkpoint_sha256']=h(out);E['actual_rows']=rows;E['actual_E2_grip']={'actual_E_native_SHA256':h(F),'source_existing_Dad_shoulder_and_hand_pose':best,'actual_66_native_model_underside_rays_verified':True,'actual_D_leg_root_carry_motion_unchanged':True};E['status']='Actual E2 saved source appearance and actual licensed carton physical support repair, source native D motion unchanged. Current visual preview pending.';(O/'evidence/actual-native-action-contact-camera-track-E2.json').write_text(json.dumps(E,indent=2));(O/'evidence/actual-E2-native-model-underside-grip-proof.json').write_text(json.dumps({'actual_native_E2_sha256':h(out),'actual_native_E_sha256':h(F),'actual_66_same_source_native_grip':contact,'source_actual_existing_joint_pose':best},indent=2));print('ACTUAL SAVED NATIVE E2',h(out),flush=True)

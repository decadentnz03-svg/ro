"""Actual A evaluated source motion self-reject repair, same authorized whole semantic scene. No new controls/body geometry or color change."""
import bpy as b,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix as M
O=Path(__file__).parent;R=O.parents[1];S=b.context.scene;F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();assert h(F)==__import__('os').environ['NATIVE_SCENE_INPUT_SHA256'];A=json.load(open(O/'evidence/actual-native-action-contact-camera-track-A.json'));rows=A['actual_rows'];assert len(rows)==369
actors={n:b.data.objects['DAD | R6' if n=='Dad' else n] for n in ['Dad','Jax','Brother','Mom','EdgeMover']};hr=b.data.objects['WH portable house move root'];cam=S.camera;pan=b.data.objects['WH actual licensed native pan | FryingPan asset root'];egg=b.data.objects['WH actual licensed native egg | FriedEgg asset root'];hearts=[b.data.objects[f'WH independent source pink heart {j}'] for j in range(7)]
support_ground=[b.data.objects[n] for n in ['WH scene source true lawn ground','WH actual child white ground support path','WH source south sidewalk physical curb','WH source south gray asphalt','WH source front entry path','WH source true front curb path','Source asphalt road segment','Source pale sidewalk']];current_yaw={};sole_indices={};neutral_sole_height={};CURRENT_ROOT_BIAS=(0,0)
src=(O/'native_physical_motion.py').read_text().split('# Actual physical ray objects')[0].replace('rx,ry=target.x-m.x,target.y-m.y','rx,ry=target.x-m.x+CURRENT_ROOT_BIAS[0],target.y-m.y+CURRENT_ROOT_BIAS[1]');exec(compile(src,str(O/'native_physical_motion.py'),'exec'))
S.frame_set(1)
for n in ('Dad','Jax'):
 for side in ('Left','Right'):set_joint(n,side+' Leg',Q());sole_indices[(n,side)]=np.asarray(A['actual_sole_persistent_vertex_indices'][n+' '+side],int)
 world_root(n,(30,9,0),0);update()
 for side in ('Left','Right'):
  v=verts(legmesh(n,side));neutral_sole_height[(n,side)]=float(v[sole_indices[(n,side)],2].mean()-v[:,2].min())
# At the actual curb transfer the two source physical feet stand on different heights. Select bias by true native leg sphere geometry, anchored actual candidate A root, then ease over surrounding native frames.
def predict_delta(n,bias):
 S.frame_set(n+1);q=rows[n]['native_physical']['Dad'];side=q['primary_stance'];t=V(q['source_target_'+side.lower()+'_world']);ground,_=actual_support(t.x,t.y);t.z=ground+neutral_sole_height[('Dad',side)];yaw=route(n)[1];loc=V(q['root_world']);set_joint('Dad','Left Leg',Q());set_joint('Dad','Right Leg',Q());world_root('Dad',(loc.x,loc.y,1),yaw);update();hip=joint_wmatrix('Dad',side+' Leg').translation;c=center_neutral('Dad',side);L=(c-hip).length
 def z(v):
  d=math.hypot(t.x-hip.x,t.y-hip.y-v);return t.z+math.sqrt(max(.0001,L*L-min(d,L*.94)**2))-(hip.z-1)
 return q['root_world'][2]+z(bias)-z(0)
# Precompute two neutral geometries once each to avoid repeated heavy depsgraph in trial grid.
def pred_params(n):
 S.frame_set(n+1);q=rows[n]['native_physical']['Dad'];side=q['primary_stance'];t=V(q['source_target_'+side.lower()+'_world']);ground,_=actual_support(t.x,t.y);t.z=ground+neutral_sole_height[('Dad',side)];yaw=route(n)[1];loc=V(q['root_world']);set_joint('Dad','Left Leg',Q());set_joint('Dad','Right Leg',Q());world_root('Dad',(loc.x,loc.y,1),yaw);update();hip=joint_wmatrix('Dad',side+' Leg').translation;L=(center_neutral('Dad',side)-hip).length;return t,hip,L,q['root_world'][2]
p1,p2=pred_params(231),pred_params(232)
def pz(p,v):
 t,hip,L,A0=p;z=lambda x:math.sqrt(max(.0001,L*L-min(math.hypot(t.x-hip.x,t.y-hip.y-x),L*.94)**2));return A0+z(v)-z(0)
bias=max(0,min(.30,min(np.linspace(0,.30,151),key=lambda v:abs(pz(p1,v)-pz(p2,v)))));print('SOURCE physical curb actual native root height target correction bias',float(bias),pz(p1,bias),pz(p2,bias),flush=True)

def actual_fast_clearance(v,idx):
 k=np.argpartition(v[:,2],min(len(v)-1,12))[:min(len(v),12)];c=v[idx].mean(axis=0);m=1e9
 for i in k:
  x,y,z=v[i];floor,_=actual_support(x,y);m=min(m,z-floor)
 floor,_=actual_support(c[0],c[1]);m=min(m,c[2]-floor)
 return float(m),c
last_angle={};changes=[];bias_rows=[]
def direct_secondary(role,side,target,desired,frame):
 # Analytic candidate from actual evaluated rigid bone-parent mesh vertices; commit selected native joint rotation then evaluate actual mesh/ray afresh.
 previous=last_angle.get((role,side),0.0);cur=actual_foot(role,side);gap=cur['true_min_evaluated_sole_gap_m'];origC=V(cur['persistent_vertex_patch_world']);idx=sole_indices[(role,side)];tg=V(target)
 if desired<=.002 and -.002<=gap<=.010: last_angle[(role,side)]=0;return 0,cur
 if desired>.002 and .68*desired<=gap<=desired+.055 and abs(gap-desired)<.027: last_angle[(role,side)]=0;return 0,cur
 v=verts(legmesh(role,side));hip=joint_wmatrix(role,side+' Leg').translation;axis=(actors[role].matrix_world.to_quaternion()@V((1,0,0))).normalized();a=np.array(axis);zero=v-np.array(hip);cross=np.cross(a[None,:],zero);proj=(zero@a)[:,None]*a[None,:];hipn=np.array(hip);scores=[]
 for deg in sorted(set([0,previous,*range(-56,57,4)])):
  ang=math.radians(deg);c=math.cos(ang);s=math.sin(ang);vv=hipn+zero*c+cross*s+proj*(1-c);g,ctr=actual_fast_clearance(vv,idx);xy=math.hypot(ctr[0]-tg.x,ctr[1]-tg.y);score=5.0*abs(g-desired)+.48*xy+(.0008*abs(deg-previous))+(20*max(0,-g-.002));scores.append((score,deg,g,xy))
 j=rig_joint(role,side+' Leg');q0=j.rotation_quaternion.copy();local=joint_wmatrix(role,side+' Leg').to_quaternion().inverted()@axis;best=None
 for sc,deg,g,xy in sorted(scores)[:5]:
  set_joint(role,side+' Leg',q0@Q(local,math.radians(deg)));update();actual=actual_foot(role,side);real=actual['true_min_evaluated_sole_gap_m'];c=actual['persistent_vertex_patch_world'];score=5*abs(real-desired)+.48*math.hypot(c[0]-tg.x,c[1]-tg.y)+.0008*abs(deg-previous)+20*max(0,-real-.002)
  if best is None or score<best[0]:best=(score,deg,j.rotation_quaternion.copy(),actual)
  if real>=-.002 and abs(real-desired)<.012:break
 set_joint(role,side+' Leg',best[2]);update();actual=actual_foot(role,side);last_angle[(role,side)]=best[1];changes.append({'ordinal':frame,'actor':role,'native_secondary_existing_joint':side+' Leg','before_true_gap_m':gap,'after_true_gap_m':actual['true_min_evaluated_sole_gap_m'],'target_source_clearance_m':desired,'actual_direct_native_joint_pitch_deg':best[1],'primary_native_world_root_not_moved_by_secondary':True});return best[1],actual

def target_lift(n,role,side):
 if n<66:
  if role=='Dad':
   if n<28:return .035*(1-smooth(n/27))+.055*math.sin(math.pi*n/27)
   return .147*math.sin(math.pi*(n-28)/37)
  if n<24:return .022*(1-smooth(n/23))+.034*math.sin(math.pi*n/23)
  return .058*math.sin(math.pi*min(1,(n-24)/30))
 if n<166:return 0
 t=((n-166)%22)/21;return .094*math.sin(math.pi*t)

def actual_palms():
 r=[]
 for s in ('Left','Right'):
  a=verts(handmesh('Dad',s));z=float(a[:,2].max());r.append((V(a[a[:,2]>=z-.028].mean(axis=0)),z))
 return r
# Source early primary anchors/camera rooted exactly unchanged. Carry bias only where physical curb causes abrupt root/secondary mesh penetration; shift same rigid payload, inside residents and camera by exact delta.
for n,row in enumerate(rows):
 f=n+1;S.frame_set(f);update();changed_root=False
 if 222<=n<=246:
  old=actors['Dad'].matrix_world.translation.copy();weight=smooth((n-222)/9) if n<=231 else 1-smooth((n-232)/14);CURRENT_ROOT_BIAS=(0,float(bias*weight));q=row['native_physical']['Dad'];L=V(q['source_target_left_world']);RR=V(q['source_target_right_world']);fl,_=actual_support(L.x,L.y);fr,_=actual_support(RR.x,RR.y);yaw=route(n)[1];d=plan_pair('Dad',L,RR,q['primary_stance'],yaw,max(0,L.z-fl),max(0,RR.z-fr));delta=actors['Dad'].matrix_world.translation-old;hr.location+=delta;cam.location+=delta;pan.location+=delta;egg.location+=delta;update();actors['Dad'].keyframe_insert(data_path='location',frame=f);actors['Dad'].keyframe_insert(data_path='rotation_quaternion',frame=f);hr.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='location',frame=f);pan.keyframe_insert(data_path='location',frame=f);egg.keyframe_insert(data_path='location',frame=f);rig_joint('Dad','Left Leg').keyframe_insert(data_path='rotation_quaternion',frame=f);rig_joint('Dad','Right Leg').keyframe_insert(data_path='rotation_quaternion',frame=f);row['native_physical']['Dad']=d;changed_root=True;bias_rows.append({'ordinal':n,'actual_native_Dad_root_delta':list(delta),'actual_source_camera_and_same_rigid_house_delta':list(delta),'source_primary_plant_anchor_unchanged':True})
  palms=actual_palms();hrow=row['actual_house'];hrow['actual_hero_root_world']=list(hr.location);hrow['actual_foundation_bottom_world_z']=hr.location.z;hrow['native_left_hand_top_world']=list(palms[0][0]);hrow['native_right_hand_top_world']=list(palms[1][0]);hrow['actual_left_palm_max_z']=palms[0][1];hrow['actual_right_palm_max_z']=palms[1][1];hrow['native_support_gap_m']=[hr.location.z-palms[0][1],hr.location.z-palms[1][1]];row['actual_house_native_world_matrix']=[[float(x) for x in t] for t in hr.matrix_world];row['camera']['world_location']=list(cam.location);row['actual_house_state_inside_local_root']={name:list(hr.matrix_world.inverted()@actors[name].matrix_world.translation) for name in ('Jax','Brother','Mom')}
 CURRENT_ROOT_BIAS=(0,0)
 for role in ('Dad','Jax'):
  q=row['native_physical'].get(role)
  if not q or 'primary_stance' not in q:continue
  side='Left' if q['primary_stance']=='Right' else 'Right';target=q['source_target_'+side.lower()+'_world'];desired=max(0,target_lift(n,role,side));deg,foot=direct_secondary(role,side,target,desired,n)
  if deg or changed_root:rig_joint(role,side+' Leg').keyframe_insert(data_path='rotation_quaternion',frame=f)
  q[side.lower()]=foot;q[q['primary_stance'].lower()]=actual_foot(role,q['primary_stance'],V(q[q['primary_stance'].lower()]['plant_anchor_world']) if q[q['primary_stance'].lower()]['plant_anchor_world'] else V(q['source_target_'+q['primary_stance'].lower()+'_world']));q['root_world']=list(actors[role].matrix_world.translation)
 # Correct independent source pink graphic upright orientation: existing standalone VFX mesh only; no expression layer or actor change.
 if 66<=n<135:
  for ob in hearts:
   if not ob.hide_render:ob.rotation_quaternion=cam.rotation_quaternion@Q((1,0,0),-math.pi/2);ob.keyframe_insert(data_path='rotation_quaternion',frame=f)
 if n%24==0 or n==368:print('ACTUAL source native correction B',n,'secondary corrections',len(changes),flush=True)
for act in b.data.actions:
 for fc in act.fcurves:
  mode='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
  for p in fc.keyframe_points:p.interpolation=mode
S.frame_set(1);update();assert h(F)==__import__('os').environ['NATIVE_SCENE_INPUT_SHA256'];assert len(actors['Dad'].data.bones)==9 and S['WH_original_T1_source_pin']=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19';b.context.preferences.filepaths.save_version=0;out=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-B.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);A['actual_native_checkpoint_sha256']=h(out);A['status']='Actual saved native B whole scene direct joint source swing/physical curb correction; original A preserved, no production render yet.';A['actual_rows']=rows;A['actual_repair_A_to_B']={'actual_A_native_SHA256':h(F),'source_physical_curb_bias_m':float(bias),'actual_secondary_existing_native_joint_corrections':len(changes),'same_root_early_native_primary':True,'actual_curb_source_native_root_updates':bias_rows,'source_independent_hearts_upright':True};(O/'evidence/actual-native-action-contact-camera-track-B.json').write_text(json.dumps(A,indent=2));(O/'evidence/actual-native-A-to-B-source-motion-repair.json').write_text(json.dumps({'native_A':h(F),'native_B':h(out),'actual_secondary_motion_repairs':changes,'curb_bias':bias_rows,'source_curb_actual_native_height_predicted_same_transfer':[pz(p1,bias),pz(p2,bias)]},indent=2));print('ACTUAL SAVED NATIVE B',h(out),'all source output no render yet',flush=True)

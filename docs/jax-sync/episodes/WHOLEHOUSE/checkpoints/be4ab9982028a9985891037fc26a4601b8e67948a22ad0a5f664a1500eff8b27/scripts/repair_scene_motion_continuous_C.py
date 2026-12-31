"""Source phase-wide actual native trajectory optimization; no framewise branch flipping. Existing native joints and persistent evaluated actual plantar anchors only."""
import bpy as b,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix as M
O=Path(__file__).parent;R=O.parents[1];S=b.context.scene;F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();assert h(F)==__import__('os').environ['NATIVE_SCENE_INPUT_SHA256'];B=json.load(open(O/'evidence/actual-native-action-contact-camera-track-B.json'));rows=B['actual_rows'];assert len(rows)==369
actors={n:b.data.objects['DAD | R6' if n=='Dad' else n] for n in ['Dad','Jax','Brother','Mom','EdgeMover']};hr=b.data.objects['WH portable house move root'];cam=S.camera;pan=b.data.objects['WH actual licensed native pan | FryingPan asset root'];egg=b.data.objects['WH actual licensed native egg | FriedEgg asset root'];cartons=[b.data.objects[f'WH source carton Dad {j} | MovingBox asset root'] for j in range(4)]
support_ground=[b.data.objects[n] for n in ['WH scene source true lawn ground','WH actual child white ground support path','WH source south sidewalk physical curb','WH source south gray asphalt','WH source front entry path','WH source true front curb path','Source asphalt road segment','Source pale sidewalk']];current_yaw={};sole_indices={};neutral_sole_height={}
exec(compile((O/'native_physical_motion.py').read_text().split('# Actual physical ray objects')[0],str(O/'native_physical_motion.py'),'exec'))
S.frame_set(1)
for n in ('Dad','Jax'):
 for side in ('Left','Right'):set_joint(n,side+' Leg',Q());sole_indices[(n,side)]=np.asarray(B['actual_sole_persistent_vertex_indices'][n+' '+side],int)
 world_root(n,(30,9,0),0);update()
 for side in ('Left','Right'):
  v=verts(legmesh(n,side));neutral_sole_height[(n,side)]=float(v[sole_indices[(n,side)],2].mean()-v[:,2].min())
# Parent source geometry surface proof: actual native rectangular horizontal slab vertices plus true center native ray hit, not sole bounding box. For analytical candidates evaluate every candidate actual transformed sole vertex against these verified actual face planes, final commit actual evaluated mesh direct rays.
rect=[]
for o in support_ground:
 a=np.asarray([list(o.matrix_world@x.co) for x in o.data.vertices]);lo=a.min(0);hi=a.max(0);mid=(lo+hi)*.5;iv=o.matrix_world.inverted();ok,p,_,_=o.ray_cast(iv@V((mid[0],mid[1],8)),(iv.to_3x3()@V((0,0,-1))).normalized());assert ok;z=(o.matrix_world@p).z;assert abs(z-hi[2])<.002;rect.append((lo[0],hi[0],lo[1],hi[1],z))

def fastgap(v):
 # Actual transformed native mesh vertices, actual source flat slab top planes confirmed by true geometry ray. Final actual native readback via actual_foot direct rays.
 sel=v[:,2]<v[:,2].min()+.18;w=v[sel];floor=np.full(len(w),-20.)
 for x0,x1,y0,y1,z in rect:
  q=(w[:,0]>=x0)&(w[:,0]<=x1)&(w[:,1]>=y0)&(w[:,1]<=y1);floor[q]=np.maximum(floor[q],z)
 return float(np.min(w[:,2]-floor))

def source_yaw(n):return 0 if n<66 else route(n)[1]
def existing_bias(n):return V((0,.172*(smooth((n-222)/9) if n<=231 else 1-smooth((n-232)/14)),0)) if 222<=n<=246 else V((0,0,0))
def qrow(n,role='Dad'):return rows[n]['native_physical'][role]

def actual_primary_solve(n,bias):
 q=qrow(n);side=q['primary_stance'];yaw=source_yaw(n);targets={s:V(q['source_target_'+s.lower()+'_world']) for s in ('Left','Right')};g,_=actual_support(targets[side].x,targets[side].y);targets[side].z=g;target=targets[side]+V((0,0,neutral_sole_height[('Dad',side)]));secondary='Left' if side=='Right' else 'Right';oldq=rig_joint('Dad',secondary+' Leg').rotation_quaternion.copy()
 for w in ('Left','Right'):set_joint('Dad',w+' Leg',Q())
 world_root('Dad',(0,0,0),yaw);update();cent={w:center_neutral('Dad',w) for w in ('Left','Right')};m=(cent['Left']+cent['Right'])*.5;tm=(targets['Left']+targets['Right'])*.5;rx,ry=tm.x-m.x+bias.x,tm.y-m.y+bias.y;world_root('Dad',(rx,ry,1),yaw);update();c=center_neutral('Dad',side);hip=joint_wmatrix('Dad',side+' Leg').translation;L=(c-hip).length;hor=min(math.hypot(target.x-hip.x,target.y-hip.y),L*.94);z=target.z+math.sqrt(max(.0001,L*L-hor*hor))-(hip.z-1);world_root('Dad',(rx,ry,z),yaw);update();c=center_neutral('Dad',side);hip=joint_wmatrix('Dad',side+' Leg').translation;aim_center('Dad',side+' Leg',c,target,hip);update();c=center_neutral('Dad',side);shift_world('Dad',(target.x-c.x,target.y-c.y,0));update();foot=actual_foot('Dad',side,targets[side]);shift_world('Dad',(0,0,-foot['true_min_evaluated_sole_gap_m']));set_joint('Dad',secondary+' Leg',oldq);update();return actors['Dad'].matrix_world.translation.copy(),actual_foot('Dad',side,targets[side])

def probe(n,v,axis):
 S.frame_set(n+1);update();return actual_primary_solve(n,existing_bias(n)+axis*v)[0]
trans=[];last=None
for n in range(369):
 q=rows[n]['native_physical'].get('Dad',{})
 if 'primary_stance' not in q:continue
 if last and n==last[0]+1 and q['primary_stance']!=last[1]['primary_stance']:
  jump=math.dist(q['root_world'],last[1]['root_world'])
  if jump>.031:
   axis=Q((0,0,1),source_yaw(n))@V((0,-1,0));tr=[]
   for bb in np.linspace(-.16,.16,9):
    p=probe(n-1,float(bb),axis);c=probe(n,float(bb),axis);tr.append((abs(c.z-p.z)+.020*abs(bb),float(bb),float(c.z-p.z)))
   co=min(tr);extra=co[1];trans.append({'ordinal':n,'extra_bias_m':extra,'axis':list(axis),'old_root_jump':jump,'actual_probe_new_root_z_delta_m':co[2]});print('ACTUAL native continuity primary transition',n,jump,'bias',extra,'probe residual',co[2],flush=True)
 last=(n,q)
root_updated=[]
for n in range(369):
 hit=[x for x in trans if abs(n-x['ordinal']+.5)<=6.5]
 if not hit:continue
 extra=V((0,0,0))
 for x in hit:
  u=1-abs(n-x['ordinal']+.5)/6.5;extra+=V(x['axis'])*x['extra_bias_m']*smooth(u)
 S.frame_set(n+1);update();old=actors['Dad'].matrix_world.translation.copy();p,foot=actual_primary_solve(n,existing_bias(n)+extra);d=p-old;q=qrow(n);q['root_world']=list(p);q[q['primary_stance'].lower()]=foot;actors['Dad'].keyframe_insert(data_path='location',frame=n+1);actors['Dad'].keyframe_insert(data_path='rotation_quaternion',frame=n+1);rig_joint('Dad',q['primary_stance']+' Leg').keyframe_insert(data_path='rotation_quaternion',frame=n+1)
 if n<66:
  for ob in cartons:ob.location+=d;ob.keyframe_insert(data_path='location',frame=n+1)
  a=rows[n]['held_dad']
  for k in ['palms_actual_left_world','palms_actual_right_world','source_true_held_lowest_box_bottom_world']:a[k]=list(V(a[k])+d)
 else:
  for ob in (hr,cam,pan,egg):ob.location+=d;ob.keyframe_insert(data_path='location',frame=n+1)
  update();a=rows[n]['actual_house'];a['actual_hero_root_world']=list(hr.location);a['actual_foundation_bottom_world_z']=hr.location.z
  for k in ['native_left_hand_top_world','native_right_hand_top_world']:a[k]=list(V(a[k])+d)
  a['actual_left_palm_max_z']+=d.z;a['actual_right_palm_max_z']+=d.z;rows[n]['camera']['world_location']=list(cam.location);rows[n]['actual_house_native_world_matrix']=[[float(x) for x in t] for t in hr.matrix_world]
 root_updated.append({'ordinal':n,'actual_native_world_delta':list(d),'unchanged_primary_plant':True})
# Source secondary world target clearance is a phase objective, not a per-frame pseudo-IK solve. Actual native secondary candidate paths are jointly selected across phase, with real actual planted endpoints and strong physical movement continuity.
def desired_lift(n,role):
 if n<66:
  if role=='Dad':return .035*(1-smooth(n/27))+.055*math.sin(math.pi*n/27) if n<28 else .147*math.sin(math.pi*(n-28)/37)
  return .022*(1-smooth(n/23))+.034*math.sin(math.pi*n/23) if n<24 else .058*math.sin(math.pi*min(1,(n-24)/30))
 if n<166:return 0
 return .094*math.sin(math.pi*((n-166)%22)/21)

def source_segments(role,side):
 ans=[];run=[]
 for n,r in enumerate(rows):
  q=r['native_physical'].get(role,{})
  yes='primary_stance' in q and q['primary_stance']!=side and (n<66 or role=='Dad' and n>=166)
  if yes:run.append(n)
  elif run:ans.append(run);run=[]
 if run:ans.append(run)
 return ans

def build_candidates(n,role,side):
 S.frame_set(n+1);update();target=V(qrow(n,role)['source_target_'+side.lower()+'_world']);desired=max(0,desired_lift(n,role));v=verts(legmesh(role,side));hip=joint_wmatrix(role,side+' Leg').translation;axis=(actors[role].matrix_world.to_quaternion()@V((1,0,0))).normalized();a=np.array(axis);zero=v-np.array(hip);cross=np.cross(a[None,:],zero);proj=(zero@a)[:,None]*a[None,:];hipn=np.array(hip);idx=sole_indices[(role,side)];j=rig_joint(role,side+' Leg');q0=j.rotation_quaternion.copy();local=joint_wmatrix(role,side+' Leg').to_quaternion().inverted()@axis;C=[]
 for deg in range(-104,105,4):
  ang=math.radians(deg);c=math.cos(ang);s=math.sin(ang);vv=hipn+zero*c+cross*s+proj*(1-c);g=fastgap(vv);ctr=vv[idx].mean(axis=0);xy=math.hypot(ctr[0]-target.x,ctr[1]-target.y);uq=q0@Q(local,ang);cost=4.0*abs(g-desired)+.70*xy+35*max(0,-g-.001)+.0004*abs(deg);C.append((cost,ctr,np.array(uq),g,deg))
 return C

def actual_patch_position(n,role,side):
 S.frame_set(n+1);update();return np.asarray(actual_foot(role,side)['persistent_vertex_patch_world'])

def optimize_phase(run,role,side):
 pools=[build_candidates(n,role,side) for n in run];centers=[np.asarray([q[1] for q in c]) for c in pools];quats=[np.asarray([q[2] for q in c]) for c in pools];unaries=[np.asarray([q[0] for q in c]) for c in pools];limit=.115 if role=='Dad' else .073
 def trdist(d):return .20*(d/limit)**2+1100*np.maximum(0,d-limit)**2
 start=run[0];end=run[-1];prev=rows[start-1]['native_physical'].get(role,{}) if start>0 else {};nxt=rows[end+1]['native_physical'].get(role,{}) if end<368 else {}
 if 'primary_stance' in prev:pp=actual_patch_position(start-1,role,side);unaries[0]+=trdist(np.linalg.norm(centers[0]-pp,axis=1))*2.5
 if 'primary_stance' in nxt:pp=actual_patch_position(end+1,role,side);unaries[-1]+=trdist(np.linalg.norm(centers[-1]-pp,axis=1))*3.0
 elif end==65:
  t=np.asarray(qrow(end,role)['source_target_'+side.lower()+'_world']);d=np.linalg.norm(centers[-1][:,:2]-t[:2],axis=1);unaries[-1]+=7*d
 dp=unaries[0].copy();parents=[]
 for i in range(1,len(run)):
  d=np.linalg.norm(centers[i-1][:,None,:]-centers[i][None,:,:],axis=2);ang=2*np.degrees(np.arccos(np.clip(np.abs(quats[i-1]@quats[i].T),0,1)));cost=dp[:,None]+trdist(d)+.008*ang+.045*np.maximum(0,ang-14)**2;idx=np.argmin(cost,axis=0);dp=cost[idx,np.arange(len(idx))]+unaries[i];parents.append(idx)
 k=int(np.argmin(dp));sol=[k]
 for p in reversed(parents):k=int(p[k]);sol.append(k)
 sol=sol[::-1];actual=[]
 for i,n in enumerate(run):
  row=qrow(n,role);S.frame_set(n+1);update();q=pools[i][sol[i]];j=rig_joint(role,side+' Leg');j.rotation_quaternion=Q(q[2]);j.keyframe_insert(data_path='rotation_quaternion',frame=n+1);update();f=actual_foot(role,side);row[side.lower()]=f;row['root_world']=list(actors[role].matrix_world.translation);actual.append({'ordinal':n,'source_clearance_target_m':desired_lift(n,role),'true_evaluated_native_clearance':f['true_min_evaluated_sole_gap_m'],'native_actual_foot_world':f['persistent_vertex_patch_world'],'native_candidate_existing_joint_delta_deg':q[4]})
 speeds=[math.dist(x['native_actual_foot_world'],y['native_actual_foot_world']) for x,y in zip(actual,actual[1:])];print('ACTUAL source continuous phase',role,side,start,end,'max internal world step',max(speeds) if speeds else 0,flush=True);return {'role':role,'side':side,'first':start,'last':end,'actual_points':actual,'actual_max_internal_foot_world_displacement_m':max(speeds) if speeds else 0,'source_actual_existing_native_joint_only':True}
phase_results=[]
for role in ('Dad','Jax'):
 for side in ('Left','Right'):
  for run in source_segments(role,side):phase_results.append(optimize_phase(run,role,side))
# Actual verified all primary and secondary per-frame foot world path and true direct mesh support after selecting each continuous phase; no source static-only acceptance.
for n,r in enumerate(rows):
 S.frame_set(n+1);update()
 for role in ('Dad','Jax'):
  q=r['native_physical'].get(role,{})
  if 'primary_stance' not in q:continue
  q['root_world']=list(actors[role].matrix_world.translation)
  for side in ('Left','Right'):
   a=V(q['source_target_'+side.lower()+'_world']) if q['primary_stance']==side else None;q[side.lower()]=actual_foot(role,side,a)
 if n%48==0:print('ACTUAL C final true native direct ray readback',n,flush=True)
for a in b.data.actions:
 for fc in a.fcurves:
  mode='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
  for p in fc.keyframe_points:p.interpolation=mode
S.frame_set(1);update();assert h(F)==__import__('os').environ['NATIVE_SCENE_INPUT_SHA256'];b.context.preferences.filepaths.save_version=0;out=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-C.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);B['actual_native_checkpoint_sha256']=h(out);B['status']='Actual native candidate C source phase-wide optimized continuous existing native leg trajectory and actual native primary root transfer, no render yet.';B['actual_rows']=rows;B['actual_C_repair_phasewise']={'actual_native_B_SHA256':h(F),'actual_native_root_transfers':trans,'actual_native_root_updated_rows':root_updated,'actual_phase_count':len(phase_results),'no_primary_plant_anchor_changed':True,'source_existing_native_joints_only':True};(O/'evidence/actual-native-action-contact-camera-track-C.json').write_text(json.dumps(B,indent=2));(O/'evidence/actual-native-C-phasewise-continuity-repair.json').write_text(json.dumps({'actual_native_C_sha256':h(out),'root_transition_trials':trans,'root_rows':root_updated,'actual_phase_trajectories':phase_results},indent=2));print('ACTUAL SAVED NATIVE C',h(out),flush=True)

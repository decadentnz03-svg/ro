"""Existing native joint world support solver: actual mesh plantar vertices, persistent stance anchors, true native surface ray, no created rig controls."""
import bpy as b, math, numpy as np, json
from mathutils import Vector as V, Quaternion as Q, Matrix as M

def update():b.context.view_layer.update()
def lerp(a,c,t):return V(a)*(1-t)+V(c)*t
def smooth(t):t=min(1,max(0,t));return t*t*(3-2*t)
def world_root(n,pos=None,yaw=None):
 o=actors[n];pos=V(pos) if pos is not None else o.matrix_world.translation.copy();yaw=float(yaw) if yaw is not None else current_yaw.get(n,0);current_yaw[n]=yaw
 if o.parent:
  inv=o.parent.matrix_world.inverted();o.location=inv@pos;o.rotation_quaternion=o.parent.matrix_world.to_quaternion().inverted()@Q((0,0,1),yaw)
 else:o.location=pos;o.rotation_quaternion=Q((0,0,1),yaw)

def shift_world(n,delta):world_root(n,actors[n].matrix_world.translation+V(delta),current_yaw[n])
def rig_joint(n,part):return actors['Dad'].pose.bones[part] if n=='Dad' else b.data.objects[n+' '+part]
def joint_wmatrix(n,part):
 j=rig_joint(n,part);return actors['Dad'].matrix_world@j.matrix if n=='Dad' else j.matrix_world.copy()
def set_joint(n,part,q):j=rig_joint(n,part);j.rotation_mode='QUATERNION';j.rotation_quaternion=q

def native_euler(n,part,x=0,y=0,z=0):
 q=Q((0,0,1),math.radians(z))@Q((0,1,0),math.radians(y))@Q((1,0,0),math.radians(x))
 if n=='Dad':
  r=actors[n].data.bones[part].matrix_local.to_quaternion();q=r.inverted()@q@r
 set_joint(n,part,q)

def legmesh(n,side):return b.data.objects[side+' Leg | sculpt' if n=='Dad' else n+' | '+side+' Leg']
def handmesh(n,side):return b.data.objects[side+' Hand | sculpt' if n=='Dad' else n+' | '+side+' Arm']

def verts(o):
 dg=b.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();a=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',a);a=a.reshape(-1,3);W=np.array(e.matrix_world,dtype=np.float64);v=a@W[:3,:3].T+W[:3,3];e.to_mesh_clear();return v

def actual_bounds(o):
 v=verts(o);return V(v.min(axis=0)),V(v.max(axis=0))

def patch_center(v,idx):return V(v[idx].mean(axis=0))

def actual_support(x,y):
 # Explicit actual additive source surfaces; read-only ray casts against real native mesh surfaces. No AABB Z contact proxy.
 q=V((float(x),float(y),8));best=None
 for g in support_ground:
  iv=g.matrix_world.inverted();ok,p,normal,_=g.ray_cast(iv@q,(iv.to_3x3()@V((0,0,-1))).normalized())
  if ok:
   w=g.matrix_world@p
   if best is None or w.z>best[0]:best=(float(w.z),g.name)
 if best is None:raise RuntimeError(('outside actual source support',x,y))
 return best

def actual_foot(n,side,anchor=None):
 v=verts(legmesh(n,side));idx=sole_indices[(n,side)];c=patch_center(v,idx);k=np.argpartition(v[:,2],min(len(v)-1,35))[:min(len(v),35)];sel=np.unique(np.concatenate((idx,k)));samples=[]
 for i in sel:
  x,y,z=v[i];floor,obj=actual_support(x,y);samples.append((float(z-floor),int(i),float(z),floor,obj))
 m=min(samples,key=lambda p:p[0]);drift=math.hypot(c.x-anchor.x,c.y-anchor.y) if anchor is not None else None
 return {'persistent_vertex_patch_world':list(c),'persistent_patch_count':len(idx),'true_min_evaluated_sole_gap_m':m[0],'actual_lowest_native_mesh_vertex':m[1],'actual_world_sole_z':m[2],'actual_ray_surface_z':m[3],'actual_ray_surface':m[4],'plant_anchor_world':list(anchor) if anchor is not None else None,'actual_plant_xy_drift_m':drift}

def center_neutral(n,side):return patch_center(verts(legmesh(n,side)),sole_indices[(n,side)])

def aim_center(n,part,current,target,hip):
 v=current-hip;w=V(target)-hip
 if v.length<1e-5 or w.length<1e-5:return
 delta=v.rotation_difference(w);j=rig_joint(n,part);q=joint_wmatrix(n,part).to_quaternion();old=j.rotation_quaternion.copy();set_joint(n,part,old@(q.inverted()@delta@q))

def plan_pair(n,left,right,support,yaw,liftL=0,liftR=0):
 # World ground-target anchors are source camera calibrated and remain fixed throughout actual primary stance.
 anchors={'Left':V(left),'Right':V(right)};lifts={'Left':liftL,'Right':liftR};other='Left' if support=='Right' else 'Right';
 for side in anchors:
  z,_=actual_support(anchors[side].x,anchors[side].y);anchors[side].z=z+lifts[side]
 for side in ('Left','Right'):set_joint(n,side+' Leg',Q())
 world_root(n,(0,0,0),yaw);update();neutral={s:center_neutral(n,s) for s in anchors};m=(neutral['Left']+neutral['Right'])*.5;target=(anchors['Left']+anchors['Right'])*.5;rx,ry=target.x-m.x,target.y-m.y
 world_root(n,(rx,ry,1),yaw);update();c=center_neutral(n,support);hip=joint_wmatrix(n,support+' Leg').translation;length=(c-hip).length;offset=neutral_sole_height[(n,support)];goal=anchors[support]+V((0,0,offset));horiz=(V((goal.x-hip.x,goal.y-hip.y,0))).length
 # Root height follows the primary planted foot leg sphere, not an unstable two-foot inverse body clamp.
 horiz=min(horiz,length*.94);z=goal.z+math.sqrt(max(.0001,length*length-horiz*horiz))-(hip.z-1)
 world_root(n,(rx,ry,z),yaw);update();c=center_neutral(n,support);hip=joint_wmatrix(n,support+' Leg').translation;aim_center(n,support+' Leg',c,goal,hip);update()
 c=center_neutral(n,support);shift_world(n,(goal.x-c.x,goal.y-c.y,0));update();f=actual_foot(n,support,anchors[support]);shift_world(n,(0,0,-f['true_min_evaluated_sole_gap_m']));update()
 # Secondary native leg rotates independently from the already planted root. No root/stance movement to force swing.
 c=center_neutral(n,other);hip=joint_wmatrix(n,other+' Leg').translation;goal2=anchors[other]+V((0,0,neutral_sole_height[(n,other)]));aim_center(n,other+' Leg',c,goal2,hip);update()
 # Secondary native joint correction only: tiny penetration/hover correction for intended landing or minimum swing floor clearance; primary world anchor untouched.
 best=actual_foot(n,other,anchors[other] if lifts[other]<.003 else None)
 if best['true_min_evaluated_sole_gap_m']<-.002:
  j=rig_joint(n,other+' Leg');q0=j.rotation_quaternion.copy();M0=joint_wmatrix(n,other+' Leg').to_quaternion();ax=Q((0,0,1),yaw)@V((1,0,0));localax=M0.inverted()@ax;bestq=q0.copy();besterr=abs(min(0,best['true_min_evaluated_sole_gap_m']))
  for deg in [-1,1,-2,2,-4,4,-7,7,-11,11,-16,16]:
   set_joint(n,other+' Leg',q0@Q(localax,math.radians(deg)));update();p=actual_foot(n,other);err=abs(min(0,p['true_min_evaluated_sole_gap_m']))
   if err<besterr:besterr=err;bestq=rig_joint(n,other+' Leg').rotation_quaternion.copy()
   if err<.001:break
  set_joint(n,other+' Leg',bestq);update()
 return {'actor':n,'root_world':list(actors[n].matrix_world.translation),'primary_stance':support,'left':actual_foot(n,'Left',anchors['Left'] if support=='Left' or liftL<.003 else None),'right':actual_foot(n,'Right',anchors['Right'] if support=='Right' or liftR<.003 else None),'left_phase':'plant' if support=='Left' else ('swing' if liftL>.003 else 'secondary_landing_or_source_transition'),'right_phase':'plant' if support=='Right' else ('swing' if liftR>.003 else 'secondary_landing_or_source_transition'),'source_target_left_world':list(anchors['Left']),'source_target_right_world':list(anchors['Right'])}

def source_move(n,frame):
 a=target_data['Dad_world_target_anchors' if n=='Dad' else 'Jax_world_target_anchors'];left0=V(a['left_initial_visible_swing']);right0=V(a['right_early_plant']);left1=V(a['left_forward_plant']);right1=V(a['right_late_plant']);land=28 if n=='Dad' else 24;last=65 if n=='Dad' else 54
 if frame<land:
  t=frame/max(1,land-1);ll=lerp(left0,left1,smooth(t));hl=(.09 if n=='Dad' else .035)*(1-smooth(t))+(.07 if n=='Dad' else .040)*math.sin(math.pi*t);return plan_pair(n,ll,right0,'Right',0,hl,0)
 t=min(1,(frame-land)/max(1,last-land));rr=lerp(right0,right1,smooth(t));hr=(.205 if n=='Dad' else .075)*math.sin(math.pi*t);return plan_pair(n,left1,rr,'Left',0,0,hr)

def route(f):
 # Source outside visible start, physical continuous carry and unseen interior local-state progression; no invented hidden source foot identity.
 p=np.array([f]);xs=np.interp(p,[166,231,280,332,368,400],[30.5,30.5,30.65,31.03,32.12,33.1])[0];ys=np.interp(p,[166,231,280,368,400],[15.28,18.10,20.35,20.35,20.35])[0];yaw=math.pi-(math.pi/2)*smooth((f-248)/43);return V((xs,ys,0)),yaw

def carry_anchors(f,side):
 p,y=route(f);sg=-1 if side=='Left' else 1;return p+Q((0,0,1),y)@V((sg*.235,0,0))

def setup_carry_feet():
 st={s:carry_anchors(166,s) for s in ('Left','Right')};P=[]
 for p in range(12):
  stp='Right' if p%2==0 else 'Left';swing='Left' if stp=='Right' else 'Right';f0=166+p*22;f1=f0+21;to=carry_anchors(f1+10,swing);P.append({'from':st[swing].copy(),'to':to,'plant':st[stp].copy(),'stance':stp,'swing':swing,'f0':f0,'f1':f1});st[swing]=to
 return P

def carry_gait(f):
 if f<166:
  ll=carry_anchors(166,'Left');rr=carry_anchors(166,'Right');return plan_pair('Dad',ll,rr,'Right',math.pi,0,0)
 q=carry_phases[min(len(carry_phases)-1,(f-166)//22)];t=(f-q['f0'])/21;_,y=route(f);swing=lerp(q['from'],q['to'],smooth(t));lift=.145*math.sin(math.pi*t);l=q['plant'] if q['stance']=='Left' else swing;r=q['plant'] if q['stance']=='Right' else swing;return plan_pair('Dad',l,r,q['stance'],y,lift if q['swing']=='Left' else 0,lift if q['swing']=='Right' else 0)

# Actual physical ray objects from source local native geometry; never delete or move original T1 object.
support_ground=[lawn,path,southcurb,southroad,northpath,northshoulder,b.data.objects['Source asphalt road segment'],b.data.objects['Source pale sidewalk']]
target_data=json.load(open(O/'evidence/source-camera-world-fit-and-targets.json'));current_yaw={};sole_indices={};neutral_sole_height={}
for n in ('Dad','Jax','Mom','Brother','EdgeMover'):
 world_root(n,(30,9,0),0);update()
 for side in ('Left','Right'):
  v=verts(legmesh(n,side));z=float(v[:,2].min());ind=np.where(v[:,2]<=z+.012)[0];assert len(ind)>=2,(n,side,len(ind));sole_indices[(n,side)]=ind;neutral_sole_height[(n,side)]=float(v[ind,2].mean()-z)
carry_phases=setup_carry_feet()
print('NATIVE same evaluated plantar vertex indices and true source ground support prepared',[(n,s,len(q)) for (n,s),q in sole_indices.items()],flush=True)

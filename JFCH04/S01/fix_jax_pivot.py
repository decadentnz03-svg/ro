"""Surgical R4 from exact S1 R3 native: stationary grip + two rooted alternating turns. Native no-render."""
import bpy,sys,hashlib,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from math import pi,sin,cos,sqrt,atan2
p=Path(__file__).resolve().parent;source=Path(bpy.data.filepath)
assert hashlib.sha256(source.read_bytes()).hexdigest()=='72604a800fdd835f3296e0e5665e65e2ea6b45fcfb8c3c3fd21deb951a3910d2'
s=bpy.context.scene; J=bpy.data.objects['Redhead'];hinge=bpy.data.objects['Fridge door semantic hinge'];sc=.9
assert all(abs(v-sc)<1e-6 for v in J.scale)
O=bpy.data.objects;left=O['Redhead Left Leg'];right=O['Redhead Right Leg']
assert tuple(left.location)==(-.5,0,-1) and tuple(right.location)==(.5,0,-1)
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def key(o,path,n):o.keyframe_insert(data_path=path,frame=n)
def mix(a,b,t):return a+(b-a)*t
def Rz(a):return Matrix.Rotation(a,3,'Z')
def Ry(a):return Matrix.Rotation(a,3,'Y')
yaw0=pi-.08; yawm=3*pi/2-.14; yawf=2*pi-.18
# R4 feet physically plant against the kitchen floor (top z=0 exactly) throughout. Left pivot begins on far side.
L0=Vector((1.95,-1.32,0));R0=L0+Rz(yaw0)@Vector((sc,0,0))
R1=L0+Rz(yawm)@Vector((sc,0,0));L1=R1+Rz(yawf)@Vector((-sc,0,0))
plan=[];contacts=[];rows=[]
# Optimize the one arm twist + legal grip point over actual nearby solid prop geometry.
# Arm is a rigid beveled native block; conservative oriented bounds triage; full BVH retest after save.
import numpy as np
from mathutils import Quaternion
arm_mesh=O['Redhead | Left Arm'];armjoint=O['Redhead Left Arm']
sam=[Vector((x,y,z)) for x in [-.94,-.5,-.06] for y in [-.46,0,.46] for z in [-1.44,-.90,-.45,.43]]
sam+= [arm_mesh.matrix_local@v.co for v in arm_mesh.data.vertices]
local_points=np.array([list(v) for v in sam])
def oriented_entry(o):
 M=o.matrix_world; mm=np.array(M)[:3,:3];t=np.array(M.translation);inv=np.linalg.inv(mm)
 bb=np.array(o.bound_box);low=bb.min(axis=0);high=bb.max(axis=0)
 # Actual vertices plus regular samples on the convex bounding surfaces; bevel conservative.
 v=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])
 if len(v)>600:v=v[::max(1,len(v)//400)]
 center=(low+high)/2
 samples=np.array([(x,y,z) for x in (low[0],center[0],high[0]) for y in (low[1],center[1],high[1]) for z in (low[2],center[2],high[2])])
 return (o.name,mm,inv,t,low,high,np.concatenate([v,samples@mm.T+t],axis=0))
def depths(points,lo,hi):
 vv=np.minimum(points-lo,hi-points)
 return max(0.,np.min(vv,axis=1).max(initial=0.))
def optimize_grip(n,door,R,sh):
 # Relative position within the actual bar, not an invented socket; four side planes.
 Hmat=hinge.matrix_world
 entries=[oriented_entry(o) for o in hinge.children if o.type=='MESH']
 # A true near-side approach; include cabinet frame and own body to rule out a grip going through furniture.
 entries += [oriented_entry(O[k]) for k in ('Refrigerator / cabinet L','Refrigerator / cabinet R','Refrigerator / cabinet top','Refrigerator / EMPTY shelf.001','Redhead | Torso','Redhead | Head')]
 sh_np=np.array(sh);q=R.to_quaternion();facepoints=[]
 for y,z in [(-.355,2.66),(-.355,2.76),(-.355,2.90),(-.185,2.76)]:
  facepoints.append((Vector((-1.53,y,z)),Vector((0,1 if y<-.27 else -1,0))))
 for x in [-1.6025,-1.4575]:
  for z in [2.57,2.72,2.87]:
   facepoints.append((Vector((x,-.27,z)),Vector((1 if x<-1.53 else -1,0,0))))
 best=None
 for localH,normal_i in facepoints:
  H=Hmat@localH;v=H-sh;d=v.length/sc
  if d<.5 or d>1.80:continue
  anchors=[]
  if d>=1:
   z=-sqrt(max(0,d*d-1))
   if z>=-1.435:anchors.append((Vector((-1,0,z)),Vector((-1,0,0))))
  for x in (-.87,-.55,-.23):
   for y in (-.5,.5):
    sq=d*d-x*x-y*y
    if sq>=0:
     z=-sqrt(sq)
     if -1.435<=z<=-.12:anchors.append((Vector((x,y,z)),Vector((0,1 if y>0 else -1,0))))
  if d>=1.5:
   x=-sqrt(max(0,d*d-2.25))
   if -.935<=x<=-.065:anchors.append((Vector((x,0,-1.5)),Vector((0,0,-1))))
  inward=(Hmat.to_quaternion()@normal_i).normalized();u=v.normalized()
  for point,normal in anchors:
   base=(q@point.normalized()).rotation_difference(u)@q;c=base@normal
   cp=c-u*c.dot(u);np_=inward-u*inward.dot(u);align=atan2(u.dot(cp.cross(np_)),cp.dot(np_))
   for twist in [0,pi/7,-pi/7,pi/3,-pi/3,pi/2,-pi/2,pi]:
    worldq=Quaternion(u,align+twist)@base;rot=np.array(worldq.to_matrix());world=local_points@(rot.T*sc)+sh_np
    worst=0.;total=0.
    armlo=np.array((-1,-.5,-1.5));armhi=np.array((0,.5,.5))
    for name,mm,inv,t,lo,hi,vv in entries:
     inside=depths((world-t)@inv.T,lo,hi)
     reverse=depths((vv-sh_np)@rot/sc,armlo,armhi)*sc
     depth=max(inside,reverse);worst=max(worst,depth);total+=depth
    reachpose=worldq.rotation_difference(q).angle
    # Favor true distal palm, minimal collisions and little wrist-bar change.
    score=15*worst+total+.018*abs(point.z+1.2)+.004*reachpose+.008*abs(localH.z-2.73)
    if best is None or score<best[0]:best=(score,worldq,H,worst,point)
 if best is None:raise ValueError('No genuine hand contact candidate')
 return best

for n in range(119,150):
 s.frame_set(n);t=(n-119)/30
 # Door opens while both soles held in place; hinge angle calibrated to prevent reaching beyond native arm.
 if n<=129:
  yaw=yaw0;roll=0.;stance='both';P=L0;stleg=left;swleg=None;swa=None;u=0
  door=1.15*smooth((t-.02)/.30)
 elif n<=139:
  u=(n-129)/10;yaw=mix(yaw0,yawm,smooth(u));roll=-.34*sin(pi*u);stance='Left';P=L0;stleg=left;swleg=right;door=1.15
 else:
  u=(n-139)/10;yaw=mix(yawm,yawf,smooth(u));roll=.34*sin(pi*u);stance='Right';P=R1;stleg=right;swleg=left;door=1.15
 R=Rz(yaw)@Ry(roll);hip=P+Vector((0,0,2*sc));J.location=hip-R@(stleg.location*sc);J.rotation_mode='XYZ';J.rotation_euler=R.to_euler()
 # Use actual native hip transforms. Sole center and angular pivot are explicit; swing leg rolls away from stance
 # so its lowest vertex clears floor and its shin does not intersect the planted leg.
 for leg in (left,right):
  if swleg and leg==swleg:
   out=-.115*sin(pi*u) if leg==right else .115*sin(pi*u);W=Rz(yaw)@Ry(out)
  else:W=Rz(yaw)
  leg.rotation_euler=(R.inverted()@W).to_euler()
  key(leg,'rotation_euler',n)
 hinge.rotation_euler[2]=door;key(hinge,'rotation_euler',n)
 arm=O['Redhead Left Arm'];other=O['Redhead Right Arm'];head=O['Redhead Head']
 head.rotation_euler=(.12+.06*sin(pi*t),0,.07)
 other.rotation_euler=(-.54*smooth((t-.60)/.35),0,.035)
 arm.rotation_euler=(-.22-.55*smooth((t-.59)/.23),0,0)
 bpy.context.view_layer.update()
 if n<=124:
  best=optimize_grip(n,door,R,arm.matrix_world.translation);_,worldq,H,worst,point=best
  arm.rotation_euler=(R.to_quaternion().inverted()@worldq).to_euler()
  release_q=arm.rotation_euler.to_quaternion()
  contacts.append({'frame':n,'label':'Jax opening fridge','hand':'Redhead | Left Arm','vertex':None,'target':list(H),'expected_error_BU':0.,'conservative_bounds_depth_candidate':float(worst),'actual_native_contact_local':list(point)})
 elif n<=129:
  # Once released, door continues through the same brief swing. No arm follows it through the slab.
  arm.rotation_euler=release_q.slerp(arm.rotation_euler.to_quaternion(),smooth((n-124)/4)).to_euler()
 key(J,'location',n);key(J,'rotation_euler',n);key(arm,'rotation_euler',n);key(other,'rotation_euler',n);key(head,'rotation_euler',n)
 plan.append({'frame':n,'phase':stance,'expected_sole_world':{'Left':list(L0),'Right':list(R0)} if stance=='both' else {stance:list(P)},'swing':swleg.name.split()[-2] if swleg else None,'swing_u':u,'yaw_rad':yaw,'roll_rad':roll,'actor_rig_scale':sc,'meaning':'Left and right sole centers fixed through hinge opening; alternating stance pivots thereafter. Vertical-axis angular rotation at a fixed stance center is intentional turning; no horizontal roll/sole slide.'})
# R4 actions real frame values, including continuity from n129 and n139 switch frames.
for ob in [J,left,right,arm,other,head,hinge]:
 a=ob.animation_data.action
 for fc in a.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);s['status']='PRIVATE R5 PRELOCK; exact source-localized narrative, user commercial Misc assertion, other rights and QA pending'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'JFCH04_S01_native.blend'),compress=True)
old=json.loads((p/'contact-intents.json').read_text());old['targets']=[c for c in old['targets'] if c['frame']<119]+contacts;(p/'contact-intents.json').write_text(json.dumps(old,indent=2))
(p/'pivot-intents.json').write_text(json.dumps({'stage':'R5 repaired intent; not measurement','foot_transform_locks':'actual measured support-relative sole position to confirm','frames':plan,'plant_centers':{'left0':list(L0),'right0':list(R0),'right1':list(R1),'left1':list(L1)}},indent=2))

"""R13 scene geometry/acting reconstruction from exact approved R12. Data-only, never render."""
import bpy,hashlib,json,math,sys
from pathlib import Path
from mathutils import Vector,Matrix,Euler,Quaternion
from math import pi,sin,cos,sqrt,atan2
import numpy as np
p=Path(__file__).resolve().parent;source=Path(bpy.data.filepath);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert H(source)=='e39ca3183a477181b1404e72c09b359c06a4a7af7caf074f1070b992bff09d09'
s=bpy.context.scene;O=bpy.data.objects;J=O['Redhead'];D=O['DAD | R6'];hinge=O['Fridge door semantic hinge'];sign=O['HELP sign semantic anchor']
left=O['Redhead Left Leg'];right=O['Redhead Right Leg'];arm=O['Redhead Left Arm'];other=O['Redhead Right Arm'];head=O['Redhead Head'];sc=.9
def key(o,path,n):o.keyframe_insert(data_path=path,frame=n)
def smooth(t):t=min(1,max(0,t));return t*t*(3-2*t)
def Rz(a):return Matrix.Rotation(a,3,'Z')
def Ry(a):return Matrix.Rotation(a,3,'Y')
def update():bpy.context.view_layer.update()
def evaluated_min(objects):
 dg=bpy.context.evaluated_depsgraph_get();vals=[]
 for obj in objects:
  e=obj.evaluated_get(dg);me=e.to_mesh();vals.extend((e.matrix_world@v.co).z for v in me.vertices);e.to_mesh_clear()
 return min(vals)
s.frame_set(149);update();finalroot=J.location.copy();finalyaw=J.rotation_euler.z+2*pi
original={}
for n in range(119,150):
 s.frame_set(n);original[n]={o.name:(o.location.copy(),o.rotation_euler.copy())for o in (J,left,right,arm,other,head)}
# Move hinge and shell around same closed cavity; preserve actual handle geometry and mirror only physical local position, never output/frame.
s.frame_set(1);update();handle=O['Fridge grab handle'];oldH=handle.matrix_world.translation.copy();hinge.location.x=2.32
for child in hinge.children:child.location.x=-child.location.x
update();newH=handle.matrix_world.translation.copy();dx=newH.x-oldH.x
assert abs(dx-2.02)<1e-4,(oldH,newH,dx)
ci=json.loads((p/'contact-intents.json').read_text());newcontacts=[]
for c in ci['targets']:
 if c['label']=='fridge handle':c['target'][0]+=dx
 if c['label']!='Jax opening fridge':newcontacts.append(c)
for n in range(1,150):
 s.frame_set(n)
 hinge.rotation_euler.z=-2.8*smooth((n-122)/6) if n>=119 else 0.;key(hinge,'rotation_euler',n)
 if n<=53:
  D.location.x+=dx;key(D,'location',n)
 if 50<=n<=53:
  u=smooth((n-49)/4)
  for side,z in [('Left',-.14),('Right',.13)]:
   b=D.pose.bones[side+' Arm'];b.rotation_quaternion=b.rotation_quaternion.slerp(Euler((-.12,0,z),'XYZ').to_quaternion(),u);key(b,'rotation_quaternion',n)
# Three planted turning phases derived backwards from exact approved final native position. 
y0,y1,y2,yf=4.0,4.2,4.6,finalyaw
R3=finalroot+Rz(yf)@Vector((.5*sc,0,-3*sc));R3.z=0
L2=R3-Rz(y2)@Vector((sc,0,0))
R1=L2+Rz(y1)@Vector((sc,0,0))
phase=[]
for n in range(119,150):
 s.frame_set(n)
 if n<=122:yaw=y0;roll=0;P=R1;stleg=right;swleg=None;u=0
 elif n<=129:
  u=(n-122)/7;yaw=y0+(y1-y0)*smooth(u);roll=.30*sin(pi*u);P=R1;stleg=right;swleg=left
 elif n<=138:
  u=(n-129)/9;yaw=y1+(y2-y1)*smooth(u);roll=-.30*sin(pi*u);P=L2;stleg=left;swleg=right
 else:
  u=(n-138)/11;yaw=y2+(yf-y2)*smooth(u);roll=.30*sin(pi*u);P=R3;stleg=right;swleg=left
 R=Rz(yaw)@Ry(roll);J.location=P+Vector((0,0,2*sc))-R@(stleg.location*sc);J.rotation_euler=R.to_euler()
 for leg in (left,right):
  out=(-.115 if leg==right else .115)*sin(pi*u) if leg==swleg else 0
  leg.rotation_euler=(R.inverted()@Rz(yaw)@Ry(out)).to_euler()
  key(leg,'rotation_euler',n)
 for o in (arm,other,head):
  o.rotation_euler=original[n][o.name][1];key(o,'rotation_euler',n)
 key(J,'location',n);key(J,'rotation_euler',n)
 phase.append({'frame':n,'stance':stleg.name,'sole':list(P),'swing':swleg.name if swleg else None,'yaw':yaw,'roll':roll})
# Source true four-frame closed grip. Reuse previous exact R7 conservative candidate-ranking algorithm with physical new handle.
armmesh=O['Redhead | Left Arm']
sam=[Vector((x,y,z))for x in [-.94,-.5,-.06]for y in [-.46,0,.46]for z in [-1.44,-.9,-.45,.43]]
sam += [armmesh.matrix_local@v.co for v in armmesh.data.vertices];points=np.array([list(v)for v in sam])
def entry(o):
 M=o.matrix_world;mm=np.array(M)[:3,:3];t=np.array(M.translation);inv=np.linalg.inv(mm);bb=np.array(o.bound_box);lo=bb.min(0);hi=bb.max(0);v=np.array([(M@x.co)[:]for x in o.data.vertices]);v=v[::max(1,len(v)//400)] if len(v)>600 else v;c=(lo+hi)/2
 samples=np.array([(x,y,z)for x in (lo[0],c[0],hi[0])for y in (lo[1],c[1],hi[1])for z in (lo[2],c[2],hi[2])])
 return mm,inv,t,lo,hi,np.concatenate([v,samples@mm.T+t],axis=0)
def depths(points,lo,hi):return max(0.,np.min(np.minimum(points-lo,hi-points),axis=1).max(initial=0.))
def optimize(n):
 sh=arm.matrix_world.translation.copy();q=J.matrix_world.to_quaternion();shnp=np.array(sh)
 entries=[entry(o)for o in hinge.children if o.type=='MESH']
 entries += [entry(O[k])for k in ('Refrigerator / cabinet L','Refrigerator / cabinet R','Refrigerator / cabinet top','Refrigerator / EMPTY shelf.001','Redhead | Torso','Redhead | Head')]
 bb=np.array(handle.bound_box);lo=bb.min(0);hi=bb.max(0);ct=(lo+hi)/2
 fpoints=[]
 for axis in [0,1]:
  for side in [0,1]:
   for z in np.linspace(lo[2]+.08,hi[2]-.08,5):
    pt=Vector((ct[0],ct[1],z));pt[axis]=(lo if side==0 else hi)[axis];nor=Vector((0,0,0));nor[axis]=1 if side==0 else -1;fpoints.append((handle.matrix_world@pt,handle.matrix_world.to_quaternion()@nor))
 best=None
 for H,nor in fpoints:
  v=H-sh;d=v.length/sc
  if not .50<d<1.80:continue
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
  u=v.normalized()
  for point,normal in anchors:
   base=(q@point.normalized()).rotation_difference(u)@q;c=base@normal;cp=c-u*c.dot(u);np_=nor-u*nor.dot(u);align=atan2(u.dot(cp.cross(np_)),cp.dot(np_))
   for twist in (0,pi/7,-pi/7,pi/3,-pi/3,pi/2,-pi/2,pi):
    worldq=Quaternion(u,align+twist)@base;rot=np.array(worldq.to_matrix());world=points@(rot.T*sc)+shnp;worst=0.;total=0.
    for mm,inv,t,lo,hi,vv in entries:
     deep=max(depths((world-t)@inv.T,lo,hi),depths((vv-shnp)@rot/sc,np.array((-1,-.5,-1.5)),np.array((0,.5,.5)))*sc);worst=max(worst,deep);total+=deep
    score=15*worst+total+.018*abs(point.z+1.2)+.004*worldq.rotation_difference(q).angle
    if best is None or score<best[0]:best=(score,worldq,H,worst,point)
 if best is None:raise ValueError(('no grip',n,list(sh),list(handle.matrix_world.translation)))
 _,worldq,H,worst,point=best;arm.rotation_euler=(q.inverted()@worldq).to_euler();update();newcontacts.append({'frame':n,'label':'Jax opening fridge','hand':'Redhead | Left Arm','target':list(H),'actual_native_contact_local':list(point),'expected_error_BU':0,'actual_candidate_nearest':(arm.matrix_world@point-H).length,'conservative_bounds_depth_candidate':worst});key(arm,'rotation_euler',n)
 return arm.rotation_euler.to_quaternion()
for n in range(119,123):
 s.frame_set(n);update();release=optimize(n)
for n in range(123,150):
 s.frame_set(n)
 if n<=130:
  target=Euler((-.25,0,-.18),'XYZ').to_quaternion();arm.rotation_euler=release.slerp(target,smooth((n-122)/5)).to_euler()
 else:
  arm.rotation_euler=Euler((-.25,0,-.18),'XYZ').to_quaternion().slerp(original[n][arm.name][1].to_quaternion(),smooth((n-130)/19)).to_euler()
 key(arm,'rotation_euler',n)
# Preserve approved n148 exact Euler and root (same actual final orientation).
s.frame_set(149)
J.location=original[149][J.name][0];J.rotation_euler=original[149][J.name][1];key(J,'location',149);key(J,'rotation_euler',149)
for obj in (left,right,arm,other,head):obj.rotation_euler=original[149][obj.name][1];key(obj,'rotation_euler',149)
# Dad falling backward, source release n95. Maintain original source held sign n84–94 exactly.
for n in range(96,119):
 s.frame_set(n);q=smooth((n-96)/13);D.rotation_euler.x=-1.38*q
 D.location.y=50.24+.65*q
 for side in ('Left','Right'):
  b=D.pose.bones[side+' Arm'];b.rotation_quaternion=Euler((-.2-1.95*q,0,-.18 if side=='Left' else .30),'XYZ').to_quaternion();key(b,'rotation_quaternion',n)
 D.location.z=0;update();D.location.z=-evaluated_min([O[k]for k in ('Left Leg | sculpt','Right Leg | sculpt','Torso | sculpt')])+.18*q
 key(D,'rotation_euler',n);key(D,'location',n)
 sign.location.x-=.98*smooth((n-96)/4);sign.location.z+=1.03*smooth((n-96)/4);key(sign,'location',n)
for name in ('Lounge / TV cabinet','Lounge / TV display','Lounge / TV frame'):O[name].location.x+=.70
# Source first shots: native camera orientation, no mirror or reversal. Aim Dad from actual source sides.
camera_setup=[('Fridge effort',[(0,(9,-5,3.8),(3.8,-.2,2.6),41),(24,(8,-5,3.8),(3.8,-.2,2.6),42)]),('Grip / effort close',[(25,(8,-6.8,6.1),(3.7,-.45,2.6),43),(36,(8,-6.2,5.9),(3.7,-.45,2.6),43)]),('Falls back on kitchen floor',[(37,(7.5,-6.7,5.6),(3.8,-.65,1.9),41),(52,(7,-6.5,5.4),(3.8,-.65,1.9),41)]),('The toothbrush',[(53,(6.4,20,4.3),(1.1,25.7,2.65),42),(83,(6.2,20,4.4),(1.1,25.7,2.65),42)]),('Even the sign',[(84,(-.8,39,4.3),(.75,50.4,3.5),42),(100,(-.8,39,4.3),(.75,50.4,3.2),41),(117,(-.8,38.5,4.4),(.75,50.5,2.6),40)])]
# Previous approved exact final camera remains; source n118–148 original R12 path.
for name,keys in camera_setup:
 c=O[name]
 for n,loc,look,lens in keys:
  c.location=loc;c.rotation_euler=(Vector(look)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;key(c,'location',n+1);key(c,'rotation_euler',n+1);key(c.data,'lens',n+1)
 for ac in (c.animation_data.action,c.data.animation_data.action):
  for fc in ac.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
for obj in (J,left,right,arm,other,head,hinge,D,sign):
 for fc in obj.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
ci['targets']=newcontacts;(p/'contact-intents.json').write_text(json.dumps(ci,indent=2)+'\n');(p/'pivot-intents.json').write_text(json.dumps({'scope':'source R13 recovered planted phase intent, actual independent validation pending','frames':phase},indent=2)+'\n')
(p/'R13-recovery-delta.json').write_text(json.dumps({'base_native':H(source),'source_sha':'a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2','physical_hinge_from':4.08,'physical_hinge_to':2.32,'closed_handle_delta':dx,'source_open_native_frames':[122,128],'source_grip_native':[119,122],'final_approved_pose_retained':True,'camera_keys':camera_setup,'source_clock':'n->2n; PTS512n; never flip/mirror/reverse','status':'recovery candidate only; actual BVH/stock QA pending'},indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.filepaths.file_preview_type='NONE';s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True,relative_remap=False)

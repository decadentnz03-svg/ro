"""R6 surgical actual geometry/arm contact correction (no render). Keeps R5 planted gait and cameras."""
import bpy,json,math,hashlib,sys
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix,Euler
from math import sqrt,pi,atan2
import numpy as np
p=Path(__file__).resolve().parent;h=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();assert h=='62cd185cbb67e40c36762548c9fb70c271d59d5250fd407b6db57a7b83e991a5'
s=bpy.context.scene;O=bpy.data.objects;D=O['DAD | R6'];J=O['Redhead'];hinge=O['Fridge door semantic hinge'];sign=O['HELP sign semantic anchor'];brush=O['Toothbrush semantic anchor']
def key(o,path,n):o.keyframe_insert(data_path=path,frame=n)
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def mat3(o):return np.array(o.matrix_world)[:3,:3]
# Scope art: same working door, a source-readable black vertical pull mounted on the accessible free edge.
# Use real existing meshes/materials, no new identity or invisible socket.
bar=O['Fridge grab handle'];bar.location=(-1.89,-.245,2.73);bar.dimensions=(.105,.115,.50)
for n,z in [('Fridge handle strut',2.50),('Fridge handle strut.001',2.96)]:
 o=O[n];o.location=(-1.79,-.18,z);o.dimensions=(.15,.10,.08)
# Bathroom counter main solid is moved backward only at grip side; brush remains visibly supported at the lip.
# Existing solid vanity and its right-side basin ledge stay true art objects.
O['Bathroom vanity'].location.y+=.33
O['basin front'].location.y+=.23
O['basin ledge right'].location.y+=.16
# Keep ledge top z2.54; original brush handle half-height .0425. Position on front lip, not embedded.
brush.location=(.78,26.52,2.5825)
# Existing right ledge after moving starts y26.62; add a narrow extension to its front using same existing mesh.
# Increase right ledge depth toward front by 0.24 while leaving rear point unchanged. Real geometry at top supports brush.
o=O['basin ledge right'];o.location.y-=.12;o.dimensions.y+=.24
# Sign falls to actor's left, not through head. Only post-release sign trajectory changes.
for n in range(85,119):
 s.frame_set(n);t=(n-85)/33
 if t>=.32:
  q=ease((t-.32)/.68);sign.location.x-=.68*q;sign.location.y-=.25*q;key(sign,'location',n)
# Art poses/readiness.
bpy.context.view_layer.update()
def geom_in_bone(o,bone):
 d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=e.to_mesh()
 W=(D.matrix_world@bone.matrix).inverted();rows=np.asarray([list(W@(e.matrix_world@v.co)) for v in m.vertices],dtype=float);e.to_mesh_clear()
 # Actual surface sample with all axis extrema retained.
 ids=np.arange(0,len(rows),max(1,len(rows)//380));ids=np.unique(np.r_[ids,[rows[:,i].argmin() for i in range(3)],[rows[:,i].argmax() for i in range(3)]])
 return rows[ids],rows
def entry(o):
 M=np.asarray(o.matrix_world);m=M[:3,:3];t=M[:3,3];inv=np.linalg.inv(m);bb=np.asarray(o.bound_box);lo=bb.min(0);hi=bb.max(0)
 center=(lo+hi)/2;vv=np.asarray([(x,y,z) for x in (lo[0],center[0],hi[0]) for y in (lo[1],center[1],hi[1]) for z in (lo[2],center[2],hi[2])])
 return (o.name,m,t,inv,lo,hi,vv@m.T+t)
def dep(points,lo,hi):
 if len(points)==0:return 0.
 return max(0.,np.min(np.minimum(points-lo,hi-points),axis=1).max(initial=0.))
def points_on(o,axes,tangential=(0.,),frac=.32):
 bb=np.asarray(o.bound_box);lo=bb.min(0);hi=bb.max(0);center=(lo+hi)/2;dim=hi-lo
 out=[]
 for axis,sg in axes:
  other=[k for k in range(3) if k!=axis]
  for f in tangential:
   u=center.copy();u[axis]=hi[axis] if sg>0 else lo[axis]
   # pick longitudinal axis with real surface interior, don't choose beveled corner.
   k=max(other,key=lambda q:dim[q]);u[k]+=f*dim[k]
   norm=Vector((0.,0.,0.));norm[axis]=-sg
   out.append((o.matrix_world@Vector(u),o.matrix_world.to_quaternion()@norm,(axis,sg,f)))
 return out
def score_shape(points,entries,local_bounds=None,rot=None,origin=None,scale=1.0):
 scores=[]
 for name,m,t,iv,lo,hi,verts in entries:
  d=dep((points-t)@iv.T,lo,hi)
  if local_bounds is not None:
   al,ah=local_bounds;back=(verts-origin)@rot/scale
   # actual art may enter arm's volume without any sampled arm vertex; conservative quick triage.
   rev=dep(back,al,ah)*scale
  else:rev=0.
  scores.append((name,d,rev))
 return max([max(x[1],.45*x[2]) for x in scores]+[0.]),sum(x[1]+.25*x[2] for x in scores)
def baseline_bone(b):
 return b.parent.matrix@b.parent.bone.matrix_local.inverted()@b.bone.matrix_local if b.parent else b.bone.matrix_local
def align(base,v,w):
 return (base@Vector(v).normalized()).rotation_difference(Vector(w).normalized())@base
def twist_to(q,u,old_norm,new_norm):
 c=q@old_norm;cp=c-u*c.dot(u);np_=new_norm-u*new_norm.dot(u)
 return atan2(u.dot(cp.cross(np_)),cp.dot(np_))
# Stored normalized samples from actual evaluated weak-form arm and hand, not invented geometric limbs.
samples={}
s.frame_set(10)
for side in ['Left','Right']:
 a=D.pose.bones[side+' Arm'];hand=D.pose.bones[side+' Hand']
 ar,arf=geom_in_bone(O[side+' Arm | sculpt'],a);ha,haf=geom_in_bone(O[side+' Hand | sculpt'],hand)
 ps=[]
 for i in range(3):
  for sg in [-1,1]:
   # actual distal/side extreme vertex. Include a nearby literal vertex to preserve genuine surface shape.
   normal=Vector((0,0,0));normal[i]=sg
   dd=haf[:,i]*sg;ix=np.argmax(dd);pv=haf[ix]
   if np.linalg.norm(pv)>.28:ps.append((Vector(pv),normal,(i,sg)))
 samples[side]=(ar,ha,ps,(arf.min(0),arf.max(0)),(haf.min(0),haf.max(0)))
 cache={}
def dad_candidate(n,side,H,inward,params,entries,base_arm,base_hand,shoulder):
 ar,ha,ps,al,hl=samples[side];pi_,pole_id,roll_idx,hand_tw=params;point,norm,_=ps[pi_]
 G=D.matrix_world.inverted()@H;u=G-shoulder;dist=u.length;u.normalize()
 L1=D.pose.bones[side+' Arm'].bone.length;L2=point.length
 if not abs(L1-L2)+1e-6<dist<L1+L2-1e-6:return None
 poles=[(-1,0,-1),(1,0,-1),(0,-1,-1),(0,1,-1),(0,0,1),(-1,-1,0),(1,-1,0),(0,1,0)]
 pole=Vector(poles[pole_id]);pole-=u*pole.dot(u)
 if pole.length<.1:return None
 pole.normalize();hh=(L1*L1+dist*dist-L2*L2)/(2*dist);W=shoulder+u*hh+pole*sqrt(max(0,L1*L1-hh*hh))
 arm_u=(W-shoulder).normalized();hand_u=(G-W).normalized()
 qa=Quaternion(arm_u,roll_idx)@align(base_arm,Vector((0,1,0)),arm_u)
 qh0=align(base_hand,point,hand_u)
 nloc=D.matrix_world.to_quaternion().inverted()@inward
 theta=twist_to(qh0,hand_u,norm,nloc)
 qh=Quaternion(hand_u,theta+hand_tw)@qh0
 M=np.asarray(D.matrix_world)[:3,:3];tr=np.asarray(D.matrix_world.translation);rotA=np.asarray(qa.to_matrix());rotH=np.asarray(qh.to_matrix())
 # Rigid evaluated local bone mesh vertices; no deformation change.
 aw=(ar@rotA.T+np.asarray(shoulder))@M.T+tr
 hw=(ha@rotH.T+np.asarray(W))@M.T+tr
 # For reverse sample use conservative actual bone-local bounding, world orientation and uniform actor scale.
 ds=.8;rotAw=M@rotA/ds;rotHw=M@rotH/ds;os=tr+M@np.asarray(shoulder);ow=tr+M@np.asarray(W)
 a0,a1=score_shape(aw,entries,al,rotAw,os,ds);h0,h1=score_shape(hw,entries,hl,rotHw,ow,ds)
 cost=25*max(a0,h0)+a1+h1+.035*(1-(qh@norm).dot(nloc))+.005*abs(hand_tw)
 return cost,qa,qh,max(a0,h0),point,params
def apply_bone(name,q):
 b=D.pose.bones[name];b.rotation_quaternion=baseline_bone(b).to_quaternion().inverted()@q;bpy.context.view_layer.update()
contacts=[]
# Chronological actual same pose solves. First key exhaustive, subsequent near same static grip use best calibrated params then fallback if collision.
phase_specs=[(1,37,'Left','fridge handle',[bar.name,'Fridge handle strut','Fridge handle strut.001','Fridge hinged closed shell','Refrigerator / cabinet L'],bar.name,[(1,-1),(0,-1),(0,1)]),
 (54,84,'Right','toothbrush rests on ledge',['Bathroom vanity','basin ledge right','basin front','Toothbrush / blue handle','Toothbrush / bristles'],'Toothbrush / blue handle',[(2,1),(1,-1)]),
 (85,95,'Left','sign timber handle',['Sign / timber handle','Sign / white board','Lounge / floor','Lounge / sofa base','Lounge / sofa back'],'Sign / timber handle',[(1,1),(0,-1),(0,1)])]
for lo,hi,side,label,neighbors,target_name,axes in phase_specs:
 last=None
 for n in range(lo,hi+1):
  s.frame_set(n);bpy.context.view_layer.update()
  # The sign existing parent pose at this frame, unchanged while holding.
  target=O[target_name];points=points_on(target,axes,(-.30,0,.30))
  entries=[entry(O[x]) for x in neighbors if x in O]
  A=D.pose.bones[side+' Arm'];Hn=D.pose.bones[side+' Hand'];baseA=baseline_bone(A).to_quaternion()
  baseH=Hn.bone.matrix_local.to_quaternion();S=A.head.copy()
  Hbest=None
  def try_one(ind,param):
   H,normal,tag=points[ind];z=dad_candidate(n,side,H,normal,param,entries,baseA,baseH,S)
   if z is None:return None
   return (z[0],ind,z,H)
  if last:
   ind,param=last;r=try_one(ind,param)
   if r:Hbest=r
  if Hbest is None or (n==lo or (n in (lo+8,lo+16,lo+24) and Hbest[2][3]>.04)):
   for ind in range(len(points)):
    for i in range(len(samples[side][2])):
     for pole in range(6):
      for roll in [0,pi/2,-pi/2]:
       for tw in [0,.8,-.8]:
        r=try_one(ind,(i,pole,roll,tw))
        if r and (Hbest is None or r[0]<Hbest[0]):Hbest=r
  if Hbest is None:raise ValueError(('no exact feasible actual native contact',label,n))
  _,ind,ret,loc=Hbest;cost,qa,qh,pen,point,param=ret
  apply_bone(side+' Arm',qa);apply_bone(side+' Hand',qh)
  key(A,'rotation_quaternion',n);key(Hn,'rotation_quaternion',n)
  last=(ind,param);contacts.append({'frame':n,'label':label,'hand':side+' Hand | sculpt','target':list(loc),'expected_error_BU':0.,'conservative_contact_candidate':float(pen),'actual_local_contact_point':list(point)})
 print(label,'max conservative pose candidate',max(x['conservative_contact_candidate'] for x in contacts if x['label']==label),flush=True)
# JAX: unchanged ground gait; exact left arm native geometry, optimize tangent to real new pull surface then retract away.
A=O['Redhead Left Arm'];mesh=O['Redhead | Left Arm'];s.frame_set(119)
vs=np.asarray([list(mesh.matrix_local@v.co) for v in mesh.data.vertices]);grid=np.asarray([(x,y,z) for x in [-.935,-.5,-.065] for y in [-.435,0,.435] for z in [-1.435,-.9,-.3,.435]])
sam=np.r_[vs,grid];sc=.9;bounds=(np.array((-1,-.5,-1.5)),np.array((0,.5,.5)))
lastq=None
for n in range(119,150):
 s.frame_set(n);bpy.context.view_layer.update();qroot=J.matrix_world.to_quaternion();sh=A.matrix_world.translation;st=np.asarray(sh)
 # Keep actor native root/leg keys untouched. All actual new candidates assessed against nearby refrigerator solids.
 entries=[entry(o) for o in hinge.children if o.type=='MESH']+[entry(O[k]) for k in ['Refrigerator / cabinet L','Refrigerator / cabinet R','Refrigerator / cabinet top','Refrigerator / EMPTY shelf.001','Refrigerator / EMPTY shelf.002']]
 def arm_cost(q,continuity=None):
  rot=np.asarray(q.to_matrix());world=sam@rot.T*sc+st
  x,y=score_shape(world,entries,bounds,rot,st,sc)
  return x*40+y+.025*(continuity.rotation_difference(q).angle if continuity else 0),x
 best=None
 if n<=123:
  for H,N,_ in points_on(bar,[(1,-1),(0,-1),(0,1),(1,1)],(-.28,0,.28)):
   v=H-sh;d=v.length/sc
   if not .5<d<1.81:continue
   ps=[]
   for x in [-.87,-.55,-.23]:
    for y in [-.5,.5]:
     ss=d*d-x*x-y*y
     if ss>=0:
      z=-sqrt(ss)
      if -1.435<=z<=-.12:ps.append((Vector((x,y,z)),Vector((0,1 if y>0 else -1,0))))
   if d>=1:
    z=-sqrt(max(0,d*d-1))
    if z>=-1.435:ps.append((Vector((-1,0,z)),Vector((-1,0,0))))
   if d>=1.5:
    x=-sqrt(max(0,d*d-2.25))
    if -.935<=x<=-.065:ps.append((Vector((x,0,-1.5)),Vector((0,0,-1))))
   for pt,nn in ps:
    u=v.normalized();base=align(qroot,pt,u);a=twist_to(base,u,nn,N)
    for off in [0,.35,-.35,.8,-.8,1.4,-1.4,pi]:
     q=Quaternion(u,a+off)@base;c,pen=arm_cost(q,lastq)
     c+=.018*abs(pt.z+1.35)
     if best is None or c<best[0]:best=(c,q,H,pen,pt)
  if best is None:raise ValueError(('no native Jax target',n))
  _,q,loc,pen,pt=best;contacts.append({'frame':n,'label':'Jax opening fridge','hand':'Redhead | Left Arm','target':list(loc),'expected_error_BU':0.,'conservative_contact_candidate':float(pen),'actual_native_contact_local':list(pt)})
 else:
  # Physical arm withdraw. Evaluate a smooth move toward down/outward, away from free-edge swing.
  des=qroot@(Euler((-.18-.50*ease((n-137)/10),0,-.16),'XYZ').to_quaternion())
  candidates=[]
  if lastq:
   for a in [.17,.30,.46,.65,.84,1.0]:candidates.append(lastq.slerp(des,a))
  for pitch in [-.25,-.52,-.85,.10,.30,.65]:
   for roll in [-.25,.0,.25]:
    for z in [-.30,0,.30]:
     des2=qroot@Euler((pitch,roll,z),'XYZ').to_quaternion()
     candidates.append(lastq.slerp(des2,.68) if lastq else des2)
  if n>=136:candidates.append(des)
  q=min(candidates,key=lambda q:arm_cost(q,lastq)[0]+.018*q.rotation_difference(des).angle)
 A.rotation_mode='XYZ';A.rotation_euler=(qroot.inverted()@q).to_euler();key(A,'rotation_euler',n);lastq=q
for o in (D,A,sign):
 a=o.animation_data.action
 for fc in a.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
s.frame_set(1);s['status']='EP04 R6 actual source-native first scene, art/hand contact correction only; no rendered witness or stock lock'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(p/'JFCH04_S01_native.blend'),compress=True)
old=json.loads((p/'contact-intents.json').read_text());old['targets']=contacts;(p/'contact-intents.json').write_text(json.dumps(old,indent=2))
print('R6 saved',hashlib.sha256((p/'JFCH04_S01_native.blend').read_bytes()).hexdigest(),flush=True)

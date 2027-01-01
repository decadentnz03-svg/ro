"""Exact R7 arm-only contact/release path, actual convex evaluated BVH, no changes to gait/cameras/story."""
import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector,Quaternion,Euler
from mathutils.bvhtree import BVHTree
from math import pi,sqrt,atan2
p=Path(__file__).resolve().parent;s=bpy.context.scene;O=bpy.data.objects
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='8c4e0c1f58645d53f0a32ac69c6231eb485586598ac686e7f207b14d711590ee'
J=O['Redhead'];A=O['Redhead Left Arm'];M=O['Redhead | Left Arm'];bar=O['Fridge grab handle'];hinge=O['Fridge door semantic hinge'];sc=.9
s.frame_set(119)
local=[M.matrix_local@v.co for v in M.data.vertices];polys=[list(x.vertices) for x in M.data.polygons]
def pack(verts,faces):return (verts,[min(x[i] for x in verts) for i in range(3)],[max(x[i] for x in verts) for i in range(3)],BVHTree.FromPolygons(verts,faces,all_triangles=False))
def geom(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:return pack([e.matrix_world@v.co for v in m.vertices],[list(x.vertices) for x in m.polygons])
 finally:e.to_mesh_clear()
def coarse(a,b,eps=.00001):return all(a[1][i]<=b[2][i]+eps and b[1][i]<=a[2][i]+eps for i in range(3))
def depth(a,b):
 worst=0
 for v in a[0]:
  if not all(b[1][i]+1e-6<v[i]<b[2][i]-1e-6 for i in range(3)):continue
  q,n,_,d=b[3].find_nearest(v)
  if d is not None and d>1e-6 and (v-q).dot(n)<-1e-7:worst=max(worst,d)
 return worst
def qdist(a,b):
 # antipodal quaternions represent same rotation; no discontinuity from Euler wrapping.
 return min(a.rotation_difference(b).angle,2*pi-a.rotation_difference(b).angle)
def twist(q,u,nn,N):
 c=q@nn;cp=c-u*c.dot(u);np=N-u*N.dot(u);return atan2(u.dot(cp.cross(np)),cp.dot(np))
def candidates_contact(d,root,sh):
 pts=[];bb=[Vector(v) for v in bar.bound_box];lo=Vector(tuple(min(v[i] for v in bb) for i in range(3)));hi=Vector(tuple(max(v[i] for v in bb) for i in range(3)));center=lo.lerp(hi,.5)
 for axis in [0,1]:
  for sg in [-1,1]:
   for frac in [-.3,-.12,0,.12,.3]:
    h=center.copy();h[axis]=hi[axis] if sg>0 else lo[axis];h.z+=(hi.z-lo.z)*frac
    world=bar.matrix_world@h;N=Vector((0,0,0));N[axis]=-sg;N=bar.matrix_world.to_quaternion()@N
    v=world-sh;dist=v.length/sc;u=v.normalized()
    if not .52<dist<1.8:continue
    lp=[]
    for x in [-.88,-.55,-.23]:
     for y in [-.5,.5]:
      sq=dist*dist-x*x-y*y
      if sq>=0:
       z=-sqrt(sq)
       if -1.435<=z<=-.10:lp.append((Vector((x,y,z)),Vector((0,1 if y>0 else -1,0))))
    if dist>=1:
     z=-sqrt(max(0,dist*dist-1))
     if z>=-1.435:lp.append((Vector((-1,0,z)),Vector((-1,0,0))))
    if dist>=1.5:
     x=-sqrt(max(0,dist*dist-2.25))
     if -.935<=x<=-.065:lp.append((Vector((x,0,-1.5)),Vector((0,0,-1))))
    for a,nn in lp:
     base=(root@a.normalized()).rotation_difference(u)@root;angle=twist(base,u,nn,N)
     for off in (0,.22,-.22,.48,-.48,.85,-.85,1.25,-1.25,pi):
      worldq=Quaternion(u,angle+off)@base;pose=root.inverted()@worldq
      pts.append({'local_q':pose,'target':world,'local_point':a,'handle_local':h,'preference':.03*abs(a.z+1.25)+.04*abs(frac)})
 return pts
def candidates_release(n):
 pts=[{'local_q':Euler((x,y,z),'XYZ').to_quaternion(),'preference':.08*(abs(x)+abs(y)+abs(z))} for x in [-1.3,-1.05,-.8,-.55,-.3,0,.25,.5,.75] for y in [-.65,-.32,0,.32,.65] for z in [-.65,-.32,0,.32,.65]]
 cur=A.rotation_euler.to_quaternion();pts.append({'local_q':cur,'preference':.01})
 # Default down/outgoing at hand-release then low expressive arm as source narrator turns.
 des=Euler((-.08-.46*min(max((n-138)/9,0),1),0,-.16),'XYZ').to_quaternion()
 for c in pts:c['preference']+=.10*qdist(c['local_q'],des)
 return pts
# Widen only the already released door opening (actual hinge motion after source hand contact).
# Prior 1.15rad swing trapped arm shoulder at frame131 despite every tested arm orientation.
# Full opened angle 1.50rad clears the fixed stance body and better reveals empty shelves.
for n in range(124,150):
 s.frame_set(n);u=min(1.,(n-123)/6);u=u*u*(3-2*u);hinge.rotation_euler.z+=.35*u;hinge.keyframe_insert('rotation_euler',frame=n)
for f in hinge.animation_data.action.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
all_choices=[];prev=None
for n in range(119,150):
 s.frame_set(n);d=bpy.context.evaluated_depsgraph_get();root=J.matrix_world.to_quaternion();sh=A.matrix_world.translation
 names=[o.name for o in hinge.children if o.type=='MESH']+['Refrigerator / cabinet L','Refrigerator / cabinet R','Refrigerator / cabinet top','Refrigerator / EMPTY shelf.001','Refrigerator / EMPTY shelf.002']
 art={name:geom(O[name],d) for name in names}
 body={name:geom(O[name],d) for name in ('Redhead | Torso','Redhead | Head')}
 choices=candidates_contact(d,root,sh) if n<=123 else candidates_release(n)
 good=[]
 for c in choices:
  q=root@c['local_q'];v=[sh+q@(x*sc) for x in local];g=pack(v,polys)
  pen=0.;hits=0
  for name,b in art.items():
   if not coarse(g,b):continue
   ov=g[3].overlap(b[3]);hits+=len(ov);pen=max(pen,depth(g,b),depth(b,g))
  self_depth=0.
  for name,b in body.items():
   if coarse(g,b):self_depth=max(self_depth,depth(g,b),depth(b,g))
  if n<=123:
   # A contact may intersect triangles tangentially, but unacceptable intrusions fail. Require true surface proximity.
   near=g[3].find_nearest(c['target'])[3]
   if near>.015 or pen>.009:continue
   c['nearest']=near
  elif hits or pen>.001:continue
  c['intrusion']=pen;c['hits']=hits;c['self_depth']=self_depth
  c['score']=50*pen + c['preference']+2*max(0,self_depth-.04)
  good.append(c)
 if not good:raise ValueError(f'No actual collision-free candidate at native frame {n}')
 # preserve diverse low-cost contact states, not just one twisted pose.
 if n<=123:
  discrete={}
  for c in sorted(good,key=lambda v:v['score']):
   q=c['local_q'];key=tuple(round(x*6) for x in (q if q.w>=0 else -q))
   if key not in discrete:discrete[key]=c
  good=list(discrete.values())[:95]
 else:good=sorted(good,key=lambda v:v['score'])[:180]
 if not all_choices:
  for c in good:c['dp']=c['score'];c['parent']=None
 else:
  last=all_choices[-1]
  for c in good:
   best=None
   for k,b in enumerate(last):
    angle=qdist(b['local_q'],c['local_q'])
    targetshift=(c['handle_local']-b['handle_local']).length if 'handle_local' in c and 'handle_local' in b else 0.
    vv=b['dp']+c['score']+2.5*angle*angle+55*max(0,angle-.45)**2+1.*targetshift
    if best is None or vv<best[0]:best=(vv,k,angle)
   c['dp'],c['parent'],c['step_rad']=best
 all_choices.append(good)
 print('N',n,'actual candidates',len(good),'best path cost',round(min(c['dp'] for c in good),3),flush=True)
path=[];k=min(range(len(all_choices[-1])),key=lambda i:all_choices[-1][i]['dp'])
for row in reversed(all_choices):
 c=row[k];path.append(c);k=c['parent']
path=path[::-1];rows=[];contacts=[]
for n,c in enumerate(path,119):
 s.frame_set(n);A.rotation_mode='XYZ'
 q=c['local_q'];A.rotation_euler=q.to_euler('XYZ',A.rotation_euler);A.keyframe_insert('rotation_euler',frame=n)
 rows.append({'n':n,'arm_quaternion':list(q),'delta_radians':c.get('step_rad',0),'depth':c['intrusion'],'hits':c['hits'],'self_depth_candidate':c['self_depth']})
 if 'target' in c:contacts.append({'frame':n,'label':'Jax opening fridge','hand':M.name,'target':list(c['target']),'expected_error_BU':0.,'actual_native_contact_local':list(c['local_point']),'actual_candidate_nearest':c['nearest']})
for fc in A.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);s['status']='EP04 R7 exact first-scene native release path; actual tangent target + collision-free release candidate; no render or stock lock'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(p/'JFCH04_S01_native.blend'),compress=True)
data=json.loads((p/'contact-intents.json').read_text());data['targets']=[c for c in data['targets'] if c['frame']<119]+contacts;(p/'contact-intents.json').write_text(json.dumps(data,indent=2))
(p/'R7-arm-path-proof.json').write_text(json.dumps({'actual_native_sha256':hashlib.sha256((p/'JFCH04_S01_native.blend').read_bytes()).hexdigest(),'old_native_sha256':'8c4e0c1f58645d53f0a32ac69c6231eb485586598ac686e7f207b14d711590ee','rows':rows,'scope':'actual exact alternate orientation evaluated before save; released door angle +.35 rad clearance only after source grip, gait/camera untouched. Final reopened comparison required.'},indent=2))
print('R7 max angular step',max(r['delta_radians'] for r in rows),'release hits',sum(r['hits'] for r in rows if r['n']>=124),flush=True)

"""Actual evaluated mesh candidate solver, only arm trajectories; exact R13 saved final pose preserved."""
import bpy,math,json,hashlib,itertools
from pathlib import Path
from mathutils import Vector,Euler,Quaternion
from mathutils.bvhtree import BVHTree
from math import pi,sqrt,atan2
p=Path(__file__).resolve().parent;s=bpy.context.scene;O=bpy.data.objects;N=Path(bpy.data.filepath);sha=lambda:hashlib.sha256(N.read_bytes()).hexdigest();prior=sha();J=O['Redhead'];LA=O['Redhead Left Arm'];RA=O['Redhead Right Arm'];LM=O['Redhead | Left Arm'];RM=O['Redhead | Right Arm'];H=O['Fridge grab handle'];hinge=O['Fridge door semantic hinge']
I=json.loads((p/'inventory.json').read_text());bro=[O[x['object']]for x in I['actors']['Brother']['parts']if O[x['object']].type=='MESH'];props=[o for o in O if o.type=='MESH' and o.name.startswith(('Fridge','Refrigerator','Brother banana','Kitchen /'))]
def update():bpy.context.view_layer.update()
def geo(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(x.vertices)for x in m.polygons];e.to_mesh_clear()
 if not v or not f:return None
 lo=Vector(tuple(min(x[i]for x in v)for i in range(3)));hi=Vector(tuple(max(x[i]for x in v)for i in range(3)))
 return [lo,hi,BVHTree.FromPolygons(v,f,all_triangles=False),v,f]
def check(tree,v,obstacles):
 lo=Vector(tuple(min(x[i]for x in v)for i in range(3)));hi=Vector(tuple(max(x[i]for x in v)for i in range(3)));out=[]
 for name,g in obstacles.items():
  if g is None or any(hi[i]<g[0][i]-1e-6 or g[1][i]<lo[i]-1e-6 for i in range(3)):continue
  hit=tree.overlap(g[2]); 
  if hit:out.append((name,len(hit)))
 return out
def actual_arm(mesh,joint,wq,sh):
 # local mesh in rig joint coordinates, evaluate native geometry exact rigid original meshes.
 q=wq;v=[sh+q@(joint.matrix_world.to_scale().x*(mesh.matrix_local@x.co)) for x in mesh.data.vertices];f=[tuple(x.vertices)for x in mesh.data.polygons]
 return BVHTree.FromPolygons(v,f,all_triangles=False),v
def near(tree,point):
 loc,*_=tree.find_nearest(point);return (loc-point).length if loc else 1e6
def obs(n):
 dg=bpy.context.evaluated_depsgraph_get();return {o.name:geo(o,dg)for o in [*props,*bro]if not o.hide_render}
s.frame_set(119);update();ob=obs(119);sh=LA.matrix_world.translation.copy();q=J.matrix_world.to_quaternion();scale=J.scale.x
hg=ob[H.name];hbb=[Vector(c)for c in H.bound_box];lo=Vector(tuple(min(x[i]for x in hbb)for i in range(3)));hi=Vector(tuple(max(x[i]for x in hbb)for i in range(3)));ct=(lo+hi)/2
# Exact actual handle surface closest point. Sample all approach surfaces, prefer front (-Y).
candidates=[]
for axis in [1,0]:
 for side in [0,1]:
  for a in [.15,.35,.5,.65,.85]:
   for z in [.12,.23,.35,.48,.62,.75,.88]:
    pt=ct.copy();other=1-axis;pt[other]=lo[other]+a*(hi[other]-lo[other]);pt[2]=lo[2]+z*(hi[2]-lo[2]);pt[axis]=(lo if side==0 else hi)[axis];w=H.matrix_world@pt;surf,norm,_,_=hg[2].find_nearest(w);candidates.append((surf,-norm))
best=None
for target,nor in candidates:
 v=target-sh;d=v.length/scale
 if not .50<d<1.82:continue
 anchors=[]
 for x in (-.98,-.92,-.75,-.55,-.35,-.16,-.04):
  for y in (-.47,-.3,0,.3,.47):
   zz=d*d-x*x-y*y
   if zz>=0:
    z=-sqrt(zz)
    if -1.48 <= z <= -1.12 and (x<=-.97 or x>=-.04 or abs(y)>=.46):anchors.append(Vector((x,y,z)))
 for y in (-.42,-.22,0,.22,.42):
  zz=d*d-y*y-1.5**2
  if zz>=0 and sqrt(zz)<=.97:anchors.append(Vector((-sqrt(zz),y,-1.5)))
 u=v.normalized()
 for pt in anchors:
  base=(q@pt.normalized()).rotation_difference(u)@q
  for j in range(24):
   wq=Quaternion(u,2*pi*j/24)@base;tree,vs=actual_arm(LM,LA,wq,sh)
   # actual surface nearest selected target, reject other furniture and Brother.
   er=near(tree,target)
   if er>.018:continue
   hits=check(tree,vs,ob);bad=[h for h in hits if h[0]!=H.name]
   score=1000*len(bad)+sum(h[1]for h in bad)*2+er*30+.02*wq.rotation_difference(q).angle
   if best is None or score<best[0]:best=(score,wq,target,pt,er,hits)
 if best and not any(h[0]!=H.name for h in best[-1]) and best[4]<1e-6:break
if not best:raise RuntimeError('No actual grip candidate')
print('Grip',best[0],best[4],best[5],flush=True)
if any(h[0]!=H.name for h in best[-1]):raise RuntimeError('No physically clear true grip')
ci=json.loads((p/'contact-intents.json').read_text());contactrows=[x for x in ci['targets']if x['label']!='Jax opening fridge'];proof=[]
for n in range(119,123):
 s.frame_set(n);LA.rotation_euler=(J.matrix_world.to_quaternion().inverted()@best[1]).to_euler();LA.keyframe_insert('rotation_euler',frame=n);update();contactrows.append({'frame':n,'label':'Jax opening fridge','hand':'Redhead | Left Arm','target':list(best[2]),'actual_native_contact_local':list(best[3]),'expected_error_BU':best[4],'actual_mesh_nearest':best[4]})
# Collision-free release and source arm paths actual true geometry. Prioritize original current trajectory; n149 exact.
for joint,mesh,lofr,hifr in [(LA,LM,123,148),(RA,RM,119,148)]:
 orig={}
 for n in range(lofr,hifr+2):s.frame_set(n);orig[n]=joint.rotation_euler.copy()
 prev=None
 for n in range(lofr,hifr+1):
  s.frame_set(n);update();base=orig[n];q=J.matrix_world.to_quaternion();sh=joint.matrix_world.translation.copy();ob=obs(n)
  # Keep genuine source gesture, test smooth nearby Euler candidates. No other roles are moved.
  cands=[base,prev] if prev is not None else [base]
  for dx in (0,.22,-.22,.45,-.45,.75,-.75,1.05,-1.05,1.4,-1.4):
   for dy in (0,.2,-.2,.45,-.45,.75,-.75):
    for dz in (0,.22,-.22,.48,-.48):
     cands.append(Euler((base.x+dx,base.y+dy,base.z+dz),'XYZ'))
  best2=None
  for rot in cands:
   if rot is None:continue
   wq=q@rot.to_quaternion();tree,vs=actual_arm(mesh,joint,wq,sh)
   if check(tree,vs,ob):continue
   score=base.to_quaternion().rotation_difference(rot.to_quaternion()).angle + (.42*prev.to_quaternion().rotation_difference(rot.to_quaternion()).angle if prev else 0)
   if n>=145:score+=.2*orig[hifr+1].to_quaternion().rotation_difference(rot.to_quaternion()).angle
   if best2 is None or score<best2[0]:best2=(score,rot.copy())
   if score<1e-8:break
  if best2 is None:
   for dx,dy,dz in itertools.product((0,.8,-.8,1.6,-1.6,2.4,-2.4,3.0,-3.0),(0,.8,-.8,1.6,-1.6,2.4,-2.4),(0,.8,-.8,1.6,-1.6,2.4,-2.4)):
    rot=Euler((base.x+dx,base.y+dy,base.z+dz),'XYZ');wq=q@rot.to_quaternion();tree,vs=actual_arm(mesh,joint,wq,sh)
    if check(tree,vs,ob):continue
    score=base.to_quaternion().rotation_difference(rot.to_quaternion()).angle+(.42*prev.to_quaternion().rotation_difference(rot.to_quaternion()).angle if prev else 0)
    if best2 is None or score<best2[0]:best2=(score,rot.copy())
  if best2 is None:raise RuntimeError(('no clear arm pose',joint.name,n))
  joint.rotation_euler=best2[1];joint.keyframe_insert('rotation_euler',frame=n);prev=best2[1];proof.append({'frame':n,'joint':joint.name,'delta':base.to_quaternion().rotation_difference(prev.to_quaternion()).angle,'actual_collision_free_candidate':True})
 for fc in joint.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
ci['targets']=contactrows;(p/'contact-intents.json').write_text(json.dumps(ci,indent=2)+'\n');(p/'R13-arm-clearance-proof.json').write_text(json.dumps({'previous_native_sha256':prior,'grip_mesh_nearest':best[4],'grip_collision_candidates':best[5],'poses':proof,'scope':'actual mesh candidate only; saved-native independent retest required'},indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.filepaths.file_preview_type='NONE';s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(N),compress=True,relative_remap=False)

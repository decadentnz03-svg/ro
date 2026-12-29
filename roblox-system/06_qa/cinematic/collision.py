"""Actual evaluated Blender camera clearance and volume occupancy.

A bounding box is broad phase only; a camera in a hollow/open room is legal.
Use world-space nearest mesh surface (sphere clearance), welded watertight
component winding/parity, and a conservative near-closed backface enclosure
fallback. A context camera also needs an unobstructed near frustum: an open
facade covering almost the entire picture at <2.5 studs is a framing blocker
even if it is not a mathematical solid. Inserts may opt out of this last
framing test only; they never opt out of physical occupancy/clearance.
"""
from __future__ import annotations
from collections import defaultdict,Counter
import itertools,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from policy import COLLISION_METHOD
METHOD=COLLISION_METHOD
CLEARANCE_STUDS=1.2
CONTEXT_DEPTH_STUDS=2.5
CONTEXT_GRID=5
CONTEXT_BLOCK_FRACTION=.88
# Near-closed fallback intentionally requires overwhelming outward-facing hits.
# Open walls/doorways/room shells are not treated as solids merely because of AABB.
DIRECTIONS=[Vector(c).normalized() for c in itertools.product((-1,0,1),repeat=3) if c!=(0,0,0)]
PARITY_DIRS=[Vector(x).normalized() for x in [(1,.317,.713),(-.473,1,.293),(.231,-.611,1),(-1,.532,-.219),(.337,1,-.821)]]

def _visible(o):
 if getattr(o,'hide_render',False):return False
 if o.users_collection and all(c.hide_render for c in o.users_collection):return False
 p=o.parent
 while p is not None:
  if p.hide_render:return False
  p=p.parent
 return True

def _original(x):return getattr(x,'original',x)
def _bounds(vertices):
 return ([min(p[k] for p in vertices) for k in range(3)],[max(p[k] for p in vertices) for k in range(3)])
def _box_contains(p,lo,hi,margin=0):
 return all(lo[k]-margin<=p[k]<=hi[k]+margin for k in range(3))
def _nested(a,b,eps):
 # A genuinely interior cavity has strictly interior AABB along all axes.
 return all(b[0][k]+eps<a[0][k] and a[1][k]<b[1][k]-eps for k in range(3))
def _diag(lo,hi):return math.sqrt(sum((hi[k]-lo[k])**2 for k in range(3)))

def _world_mesh(e,matrix):
 me=e.to_mesh()
 try:
  if not me or not me.polygons:return [],[]
  me.calc_loop_triangles()
  verts=[matrix@v.co for v in me.vertices];tri=[tuple(t.vertices) for t in me.loop_triangles]
  return verts,tri
 finally:e.to_mesh_clear()

def _weld_components(verts,triangles,eps):
 """For topology only: weld coincident UV/normal seam vertices, never edit source."""
 # Quantization plus neighbor lookup handles vertices on adjacent quantization cells.
 canonical=[];rep=[];cells=defaultdict(list)
 for v in verts:
  key=tuple(int(math.floor(x/eps)) for x in v);found=None
  for delta in itertools.product((-1,0,1),repeat=3):
   for idx in cells.get(tuple(key[k]+delta[k] for k in range(3)),()):
    if (v-canonical[idx]).length<=eps:found=idx;break
   if found is not None:break
  if found is None:
   found=len(canonical);canonical.append(v);cells[key].append(found)
  rep.append(found)
 valid=[];edges=defaultdict(list)
 for tri in triangles:
  w=tuple(rep[i] for i in tri)
  if len(set(w))!=3:continue
  ti=len(valid);valid.append((tri,w))
  for a,b in zip(w,(w[1],w[2],w[0])):
   edges[(min(a,b),max(a,b))].append((ti,1 if a<b else -1))
 parent=list(range(len(valid)))
 def find(a):
  while parent[a]!=a:
   parent[a]=parent[parent[a]];a=parent[a]
  return a
 def union(a,b):
  a=find(a);b=find(b)
  if a!=b:parent[b]=a
 for li in edges.values():
  for ti,_ in li[1:]:union(li[0][0],ti)
 groups=defaultdict(list)
 for i,(tri,w) in enumerate(valid):groups[find(i)].append(tri)
 status={k:[True,True] for k in groups};boundary=defaultdict(lambda:defaultdict(set))
 for edge,li in edges.items():
  k=find(li[0][0])
  if len(li)!=2:status[k][0]=False;status[k][1]=False
  elif li[0][1]==li[1][1]:status[k][1]=False
  if len(li)==1:
   a,b=edge;boundary[k][a].add(b);boundary[k][b].add(a)
 # Find each real opening boundary separately. A large doorway/open wall rules
 # out the 'almost closed solid' fallback, even if finite direction rays miss it.
 apertures={}
 for k,g in boundary.items():
  visited=set();span=0.0
  for seed in g:
   if seed in visited:continue
   todo=[seed];component=[]
   while todo:
    i=todo.pop()
    if i in visited:continue
    visited.add(i);component.append(canonical[i]);todo.extend(g[i]-visited)
   if component:span=max(span,_diag(*_bounds(component)))
  apertures[k]=span
 return [(v,*status[k],apertures.get(k,0.0)) for k,v in groups.items()]

def _winding(verts,triangles,point):
 # Signed solid angle of actual evaluated triangles. ±1 for inside an oriented
 # watertight component, 0 for outside. No axis-aligned ray dependency.
 if not triangles:return 0.0
 arr=np.asarray(verts,dtype=np.float64);tri=arr[np.asarray(triangles,dtype=np.int64)]-np.asarray(point,dtype=np.float64)
 a,b,c=tri[:,0],tri[:,1],tri[:,2]
 la=np.linalg.norm(a,axis=1);lb=np.linalg.norm(b,axis=1);lc=np.linalg.norm(c,axis=1)
 num=np.einsum('ij,ij->i',a,np.cross(b,c))
 den=la*lb*lc+np.einsum('ij,ij->i',a,b)*lc+np.einsum('ij,ij->i',b,c)*la+np.einsum('ij,ij->i',c,a)*lb
 return float((2*np.arctan2(num,den)).sum()/(4*math.pi))

def _parity(bvh,point,direction,limit,eps):
 start=Vector(point);cur=start.copy();hits=0
 for _ in range(512):
  remain=limit-(cur-start).length
  if remain<=eps:break
  loc,normal,i,dist=bvh.ray_cast(cur,direction,remain)
  if loc is None:break
  hits+=1;cur=loc+direction*eps
 return hits%2

def _component_contains(verts,triangles,point,eps,oriented):
 lo,hi=_bounds([verts[i] for t in triangles for i in t])
 if not _box_contains(point,lo,hi):return None
 if oriented:
  w=_winding(verts,triangles,point)
  if abs(w)>.5:return (w,(lo,hi),True)
  return None
 # Closed topology with inconsistent triangle orientation: majority of five
 # off-axis ray parity tests, conservative physical solid (not a cavity).
 bvh=BVHTree.FromPolygons(verts,triangles,all_triangles=True);limit=_diag(lo,hi)*2+10*eps
 votes=[_parity(bvh,point,u,limit,eps*8) for u in PARITY_DIRS]
 return (1.,(lo,hi),False) if sum(votes)>=3 else None

def _inside(verts,triangles,eye,eps,stud):
 components=_weld_components(verts,triangles,eps)
 contained=[];opened=[]
 for tri,closed,oriented,aperture in components:
  if not closed:
   # Large physically open boundary = room/facade, not inferred solid. A nearby
   # surface still fails sphere clearance; a wall filling context still fails
   # the screen grid. Only tiny seams use the near-closed fallback.
   if aperture<2.0*stud:opened.extend(tri)
   continue
  hit=_component_contains(verts,tri,eye,eps,oriented)
  if hit:contained.append(hit)
 if contained:
  # Hollow double-shell rooms: a positive outer + oppositely oriented strictly
  # nested inner component cancel. Disjoint/overlapping or inconsistently
  # oriented solids do not cancel simply because two parity counts are odd.
  if len(contained)==1 or abs(sum(x[0] for x in contained))>.5 or any(not x[2] for x in contained):
   return {'reason':'inside_watertight_solid','closed_components_inside':len(contained)}
  outer=[x for x in contained if not any(_nested(x[1],y[1],eps*8) for y in contained if y is not x)]
  for shell in outer:
   inner=[x for x in contained if _nested(x[1],shell[1],eps*8)]
   if not inner or abs(shell[0]+sum(x[0] for x in inner))>.5:
    return {'reason':'inside_watertight_solid','closed_components_inside':len(contained)}
 # Do not infer volume from AABB alone. An almost-closed, outward-facing
 # imported hull may have tiny disconnected seams or missing triangles.
 if opened:
  lo,hi=_bounds([verts[i] for t in opened for i in t])
  if _box_contains(eye,lo,hi):
   bvh=BVHTree.FromPolygons(verts,opened,all_triangles=True);limit=_diag(lo,hi)*2+eps*8;back=front=miss=0
   for u in DIRECTIONS:
    loc,normal,idx,dist=bvh.ray_cast(eye,u,limit)
    if loc is None:miss+=1
    elif normal.dot(u)>.12:back+=1
    elif normal.dot(u)<-.12:front+=1
   # At most one escape ray, no material inward-facing wall, and ≥24/26 exits.
   if back>=24 and miss<=1 and front<=1:
    return {'reason':'near_closed_outward_hull','backface_exits':back,'escape_rays':miss,'inward_hits':front,'directions':len(DIRECTIONS)}
 return None

def _screen_obstruction(scene,deps,eye,stud,cam,visible_fn):
 if cam is None or cam.data.type!='PERSP':return None
 corners=cam.data.view_frame(scene=scene);xx=[v.x for v in corners];yy=[v.y for v in corners];zz=sum(v.z for v in corners)/len(corners)
 m=cam.evaluated_get(deps).matrix_world.to_3x3();depth=CONTEXT_DEPTH_STUDS*stud
 counts=Counter();distances=defaultdict(list)
 for u,v in itertools.product(np.linspace(.08,.92,CONTEXT_GRID),repeat=2):
  local=Vector((min(xx)+(max(xx)-min(xx))*float(u),min(yy)+(max(yy)-min(yy))*float(v),zz));ray=(m@local).normalized();cur=eye.copy()
  for _ in range(24):
   rem=depth-(cur-eye).length
   if rem<=1e-6:break
   hit,loc,normal,index,obj,_=scene.ray_cast(deps,cur,ray,distance=rem)
   if not hit:break
   obj=_original(obj)
   if visible_fn(obj):
    counts[obj.name]+=1;distances[obj.name].append((loc-eye).length/stud);break
   cur=loc+ray*max(stud*.002,1e-5)
 if not counts:return None
 name,k=counts.most_common(1)[0];frac=k/(CONTEXT_GRID**2)
 if frac>=CONTEXT_BLOCK_FRACTION:
  return {'reason':'near_frustum_obstruction','object':name,'screen_fraction':round(frac,4),'near_grid_hits':k,'grid_total':CONTEXT_GRID**2,'median_depth_studs':round(float(np.median(distances[name])),4),'context_only':True}
 return None

def collision_report(scene,deps,eye,stud,cam=None,require_context=True,visible_fn=None):
 """No source modifications; inspect evaluated world-space triangles and near screen.
 Returns machine-readable reason. Physical collision may never be waived by
 setting require_context=False (only the contextual screen-blocker test).
 """
 if not math.isfinite(stud) or stud<=0:raise ValueError('actual avatar/stud calibration required')
 eye=Vector(eye);radius=CLEARANCE_STUDS*stud;eps=max(stud*1e-5,1e-7);visible_fn=visible_fn or _visible
 out={'method':METHOD,'blocked':False,'reason':'clear','clearance_studs':CLEARANCE_STUDS,'context_required':bool(require_context),'evaluated_candidates':0}
 for inst in deps.object_instances:
  e=inst.object;orig=_original(e)
  if e.type!='MESH':continue
  # Instance source can be hidden intentionally; actual owning emitter must be visible.
  if inst.is_instance:
   parent=_original(inst.parent) if inst.parent is not None else orig
   if not visible_fn(parent):continue
  elif not visible_fn(orig):continue
  matrix=inst.matrix_world.copy();points=[matrix@Vector(p) for p in e.bound_box];lo,hi=_bounds(points)
  if not _box_contains(eye,lo,hi,radius):continue
  verts,tris=_world_mesh(e,matrix)
  if not verts or not tris:continue
  out['evaluated_candidates']+=1
  bvh=BVHTree.FromPolygons(verts,tris,all_triangles=True)
  near,normal,idx,dist=bvh.find_nearest(eye,radius)
  if near is not None and dist is not None and dist<=radius+eps:
   out.update(blocked=True,reason='mesh_sphere_clearance',object=orig.name,nearest_distance_studs=round(float(dist/stud),5),nearest_world=[round(float(x),5) for x in near]);return out
  if _box_contains(eye,lo,hi):
   hit=_inside(verts,tris,eye,eps,stud)
   if hit:
    out.update(blocked=True,object=orig.name,**hit);return out
 if require_context:
  hit=_screen_obstruction(scene,deps,eye,stud,cam or scene.camera,visible_fn)
  if hit:out.update(blocked=True,**hit)
 return out

def collision(scene,deps,eye,stud,cam=None,require_context=True,visible_fn=None):
 return collision_report(scene,deps,eye,stud,cam,require_context,visible_fn)['blocked']

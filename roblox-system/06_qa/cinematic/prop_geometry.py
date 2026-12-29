"""Shared source/runtime geometry hashing. No names, transform, material/tint in mesh digest."""
import hashlib,array,struct
GEOMETRY_TYPES={'MESH','CURVE','SURFACE','META','FONT','CURVES','POINTCLOUD','VOLUME','GPENCIL','GREASEPENCIL'}
def mesh_digest(mesh):
 if mesh is None or not len(mesh.vertices) or not len(mesh.polygons):return None
 h=hashlib.sha256()
 for seq,attr,count,code in [(mesh.vertices,'co',3,'f'),(mesh.loops,'vertex_index',1,'i'),(mesh.polygons,'loop_start',1,'i'),(mesh.polygons,'loop_total',1,'i')]:
  data=array.array(code,[0])*(len(seq)*count)
  seq.foreach_get(attr,data)
  h.update(struct.pack('<Q',len(seq)));h.update(data.tobytes())
 return h.hexdigest()
def object_geometry(obj,deps):
 """Hash base mesh AND actual evaluated mesh; reject source node that is only an image."""
 orig=getattr(obj,'original',obj)
 base=mesh_digest(orig.data) if orig.type=='MESH' else None
 evaluated=obj if getattr(obj,'is_evaluated',False) else obj.evaluated_get(deps)
 mesh=evaluated.to_mesh()
 try:
  actual=mesh_digest(mesh)
  if actual is None:return None
  return hashlib.sha256(((base or 'evaluated-non-mesh')+':'+actual).encode()).hexdigest()
 finally:evaluated.to_mesh_clear()

def tree_shape(obj,deps):
 """Actual evaluated canopy faceting and round-shell tripwire; human silhouette review remains.
 Connected round ellipsoid/UV/ico-sphere meshes are disallowed, even flat-shaded.
 """
 import math
 e=obj.evaluated_get(deps);mesh=e.to_mesh()
 try:
  if mesh is None or not len(mesh.polygons):return {'flat_fraction':0,'sphere_components':0}
  flat=sum(not p.use_smooth for p in mesh.polygons)/len(mesh.polygons)
  n=len(mesh.vertices);parent=list(range(n))
  def find(a):
   while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
   return a
  def join(a,b):
   a=find(a);b=find(b)
   if a!=b:parent[b]=a
  welded={}
  for v in mesh.vertices:
   key=tuple(round(x,6) for x in v.co)
   if key in welded:join(v.index,welded[key])
   else:welded[key]=v.index
  for edge in mesh.edges:join(*edge.vertices)
  groups={}
  for v in mesh.vertices:groups.setdefault(find(v.index),[]).append(tuple(v.co))
  spheres=0
  for pts in groups.values():
   if len(pts)<12:continue
   lo=[min(x[i] for x in pts) for i in range(3)];hi=[max(x[i] for x in pts) for i in range(3)]
   radii=[(b-a)/2 for a,b in zip(lo,hi)]
   if min(radii)<1e-6 or min(radii)/max(radii)<.35:continue
   center=[(a+b)/2 for a,b in zip(lo,hi)]
   rad=[math.sqrt(sum(((x[i]-center[i])/radii[i])**2 for i in range(3))) for x in pts]
   mean=sum(rad)/len(rad)
   if mean>0 and (sum((x-mean)**2 for x in rad)/len(rad))**.5/mean<.075 and sum(abs(x-mean)<=.1*mean for x in rad)/len(rad)>=.85:spheres+=1
  return {'flat_fraction':round(flat,5),'sphere_components':spheres}
 finally:e.to_mesh_clear()

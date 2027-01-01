"""Data-only actual visible mesh BVH for changed kitchen/lounge/Jax; no render."""
import bpy,json,hashlib,collections
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;O=bpy.data.objects;s=bpy.context.scene;native=Path(bpy.data.filepath)
inv=json.loads((p/'inventory.json').read_text());groups={g:[O[x['object']]for x in y['parts']if O[x['object']].type=='MESH']for g,y in inv['actors'].items()};art=[o for o in O if o.type=='MESH' and o.name.startswith(('Fridge','Refrigerator','Lounge','Sign /','Brother banana','Kitchen /'))]
def cached(o,dg,cache):
 if o.name in cache:return cache[o.name]
 e=o.evaluated_get(dg);me=e.to_mesh();v=[e.matrix_world@x.co for x in me.vertices]
 if not v:e.to_mesh_clear();cache[o.name]=None;return None
 faces=[tuple(f.vertices)for f in me.polygons];e.to_mesh_clear();lo=Vector(tuple(min(x[i]for x in v)for i in range(3)));hi=Vector(tuple(max(x[i]for x in v)for i in range(3)));ret=[lo,hi,v,faces,None];cache[o.name]=ret;return ret
def overlap(a,b,dg,c):
 x=cached(a,dg,c);y=cached(b,dg,c)
 if not x or not y or any(x[1][i]<y[0][i]-1e-6 or y[1][i]<x[0][i]-1e-6 for i in range(3)):return 0
 for z in (x,y):
  if z[4] is None:z[4]=BVHTree.FromPolygons(z[2],z[3],all_triangles=False,epsilon=0)
 return len(x[4].overlap(y[4]))
rows=[];pair=collections.Counter();feet=[];contacts=json.loads((p/'contact-intents.json').read_text())['targets'];byframe=collections.defaultdict(list)
for z in contacts:byframe[z['frame']].append(z)
for n in [*range(1,54),*range(85,150)]:
 s.frame_set(n);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();c={};vis=lambda o:not o.hide_render and not o.evaluated_get(dg).hide_render
 if n<119:
  A=[o for o in groups['DAD | R6']if vis(o) and not o.name.startswith('R6 |')];B=[]
 else:
  A=[o for o in groups['Redhead']if vis(o)];B=[o for o in groups['Brother']if vis(o)]
 ar=[o for o in art if vis(o) and (o.name.startswith(('Fridge','Refrigerator','Kitchen /','Brother banana')) if n<=53 or n>=119 else o.name.startswith(('Lounge','Sign /')))]
 hits=[]
 for a in A+B:
  for b in ar:
   num=overlap(a,b,dg,c)
   if num:hits.append([a.name,b.name,num]);pair[(a.name,b.name)]+=1
 for a in A:
  for b in B:
   num=overlap(a,b,dg,c)
   if num:hits.append([a.name,b.name,num]);pair[(a.name,b.name)]+=1
 zp={}
 for a in A+B:
  if 'Leg' in a.name and (not a.name.startswith('R6 |')):
   q=cached(a,dg,c);zp[a.name]=q[0].z
 err=[]
 for z in byframe[n]:
  if 'actual_native_contact_local' in z:
   e=O['Redhead Left Arm'].evaluated_get(dg);actual=e.matrix_world@Vector(z['actual_native_contact_local']);err.append((actual-Vector(z['target'])).length)
  elif 'actual_local_contact_point' in z:
   q=cached(O[z['hand']],dg,c);tree=q[4] or BVHTree.FromPolygons(q[2],q[3],all_triangles=False);actual,_,_,_=tree.find_nearest(Vector(z['target']));err.append((actual-Vector(z['target'])).length)
 rows.append({'frame':n,'hits':hits,'foot_z':zp,'grip_error':err})
print('pairs',[(a,b,k)for(a,b),k in pair.most_common()])
(p/'R13-targeted-actual.json').write_text(json.dumps({'native_sha256':hashlib.sha256(native.read_bytes()).hexdigest(),'rows':rows,'pairs':[{'a':a,'b':b,'frames':k}for(a,b),k in pair.items()]},indent=2))

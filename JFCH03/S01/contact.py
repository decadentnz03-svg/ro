"""Targeted actual saved native R6 actor/prop BVH and camera visibility. No rendering."""
import bpy as b,json,hashlib,itertools,math
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as T
from bpy_extras.object_utils import world_to_camera_view as P
s=b.context.scene;O=b.data.objects;D=Path(__file__).resolve().parent.parent/'checkpoint'
groupRoot={'J':O['Redhead'],'S':O['SISTER03 · jüngere Schwester'],'Dad':O['DAD | R6'],'Dog':O['DOG03 · Hund']}
for n in ['SL.CH.MOM_REAL','MOM_REAL','Mom']:
 if O.get(n):groupRoot['Mom']=O[n];break
def active(o):return o.type=='MESH' and not o.hide_render and not o.hide_viewport
def bbox(o,d):v=[o.evaluated_get(d).matrix_world@V(k)for k in o.evaluated_get(d).bound_box];return [(min(p[i]for p in v),max(p[i]for p in v))for i in range(3)]
def broad(a,b):return all(p[0]<q[1]-.0001 and q[0]<p[1]-.0001 for p,q in zip(a,b))
def calc(o,d,cache):
 if o.name not in cache:
  a=o.evaluated_get(d);m=a.to_mesh();v=[a.matrix_world@p.co for p in m.vertices];f=[tuple(p.vertices)for p in m.polygons];a.to_mesh_clear();cache[o.name]=T.FromPolygons(v,f)
 return cache[o.name]
def hit(o,p,d,cache):
 return len(calc(o,d,cache).overlap(calc(p,d,cache)))
def ray(c,p,d):
 org=c.matrix_world.translation;dist=(p-org).length;u=(p-org).normalized()
 for i in range(8):
  if dist<=0:return None
  q,pt,no,j,o,mat=s.ray_cast(d,org,u,distance=dist+.035)
  if not q:return None
  if active(o):return o.name
  step=(pt-org).length+.015;org=pt+u*.015;dist-=step
 return None
def boundsPs(c,pts):
 xy=[P(s,c,p)for p in pts];return [round(min(v.x for v in xy),4),round(min(v.y for v in xy),4),round(max(v.x for v in xy),4),round(max(v.y for v in xy),4)]
def pts(o,d):x=o.evaluated_get(d);return [x.matrix_world@V(v)for v in x.bound_box]
rs=[];glyph=[];collide=[];supports=[]
for n in range(140):
 s.frame_set(n+1);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();c=s.camera;cache={}
 sources={k:[o for o in r.children_recursive if active(o)]for k,r in groupRoot.items()}
 # Dad face features are genuine mesh layers; collision between Dad face meshes or skin layers intentional. Cross actors only.
 props=[o for o in b.data.collections['Buchstaben und Requisiten'].all_objects if active(o)]
 # We also check actual major frame letters body/support, not only glyph centers.
 major=set(['J','S','Dad','Dog','Mom']);sources['blocks']=props
 bs={o.name:bbox(o,d)for ls in sources.values()for o in ls}
 for (a,ls),(z,ks)in itertools.combinations(sources.items(),2):
  for x,y in itertools.product(ls,ks):
   if broad(bs[x.name],bs[y.name]):
    count=hit(x,y,d,cache)
    if count:collide.append([n,a,z,x.name,y.name,count])
 # Block support/collision between actual cube groups. Same cube's layers intended; different cubes may never interpenetrate.
 roots=[o for o in b.data.collections['Buchstaben und Requisiten'].objects if o.type=='EMPTY' and not o.hide_render]
 bodies=[next(x for x in r.children if x.name.endswith(' body'))for r in roots]
 for x,y in itertools.combinations(bodies,2):
  if broad(bs[x.name],bs[y.name]):
   count=hit(x,y,d,cache)
   if count:collide.append([n,'block','block',x.name,y.name,count])
 for o in bodies:
  supports.append([n,o.name,round(bs[o.name][2][0],6)])
 # Major source-reveal letters must really be visible and in frame (not all arbitrary opening alphabet).
 if 42<=n<=81:
  for o in [o for o in props if 'actual glyph mesh' in o.name]:
   cand=pts(o,d);mid=sum(cand,V((0,0,0)))/len(cand)
   # Actual glyph meshes often have no center fill; cast toward several visible local surface transformed vertices.
   ev=o.evaluated_get(d);me=ev.to_mesh();vertices=[ev.matrix_world@v.co for v in me.vertices];ev.to_mesh_clear()
   front=sorted(vertices,key=lambda p:abs(p.y-mid.y))
   sample=[front[i]for i in range(0,len(front),max(1,len(front)//8))][:9]
   rayHits=[ray(c,p,d)for p in sample]
   glyph.append([n,o.name,boundsPs(c,cand),rayHits])
(D/'contact-report.json').write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'ordinals':140,'cross_mesh_candidates':collide,'active_letter_bounds_and_rays':glyph,'block_bottoms':supports,'scope':'actual broad+BVH cross-actors/block and source text first-hit on saved native. Surface intersections candidates; visible native witnesses and all stock checks separate.'},indent=2))
print('cross candidates',len(collide),'unique',sorted({(r[1],r[2],r[3],r[4])for r in collide}));print('glyph tests',len(glyph),'crop',sum(any([r[2][0]<0,r[2][1]<0,r[2][2]>1,r[2][3]>1])for r in glyph),'ground min',min(r[2]for r in supports))

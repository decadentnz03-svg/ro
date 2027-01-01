"""Bounded actual reopened native geometry checks across first scene. Not a replacement for stock collector."""
import bpy,math,json,hashlib,sys,itertools
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene;O=bpy.data.objects;inv=json.loads((p/'inventory.json').read_text())
native=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
def geometry(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:
  vs=[e.matrix_world@v.co for v in m.vertices];ps=[list(p.vertices) for p in m.polygons]
  return (vs,ps,[min(v[k] for v in vs) for k in range(3)],[max(v[k] for v in vs) for k in range(3)])
 finally:e.to_mesh_clear()
def tree(g):return BVHTree.FromPolygons(g[0],g[1],all_triangles=False)
def coarse(g,h,eps=.00002):return all(g[2][i]<=h[3][i]+eps and h[2][i]<=g[3][i]+eps for i in range(3))
def depth(a,b,t):
 d=0;num=0
 for v in a[0]:
  if not all(b[2][k]+.00001<v[k]<b[3][k]-.00001 for k in range(3)):continue
  q,n,_,dist=t.find_nearest(v)
  if q is not None and dist>0.00001 and (v-q).dot(n)<-.000001:d=max(d,dist);num+=1
 return round(d,6),num
def candidate(an,g,at,ek,h,et):
 ov=at.overlap(et);ad,ac=depth(g,h,et);ed,ec=depth(h,g,at)
 if ov or ac or ec:return {'actor':an,'art':ek,'tri_pairs':len(ov),'actor_depth':ad,'actor_depth_count':ac,'art_into_actor_depth_candidate':ed,'art_into_actor_count_candidate':ec}
 return None
act=[q['object'] for x in inv['actors'].values() for q in x['parts'] if O[q['object']].type=='MESH'];art=[n for n,x in inv['art'].items() if x['collision_check']]
gift=[n for n in art if inv['art'][n]['asset_id']=='hero-wrapped-present'];static={};rows=[]
for n in range(1,272):
 s.frame_set(n);d=bpy.context.evaluated_depsgraph_get();ar={};
 for k in art:
  if k not in static or k in gift:
   g=geometry(O[k],d);entry=(g,tree(g))
   if k not in gift:static[k]=entry
  else:entry=static[k]
  ar[k]=entry
 events=[]
 for a in act:
  o=O[a];vis=not o.hide_render
  # Stock also reports hidden parked actors; inspect geometric candidates, retain explicit active flag.
  g=geometry(o,d)
  possible=[(e,h,t) for e,(h,t) in ar.items() if coarse(g,h)]
  if not possible:continue
  at=tree(g)
  for e,h,et in possible:
   x=candidate(a,g,at,e,h,et)
   if x:x['visible_actor']=vis;events.append(x)
 for a in gift:
  g,at=ar[a]
  for e,(h,et) in ar.items():
   if e==a or (e in gift and a>e) or not coarse(g,h):continue
   x=candidate(a,g,at,e,h,et)
   if x:x['visible_actor']=True;x['semantic_gift_internal']=e in gift;events.append(x)
 rows.append({'ordinal0':n-1,'frame1':n,'candidates':events})
(p/'supplemental-actual-physics.json').write_text(json.dumps({'scope':'actual loaded mesh, raw candidates only. Signed interior of convex art is reliable; art vertex into nonconvex actor is conservative candidate, requires independent review. No artistic PASS.', 'native_sha256':native,'rows':rows},indent=1))
deep=[(x['frame1'],r['actor'],r['art'],max(r['actor_depth'],r['art_into_actor_depth_candidate'])) for x in rows for r in x['candidates'] if r['visible_actor'] and not r.get('semantic_gift_internal') and max(r['actor_depth'],r['art_into_actor_depth_candidate'])>.025]
print('actual total candidate rows',sum(len(x['candidates']) for x in rows),'deep visible candidate count',len(deep),'top',sorted(deep,key=lambda x:-x[-1])[:15])

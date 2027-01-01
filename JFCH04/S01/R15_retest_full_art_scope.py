"""Actual visible Dad changed-frame all-art, includes EVERY inventory room/floor/wall/scaffold. Data only."""
import bpy,json,hashlib,collections
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(bpy.data.filepath).parent;N=Path(bpy.data.filepath);s=bpy.context.scene;O=bpy.data.objects;native=hashlib.sha256(N.read_bytes()).hexdigest();I=json.loads((p/'inventory.json').read_text())
art=[O[k]for k in I['art']if O[k].type=='MESH'];dad=[O[x['object']]for x in I['actors']['DAD | R6']['parts']if O[x['object']].type=='MESH']
def bb(o,d):
 e=o.evaluated_get(d);points=[e.matrix_world@Vector(v)for v in e.bound_box];return (Vector([min(x[i]for x in points)for i in range(3)]),Vector([max(x[i]for x in points)for i in range(3)]))
def tree(o,d,c):
 if o.name in c:return c[o.name]
 e=o.evaluated_get(d);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(x.vertices)for x in m.polygons];e.to_mesh_clear()
 t=BVHTree.FromPolygons(v,f,all_triangles=False) if f else None;c[o.name]=(t,v);return c[o.name]
rows=[];pair=collections.defaultdict(list);tested=0;bad=[]
for n in list(range(37,53))+list(range(84,118)):
 s.frame_set(n+1);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();visible=lambda o:not o.evaluated_get(d).hide_render
 A=[o for o in dad if visible(o)];B=[o for o in art if visible(o)];bounds={o.name:bb(o,d)for o in A+B};cache={};hits=[]
 for a in A:
  for b in B:
   tested+=1;lo,hi=bounds[a.name];l2,h2=bounds[b.name]
   if any(hi[i]<l2[i]-1e-6 or h2[i]<lo[i]-1e-6 for i in range(3)):continue
   x,_=tree(a,d,cache);y,_=tree(b,d,cache)
   if x is None or y is None:continue
   v=x.overlap(y)
   if v:
    hits.append([a.name,b.name,len(v)]);pair[a.name,b.name].append(n)
    allowed=(a.name=='Left Hand | sculpt'and b.name=='Sign / timber handle'and 84<=n<=94)or ('Leg | sculpt'in a.name and b.name.endswith('/ floor'))
    if not allowed:bad.append({'n':n,'pair':[a.name,b.name],'triangles':len(v)})
 mins={}
 for k in ('Left Hand | sculpt','Right Hand | sculpt','Left Leg | sculpt','Right Leg | sculpt'):
  _,v=tree(O[k],d,cache);mins[k]=min(x.z for x in v)
 rows.append({'n':n,'source_F':2*n,'source_pts':512*n,'all_visible_actor_art_hits':hits,'actual_min_z':mins})
(p/'R15-actual-all-art-targeted-retest.json').write_text(json.dumps({'native_sha256':native,'scope':'all visible Dad member meshes vs EVERY visible inventory art mesh, includes real floors/rear walls and plinth, changed-frame ranges37–52 and84–117. No prefix omission. Actual full provider before production.','art_inventory_count':len(art),'mesh_pair_tests':tested,'rows':rows,'pairs':[{'a':a,'b':b,'frames':v}for(a,b),v in pair.items()],'unintended':bad},indent=2)+'\n')
print('actual all-art targeted',tested,'pairs',[(a,b,len(v))for(a,b),v in pair.items()],'unexpected',bad)

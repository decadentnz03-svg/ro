import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;inv=json.loads((Path(__file__).resolve().parent/'inventory.json').read_text())
def tree(o,d):
 e=o.evaluated_get(d);m=e.to_mesh();v=[e.matrix_world@p.co for p in m.vertices];pol=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return BVHTree.FromPolygons(v,pol,all_triangles=False),v
rows=[]; stat={}
for n in range(119,150):
 s.frame_set(n);d=bpy.context.evaluated_depsgraph_get()
 bo=[s.objects[p['object']] for p in inv['actors']['Brother']['parts'] if s.objects[p['object']].type=='MESH' and not s.objects[p['object']].hide_render]
 ar=[s.objects[k] for k,v in inv['art'].items() if v['collision_check'] and not s.objects[k].hide_render and s.objects[k].type=='MESH' and any('House 01' in c.name or 'Hero props' in c.name for c in s.objects[k].users_collection)]
 btrees={o.name:tree(o,d) for o in bo+ar}
 for o in bo:
  t,v=btrees[o.name];candidates=[]
  for a in ar:
   q=len(t.overlap(btrees[a.name][0]))
   if q:candidates.append([a.name,q])
  rows.append({'n':n-1,'actor_part':o.name,'min_z':min(vv.z for vv in v),'candidates':candidates})
 if n>=136:
  banana,verts=btrees['Brother banana / peel'];hand,handverts=btrees['Brother | Left Arm'];nearest=[hand.find_nearest(v)[3] for v in verts];stat[n-1]={'banana_arm_overlap':len(hand.overlap(banana)),'banana_min_nearest_arm':min(q for q in nearest if q is not None)}
# Exact reopened static window clearance.
s.frame_set(69);d=bpy.context.evaluated_depsgraph_get()
window=['House 02 • bathroom / window surround','House 02 • bathroom / window glass'];mirrors=['Bathroom mirror','Bathroom mirror bezel']
for a in window:
 for b in mirrors:
  stat[a+' vs '+b]=len(tree(s.objects[a],d)[0].overlap(tree(s.objects[b],d)[0]))
(Path(__file__).resolve().parent/'R10-targeted-evaluated.json').write_text(json.dumps({'rows':rows,'actual':stat},indent=2))

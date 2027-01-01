import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene; inv=json.loads((Path(__file__).resolve().parent/'inventory.json').read_text())
def meshes(actor):
 return [s.objects[v['object']] for v in inv['actors'][actor]['parts'] if s.objects[v['object']].type=='MESH' and not s.objects[v['object']].hide_render]
def get(o,d):
 e=o.evaluated_get(d);m=e.to_mesh();co=[e.matrix_world@v.co for v in m.vertices];pol=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return BVHTree.FromPolygons(co,pol),co
rows=[]
for n in range(119,150):
 s.frame_set(n);d=bpy.context.evaluated_depsgraph_get();a=meshes('Brother');b=meshes('Redhead')
 aa={o.name:get(o,d) for o in a};bb={o.name:get(o,d) for o in b}
 overlap=[(an,bn,len(at.overlap(bt))) for an,(at,av) in aa.items() for bn,(bt,bv) in bb.items() if at.overlap(bt)]
 def bounds(items):
  v=[world_to_camera_view(s,s.camera,p) for t,pts in items for p in pts];return [min(p.x for p in v),min(p.y for p in v),max(p.x for p in v),max(p.y for p in v)]
 banana=s.objects['Brother banana / peel'];banana_tree,_=get(banana,d);banana_cross=[(bn,len(banana_tree.overlap(bt))) for bn,(bt,bv) in bb.items() if not banana.hide_render and banana_tree.overlap(bt)];rows.append({'n':n-1,'Brother_visible_mesh_count':len(a),'Redhead_visible_mesh_count':len(b),'Brother_vs_Redhead_BVH_pairs':overlap,'banana_hide_render':banana.hide_render,'banana_vs_Redhead_BVH_pairs':banana_cross,'Brother_head_screen':bounds([aa['Brother | Head']]),'Brother_arm_screen':bounds([aa['Brother | Left Arm']]),'Redhead_head_screen':bounds([bb['Redhead | Head']]),'all_Brother_visible_screen':bounds(aa.values())})
(Path(__file__).resolve().parent/'R10-cameo-visibility.json').write_text(json.dumps(rows,indent=2))

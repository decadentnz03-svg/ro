import bpy as b,json,sys,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[1];P=R/'episode/SCENE01-recovery';v=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'E'
S=next(s for s in b.data.scenes if s.name.startswith('FIRSTWORD | SCENE01 recovery'));b.context.window.scene=S
lc=S.view_layers[0].layer_collection.children.get('T0 FACETED FOREST')
if lc:lc.exclude=True # CPU actual local geometry evaluation only, no render/save.
S.frame_set(0);b.context.view_layer.update();deps=b.context.evaluated_depsgraph_get()
def mesh(o):
 q=o.evaluated_get(deps);m=q.to_mesh()
 vs=[q.matrix_world@x.co for x in m.vertices];faces=[list(x.vertices) for x in m.polygons];q.to_mesh_clear()
 return vs,faces,BVHTree.FromPolygons(vs,faces)
def tip(s):return b.data.objects['Jax '+s+' Arm'].matrix_world@Vector((-.5 if s=='Left' else .5,0,-1.5))
target=Vector(json.load(open(P/f'scene-{v}-native-prop-track.json'))['rows'][0]['chair_rail_target'])
side=min(['Left','Right'],key=lambda s:(tip(s)-target).length);t=tip(side);arm=b.data.objects['Jax | '+side+' Arm']
avs,af,ab=mesh(arm);rows=[]
for rail in [o for o in S.objects if o.name.startswith('FW chair real hand rail')]:
 rv,rf,rb=mesh(rail);over=ab.overlap(rb)
 cuffs=[x for x in avs if (x-t).length<.75];assert cuffs
 dist=[(rb.find_nearest(x)[3],list(x),list(rb.find_nearest(x)[0])) for x in cuffs if rb.find_nearest(x)]
 nearest=rb.find_nearest(t);rows.append({'actual_native_arm_mesh':arm.name,'actual_rail':rail.name,'actual_BVH_surface_overlap_pair_count':len(over),'closest_real_cuff_vertex_to_rail_surface':min(dist,key=lambda z:z[0]),'actual_native_tip_distance_to_real_rail_surface_m':nearest[3],'actual_tip':list(t),'source_rail_target_point':list(target),'arbitrary_target_distance_m':(t-target).length})
if lc:lc.exclude=False
res={'actual_native_checkpoint_sha256':hashlib.sha256((P/f'FIRSTWORD-SCENE01-native-{v}.blend').read_bytes()).hexdigest(),'actual_source_ordinal':0,'source':'Original source visible son near-arm on chair rail; actual BVH surface diagnostic, visual witness still necessary. Same native pose held all scene. Actual surfaces not arbitrary target point.','actual_results':rows}
(P/f'scene-{v}-actual-Jax-rail-surface-probe.json').write_text(json.dumps(res,indent=2))
print(json.dumps(res,indent=2))

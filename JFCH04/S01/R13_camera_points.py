import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;O=bpy.data.objects;s=bpy.context.scene;I=json.loads((p/'inventory.json').read_text())
D=[O[x['object']]for x in I['actors']['DAD | R6']['parts']if O[x['object']].type=='MESH' and not x['object'].startswith('R6 |')]
P={0:[o for o in O if o.type=='MESH' and o.name.startswith(('Fridge','Refrigerator'))],1:[o for o in O if o.type=='MESH' and o.name.startswith('Toothbrush')],2:[o for o in O if o.type=='MESH' and o.name.startswith('Sign /')]}
anchors=[0,12,24,25,36,37,45,52,53,68,83,84,100,117];rows=[]
for n in anchors:
 s.frame_set(n+1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();group=P[0 if n<53 else (1 if n<84 else 2)];cam=s.camera.evaluated_get(dg)
 def coords(group):
  points=[]
  for o in group:
   if o.hide_render:continue
   e=o.evaluated_get(dg);me=e.to_mesh()
   if me.vertices:
    step=max(1,len(me.vertices)//1000);points.extend(list(e.matrix_world@v.co)for v in list(me.vertices)[::step])
   e.to_mesh_clear()
  return points
 rows.append({'n':n,'camera':cam.name,'loc':list(cam.matrix_world.translation),'forward':list(cam.matrix_world.to_quaternion()@Vector((0,0,-1))),'lens':cam.data.lens,'sensor':cam.data.sensor_width,'actor':coords(D),'prop':coords(group)})
(p/'R13-camera-worldpoints.json').write_text(json.dumps(rows))

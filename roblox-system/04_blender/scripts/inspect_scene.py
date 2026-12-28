import bpy, json
from pathlib import Path
from mathutils import Vector
Root=Path(__file__).resolve().parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
gltf=next((Root/'04_blender/assets/sketchfab/200fc33b8a2b4da98e71590feeb255a8').rglob('*.gltf'))
bpy.ops.import_scene.gltf(filepath=str(gltf))
for o in [q for q in bpy.context.scene.objects if q.type=='MESH']:
 v=[o.matrix_world@Vector(b) for b in o.bound_box];p=[round(min(q[i] for q in v),3) for i in range(3)];x=[round(max(q[i] for q in v),3) for i in range(3)]
 print('MESH',o.name,o.parent.name if o.parent else None,p,x,'faces',len(o.data.polygons))
p=next((Root/'local/import/rigs').rglob('Starter_Blocky_Rig.blend'))
with bpy.data.libraries.load(str(p)) as (src,dst):dst.collections=['Starter Blocky Rig']
c=dst.collections[0];bpy.context.scene.collection.children.link(c);arm=next(o for o in c.all_objects if o.type=='ARMATURE')
for b in arm.pose.bones:
 if len(b.keys()):print('PROPERTY',b.name,list(b.items()))
for block in [arm,arm.data]:
 for f in block.animation_data.drivers if block.animation_data else []:
  if 'Front.' in f.data_path or 'Hand.R' in f.data_path:print('DRIVER',f.data_path,f.driver.expression,[(v.name,v.type,[(t.data_path,t.bone_target,t.transform_type) for t in v.targets]) for v in f.driver.variables],f.is_valid)
print('engine enum',list(bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items.keys()))

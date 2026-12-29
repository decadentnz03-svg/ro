"""Independent pristine Blender import of exact downloaded model bytes; NOT episode adapter."""
import bpy,sys,argparse,pathlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from prop_geometry import GEOMETRY_TYPES,object_geometry
p=argparse.ArgumentParser();p.add_argument('--model',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
file=a.model.resolve();ext=file.suffix.lower()
bpy.ops.wm.read_factory_settings(use_empty=True)
if ext=='.blend':
 bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
 if bpy.data.libraries:raise RuntimeError('Source blend links external geometry libraries; exact independently pinned source model files required')
elif ext=='.glb':bpy.ops.import_scene.gltf(filepath=str(file))
elif ext=='.fbx':bpy.ops.import_scene.fbx(filepath=str(file))
elif ext=='.obj':bpy.ops.wm.obj_import(filepath=str(file))
else:raise RuntimeError('Unsupported actual model format')
rows={}
# Native author scenes can have nested mesh objects, including source collection instances.
for scene in bpy.data.scenes:
 bpy.context.window.scene=scene;scene.frame_set(1)
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 candidates={o.name:o for o in scene.objects if o.type in GEOMETRY_TYPES}
 for di in deps.object_instances:
  ob=getattr(di.object,'original',di.object)
  if ob.type in GEOMETRY_TYPES:candidates[ob.name]=ob
 for name,o in candidates.items():
  try: sig=object_geometry(o,deps)
  except (RuntimeError,TypeError,AttributeError):continue
  if sig:rows.setdefault(name,set()).add(sig)
# Author libraries may keep base meshes unlinked until used as collection instances.
# Only exact actual nonempty mesh source geometry is acceptable; no synthetic surface.
for o in bpy.data.objects:
 if o.name not in rows and o.type=='MESH':
  try: sig=object_geometry(o,bpy.context.evaluated_depsgraph_get())
  except (RuntimeError,TypeError,AttributeError):continue
  if sig:rows[o.name]={sig}
if not rows:raise RuntimeError('Source binary has no actual imported polygon model geometry')
a.out.write_text(json.dumps({'blender':bpy.app.version_string,'geometry':{k:sorted(v) for k,v in sorted(rows.items())}},ensure_ascii=False),encoding='utf-8')
print('ACTUAL_SOURCE_MODEL_IMPORT',file.name,'objects',len(rows),flush=True)

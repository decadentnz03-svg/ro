"""Shift new source context away from approved cropped Brother arm; no pose/model edit/render."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;s=bpy.context.scene;src=p/'JFCH04_S01_native.blend';sha=lambda q:hashlib.sha256(Path(q).read_bytes()).hexdigest();prev=sha(src)
assert prev=='57e498cedaef04aef2060b54793ff9d48d98d7de92392254f3dec107834575a1'
d=json.loads((p/'R12-kitchen-context-delta.json').read_text());rows=[]
for name in d['new_objects']:
 o=bpy.data.objects[name];old=list(o.location)
 if name.startswith('House 01'):o.location.x+=.4
 elif name.startswith('Kitchen right counter'):o.location+=Vector((.4,.25,0))
 else:o.location+=Vector((.4,.25,.12))
 rows.append({'name':name,'old':old,'new':list(o.location)})
for name in ['House 01 • kitchen / floor','House 01 • kitchen / white ceiling','House 01 • kitchen / rear wall','House 01 • kitchen / upper wall closure']:
 o=bpy.data.objects.get(name)
 if not o:continue
 old=list(o.dimensions);o.scale.x*=15.6/old[0];bpy.context.view_layer.update();rows.append({'name':name,'old_dimensions':old,'new_dimensions':list(o.dimensions)})
(p/'R12-context-clearance-delta.json').write_text(json.dumps({'scope':'Fresh actual n148 scoped geometry caught offscreen existing approved Brother Right Arm intersecting NEW right wall 17 candidate pairs, max x7.42283. Shift only wall and attached contextual props .4 x to inner wall7.6, preserve all actors/poses/cameras and visible source cabinet/clock composition; extend same floor/ceiling span to wall. No render.','previous_native_sha256':prev,'rows':rows},indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.filepaths.file_preview_type='NONE';s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True,relative_remap=False)

"""R8 surgical source-accurate ceiling closure only. No actor, prop, camera, gait or story change."""
import bpy,json,hashlib,sys
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]);sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
assert sha(bpy.data.filepath)=='10ea37fe7826f5c2a46a874267961ea6c5eee15a241ec41bbb440acd7bd4c196'
s=bpy.context.scene;white=bpy.data.materials['porcelain white'];rows=[]
for name,y in [('House 01 • kitchen',0),('House 03 • lounge',50)]:
 c=bpy.data.collections[name];back=bpy.data.objects[name+' / rear wall'];mat=back.data.materials[0]
 for key,pos,dim,m in [('white ceiling', (0,y,8.41),(13.,11.,.16),white),('upper wall closure',(0,y+5.30,7.95),(13.,.27,.90),mat)]:
  bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name+' / '+key;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
  for col in list(o.users_collection):col.objects.unlink(o)
  c.objects.link(o);rows.append({'object':o.name,'world_bounds_center':list(o.location),'dimensions':list(o.dimensions),'material':m.name})
assert len(rows)==4
s['status']='EP04 R8 native candidate; genuine missing kitchen/lounge ceilings repaired; exact prior actor/prop motion preserved, no render'
bpy.context.preferences.filepaths.save_version=0;out=p/'JFCH04_S01_native.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
(p/'R8-room-closure-delta.json').write_text(json.dumps({'R7':'10ea37fe7826f5c2a46a874267961ea6c5eee15a241ec41bbb440acd7bd4c196','R8':sha(out),'only_new_objects':rows,'basis':'Actual source home interiors have white ceilings. Producer R7 actual cinematic top rays escaped bare sky in lounge sign and kitchen reveal (declared source interior depth threshold unmet). Add true ceiling and upper wall architectural closure, no fake rays or camera change. Existing area lights all below closure.'},ensure_ascii=False,indent=2))
print('R8',sha(out),'four new source architectural meshes')

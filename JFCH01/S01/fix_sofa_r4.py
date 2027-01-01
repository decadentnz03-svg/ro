"""R4 only invalidated household sofa geometry placement; no actor, camera, gift or timing change."""
import bpy,hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]).resolve()
h=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert h=='b6caafc5af37081327b5f730e92839b429ef2e107a1507094e4198da9e4ebbb5'
changed=[]
for o in bpy.context.scene.objects:
 if o.name.startswith('sofa '):
  assert o.parent is None and not o.animation_data
  before=list(o.location);o.location.y+=.45;changed.append({'object':o.name,'before':before,'after':list(o.location)})
assert len(changed)>=8 and all(x['after'][0]==x['before'][0] and x['after'][2]==x['before'][2] for x in changed)
bpy.context.scene['status']='PRIVATE/PUBLIC-AS-AUTHORIZED R4 actual candidate; sofa collision correction only; not admitted'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'JFCH01_S01.blend'),compress=True)
new=hashlib.sha256((p/'JFCH01_S01.blend').read_bytes()).hexdigest()
(p/'sofa-r4-delta.json').write_text(json.dumps({'old_native':h,'new_native':new,'exact_objects_changed':changed,'intent':'Move all existing sofa components deeper by +0.45 BU to clear visible source-mapped actor arms; actor rig/animation, camera/lens, semantic gift transforms and image material unchanged.'},indent=2))
print('R4',new,'components',len(changed))

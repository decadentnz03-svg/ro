"""Reopen packed preflight cast checkpoint; actual neutral front/profile/rear evidence."""
import bpy as b,json,math,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1];O=P/'preflight/cast-proof-R3'
S=b.context.scene;roots=[o for o in S.objects if o.get('cast_id')]
r=json.loads((P/'preflight/cast-rig-proof-R3.json').read_text());m=json.loads((P/'preflight/misc-proof-R3.json').read_text())
assert len(roots)==len(r['cast'])==18
for item in r['cast']:
 u=next(o for o in roots if o['cast_id']==item['id'])
 for part in item['native_parts']:
  jj=b.data.objects[item['actor_root']+' '+part['part']];oo=b.data.objects[item['actor_root']+' | '+part['part']]
  assert jj.parent==u and oo.parent==jj and tuple(jj.location)==tuple(part['pivot'])
 head=b.data.objects[item['actor_root']+' | Head'];im=head.active_material.node_tree.nodes['Native Misc'].image
 assert sum(p.material_index==1 for p in head.data.polygons)==item['r2_head_nonface_fix']['nonface_polygons_matching_skin']; assert im.packed_file is not None and im.name==f"{item['id']} Misc {item['witness_misc']}"
 pix=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(pix)
 assert np.max(pix)-np.min(pix)>.08
 print('REOPEN_NATIVE',item['id'],im.name,im.size[:],flush=True)
assert S.eevee.use_shadows
assert all(im.packed_file for im in b.data.images if im.source=='FILE')
rv=[]
for angle,name in [(0,'front'),(90,'side'),(180,'back')]:
 for actor in roots:actor.rotation_euler.z=math.radians(angle)
 b.context.view_layer.update();S.render.filepath=str(O/f'cast-R3-{name}.png')
 b.ops.render.render(write_still=True)
 path=O/f'cast-R3-{name}.png'
 rv.append({'angle':angle,'file':str(path.relative_to(P)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
 print('ACTUAL_CAST_WITNESS',name,flush=True)
(O/'reopen-proof.json').write_text(json.dumps({'native_file_sha256':hashlib.sha256((P/'preflight/cast-native-recovery-R3.blend').read_bytes()).hexdigest(),'actual_reopen_all18':True,'native_misc_only':True,'external_files_unpacked':False,'cast_views':rv},indent=2))

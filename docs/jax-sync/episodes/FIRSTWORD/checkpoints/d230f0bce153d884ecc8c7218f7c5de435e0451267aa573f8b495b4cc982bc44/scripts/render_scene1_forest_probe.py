"""Actual native saved whole-scene render; no invented/replaced geometry or postgrading."""
import bpy as b,sys,json,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];OUT=R/'episode/SCENE01-recovery'
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
version=arg[0] if arg else 'A';frames=[int(x) for x in arg[1:]] or [0,61,115,158,192,222,230]
S=next(s for s in b.data.scenes if s.name.startswith('FIRSTWORD | SCENE01 recovery'))
b.context.window.scene=S
track=json.load(open(OUT/f'scene-{version}-native-misc-track.json'))['tracks']
def node(role):
 h=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'];m=h.data.materials[0];p=m.node_tree.nodes['Principled BSDF'];return next(l.from_node for l in m.node_tree.links if l.to_node==p and l.to_socket.name=='Base Color')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
proof=[]
for role,tr in track.items():
 for v in tr:
  im=b.data.images[v['actual_packed_image']];p=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(p);assert im.packed_file and p.reshape(-1,4)[:,:3].std()>.02
  proof.append({'role':role,'first':v['first'],'actual_misc_index':v['native_misc_index'],'native_packed_image':im.name,'actual_RGBA_sha256':hashlib.sha256(p.tobytes()).hexdigest(),'actual_nonblank_std':float(p.reshape(-1,4)[:,:3].std())})
raw=OUT/f'native-raw-{version}';raw.mkdir(exist_ok=True)
(OUT/f'scene-{version}-actual-clean-reopen.json').write_text(json.dumps({'actual_scene':S.name,'saved_native_sha256':sha(OUT/f'FIRSTWORD-SCENE01-native-{version}.blend'),'actual_misc_reopen':proof,'native_dad_bones':list(b.data.objects['DAD | R6'].data.bones.keys()),'true_global_shadows':bool(S.eevee.use_shadows),'original_T1_scene_objects':len(b.data.scenes['Scene'].objects),'unpacked_file_images':[im.name for im in b.data.images if im.source=='FILE' and im.users and not im.packed_file]},indent=2))
# Exact same saved native checkpoint, same scene sensor/timing/samples and true shadows.
# Only episode View Layer forest collection exclusion in second probe; canonical base scene remains complete.
lc=S.view_layers[0].layer_collection.children.get('T0 FACETED FOREST')
assert lc and not lc.exclude
for mode in ('full','forest-cull-probe'):
 lc.exclude=(mode=='forest-cull-probe');b.context.view_layer.update()
 dest=raw if mode=='full' else OUT/f'native-raw-{version}-cullprobe';dest.mkdir(exist_ok=True)
 for f in frames:
  assert 0<=f<=251
  S.frame_set(f)
  for role,tr in track.items():
   cur=next(x for x in reversed(tr) if x['first']<=f);node(role).image=b.data.images[cur['actual_packed_image']]
  b.context.view_layer.update()
  p=dest/f'f{f:04}.png';S.render.filepath=str(p);b.ops.render.render(write_still=True)
  print('ACTUAL native same-source probe',mode,version,f,sha(p),flush=True)
lc.exclude=False
assert len(b.data.scenes['Scene'].objects)==5751

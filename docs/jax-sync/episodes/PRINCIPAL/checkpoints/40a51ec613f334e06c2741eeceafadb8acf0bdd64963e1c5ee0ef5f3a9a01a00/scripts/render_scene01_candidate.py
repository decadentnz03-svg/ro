"""Actual native scene candidate render (one scene, two internal source cameras).
Requires existing fresh dual-approved whole-scene START receipt. Use shared external flock.
Usage blender -b <native.blend> -t 2 --disable-autoexec --python-exit-code 1 --python this.py -- <candidate-id> <frames comma-separated>
"""
from pathlib import Path
import bpy as b,sys,json,hashlib
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1];L=json.loads((P/'scene-ledger-recovery.json').read_text());attempt=L['scenes'][0]['v1_attempts'][-1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert attempt['attempt_started_utc'] and not attempt['voided_utc'] and sha(P/attempt['receipt']['path'])==attempt['receipt']['sha256']
argument=sys.argv[sys.argv.index('--')+1:];tag=argument[0];frames=[int(x) for x in argument[1].split(',')];assert all(0<=i<130 for i in frames) and len(frames)==len(set(frames))
O=P/'production/SCENE01'/tag;O.mkdir(parents=True,exist_ok=True);S=b.context.scene
assert (S.frame_start,S.frame_end,S.render.fps,S.render.fps_base)==(0,129,60,1.0)
assert S.render.resolution_x*16==S.render.resolution_y*9 and S.eevee.use_shadows
assert b.data.objects['Jax']['qa_actor_id']=='JAX' and b.data.objects['Mom']['qa_actor_id']=='MOM'
assert b.data.objects['Jax | Head'].active_material.node_tree.nodes['Native Misc'].image.packed_file
for i in frames:
 out=O/f'f{i:04d}.png'
 assert not out.exists(),('Do not overwrite actual prior candidate',out)
 S.frame_set(i);S.camera=b.data.objects['Scene01 P01 native camera' if i<72 else 'Scene01 P02 native camera'];b.context.view_layer.update()
 S.render.filepath=str(out);b.ops.render.render(write_still=True)
 assert out.is_file() and out.stat().st_size
 print('ACTUAL_NATIVE_SCENE01_RENDER',tag,i,sha(out),flush=True)

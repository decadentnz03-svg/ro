"""Narrow R9 actor-actor collision correction; no render, no character design."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Euler
p=Path(__file__).resolve().parent
source=p/'JFCH04_S01_native.blend'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='3f847245b707f5a158b281b56c691044d678e97c6388592ddf140d8cf6c3e100'
s=bpy.context.scene;arm=bpy.data.objects['Brother Left Arm'];ban=bpy.data.objects['Brother banana semantic anchor']
s.frame_set(149);bpy.context.view_layer.update();base_rotation=arm.rotation_euler.copy();base_arm=arm.matrix_world.copy();base_banana=ban.matrix_world.copy()
base_loc=ban.location.copy();base_euler=ban.rotation_euler.copy();base_scale=ban.scale.copy()
# Actual per-ordinal source cameo gentle outward/away arm retreat to avoid unintended contact.
# Positive interval only while Redhead turns and lifts right arm. Exact first/last poses preserved.
angles={137:0,138:0,139:-.12,140:-.30,141:-.54,142:-.60,143:-.60,144:-.48,145:-.24,146:-.12,147:0,148:0}
rows=[]
for n,a in angles.items():
 f=n+1;s.frame_set(f)
 arm.rotation_euler=base_rotation.copy();arm.rotation_euler.x+=a;bpy.context.view_layer.update()
 arm.keyframe_insert(data_path='rotation_euler',frame=f)
 if a==0:
  ban.location=base_loc;ban.rotation_euler=base_euler;ban.scale=base_scale
 else:
  ban.matrix_world=arm.matrix_world@base_arm.inverted()@base_banana
 for k in ['location','rotation_euler','scale']:ban.keyframe_insert(data_path=k,frame=f)
 bpy.context.view_layer.update()
 rows.append({'output_ordinal':n,'Brother_left_shoulder_delta_x_rad':a,'banana_world':[[float(v) for v in r] for r in ban.matrix_world]})
# Exact unchanged neutral prior to n139, interpolation between explicit integer keys only.
for o in [arm,ban]:
 for fc in o.animation_data.action.fcurves:
  for kp in fc.keyframe_points:
   if fc.data_path=='hide_render':kp.interpolation='CONSTANT'
   else:kp.interpolation='LINEAR'
s.frame_set(149);bpy.context.view_layer.update()
assert list(arm.rotation_euler)==list(base_rotation)
assert max(abs(a-b) for r,t in zip(ban.matrix_world,base_banana) for a,b in zip(r,t))<1e-6
proof={'previous_native_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'scope':'real R9 unintended actor-to-actor contact n141–145: exact Brother existing left arm trajectory and corresponding existing banana anchor only; return exact n148 base pose. No other actor, art geometry, camera, identity or source-clock edits.','root_cause':'left outstretched cameo arm too close to Redhead rising right arm. Independent signed real mesh penetration .23857058584690094 BU max n143.','rows':rows}
(p/'R10-arm-collision-delta.json').write_text(json.dumps(proof,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)

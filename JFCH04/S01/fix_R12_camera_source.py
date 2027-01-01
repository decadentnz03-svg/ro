"""Source camera-path fit and narrow actual n133 shelf clear fix, data only."""
import bpy,json,hashlib
from mathutils import Vector
from pathlib import Path
p=Path(__file__).resolve().parent;s=bpy.context.scene;src=p/'JFCH04_S01_native.blend';h=lambda q:hashlib.sha256(Path(q).read_bytes()).hexdigest();prev=h(src)
assert prev=='98437b95e77839142ce2e242ce42d13c7002d993c53b8ba093277ac715767de4'
c=bpy.data.objects['Jax / empty fridge'];a=bpy.data.objects['Redhead Left Arm']
keys={118:([-4.2,-6.6,3.0],[1.6,-.3,2.6],39),126:([-4.2,-6.6,3.0],[1.6,-.3,2.6],39),133:([-3.0,-6.6,3.0],[2.8,-.3,2.9],41),141:([-3.0,-6.6,3.0],[3.6,-.8,2.9],41),148:([-2.,-6.5,3.5],[3.95,-.6,2.6],43)}
for n,(loc,look,lens) in keys.items():
 c.location=loc;c.rotation_euler=(Vector(look)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens
 c.keyframe_insert('location',frame=n+1);c.keyframe_insert('rotation_euler',frame=n+1);c.data.keyframe_insert('lens',frame=n+1)
for action in [c.animation_data.action,c.data.animation_data.action]:
 for fc in action.fcurves:
  for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
original={}
for n in range(131,136):s.frame_set(n+1);original[n]=a.rotation_euler.copy()
for n,y in [(132,.04),(133,.12),(134,.04)]:
 s.frame_set(n+1);q=original[n];q.y+=y;a.rotation_euler=q;a.keyframe_insert('rotation_euler',frame=n+1)
for fc in a.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(149);bpy.context.view_layer.update()
(p/'R12-camera-motion-delta.json').write_text(json.dumps({'previous_native_sha256':prev,'scope':'Only final source shot camera keyed n118–148 from source projection anchor fit and n132–134 narrow left arm shelf clearance. Main story and final R11 pose retained. Source camera source-fit approximate based on current native environment; fresh full physical/gait QA and full source review before video.','source_camera_keys':{str(n):{'location':loc,'look':look,'lens':l,'source_reference_ordinal':2*n,'source_pts':n*512}for n,(loc,look,l)in keys.items()},'arm_y_delta':{'132':.04,'133':.12,'134':.04}},indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.filepaths.file_preview_type='NONE';s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True,relative_remap=False)

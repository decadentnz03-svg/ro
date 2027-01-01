"""Only main source framing: early Jax clipping after physical turn. Approved n141/148 untouched."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;p=Path(__file__).resolve().parent;N=Path(bpy.data.filepath);cam=bpy.data.objects['Jax / empty fridge'];old=hashlib.sha256(N.read_bytes()).hexdigest();rows=[]
for n,v in ((118,.19),(126,.22),(133,.105)):
 s.frame_set(n+1);bpy.context.view_layer.update();q=cam.rotation_euler.to_quaternion();f=q@Vector((0,0,-1));r=q@Vector((1,0,0));aim=(f+r*v).normalized();cam.rotation_euler=aim.to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('rotation_euler',frame=n+1);rows.append({'n':n,'source_ordinal':2*n,'native_forward_delta':v,'new_forward':list(aim)})
for fc in cam.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
(p/'R13-early-reframe-delta.json').write_text(json.dumps({'previous_native_sha256':old,'source_reason':'actual early actor bbox right edge1.06 clips source main action; source camera left fridge/center Jax. Only early camera pan to retain actor in frame; n141 and approved n148 exact original pose/camera retained.','keys':rows},indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.filepaths.file_preview_type='NONE';s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(N),compress=True,relative_remap=False)

"""Same F source framing correction before rendering: two seated native actor pair must remain inside frame. No action/seat/rig/light/prop change."""
import bpy as b,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
O=Path(__file__).parent;R=O.parents[1];S=b.context.scene;F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();assert h(F)=='d0ee4e4e412d54d5c1c3b79711192fb8beb8dfe6fca73b4f303224a66af1ef7e'
src=json.load(open(O/'evidence/actual-native-action-contact-camera-track-F.json'));rows=src['actual_rows'];cam=S.camera;cd=cam.data;caps=[o for o in b.data.collections['WH_SCENE01_SOURCE_VFX_CAPTIONS'].objects if o.type=='FONT' and o.name.startswith('WH source native caption')]
def pts():
 return [o.matrix_world@V(v) for n in ['Jax','Brother'] for o in b.data.objects[n].children_recursive if o.type=='MESH' and not o.hide_render for v in o.bound_box]
def rect():
 a=np.array([[p.x,1-p.y] for q in pts() for p in [world_to_camera_view(S,cam,q)]]);return [*a.min(0),*a.max(0)]
proof=[]
for n in range(232,280):
 S.frame_set(n+1);b.context.view_layer.update();old=rect();before=cd.lens;cd.lens=before*.69;cam.rotation_quaternion=cam.rotation_quaternion@Q((1,0,0),math.radians(2));cam.keyframe_insert(data_path='rotation_quaternion',frame=n+1);cd.keyframe_insert(data_path='lens',frame=n+1);b.context.view_layer.update();new=rect();assert new[0]>-.025 and new[2]<1.025,(n,new)
 for o in caps:
  if not o.hide_render:
   ratio=32/cd.lens;o.location.y=1.56*ratio;o.scale=(ratio,)*3
   for a in ('location','scale'):o.keyframe_insert(data_path=a,frame=n+1)
 rows[n]['camera']['world_rotation_quaternion']=list(cam.rotation_quaternion);rows[n]['camera']['lens']=cd.lens;proof.append({'ordinal':n,'source_pts':n*256,'before_native_pair_box':old,'after_native_pair_box':new,'before_lens':before,'after_lens':cd.lens})
for o in [cam,cd,*caps]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
S.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0;out=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-F2.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);src['actual_native_checkpoint_sha256']=h(out);src['actual_rows']=rows;src['actual_F2_source_living_projection']={'input_F_sha256':h(F),'source_target':'Both children complete seated source silhouette; prior F CPU projected width>frame, same actual source camera and native seat/rig. Lens+2 degree aim only.','actual_projection_all48':proof};(O/'evidence/actual-native-action-contact-camera-track-F2.json').write_text(json.dumps(src,indent=2));(O/'evidence/actual-F2-source-living-projection.json').write_text(json.dumps(src['actual_F2_source_living_projection'],indent=2));print('ACTUAL native F2 saved',h(out),'f253',proof[21],flush=True)
exec(compile((O/'export_public_safe_native_F_numeric.py').read_text(),str(O/'export_public_safe_native_F_numeric.py'),'exec'))

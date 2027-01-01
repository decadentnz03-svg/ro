"""Root-authorized mechanical near-camera native caption depth repair only. Every F4 action/body/rig/map/material/prop/camera unchanged."""
import bpy as b,hashlib,json,numpy as np
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
O=Path(__file__).parent;R=O.parents[1];F=Path(b.data.filepath);S=b.context.scene;h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();assert h(F)=='a2d6ef852e3502e4de611619d097966adee0d4cc54f69348b7bdd90ec4fbe988'
src=json.load(open(O/'evidence/actual-native-action-contact-camera-track-F4.json'));cam=S.camera;assert abs(cam.data.clip_start-.035)<.001
caps=[o for o in b.data.collections['WH_SCENE01_SOURCE_VFX_CAPTIONS'].objects if o.type=='FONT' and o.name.startswith('WH source native caption')];assert caps and all(o.parent==cam for o in caps)
def at(n):S.frame_set(n+1);b.context.view_layer.update()
def project(o):
 p=np.array([[q.x,q.y] for v in o.bound_box for q in [world_to_camera_view(S,cam,o.matrix_world@V(v))]]);return [*p.min(0),*p.max(0)]
def trace(n):
 at(n);dg=b.context.evaluated_depsgraph_get();c=cam.matrix_world.translation;rs=[]
 for o in caps:
  if o.hide_render:continue
  target=o.matrix_world.translation;v=target-c;hit,w,normal,face,obj,_=S.ray_cast(dg,c,v.normalized(),distance=v.length+.001)
  rs.append({'font':o.name,'word':o.data.body,'camera_local_caption_depth':float(o.location.z),'native_screen_bbox_xy_bottomup':project(o),'camera_to_caption_distance_m':v.length,'actual_visible_ray_first_hit':obj.name if hit else None,'actual_first_hit_distance_m':float((w-c).length) if hit else None,'actual_obstacle_before_caption':bool(hit and obj.name not in {q.name for q in caps} and (w-c).length<v.length-.004)})
 return {'ordinal':n,'source_pts':n*256,'active_native_caption':rs}
ns=[0,90,144,253,279,300,310,332,350];before=[trace(n) for n in ns];factor=.12;at(0);seen=set()
for o in caps:
 o.location=V(o.location)*factor;o.scale=V(o.scale)*factor
 if o.animation_data and o.animation_data.action:
  ac=o.animation_data.action
  if ac.name in seen:continue
  seen.add(ac.name)
  for fc in ac.fcurves:
   if fc.data_path in ('location','scale'):
    for k in fc.keyframe_points:k.co.y*=factor;k.handle_left.y*=factor;k.handle_right.y*=factor
    fc.update()
after=[trace(n) for n in ns];errs=[]
for q,r in zip(before,after):
 a={x['font']:x for x in q['active_native_caption']};c={x['font']:x for x in r['active_native_caption']};assert a.keys()==c.keys() and a
 for name,x in a.items():
  y=c[name];assert x['word']==y['word'];err=float(np.max(np.abs(np.asarray(x['native_screen_bbox_xy_bottomup'])-np.asarray(y['native_screen_bbox_xy_bottomup']))));errs.append(err);assert err<.00015,(q['ordinal'],name,err);assert not y['actual_obstacle_before_caption'],(q['ordinal'],name,y)
  assert abs(y['camera_local_caption_depth'])>cam.data.clip_start+.045
 print('ACTUAL source near caption projected exact',q['ordinal'],[(x['word'],x['actual_visible_ray_first_hit'],x['actual_obstacle_before_caption']) for x in q['active_native_caption']], '->',[(x['word'],x['actual_visible_ray_first_hit'],x['actual_obstacle_before_caption']) for x in r['active_native_caption']],flush=True)
at(0);b.context.preferences.filepaths.save_version=0;out=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-F4b.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
proof={'actual_input_F4_sha256':h(F),'actual_new_F4b_native_sha256':h(out),'mechanical_only_native_caption_local_location_and_scale_factor':factor,'actual_camera_clip_start':cam.data.clip_start,'actual_projected_screen_bbox_max_abs_error':max(errs),'actual_before_F4_caption_ray':before,'actual_after_F4b_caption_ray':after,'actual_original_native_body_rig_camera_world_poses_props_lights_map_unchanged':True,'no_native_text_word_timing_or_visibility_change':True};src['actual_native_checkpoint_sha256']=h(out);src['actual_F4b_mechanical_native_caption_proof']=proof
(O/'evidence/actual-native-action-contact-camera-track-F4b.json').write_text(json.dumps(src,indent=2));(O/'evidence/actual-F4b-native-caption-near-plane-proof.json').write_text(json.dumps(proof,indent=2));print('ACTUAL F4b native caption only saved',h(out),'max exact projected error',max(errs),flush=True)
exec(compile((O/'export_public_safe_native_F_numeric.py').read_text(),str(O/'export_public_safe_native_F_numeric.py'),'exec'))

"""Narrow actual provider physical blocker correction only: source seated Dad hands, lounge rear wall. No render."""
import bpy as b,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R12,R14=map(Path,sys.argv[sys.argv.index('--')+1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert H(R12)=='e39ca3183a477181b1404e72c09b359c06a4a7af7caf074f1070b992bff09d09';assert H(R14)=='1c0f92cc314aa151df54b9e4c3d6f8ce60d10156f43e64f1f722f68fb48ebc3e'
b.ops.wm.open_mainfile(filepath=str(R12));s=b.context.scene;D=b.data.objects['DAD | R6'];oldarms={}
for f in range(50,54):
 s.frame_set(f);b.context.view_layer.update();oldarms[f]={k:D.pose.bones[k].rotation_quaternion.copy()for k in ('Left Arm','Right Arm')}
b.ops.wm.open_mainfile(filepath=str(R14));s=b.context.scene;O=b.data.objects;D=O['DAD | R6'];p=R14.parent;I=json.loads((p/'inventory.json').read_text());dad=[O[x['object']]for x in I['actors']['DAD | R6']['parts']if O[x['object']].type=='MESH']
def upd():b.context.view_layer.update()
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def state(o,d):
 e=o.evaluated_get(d);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(x.vertices)for x in m.polygons];e.to_mesh_clear();return v,f
rows=[]
# Restore exact previous original forward-source seated arm pose from R12 approved baseline, only last4 native frames.
for f in range(50,54):
 s.frame_set(f)
 for k,v in oldarms[f].items():
  D.pose.bones[k].rotation_quaternion=v;D.pose.bones[k].keyframe_insert('rotation_quaternion',frame=f)
 upd();d=b.context.evaluated_depsgraph_get();mins={k:min(v.z for v in state(O[k],d)[0])for k in ('Left Hand | sculpt','Right Hand | sculpt')}
 assert min(mins.values())>=-1e-5,(f,mins)
 rows.append({'frame':f,'scope':'exact R12 original source seated arm pose','actual_hand_min_z':mins})
# Translate only actual falling Dad root to keep visible head/hair/hands inside room physical rear wall and low plinth.
for f in range(101,119):
 s.frame_set(f);upd();d=b.context.evaluated_depsgraph_get()
 visible=[o for o in dad if not o.hide_render and not o.name.startswith(('R6 | Torso','R6 | Left','R6 | Right'))]
 ymax=max(max((o.evaluated_get(d).matrix_world@Vector(v)).y for v in o.evaluated_get(d).bound_box)for o in visible)
 shift=max(0,ymax-54.92,1.10*smooth((f-101)/8))
 old=D.location.y;D.location.y-=shift;D.keyframe_insert('location',frame=f);upd();d=b.context.evaluated_depsgraph_get()
 after=max(max((o.evaluated_get(d).matrix_world@Vector(v)).y for v in o.evaluated_get(d).bound_box)for o in visible)
 assert after<=54.92001,(f,after)
 rows.append({'frame':f,'scope':'source backward falling whole rig root clearance only; pitch/arms/hair/face unchanged','prior_root_y':old,'delta_y':-shift,'actual_pre_ymax':ymax,'actual_after_ymax':after})
for fc in D.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='CONSTANT'if fc.data_path.endswith('hide_render')else'LINEAR'
(p/'R15-material-physics-delta.json').write_text(json.dumps({'scope':'actual R13 provider exposed wall and floor omitted by local selector. Only source Dad late seated arm keys and final source backward fall root y. R14 exact source genuine20 and approved final n148 untouched. New all-art exact retest before stock.','previous_native_sha256':H(R14),'rows':rows},indent=2)+'\n')
b.context.preferences.filepaths.save_version=0;b.context.preferences.filepaths.file_preview_type='NONE';s.frame_set(1);b.ops.wm.save_as_mainfile(filepath=str(R14),compress=True,relative_remap=False)

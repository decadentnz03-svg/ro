"""Evaluated all 149 native frames, exact fixed actor, all cameras and animated props; no render."""
import bpy,json,sys,hashlib
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;O=bpy.data.objects;out=Path(sys.argv[sys.argv.index('--')+1])
actors=sorted({o.name for root in ('DAD | R6','Redhead') for o in [O[root],*O[root].children_recursive]});cams=sorted(o.name for o in s.objects if o.type=='CAMERA');props=sorted({o.name for root in ('Fridge door semantic hinge','Toothbrush semantic anchor','HELP sign semantic anchor') for o in [O[root],*O[root].children_recursive]})
def hashval(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def matrix(m):return [[round(float(x),8) for x in row] for row in m]
rows={};maxz=-1e9;ceilings=[o for o in s.objects if o.name.endswith(('white ceiling','upper wall closure'))];new=[{'name':o.name,'z_min':min((o.matrix_world@Vector(v)).z for v in o.bound_box)} for o in ceilings]
for n in range(1,150):
 s.frame_set(n);d=bpy.context.evaluated_depsgraph_get()
 def st(name):
  o=O[name].evaluated_get(d);q={'matrix':matrix(o.matrix_world),'render_hidden':o.hide_render,'type':o.type}
  if o.type=='CAMERA':q['lens']=[o.data.type,o.data.lens,o.data.sensor_width,o.data.sensor_fit,o.data.clip_start,o.data.clip_end]
  if o.type=='ARMATURE':q['pose']={b.name:matrix(b.matrix) for b in o.pose.bones}
  if o.type=='MESH':q['material_slots']=[m.material.name if m.material else None for m in o.material_slots]
  if o.type=='FONT':q['body']=o.data.body
  return q
 # actual bounding high water of visible actors/props, excluding rendered hidden facial presets.
 for name in actors+props:
  o=O[name].evaluated_get(d)
  if o.type in {'MESH','FONT'} and not o.hide_render:maxz=max(maxz,max((o.matrix_world@Vector(v)).z for v in o.bound_box))
 rows[str(n)]={'actor':hashval({n:st(n) for n in actors}),'camera':hashval({n:st(n) for n in cams}),'active':s.camera.name,'prop':hashval({n:st(n) for n in props})}
out.write_text(json.dumps({'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'actual_frames':149,'fixed_evaluated':rows,'visible_actor_prop_max_z':maxz,'new_architecture_min_z':new},ensure_ascii=False,indent=1))

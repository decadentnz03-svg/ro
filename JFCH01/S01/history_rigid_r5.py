"""Historical blocking as one actual rigid stage rotation (no relative-grip/pose change)."""
import bpy,json,hashlib,sys
from pathlib import Path
from mathutils import Vector,Matrix
from math import radians
p=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene;O=bpy.data.objects
src=Path(bpy.data.filepath);a=Matrix.Rotation(radians(19),3,'Z');center=Vector((0,1.30,0))
roots=[O['FR01.Grandma'],O['Mom'],O['Paket / Bezug']]
states=[]
# capture all original frame root tracks before changing any evaluated fcurve.
for f in range(235,272):
 s.frame_set(f);states.append((f,[(o,Vector(o.location),tuple(o.rotation_euler)) for o in roots]))
for f,ars in states:
 s.frame_set(f)
 for o,loc,rot in ars:
  o.location=center+a@(loc-center);o.rotation_euler=(rot[0],rot[1],rot[2]+radians(19))
  o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
for o in roots:
 for fc in o.animation_data.action.fcurves:
  if fc.data_path in ('location','rotation_euler'):
   for kp in fc.keyframe_points:
    if 235<=kp.co.x<=271:kp.interpolation='LINEAR'
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
out=p/'R5-history-blocking.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
(p/'R5-history-rigid-transform.json').write_text(json.dumps({'prior_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'current_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'source_scope':'Before birth only source 468..541 / native 235..271. Exact same Grandma/Mother/gift rigid planar transform, rotates stage and gaze perspective as a unit. Existing local articulated hand/parcel poses untouched, no ownership retiming.', 'degrees':19,'world_center_xyz':list(center),'native_roots':[o.name for o in roots], 'why':'Source historical camera is motivated behind Mother and reveals Grandma. Actual unmodified relative pair plus overly oblique same-axis camera hid Grandma. Rotate staging as rigid unit to reveal the right source perspectives without rewriting grip.'},indent=2)+'\n')

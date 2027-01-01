"""Recovered source sign toss and source-native camera fit: physical native only, no reverse/mirror/render."""
import bpy,json,hashlib,math,itertools
from pathlib import Path
from mathutils import Vector,Euler
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;N=Path(bpy.data.filepath);s=bpy.context.scene;O=bpy.data.objects;sign=O['HELP sign semantic anchor'];D=O['DAD | R6'];prior=hashlib.sha256(N.read_bytes()).hexdigest()
I=json.loads((p/'inventory.json').read_text());dad=[O[x['object']]for x in I['actors']['DAD | R6']['parts']if O[x['object']].type=='MESH'and not x['object'].startswith('R6 |')]
def update():bpy.context.view_layer.update()
def smooth(t):t=min(1,max(0,t));return t*t*(3-2*t)
def geom(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(x.vertices)for x in m.polygons];e.to_mesh_clear()
 if not v or not f:return None
 lo=Vector(tuple(min(x[k]for x in v)for k in range(3)));hi=Vector(tuple(max(x[k]for x in v)for k in range(3)));return lo,hi,BVHTree.FromPolygons(v,f,all_triangles=False)
def bad(a,b):
 if a is None or b is None or any(a[1][k]<b[0][k]-1e-6 or b[1][k]<a[0][k]-1e-6 for k in range(3)):return False
 return bool(a[2].overlap(b[2]))
# Sign board source F168 near left top held; after source n95 release, F200 visible overhead then leaves frame.
# Keep world ceiling clearance, actual source toss exits left on horizontal trajectory.
s.frame_set(95);update();start=O['Sign / white board'].matrix_world.translation.copy();sr=sign.rotation_euler.copy();records=[]
for n in range(96,119):
 s.frame_set(n);update();dg=bpy.context.evaluated_depsgraph_get();A={o.name:geom(o,dg)for o in dad if not o.hide_render}
 for o in O:
  if o.type=='MESH' and o.name.startswith(('House 03','Lounge /')) and not o.hide_render:
   A[o.name]=geom(o,dg)
 if n<=101:
  u=smooth((n-95)/6);target=start.lerp(Vector((.10,49.05,6.9)),u);rot=Euler((.32*u,.08*u,.12*u),'XYZ')
 else:
  u=smooth((n-101)/17);target=Vector((.10,49.05,6.9)).lerp(Vector((-4.9,48.75,7.45)),u);rot=Euler((.32+.85*u,.08+.1*u,.12+.5*u),'XYZ')
 # Compute real actual mesh positions at candidate rigid transforms, not render. Search small source-compatible offsets.
 best=None
 for dx,dy,dz in itertools.product((0,-.25,.25,-.5,.5,-.8,.8),(0,-.25,-.5,.25,.5), (0,.18,.35,.52,-.12)):
  pt=target+Vector((dx,dy,dz));sign.rotation_euler=rot;sign.location=pt-rot.to_matrix()@O['Sign / white board'].location;update()
  # actual evaluated geometry (scene's animation isn't re-evaluated without frame change).
  dg=bpy.context.evaluated_depsgraph_get();hits=[];boxes=[geom(O[k],dg)for k in ('Sign / white board','Sign / timber handle')]
  if max(g[1].z for g in boxes) >=8.30:continue
  for g in boxes:
   for name,h in A.items():
    if bad(g,h):hits.append(name)
  if hits:continue
  score=abs(dx)+abs(dy)+abs(dz)
  if best is None or score<best[0]:best=score,sign.location.copy(),pt.copy()
  if score==0:break
 if best is None:raise RuntimeError(('no clear sign toss',n,list(target)))
 sign.location=best[1];sign.rotation_euler=rot;sign.keyframe_insert('location',frame=n);sign.keyframe_insert('rotation_euler',frame=n);records.append({'frame':n,'board_center':list(best[2]),'nominal_source_target':list(target),'actual_collision_free':True})
print('sign trajectory',records[-1],flush=True)
# Recovered actual source camera fit. Kitchen right-wall stays visible and unmodified: camera must remain inside x<7.5.
# Native positions from source exact actor facing, direct source left-right; maintain continuous source shot paths.
fit=json.loads((p/'R13-source-camera-fit.json').read_text());camrows=[]
for r in fit['rows']:
 n=r['n'];c=O[r['camera']];loc=Vector(r['loc']);f=Vector(r['forward']);lens=r['lens']
 if n<53:
  # Keep camera in room and retarget toward current source actor/props. Source cut n25 camera elevated vs first shot.
  oldloc=loc.copy();oldlook=oldloc+f*7
  if loc.x>7.40:loc.x=7.40;lens=max(28,lens*(7.40-3.2)/max(oldloc.x-3.2,4.2))
  if 25<=n<=36:loc.z=max(loc.z,5.0)
  f=(oldlook-loc).normalized()
 elif n<84:
  # Source Dad appears right, toothbrush and vanity left: negative-x physical view (not image mirror).
  loc=Vector((-4.8,21.2,4.1+(n-53)*.006));look=Vector((1.2,25.65,2.6));f=(look-loc).normalized();lens=40
 else:
  # Source actual F168 frontal Dad, F200 wider fall, F234 farther. Push slightly back and zoom progressively wider.
  u=(n-84)/33;loc=Vector((.4,41.0-1.2*u,4.2));look=Vector((.78,50.45,3.5-.75*u));f=(look-loc).normalized();lens=47-10*u
 c.location=loc;c.rotation_euler=f.to_track_quat('-Z','Y').to_euler();c.data.lens=lens
 c.keyframe_insert('location',frame=n+1);c.keyframe_insert('rotation_euler',frame=n+1);c.data.keyframe_insert('lens',frame=n+1)
 camrows.append({'n':n,'source_ordinal':2*n,'source_pts':512*n,'name':c.name,'loc':list(loc),'forward':list(f),'lens':lens})
for c in [O[x]for x in I['cameras']if x!='Jax / empty fridge']:
 for ac in (c.animation_data.action,c.data.animation_data.action):
  for fc in ac.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
for fc in sign.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='CONSTANT'if fc.data_path.endswith('hide_render')else 'LINEAR'
(p/'R13-sign-camera-delta.json').write_text(json.dumps({'prior_native':prior,'source_sign_toss':records,'camera_keys':camrows,'scope':'source native camera no flip/reverse. R12 exact approved final camera unchanged. Actual sign/architecture candidate collision checks, saved-native independent retest required.'},indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.filepaths.file_preview_type='NONE';s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(N),compress=True,relative_remap=False)

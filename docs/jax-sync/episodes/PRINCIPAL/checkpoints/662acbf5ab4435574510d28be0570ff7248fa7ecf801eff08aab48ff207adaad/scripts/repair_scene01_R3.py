"""Whole semantic scene source-directed R3 after actual R2b anchor review.
Only source readability/landmarks/opening grip and glint corrections; preserve actual native body and packed Misc; no per-angle gate or source audio. Save, backup before render.
"""
import bpy as b, math, json, hashlib
from pathlib import Path
from mathutils import Vector as V, Euler
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';S=b.context.scene
l=json.loads((P/'scene-ledger-recovery.json').read_text());a=l['scenes'][0]['v1_attempts'][-1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert a['attempt_started_utc'] and a['authorization']['review']['decision']=='PASS' and not a['voided_utc'] and sha(P/a['receipt']['path'])==a['receipt']['sha256']
assert Path(b.data.filepath).name=='scene01-native-R2b.blend' and S.eevee.use_shadows
b.context.preferences.filepaths.save_version=0
# R2b direct source/native measurements: source f0 ceiling 219/215/205 vs current 151/152/148;
# mint 163/196/193 vs current112/139/136. Reverse ceiling even dimmer. Target physical surfaces,
# not blanket exposure or brightening white hair. Local emitters are aimed away from actor heads.
def aim(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,loc,target,w,size,ysize,c):
 d=b.data.lights.new(n,'AREA');d.shape='RECTANGLE';d.energy=w;d.size=size;d.size_y=ysize;d.color=c;d.use_shadow=True
 if hasattr(d,'use_shadow_jitter'):d.use_shadow_jitter=False
 o=b.data.objects.new(n,d);S.collection.objects.link(o);o.location=loc;aim(o,target);return o
front=b.data.objects['Source soft large frontal diffuse'];front.data.energy=435;front.location.z=5.45;aim(front,(0,0,3.35))
b.data.lights['Source side diffuse'].energy=155
b.data.lights['Source warm ceiling fill'].energy=235
b.data.lights['Source local lower mint diffuse'].energy=96
b.data.lights['Source localized reverse wall diffuse'].energy=52
area('Source R3 upward ceiling-only room diffuse',(0,-.45,6.70),(0,.2,8.78),205,4.35,2.5,(1,.97,.92))
area('Source R3 upper mint cabinet diffuse',(0,.75,6.2),(0,3.55,6.45),146,5.8,2.2,(.96,.99,1))
area('Source R3 low cream tile diffuse',(0,-1.15,1.12),(0,.0,0),56,5.0,2.3,(1,.96,.88))
# Same authored source clock assembly: actual R2b partial occlusion by cupboard, never float in front of wall.
# Shift whole clock left enough to expose red rim / clock hands in reverse source; all parts remain wall-mounted.
for o in S.objects:
 if o.name.startswith(('Source red wall clock bezel','Source white clock face','Source clock minute hand','Source clock hour hand','Source red clock pin')):o.location.x-=.42
# Reverse source show's taller fridge and actual red heart prior to haircut. Existing complete fridge assembly
# is shifted modestly into this same stage (no source-shot visibility toggles).
for o in S.objects:
 if o.name.startswith(('White kitchen fridge body','Fridge separate source door','Fridge actual vertical handle','Fridge source red heart magnet')):
  o.location.x+=.25;o.location.z*=1.065
  if not o.name.startswith('Fridge source red heart magnet'):o.scale.z*=1.065
# P02 source framing face x ~.31; actual R2b x~.25. Pan existing native camera left modestly,
# leaving lens and source camera hard cut/temporal motion unchanged, helping actual cuff and left fridge.
cam=b.data.objects['Scene01 P02 native camera'];cam.animation_data.action.fcurves.find('rotation_euler',index=2)
for f,target in [(72,(-.18,.02,4.48)),(129,(-.21,.02,4.53))]:
 S.frame_set(f);aim(cam,target);cam.keyframe_insert('rotation_euler',frame=f)
for fc in cam.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
# Initial source Mom face remains legible above her native raised clipper hand. Jax's free right arm
# sits close to his body rather than blocking her blue sleeve. No new pivot, no wrist, no resizing.
jr=b.data.objects['Jax Right Arm'];jr.rotation_mode='XYZ';jr.rotation_euler=tuple(math.radians(x) for x in (-5,-7,-3))
# The source clipper grip must stay native exactly. Rotate pre-pivot existing shoulder modestly to let
# face read, matching source diagonal sleeve. Existing rear-crown shave control f73+ untouched.
marm=b.data.objects['Mom Left Arm'];mom=b.data.objects['Mom'];mhead=b.data.objects['Mom Head'];clip=b.data.objects['P-CLIPPER']
for f in range(73):
 S.frame_set(f);marm.rotation_mode='QUATERNION';marm.rotation_quaternion=Euler(tuple(math.radians(x) for x in (-37,190,-13)),'XYZ').to_quaternion();marm.keyframe_insert('rotation_quaternion',frame=f)
for fc in marm.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
# The separate source payoff glint visible f121–129 is wide, not a tiny spike in profile. Native geometric
# glint only faces camera (not a face pixel/material); source timing untouched.
gl=b.data.objects['Source crown shine separate VFX'];gl.animation_data_clear();gl.location=(0,-.07,.66);gl.rotation_mode='QUATERNION'
for f in [0,120]+list(range(121,130)):
 S.frame_set(f);b.context.view_layer.update();cam_now=b.data.objects['Scene01 P01 native camera'] if f<72 else cam
 gscale=0 if f<121 else .64+(f-121)*.22
 gl.scale=(gscale,)*3;gl.keyframe_insert('scale',frame=f)
 q=(cam_now.matrix_world.translation-gl.matrix_world.translation).normalized().to_track_quat('-Y','Z');gl.rotation_quaternion=gl.parent.matrix_world.to_quaternion().inverted()@q;gl.keyframe_insert('rotation_quaternion',frame=f)
for fc in gl.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
S.frame_set(0);S.camera=b.data.objects['Scene01 P01 native camera'];b.context.view_layer.update()
# Exact actual unchanged native body count/pivot structure, source actor IDs and expression channel
# remain subject to separate evaluated readback all130, never auto approve from authoring script.
assert b.data.objects['Jax']['qa_actor_id']=='JAX' and mom['qa_actor_id']=='MOM' and clip.parent==marm
assert b.data.objects['Jax | Head'].active_material.node_tree.nodes['Native Misc'].image.packed_file
out=O/'scene01-native-R3.blend';assert not out.exists();b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
(O/'R3-repair-record.json').write_text(json.dumps({'actual_base_R2b_native_sha256':'0d3a8bd117282cd49168414b0a431c0365008b32494c957bae62332125d13f14','new_native_sha256':sha(out),'source_R2b_review_actual':True,'source_lighting_roi_approx':{'f0_source_ceiling':[219,215,205],'f0_R2b_ceiling':[151,152,148],'f0_source_mint':[163,196,193],'f0_R2b_mint':[112,139,136]},'changes':['physical separate upward and wall/floor diffuse, small lower front fill','same wall-clock whole assembly moved left and fridge assembly slightly taller','same reverse camera small left pan, unchanged source lens/timing','same native free arm held closer to torso and opening clipper shoulder diagonal; grip and f73+ crown sequence unchanged','same independent source glint faces camera from f121, wider source payoff'],'producer_unapproved_candidate':True},indent=2))
print('ACTUAL R3 save-only source correction',sha(out),flush=True)

"""Material R3 correction from actual source comparisons: balance identified local hotspots only,
source-visible fridge heart and hair arc passes behind left face at f110, same native body/rig/Misc.
Preserve current approved whole-scene START, do not overwrite actual R3 rejected checkpoint.
"""
import bpy as b, json,hashlib
from pathlib import Path
from mathutils import Vector as V
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';S=b.context.scene
l=json.loads((P/'scene-ledger-recovery.json').read_text());a=l['scenes'][0]['v1_attempts'][-1];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert a['attempt_started_utc'] and not a['voided_utc'] and sha(P/a['receipt']['path'])==a['receipt']['sha256'];assert Path(b.data.filepath).name=='scene01-native-R3.blend';b.context.preferences.filepaths.save_version=0
# Actual R3 f0 ceiling [255,255,255], source [219,215,205], R2b [151,152,148];
# upper mint actual [211,255,247], source [163,196,193], R2b [112,139,136].
# Linear light increments not RGB increments; keep wide sources close to target without broad clipping.
def aim(o,p):o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
front=b.data.objects['Source soft large frontal diffuse'];front.data.energy=365;front.location.z=6.10;aim(front,(0,0,3.35))
b.data.lights['Source side diffuse'].energy=140;b.data.lights['Source warm ceiling fill'].energy=225;b.data.lights['Source local lower mint diffuse'].energy=86
up=b.data.objects['Source R3 upward ceiling-only room diffuse'];up.data.energy=90;up.data.size=5.7;up.data.size_y=3.15;up.location.z=6.45;aim(up,(0,.2,8.78))
wall=b.data.objects['Source R3 upper mint cabinet diffuse'];wall.data.energy=55;wall.data.size=6.4;wall.data.size_y=2.5;wall.location.y=.50;aim(wall,(0,3.55,6.45))
b.data.lights['Source R3 low cream tile diffuse'].energy=35
assert S.eevee.use_shadows and S.view_settings.exposure==0
# Source red heart magnet remains same true mesh on existing fridge door, but recover visible source landmark.
mag=b.data.objects['Fridge source red heart magnet'];mag.location.x+=.68
# Actual f110 R3 unique original native hair/blob on left, but it encroaches left eye in current camera.
# Source crown-cleared flight travels behind head; shift existing assembly deeper only after f100.
# No new hair asset/second tail, unchanged release f79, detached f97, same native cluster.
h=b.data.objects['Jax original hair and blob tracked attachment'];cam=b.data.objects['Scene01 P02 native camera'];old=[]
for f in range(97,130):
 S.frame_set(f);b.context.view_layer.update();d=0 if f<=100 else min(.42,(f-100)*.042);forward=cam.matrix_world.to_quaternion()@V((0,0,-1));old.append((f,h.location.copy()+forward*d))
for f,p in old:h.location=p;h.keyframe_insert('location',frame=f)
for fc in h.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='CONSTANT' if 'influence' in fc.data_path else 'LINEAR'
S.frame_set(0);S.camera=b.data.objects['Scene01 P01 native camera'];b.context.view_layer.update()
path=O/'scene01-native-R3b.blend';assert not path.exists();base=sha(Path(b.data.filepath));b.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
(O/'R3b-repair-record.json').write_text(json.dumps({'base_actual_R3_sha256':base,'R3b_actual_sha256':sha(path),'actual_earlier_anchor_measurements':{'f0_ceiling_source':[219,215,205],'f0_ceiling_R3':[255,255,255],'f0_mint_source':[163,196,193],'f0_mint_R3':[211,255,247]},'physical_source_light_delta':'localized spread and energy moderated, no global exposure/face/body identity changes; physical shadows retained','source_hair_flight':'same original assembly shifts deeper only f101+, source f100 native bald payoff unchanged','fridge_heart':'same mesh physically on door, not visibility toggle','producer_unapproved_candidate':True},indent=2))
print('ACTUAL R3b save-only native',sha(path),flush=True)

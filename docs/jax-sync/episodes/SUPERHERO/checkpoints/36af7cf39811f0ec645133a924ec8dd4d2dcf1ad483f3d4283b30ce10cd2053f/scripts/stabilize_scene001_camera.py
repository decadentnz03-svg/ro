"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Within current BUILD: prevent known source diagnostic contamination camera jumps before actual visual preview."""
from pathlib import Path
import bpy as b,sys,math,json,hashlib,numpy as np
from mathutils import Vector as V
E=Path(__file__).resolve().parents[1];N=E/'scene001';L=json.loads((E/'SUPERHERO-recovery-scene-ledger.json').read_text());assert L['scenes'][0]['v1_attempts'][0]['attempt_started_utc']
old=N/'SCENE001-recovery-V1-native-R1.blend';proof=json.loads((N/'native-build-R1-proof.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(old)==proof['native_scene_sha256']
b.ops.wm.open_mainfile(filepath=str(old),use_scripts=False);S=b.context.scene;cam=S.camera;data=cam.data
orig={x['ordinal']:np.array(x['parameters'],float) for x in proof['camera_track']}
rows=[]
def pxy(eye,yaw,pitch,F,p):
 d=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)]);r=np.array([math.cos(yaw),-math.sin(yaw),0]);u=np.cross(r,d);p=np.array(p)-np.array(eye);z=p@d;return np.array([270+F*(p@r)/z,480-F*(p@u)/z])
def stable_fit(eye,yaw,ytop,ybottom,guess_F):
 # Source face crown/chin projection; source exact current camera orientation physically coherent.
 q=np.array([-0.1,guess_F],float)
 targets=np.array([ytop,ybottom])
 def f(x):return np.array([pxy(eye,yaw,x[0],x[1],p)[1] for p in [(0,-.15,5.46),(0,-.53,4.06)]])-targets
 for _ in range(25):
  v=f(q);j=np.column_stack(((f(q+[.0004,0])-v)/.0004,(f(q+[0,.5])-v)/.5));dq=np.linalg.lstsq(j,-v,rcond=None)[0]
  q+=np.clip(dq,[-.07,-150],[.07,150]);q=np.clip(q,[-.7,500],[.45,2600])
  if np.linalg.norm(dq)<.002:break
 return np.array([*eye,yaw,q[0],q[1]])
D=json.loads((E/'source-spec/SCENE001-recovery-source-landmark-diagnostics.json').read_text())['frames']
# Source f54→55 is intentionally sharp; hold camera above native head as source frontal angle thereafter.
keys4={55:stable_fit((0,-8.2,6.05),0,272,473,1000),66:stable_fit((0,-7.9,5.97),0,235,480,1100)}
# Source f85→89 actual pushed close from left then stable slight forward. Historic actual source camera-direction values only; current source head landmarks refit for new native.
lenskeys={85:((-5.06,-18.58,8.42),278,448),86:((-3.69,-14.21,6.82),218,436),87:((-3.42,-13.21,6.52),183,432),89:((-3.34,-12.95,6.37),184,431),95:((-3.31,-12.88,6.33),194,431),101:((-3.31,-12.88,6.33),183,419)}
keys6={}
for f,(eye,t,c) in lenskeys.items():
 yaw=math.atan2(-eye[0],-eye[1]);keys6[f]=stable_fit(eye,yaw,t,c,1800)
def interpolate(keys,f):
 lo=max(x for x in keys if x<=f);hi=min(x for x in keys if x>=f);t=(f-lo)/(hi-lo) if hi!=lo else 0
 return keys[lo]*(1-t)+keys[hi]*t
for f in range(102):
 q=orig[f].copy()
 if 55<=f<=66:q=interpolate(keys4,f)
 if 67<=f<=84:
  # True source steady approach with small f79→80 impact; do not trust dark piano / shadow mask fit at those ordinals.
  t=(f-67)/17;q=orig[67]*(1-t)+orig[84]*t
  if f==79:q[2]+=.06;q[4]-=.004
  if f==80:q[2]-=.05;q[4]+=.003
 if 85<=f<=101:q=interpolate(keys6,f)
 x,y,z,yaw,pitch,F=q;cam.location=(x,y,z);cam.rotation_euler=V((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch))).to_track_quat('-Z','Y').to_euler();data.lens=F*36/540
 cam.keyframe_insert(data_path='location',frame=f+1);cam.keyframe_insert(data_path='rotation_euler',frame=f+1);data.keyframe_insert(data_path='lens',frame=f+1);rows.append(dict(ordinal=f,parameters=q.tolist(),world_eye=list(cam.location),lens_mm=data.lens))
for act in b.data.actions:
 for fc in act.fcurves:
  if fc.data_path in ('location','rotation_euler','lens'):
   for p in fc.keyframe_points:p.interpolation='LINEAR'
b.context.preferences.filepaths.save_version=0;S.frame_set(1);b.ops.file.pack_all()
out=N/'SCENE001-recovery-V1-native-R2.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
proof.update(native_scene_sha256=sha(out),native_scene_bytes=out.stat().st_size,camera_track=rows,prior_native_r1_sha256=sha(old),camera_correction='Source exact source visual anchor/camera smooth 55–66, 67–84 with source impact, 85–101 fixed source angled-left direction and no per-frame confused confetti/piano segmentation. No changes to actual actor pose or native set/props; no visual PASS claimed.')
(N/'native-build-R2-proof.json').write_text(json.dumps(proof,indent=2));print('STABLE NATIVE SCENE R2',out,sha(out),out.stat().st_size)

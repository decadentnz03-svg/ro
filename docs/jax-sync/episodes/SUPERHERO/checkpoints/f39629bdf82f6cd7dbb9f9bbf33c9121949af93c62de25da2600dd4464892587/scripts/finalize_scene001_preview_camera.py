"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Actual R2-source repair coherent camera staging; no extra body/face modifications."""
from pathlib import Path
import bpy as b,math,json,hashlib,numpy as np
from mathutils import Vector as V
E=Path(__file__).resolve().parents[1];N=E/'scene001';old=N/'SCENE001-recovery-V1-native-R3.blend'
proof=json.loads((N/'native-build-R3-proof.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(old)==proof['native_scene_sha256']
b.ops.wm.open_mainfile(filepath=str(old),use_scripts=False);S=b.context.scene
for n in ['Hero Misc 130','Hero Misc 16','Hero Misc 139','Statue Misc 139']:
 im=b.data.images[n];assert im.packed_file,n
 if n.startswith('Hero'):assert im.use_fake_user,n
print('ACTUAL CLEAN REOPEN MISC all required packed native',flush=True)
p=b.data.objects['SOURCE PHYSICAL HERO DISPLAY'];p.location.z=29.4;p.scale=(3.42,)*3
for n in ['OUR HERO source physical title','OUR HERO source physical title source outline']:b.data.objects[n].location.z=21.4
o=b.data.objects['Source physical portrait directional face and board shadow'];o.rotation_euler=(V((0,22,29.4))-o.location).to_track_quat('-Z','Y').to_euler()
o=b.data.objects['Source physical portrait warm neutral face fill'];o.rotation_euler=(V((0,21,29.4))-o.location).to_track_quat('-Z','Y').to_euler()
# Physical source before-impact shadow: light rays cross actual falling piano world y3.023/z16.5 on f77 toward gold chest.
# Receiver only original source sculpture; physical actual object occludes this light. No overlay.
o=b.data.objects['Source sculpture soft broad neutral fill'];o.location=(0,-10,28);o.rotation_euler=(V((0,13.5,11.2))-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=4000;o.data.size=6
# Manual coherent source camera tracks using real-world geometry and original observed source framing anchors; avoid underdetermined color box solve.
orig={r['ordinal']:np.array(r['parameters'],float) for r in proof['camera_track']}
def view(x,y,z,F,pitch):
 yaw=math.atan2(-x,21-y)
 return np.array([x,y,z,yaw,pitch,F],float)
k2={16:view(-4.5,2.0,13.4,920,.582),19:view(-3.8,2.5,13.0,1040,.608),28:view(-1.65,2.75,13.1,1080,.614)}
k3={29:np.array([.10,1.60,2.50,-.006,.630,925]),41:np.array([.05,2.20,2.20,-.004,.647,960]),53:np.array([0,2.60,1.95,0,.665,995])}
def interp(k,f):
 a=max(x for x in k if x<=f);c=min(x for x in k if x>=f);t=(f-a)/(c-a) if a!=c else 0
 return k[a]*(1-t)+k[c]*t
cam=S.camera;cd=cam.data;rows=[]
for f in range(102):
 q=orig[f].copy()
 if 16<=f<=28:q=interp(k2,f)
 if 29<=f<=53:q=interp(k3,f)
 x,y,z,yaw,pitch,F=q;cam.location=(x,y,z);cam.rotation_euler=V((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch))).to_track_quat('-Z','Y').to_euler();cd.lens=F*36/540
 cam.keyframe_insert(data_path='location',frame=f+1);cam.keyframe_insert(data_path='rotation_euler',frame=f+1);cd.keyframe_insert(data_path='lens',frame=f+1);rows.append(dict(ordinal=f,parameters=q.tolist(),world_eye=list(cam.location),lens_mm=cd.lens))
for ac in [cam.animation_data.action,cd.animation_data.action]:
 for fc in ac.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
S.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
out=N/'SCENE001-recovery-V1-native-R4.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
proof.update(native_scene_sha256=sha(out),native_scene_bytes=out.stat().st_size,camera_track=rows,prior_native_r3_sha256=sha(old),source_preview_camera='Physical camera ahead of Hero, deliberate stable billboard low-to-level and source upward statue angles; manual source geometry coherent replacement of noisy extreme solver positions before visual retest. Local physical statue fill direction set to cast real piano precursor. Native body and face unchanged from R3. Actual clean reopen of all required packed source Misc passed.')
(N/'native-build-R4-proof.json').write_text(json.dumps(proof,indent=2));print('R4 NATIVE SAVE',sha(out),out.stat().st_size,flush=True)

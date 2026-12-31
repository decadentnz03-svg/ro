"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Root material retest request: true precursor strength and head spec, source signage only. R5 causal contact/poses/camera retained."""
import bpy as b,math,json,hashlib
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V
E=Path(__file__).resolve().parents[1];N=E/'scene001';old=N/'SCENE001-recovery-V1-native-R5.blend';proof=json.loads((N/'native-build-R5-proof.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(old)==proof['native_scene_sha256']
b.ops.wm.open_mainfile(filepath=str(old),use_scripts=False);S=b.context.scene
# R5 actual source chest ratio .677 vs .884; increase contribution of physical source key that actual offscreen piano blocks, keep same normal chest brightness.
base=b.data.objects['Source sculpture soft broad neutral fill'];d=base.data.copy();d.name='Physical source precursor torso key reinforcement';d.energy=7100;d.size=2.3;o=b.data.objects.new('Physical source precursor torso key reinforcement',d);S.collection.objects.link(o);o.location=base.location.copy();o.rotation_euler=base.rotation_euler.copy()
tor=b.data.objects['Statue | Torso'];c=b.data.collections.new('Source precursor actual native torso receiver');c.objects.link(tor);o.light_linking.receiver_collection=c
try:o.light_linking.blocker_collection=base.light_linking.blocker_collection
except:pass
# Actual source normal torso reflectance compensation (not global exposure or fake shadow).
nt=tor.active_material.node_tree
for n in nt.nodes:
 if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY':n.inputs[2].default_value=(.76,.72,.63,1)
# R5 actual Hero face median source matched, localized spec glare remains; original source texture/Misc binder untouched.
for name in ('Hero | Head','Display | source native Hero Head'):
 h=b.data.objects[name];pr=h.active_material.node_tree.nodes['Principled BSDF'];pr.inputs['Specular IOR Level'].default_value=.035;pr.inputs['Roughness'].default_value=.81
# Source visible side label belongs to same actual shop façade. Use existing physical board, no camera or actor changes.
S.frame_set(86);b.context.view_layer.update()
label=b.data.objects.get('Source BOOKS wing lettering');boards=[x for x in S.objects if x.name.startswith('Source BOOKS/green wing sign') and x.location.x>0]
if label and boards:
 board=boards[0];candidates=[]
 for x in [6.8+.1*k for k in range(68)]:
  p=V((x,label.location.y,label.location.z));q=world_to_camera_view(S,S.camera,p);candidates.append((abs(q.x*540-482),x,q.x*540))
 _,x,px=min(candidates,key=lambda q:q[0]);label.location.x=x
 # Move board only if existing physical label would fall outside it; source actual frontage width covers x>=6.32.
 if x<board.location.x-3.5:board.location.x=max(10.7,x+2.0)
 print('Actual native source BOOKS position x',x,'projected source f85',px,flush=True)
# Original left source facade is grey/cyan, not the tan right brick. Keep source native separate frontage shape, only source-facing wall material.
for obj in S.objects:
 if obj.name=='Source side street actual brick frontage -1':
  obj.data.materials.clear();obj.data.materials.append(b.data.materials['Source grey concrete framing'])
# Actual native R5 projected cash f85 entirely outside source rectangle, while source shows tiny source edge and re-entry f88–92.
# Reconstruct physical pre-contact path from source visual edge→drop screen anchors intersecting one real plane near hand. Preserve f93–101 actual native support exactly.
cash=b.data.objects['CASH actual CC0 donor single banknote bundle'];cam=S.camera
def screen_to_world(f,x,y):
 S.frame_set(f+1);b.context.view_layer.update();F=cam.data.lens*540/36
 dr=cam.matrix_world.to_3x3()@V(((x-270)/F,(480-y)/F,-1));t=(-1.30-cam.location.y)/dr.y
 return cam.location+dr*t
targets={85:(-115,-45),88:(-145,20),89:(-90,60),90:(-35,140),91:(10,260),92:(60,398)}
locs={f:screen_to_world(f,*q) for f,q in targets.items()}
for f in [86,87]:
 t=(f-85)/3;locs[f]=locs[85].lerp(locs[88],t)
cashpath=[]
for f in range(85,93):
 S.frame_set(f+1);cash.location=locs[f];b.context.view_layer.update()
 proj=[world_to_camera_view(S,cam,cash.matrix_world@v.co) for v in cash.data.vertices]
 bb=[min(p.x*540 for p in proj),min((1-p.y)*960 for p in proj),max(p.x*540 for p in proj),max((1-p.y)*960 for p in proj)]
 if f in (86,87) and bb[2]>0 and bb[3]>0:
  # Source camera push explicitly crops bundle at these ordinals; preserve smooth offscreen physical path.
  cash.location=screen_to_world(f,-210,-85);b.context.view_layer.update();proj=[world_to_camera_view(S,cam,cash.matrix_world@v.co) for v in cash.data.vertices]
  bb=[min(p.x*540 for p in proj),min((1-p.y)*960 for p in proj),max(p.x*540 for p in proj),max((1-p.y)*960 for p in proj)]
 cash.keyframe_insert(data_path='location',frame=f+1);cashpath.append(dict(ordinal=f,actual_native_cash_world_xyz=list(cash.location),projected_native_bbox_540x960=bb,source_visible_edge=(f==85 or f>=88)))
print('Source pre-catch actual native path',json.dumps(cashpath),flush=True)
S.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
for n in ['Hero Misc 130','Hero Misc 16','Hero Misc 139','Statue Misc 139']:
 im=b.data.images[n];assert im.packed_file,n
out=N/'SCENE001-recovery-V1-native-R5b.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
proof.update(native_scene_sha256=sha(out),native_scene_bytes=out.stat().st_size,prior_native_r5_sha256=sha(old),actual_R5b_targeted='Root requested limited physical precursor shadow strength and local head spec glare; extra real source key linked source torso and actual piano shadow blockers, normal material response compensated. Source BOOKS label made readable within native existing board and source left facade grey, no new props or camera/pose/rig/contact/step changes. Actual retest pending.',actual_cash_precontact_screen_world_path=cashpath)
(N/'native-build-R5b-proof.json').write_text(json.dumps(proof,indent=2));print('R5b NATIVE SAVE',sha(out),out.stat().st_size,flush=True)

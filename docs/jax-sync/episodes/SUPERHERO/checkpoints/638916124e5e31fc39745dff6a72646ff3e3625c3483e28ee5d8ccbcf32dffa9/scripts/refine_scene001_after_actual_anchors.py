"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Same whole-scene BUILD1, actual R2 source review repair, not a formal shot gate."""
import sys,json,hashlib,math
from pathlib import Path
import bpy as b,numpy as np
from mathutils import Vector as V
E=Path(__file__).resolve().parents[1];N=E/'scene001';P=E/'preflight';R=E/'repo'
L=json.loads((E/'SUPERHERO-recovery-scene-ledger.json').read_text());assert L['scenes'][0]['v1_attempts'][0]['attempt_started_utc']
old=N/'SCENE001-recovery-V1-native-R2.blend';proof=json.loads((N/'native-build-R2-proof.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(old)==proof['native_scene_sha256']
# Canonical existing Misc binder, same source PNGs and projection, no new face layers.
sys.path.insert(0,str(R/'lab/v2'));import face
face.tracks={'Hero':[(0,130),(54,16),(67,130),(85,139)]};panel=face.open_panel(P/'face-input')
b.ops.wm.open_mainfile(filepath=str(old),use_scripts=False);S=b.context.scene
head=b.data.objects['Hero | Head'];anchor=next(o for o in head.parent.children if o.name.startswith('Face'));flags={o.name:o.hide_render for o in anchor.children};old130=b.data.images['Hero Misc 130'];old130.use_fake_user=True
change=face.attach(panel)
for n,v in flags.items():b.data.objects[n].hide_render=v
for f in [54,85]:
 change(f);im=head.active_material.node_tree.nodes.active.image;assert im.name.startswith('Hero Misc '+('16' if f==54 else '139'))
 if not im.packed_file:im.update();im.pack()
 im.use_fake_user=True
 assert im.packed_file
# Reuse actual already native-binder packed 130; static billboard original remains separate.
head.active_material.node_tree.nodes.active.image=old130
for n in ['Hero Misc 130','Hero Misc 16','Hero Misc 139','Statue Misc 139']:
 im=b.data.images[n];im.use_fake_user=True;assert im.packed_file,n
# Source exact original f0/f15 shows title only; physical portrait above plaque/crop. In f16–53 source camera sees billboard and statue only.
p=b.data.objects['Physical black frame billboard'];p.location.z=27.6;p.scale.z=15.25/9.5
p=b.data.objects['Physical yellow title panel'];p.location.z=27.6;p.scale.z=14.86/9.05
for n in ['OUR HERO source physical title','OUR HERO source physical title source outline']:
 p=b.data.objects[n];p.location.z=22.48;p.data.size=2.68
p=b.data.objects['SOURCE PHYSICAL HERO DISPLAY'];p.location.z=31.0;p.scale=(2.95,)*3
# Continue native glass facade upwards; source original f16–53 has glass to top, no blank sky.
o=b.data.objects['Source city glass central building'];o.location.z=33;o.scale.z=1.5
pane=b.data.objects['Glazing source pane']
for ix in range(-8,9):
 for iz in range(15,24):
  q=pane.copy();q.name='Source upper glass continuation';S.collection.objects.link(q);q.location=(ix*2.13,22.44,3.75+iz*2.58)
for o in S.objects:
 if o.name.startswith('Thin vertical window division'):o.scale.z=1.55;o.location.z=33
proto=b.data.objects['Thin horizontal window division']
for iz in range(16,25):
 q=proto.copy();q.name='Source upper horizontal grid';S.collection.objects.link(q);q.location=(0,22.38,2.46+2.58*iz)
# Source monument support physical floor covers entire source native sculpture feet; no abrupt grey facade.
grey=b.data.materials['Source lit pale concrete'];terr=b.data.objects['Source elevated terrace under statue'];terr.data.materials.clear();terr.data.materials.append(grey)
# actual flat deck z2.881 for monument native evaluated soles + source gentle paved approach
z=2.881;vz=[(x,y,h) for h in (0,z) for y in (12.35,13.55) for x in (-15.5,15.5)]
me=b.data.meshes.new('Source physical monument deck');me.from_pydata(vz,[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]);me.update();o=b.data.objects.new('Source monument actual front foot support deck',me);S.collection.objects.link(o);o.data.materials.append(grey)
v=[(-15.5,5.4,0),(15.5,5.4,0),(-15.5,12.36,0),(15.5,12.36,0),(-15.5,12.36,z),(15.5,12.36,z)]
me=b.data.meshes.new('Source sloping plaza approach');me.from_pydata(v,[],[(0,1,3,2),(0,4,5,1),(2,3,5,4),(0,2,4),(1,5,3)]);me.update();o=b.data.objects.new('Source pale paved gentle approach replaces visible retaining face',me);S.collection.objects.link(o);o.data.materials.append(grey)
# Source BlueFan edge source head readable; no scaling, only source staging native root and held sign.
u=b.data.objects['BlueFan'];u.location.x-=.45
# Source source first shot left sign smaller/cropped, source hold preserved by native joint.
for name,delta in [('BlondeFan source flat sign',.87),('BlondeFan actual sign letters',.87),('BlueFan source flat sign',.83),('BlueFan actual sign letters',.83)]:
 q=b.data.objects.get(name)
 if q:q.scale.x*=delta;q.scale.z*=delta
# Keep source black jacket/zipper native atlas, reduce broad material grey reflection.
for n in ['Torso','Left Arm','Right Arm','Left Leg','Right Leg']:
 o=b.data.objects['Hero | '+n];pr=o.active_material.node_tree.nodes.get('Principled BSDF');pr.inputs['Specular IOR Level'].default_value=.16;pr.inputs['Roughness'].default_value=.61
# Source gold actual bright foil source; keep original atlas/material identity color and true local shadows.
for m in b.data.materials:
 if m.name.startswith('Statue source foil response'):
  nt=m.node_tree;pr=nt.nodes['Principled BSDF'];src=pr.inputs['Base Color'].links[0].from_socket
  mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;mult.inputs[2].default_value=(1.47,1.33,1.04,1);nt.links.new(src,mult.inputs[1]);nt.links.new(mult.outputs[0],pr.inputs['Base Color']);pr.inputs['Metallic'].default_value=.06;pr.inputs['Roughness'].default_value=.49
# Glass source actual lighter cyan, preserve same source architectural layout.
m=b.data.materials['Source pale blue glass panel'];pr=m.node_tree.nodes['Principled BSDF'];pr.inputs['Base Color'].default_value=tuple((int('adcee1'[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def area(n,loc,target,energy,size,col,receivers=None):
 d=b.data.lights.new(n,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=col;d.use_shadow=True;o=b.data.objects.new(n,d);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
 if receivers:
  try:
   c=b.data.collections.new(n+' source receiver')
   for r in receivers:c.objects.link(r)
   o.light_linking.receiver_collection=c
  except Exception as ex:print('local shadow fill receiver',str(ex))
 return o
area('Source sculpture soft broad neutral fill',(0,5,19),(0,13.5,11.2),1100,10,(1,.98,.92),[o for o in b.data.objects['Statue'].children_recursive if o.type=='MESH'])
area('Source physical portrait warm neutral face fill',(0,10,30),(0,21,31),1050,9,(1,.99,.96),[o for o in b.data.objects['SOURCE PHYSICAL HERO DISPLAY'].children_recursive if o.type=='MESH'])
# Maintain actual original physical portrait directional cast shadow after billboard raised.
o=b.data.objects['Source physical portrait directional face and board shadow'];o.location.z+=5.4;o.rotation_euler=(V((0,22,30.7))-o.location).to_track_quat('-Z','Y').to_euler()
# Source white paper crossing lenses, not randomly above crown.
for i in range(3):
 o=b.data.objects['Statue actual white crossing '+str(i)]
 for f in [38,41,45,47]:
  t=(f-38)/9;o.location=(-.85+1.1*t+.25*i,12.05-.03*i,14.37-1.56*t+.15*i);o.keyframe_insert(data_path='location',frame=f+1)
# Source actual low angle camera physically ahead of Hero, fit robust source targets without changing scene objects.
cam=S.camera;cd=cam.data;orig={r['ordinal']:np.array(r['parameters'],float) for r in proof['camera_track']};diag=json.loads((E/'source-spec/SCENE001-recovery-source-landmark-diagnostics.json').read_text())['frames']
def proj(q,pts):
 x,y,z,yaw,pitch,F=q;p=np.array(pts)-[x,y,z];f=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)]);r=np.array([math.cos(yaw),-math.sin(yaw),0]);u=np.cross(r,f);d=np.maximum(p@f,1e-3);return np.column_stack((270+F*(p@r)/d,480-F*(p@u)/d))
def fit(init,matches,bounds):
 init=np.array(init,float);q=init.copy();pts=[a[0] for a in matches];xy=np.array([a[1] for a in matches]);w=np.array([a[2] for a in matches])[:,None];reg=np.array([1.4,1.4,1.4,25,25,.04])
 def fun(v):return np.concatenate((((proj(v,pts)-xy)*w).ravel(),reg*(v-init)))
 for _ in range(70):
  v=fun(q);j=np.empty((len(v),6))
  for k,h in enumerate([.02,.02,.02,.0004,.0004,.5]):
   a=q.copy();a[k]+=h;j[:,k]=(fun(a)-v)/h
  dx=np.linalg.lstsq(np.concatenate((j,np.eye(6)*.12)),np.concatenate((-v,np.zeros(6))),rcond=None)[0];dx=np.clip(dx,[-.8,-.8,-1,-.06,-.06,-80],[.8,.8,1,.06,.06,80]);nq=np.clip(q+dx,*bounds)
  if np.linalg.norm(fun(nq))>np.linalg.norm(v):nq=(nq+q)*.5
  if np.linalg.norm(nq-q)<.006:break
  q=nq
 return q
def bc(f,k,default,i=0):
 a=diag[f]['diagnostic_candidates'].get(k,[]);return a[min(i,len(a)-1)]['bbox'] if a else default
def cx(a):return (a[0]+a[2])/2
keys2={}
for f in [16,19,28]:
 hair=bc(f,'portrait_hair_dark_candidates',[170,250,390,410]);skin=bc(f,'portrait_skin_candidates',[171,260,375,440]);pl=bc(f,'plaque_gold_candidates',[0,240,539,775]);stat=bc(f,'statue_visible_gold_candidates',[260,820,450,950]);sy={16:849,19:815,28:780}[f]
 targets=[((0,20.65,34.02),(cx(skin),hair[1]),1.35),((0,19.7,29.22),(cx(skin),skin[3]),1.3),((0,21.7,22.48),(270,{16:650,19:723,28:729}[f]),1),((0,22,19.96),(270,pl[3]),.85),((0,13.5,16.1),({16:408,19:407,28:319}[f],sy),.8)]
 keys2[f]=fit([-2.4 if f==16 else -1.3,2.0 if f==16 else 2.65,16.5,.07,.49,890],targets,([-9,.7,8,-.65,-.15,380],[9,7.5,25,.65,.84,1800]))
keys3={}
for f in [29,41,53]:
 glasses=bc(f,'statue_dark_glasses_candidates',[213,245,330,298]);waist=bc(f,'gold_statue_lower_candidates',[65,640,470,959]);ph=bc(f,'portrait_dark_hair_candidates',[125,90,405,210])
 z=2.881+2*2.3589;targets=[((0,12.50,2.881+4.58*2.3589),(cx(glasses),(glasses[1]+glasses[3])/2),1.4),((-2.33,12.55,z),(108,waist[1]),1),((2.33,12.55,z),(431,waist[1]),1),((0,20.6,34.02),(270,ph[1]),.65)]
 keys3[f]=fit([0,3.1,2.3,.02,.54,930],targets,([-4,1.0,.65,-.4,.05,400],[4,6,6,.4,1.03,1550]))
# Continuity smooth inside the actual source cut.
def interp(q,f):
 lo=max(k for k in q if k<=f);hi=min(k for k in q if k>=f);t=(f-lo)/(hi-lo) if hi!=lo else 0
 return q[lo]*(1-t)+q[hi]*t
rows=[]
for f in range(102):
 q=orig[f].copy()
 if 16<=f<=28:q=interp(keys2,f)
 if 29<=f<=53:q=interp(keys3,f)
 x,y,z,yaw,pitch,F=q;cam.location=(x,y,z);cam.rotation_euler=V((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch))).to_track_quat('-Z','Y').to_euler();cd.lens=F*36/540
 cam.keyframe_insert(data_path='location',frame=f+1);cam.keyframe_insert(data_path='rotation_euler',frame=f+1);cd.keyframe_insert(data_path='lens',frame=f+1);rows.append(dict(ordinal=f,parameters=q.tolist(),world_eye=list(cam.location),lens_mm=cd.lens))
for ac in b.data.actions:
 for fc in ac.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT' if fc.data_path in ('hide_render','energy') else 'LINEAR'
S.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
out=N/'SCENE001-recovery-V1-native-R3.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
proof.update(native_scene_sha256=sha(out),native_scene_bytes=out.stat().st_size,camera_track=rows,prior_native_r2_sha256=sha(old),actual_R2_defects=['f0/f15 source physical portrait wrongly visible and title low','f19/f41 raised plaque/camera behind Hero/blank sky','gold source muted local material, actual terrace support slope','original inactive native Hero Misc16/139 orphan-purged on reopen; canonical binder restored with use_fake_user'],repair='Native static source plaque sign/portrait raised, source actual upper glass extension, true statue support deck and slope, source original local gold/glass/black response, physical camera ahead of live Hero for f16–53, current original Misc texture IDs persistent fake users with canonical unchanged binder, source white paper position, BlueFan source edge. No native mesh/pivots/identity change. Actual current visual retest pending.',actual_native_required_misc={n:{'packed':bool(b.data.images[n].packed_file),'fake_user':b.data.images[n].use_fake_user} for n in ['Hero Misc 130','Hero Misc 16','Hero Misc 139','Statue Misc 139']})
(N/'native-build-R3-proof.json').write_text(json.dumps(proof,indent=2));print('R3 ACTUAL NATIVE SAVE',out,sha(out),out.stat().st_size,'source camera anchors',keys2,keys3)

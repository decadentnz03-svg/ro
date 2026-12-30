"""Current authorized whole-scene correction from actual R1 source/native anchor FAIL.
Do not mutate native R1 checkpoint. No new body controls/skin/face pixels.
"""
import bpy as b,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Euler
from bpy_extras.object_utils import world_to_camera_view
import numpy as np
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';S=b.context.scene
a=json.loads((P/'scene-ledger-recovery.json').read_text())['scenes'][0]['v1_attempts'][-1]
assert a['attempt_started_utc'] and a['authorization']['review']['decision']=='PASS'
assert hashlib.sha256((P/a['receipt']['path']).read_bytes()).hexdigest()==a['receipt']['sha256']
assert Path(b.data.filepath).name=='scene01-native-initial.blend'
b.context.preferences.filepaths.save_version=0
def rgb(h):
 q=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in q)
def box(n,par,loc,dim,m):
 b.ops.mesh.primitive_cube_add(size=1);o=b.context.object;o.name=n;o.parent=par;o.location=loc
 for p in o.data.vertices:p.co=V([p.co[i]*dim[i] for i in range(3)])
 o.data.materials.append(m);mod=o.modifiers.new('Source rounded furniture','BEVEL');mod.width=.025;mod.segments=3;return o
def emission(m,h):
 nt=m.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb(h),1);e.inputs[1].default_value=1;nt.links.new(e.outputs[0],out.inputs[0])
# Source R1 actual: overexposed silver, crushed contrast, large white wall patch. Pure local physical correction.
for n,energy in {'Source soft large frontal diffuse':340,'Source warm ceiling fill':215,'Source side diffuse':125,'Window physically lit interior':85,'Source local lower mint diffuse':63,'Source localized reverse wall diffuse':30}.items():
 d=b.data.lights[n];d.energy=energy;d.use_shadow=True
 if hasattr(d,'use_shadow_jitter') and n!='Source soft large frontal diffuse':d.use_shadow_jitter=False
for n in ['JAX_HAIR hair source tone','MOM source long hair tone']:
 m=b.data.materials.get(n)
 if m and m.use_nodes:
  p=m.node_tree.nodes.get('Principled BSDF')
  if p:p.inputs['Specular IOR Level'].default_value=.10
for m in b.data.materials:
 if m.name.startswith('jax ') and m.use_nodes:
  p=m.node_tree.nodes.get('Principled BSDF')
  if p:p.inputs['Specular IOR Level'].default_value=.08;p.inputs['Roughness'].default_value=.79
for name,h in [('Window exterior clear source sky','85bbde'),('Window exterior source lawn','5ca737'),('Source visible yellow sun disk','fbef9c'),('Source caption white','ffffff'),('Source caption black outline','030303'),('Separate source glint white','ffffff')]:emission(b.data.materials[name],h)
S.eevee.taa_render_samples=20;S.eevee.use_shadows=True;S.view_settings.exposure=0
# Source kitchen landmark heights actual R1 too low relative cast; source actual taller room/upper cabinets,
# counter and window. Keep authored set identity, adjust source layout dimensions.
def move_prefix(token,dz):
 for o in S.objects:
  if o.name.startswith(token):o.location.z+=dz
for name in ['Kitchen back wall left','Kitchen back wall right','Kitchen left wall','Kitchen right wall']:
 o=b.data.objects[name];o.scale.z*=8.85/7.30;o.location.z=8.85/2
o=b.data.objects['Kitchen back wall below window'];o.scale.z*=4.48/3.48;o.location.z=4.48/2
o=b.data.objects['Kitchen back wall above window'];o.scale.z*=(8.85-6.62)/(7.30-5.62);o.location.z=(8.85+6.62)/2
b.data.objects['Kitchen ceiling'].location.z=8.90;b.data.objects['Back ceiling crown molding'].location.z=8.61
for token in ['Window white','Source window distant','Source distant green','Source visible sun','Warm upper source cupboard','Cupboard subtle warm side','Source red wall clock bezel','Source white clock face','Source clock minute hand','Source clock hour hand','Source red clock pin']:
 move_prefix(token,1.00)
counter_delta=.91;cs=(2.62+counter_delta)/2.62
for o in S.objects:
 if any(o.name.startswith(t) for t in ['Teal lower cabinet carcass','Teal lower cabinet inset panel','Teal lower cabinet front panel']):
  o.location.z*=cs;o.scale.z*=cs
 elif o.name.startswith(('Warm drawer fascia','Source cabinet handle')):o.location.z*=cs
 elif o.name.startswith(('Continuous source gray countertop','Stacked white source dish','Source flat black cooker','Stove plain circular element','Source white fruit tray','P-FRUIT actual')):o.location.z+=counter_delta
for o in S.objects:
 if o.name.startswith(('White kitchen fridge body','Fridge separate source door','Fridge actual vertical handle','Fridge source red heart magnet')):
  o.location.z*=1.27
  if not o.name.startswith('Fridge source red heart magnet'):o.scale.z*=1.27
# Raise physically localized window emitter with actual source window aperture, lower fill aims behind actors.
b.data.objects['Window physically lit interior'].location.z+=1.00
l=b.data.objects['Window physically lit interior'];l.rotation_euler=(V((0,-2,3.0))-l.location).to_track_quat('-Z','Y').to_euler()
# Source seat support and separate pink child's chair left. Remove confusing pink stripe crossing right arm.
stool=b.data.objects['Jax source stool'];stool.location.x+=.18
seat=b.data.objects['Source pink seat'];seat.data.materials.clear();seat.data.materials.append(b.data.materials['Chair support gray'])
back=b.data.objects['Source pink backrest'];back.location.x=-1.56;back.location.y=.59;back.location.z=1.95
pink=b.data.materials['Source child chair pink'];gray=b.data.materials['Chair support gray']
box('Separate left source pink child chair seat',stool,(-1.56,0,1.27),(1.39,1.15,.14),pink)
for x in (-2.07,-1.05):
 for y in (-.43,.43):box('Left source pink child chair support',stool,(x,y,.60),(.11,.11,1.27),gray)
# Exact source camera two angles, source R1 wide framing corrected. No actor resize.
camA=b.data.objects['Scene01 P01 native camera'];camB=b.data.objects['Scene01 P02 native camera']
def camset(cam,loc,tar,lens,f):
 cam.location=loc;cam.rotation_euler=(V(tar)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.keyframe_insert('lens',frame=f)
for c in (camA,camB):c.animation_data_clear();c.data.animation_data_clear()
camset(camA,(-.25,-7.4,4.55),(.0,0,4.14),49,0)
camset(camA,(-.18,-5.85,4.47),(.0,0,4.26),60,71)
camset(camB,(3.25,-6.35,4.61),(.0,.02,4.48),67,72)
camset(camB,(3.08,-5.82,4.57),(-.03,.02,4.53),68,129)
for ca in (camA,camB):
 for ob in (ca,ca.data):
  for fc in ob.animation_data.action.fcurves:
   for p in fc.keyframe_points:p.interpolation='LINEAR'
# Source caption shape fixed screen positions, white with source dark thicker outline.
for d in b.data.curves:
 if isinstance(d,b.types.TextCurve) and d.name.startswith('Caption') and d.offset>0:d.offset=.055
for ca,lo,hi in ((camA,0,71),(camB,72,129)):
 o=b.data.objects[ca.name+' source caption screen anchor'];o.animation_data_clear()
 for f in range(lo,hi+1):
  S.frame_set(f);half=(18/ca.data.lens)*(16/9)*1.10;o.location=(0,half*.70,-1.10);o.scale=(half*.108,)*3;o.keyframe_insert('location',frame=f);o.keyframe_insert('scale',frame=f)
# Native Jax source seat pose, stable same body and scale; original source direction/timing.
jax=b.data.objects['Jax'];mom=b.data.objects['Mom'];jface=b.data.objects['Jax Face'];jh=b.data.objects['Jax | Head'];jarm=b.data.objects['Jax Left Arm'];jrarm=b.data.objects['Jax Right Arm'];jl=b.data.objects['Jax Left Leg'];jr=b.data.objects['Jax Right Leg'];marm=b.data.objects['Mom Left Arm'];mhead=b.data.objects['Mom Head'];mrarm=b.data.objects['Mom Right Arm']
for ob in (jax,mom,jarm,jrarm,jl,jr,marm,mhead,mrarm):ob.animation_data_clear()
jax.location=(-.67,-.12,2.70);jax.rotation_euler=(0,0,math.radians(1))
def rot(ob,q):ob.rotation_mode='XYZ';ob.rotation_euler=tuple(math.radians(float(x)) for x in q)
rot(jl,(-83,5,-3));rot(jr,(-83,-5,3));rot(jrarm,(-5,-17,-3));rot(mrarm,(-7,-24,4))
gum=b.data.objects['P-GUM'];tail=b.data.objects['P-GUM separate tapered strand'];hair=b.data.objects['Jax original hair and blob tracked attachment'];attach=hair.constraints['Native Face attachment until actual source hair lift'];clip=b.data.objects['P-CLIPPER']
gum.location=(-.40,-.045,.91);gum.scale=(1.22,)*3
cuff=V((-.84,-.5,-1.1));axis=V((-.50,0,-1.42));angles=[]
# Find 3D native arm rotation with actual source-like screen lateral orientation across both native cameras.
# This solves the existing pivot only, not 2D sprite placement or root/articulation changes.
contexts=[]
for ff,ca in [(52,camA),(78,camB)]:
 S.frame_set(ff);S.camera=ca;b.context.view_layer.update()
 contexts.append((ff,ca.matrix_world.copy(),ca.data.lens,jax.matrix_world.copy()))
for x in range(-55,56,5):
 for y in range(82,120,3):
  for z in range(-24,25,6):
   q=Euler(tuple(math.radians(t) for t in (x,y,z)),'XYZ').to_matrix();score=0;ds=[]
   for ff,cm,lens,root in contexts:
    # exact actual camera projection from local camera coords, fixed horizontal sensor.
    inv=cm.inverted();a0=inv@(root@jarm.location);a1=inv@(root@(jarm.location+q@axis));ac=inv@(root@(jarm.location+q@cuff))
    def proj(v):
     d=-v.z;return np.array([.5+float(v.x)*lens/(36*d),.5+float(v.y)*lens/(64*d)])
    p0,p1,pc=proj(a0),proj(a1),proj(ac);dx,dy=p1-p0;pixslope=abs(dy*640/max(abs(dx*360),1e-5));desired=.03 if ff==52 else .12
    score+=(max(0,.07+dx)*7)**2 + min(4,pixslope)**2 + (9.0*max(0,abs(pc[0]-desired)-.04))**2 + (max(0,-dx-.28)*5)**2
    ds.append((ff,float(dx),float(dy),float(pc[0]),float(pc[1]),float(pixslope)))
   score+=.00005*((x-(-10))**2+(y-98)**2+z*z)
   angles.append((score,(x,y,z),ds))
angles.sort(key=lambda v:v[0]);late=angles[0][1];print('source-native-lateral-solve',angles[0],flush=True)
def lin(keys,f):
 if f<=keys[0][0]:return V(keys[0][1])
 if f>=keys[-1][0]:return V(keys[-1][1])
 for (x,va),(y,vb) in zip(keys,keys[1:]):
  if x<=f<=y:return V(va).lerp(V(vb),(f-x)/(y-x))
palm=V((-.50,-.04,-1.50));grip=V((0,0,-.16));tip=V((0,0,.555));sc=.86
mom.location=(1.10,.84,3.0);mom.rotation_euler.z=math.radians(-1);rot(marm,(-42,195,-10));rot(mhead,(0,0,5));b.context.view_layer.update()
clip.rotation_mode='QUATERNION';desired=Euler((math.radians(-3),math.radians(-18),math.radians(5)),'XYZ').to_quaternion();cq=marm.matrix_world.to_quaternion().inverted()@desired
clip.scale=(sc,)*3;clip.rotation_quaternion=cq;clip.location=palm-cq@(grip*sc);D=palm+cq@((tip-grip)*sc)
tail.data.animation_data_clear();hair.animation_data_clear()
pts=tail.data.splines[0].points;last_face=None;rows=[]
for f in range(130):
 S.frame_set(f);S.camera=camA if f<72 else camB
 anglesf=lin([(0,(-24,124,2)),(48,(-24,124,2)),(52,late),(79,late),(80,tuple(V(late)*.9)),(82,(-7,65,-5)),(85,(-5,40,-5)),(88,(-2,13,-4)),(90,(0,0,-4)),(129,(0,0,-4))],f);rot(jarm,anglesf)
 jarm.keyframe_insert('rotation_euler',frame=f)
 if f<73:
  mom.location=(1.10,.84,3.0);mom.rotation_euler.z=math.radians(-1);rot(mhead,(0,0,5));qq=Euler(tuple(math.radians(q) for q in (-42,195,-10)),'XYZ').to_quaternion()
 else:
  mom.location=(1.10,.84,3.0);mom.rotation_euler.z=math.radians(-65);rot(mhead,(0,0,-37))
  b.context.view_layer.update()
  crown=jh.matrix_world@V((.03,.30,.55));target=crown+V((.025,.055,.075))
  if f<97:target+=V((0,.08,.08))
  elif f>105:target+=V((.12,.06,.06))
  shoulder=mom.matrix_world@marm.location;delta=target-shoulder;horizontal=V((delta.x,delta.y,0))
  radius=math.sqrt(max(.002,D.length**2-delta.z**2))
  if horizontal.length>1e-5:
   amount=max(-.46,min(.46,horizontal.length-radius));mom.location+=horizontal.normalized()*amount
  mom.location.z=3.0
  b.context.view_layer.update();local=mom.matrix_world.inverted()@target-marm.location;qq=D.normalized().rotation_difference(local.normalized())
 marm.rotation_mode='QUATERNION';marm.rotation_quaternion=qq
 for o,path in [(mom,'location'),(mom,'rotation_euler'),(marm,'rotation_quaternion'),(mhead,'rotation_euler')]:o.keyframe_insert(path,frame=f)
 b.context.view_layer.update()
 if f<=96:last_face=jface.matrix_world.copy()
 attach.influence=1.0 if f<=96 else 0.0;attach.keyframe_insert('influence',frame=f)
 if f>=97:
  p=last_face.translation;Q0=last_face.to_quaternion();sca=last_face.to_scale()
  right=camB.matrix_world.to_quaternion()@V((1,0,0));up=camB.matrix_world.to_quaternion()@V((0,1,0))
  off=lin([(97,(.02,.08,0)),(100,(.16,.83,0)),(103,(.55,.97,.04)),(106,(.95,.64,.07)),(110,(1.43,-.03,.09)),(112,(2.02,-.52,.10)),(113,(2.7,-1.25,.20)),(129,(5.4,-2.8,.40))],f)
  hair.location=p-right*off.x+up*off.y+V((0,off.z,0));hair.rotation_mode='QUATERNION';hair.rotation_quaternion=Q((0,1,0),math.radians(min(32,(f-97)*2.0)))@Q0;hair.scale=sca
  for name in ('location','rotation_quaternion','scale'):hair.keyframe_insert(name,frame=f)
 b.context.view_layer.update()
 if f<79:
  end=tail.matrix_world.inverted()@(jarm.matrix_world@cuff);start=V((-.29,0,.08))
  for i,p in enumerate(pts):
   t=i/(len(pts)-1);v=start.lerp(end,t)+V((0,-.05*math.sin(t*math.pi),-.015*math.sin(t*math.pi)));p.co=(*v,1);p.keyframe_insert('co',frame=f)
 rows.append({'ordinal':f,'source_pts':256*f,'mom_ground_z':float(mom.location.z),'JAX_left_arm_euler':list(jarm.rotation_euler),'clipper_teeth_world':list(clip.matrix_world@tip),'hair_assembly_world':list(hair.matrix_world.translation),'source_tail_visible':f<79})
for o in (mom,marm,mhead,jarm,hair,tail.data):
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT' if 'influence' in fc.data_path else 'LINEAR'
gl=b.data.objects['Source crown shine separate VFX'];gl.animation_data_clear()
for f,scale in [(0,0),(120,0),(121,.56),(125,.95),(129,1.16)]:gl.scale=(scale,)*3;gl.keyframe_insert('scale',frame=f)
S.frame_set(0);S.camera=camA
(O/'scene01-R2b-repair-track.json').write_text(json.dumps({'source_exact_R1_issues':['actual overexposure/glare','actual background landmark height and reverse camera wide','actual source clipper too high','actual source late native arm foreshortened','actual source seated leg/ground support','actual tiny caption outline'],'r1_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'source_lateral_native_solve':angles[0],'actual_pose_rows':rows,'producer_candidate_not_approved':True},indent=2))
b.ops.wm.save_as_mainfile(filepath=str(O/'scene01-native-R2b.blend'),compress=True)
print('R2 source candidate saved, no render pass',flush=True)

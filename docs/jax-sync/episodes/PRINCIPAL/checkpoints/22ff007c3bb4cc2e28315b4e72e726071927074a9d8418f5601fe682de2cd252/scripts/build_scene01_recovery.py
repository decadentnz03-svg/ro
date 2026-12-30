"""Source-scoped guarded native V1 whole Scene01 only (f0-129).
UNEXECUTED source plan until fresh independent QA5/root exact release and real START receipt.
Original packed R3 cast & source Misc only. Scene sets and generic furniture authored, source small props native.
"""
from pathlib import Path
import sys,json,hashlib,math
import bpy as b
import numpy as np
from mathutils import Vector as V,Quaternion as Q,Euler,Matrix as M
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';L=P/'scene-ledger-recovery.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
l=json.loads(L.read_text());s=l['scenes'][0];a=s['v1_attempts'][-1]
assert l['episode']=='PRINCIPAL-RECOVERY-20261230' and s['id']=='SCENE01' and (s['first'],s['last'])==(0,129) and s['shot_ids']==['P01','P02']
auth=a['authorization']
assert auth['mode']=='BUILD' and auth['scene_id']=='SCENE01' and auth['version']=='V1'
assert a['attempt_started_utc'] and not a['voided_utc'] and a['receipt'] and auth['review']['decision']==auth['qa5_review']['decision']=='PASS'
assert sha(P/a['receipt']['path'])==a['receipt']['sha256']
assert sha(P/'preflight/cast-native-recovery-R3.blend')=='ea5532dd23e8616675489b1f9d042465968446b4ad31b8b6e589ea971c658020'
# Caller MUST run canonical check_scene_ledger --mode start-scene independently before invoking.
O.mkdir(parents=True,exist_ok=True)
b.ops.wm.open_mainfile(filepath=str(P/'preflight/cast-native-recovery-R3.blend'),use_scripts=False)
S=b.context.scene;C=S.collection
b.context.preferences.filepaths.save_version=0
def link(o):C.objects.link(o);return o
keep_roots={o for o in S.objects if o.get('cast_id') in ('JAX_HAIR','MOM')}
keep=set()
for r in keep_roots:keep.add(r);keep.update(r.children_recursive)
for o in list(S.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
jax=b.data.objects['Jax'];mom=b.data.objects['Mom'];jface=b.data.objects['Jax Face']
jh=b.data.objects['Jax | Head'];mh=b.data.objects['Mom | Head']
jhair=next(o for o in jface.children if o.name=='Jax hair')
jarm=b.data.objects['Jax Left Arm'];jrarm=b.data.objects['Jax Right Arm'];jl=b.data.objects['Jax Left Leg'];jr=b.data.objects['Jax Right Leg'];jhead=b.data.objects['Jax Head']
marm=b.data.objects['Mom Left Arm'];mrarm=b.data.objects['Mom Right Arm'];mhead=b.data.objects['Mom Head'];mt=b.data.objects['Mom Torso']
jax['qa_actor_id']='JAX';mom['qa_actor_id']='MOM'
assert jax['cast_id']=='JAX_HAIR' and mom['cast_id']=='MOM' and abs(jax.scale.x-.92)<1e-6 and mom.scale.x==1.0
def rgb(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4 for q in a)
mats={}
def mat(name,h,rough=.67,metal=0,emis=False):
 if name in mats:return mats[name]
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb(h),1);p=m.node_tree.nodes['Principled BSDF'];p.inputs[0].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Specular IOR Level'].default_value=.18
 if emis:p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=1.0
 mats[name]=m;return m
def empty(n,loc=(0,0,0),par=None):
 o=link(b.data.objects.new(n,None));o.parent=par;o.location=loc;return o
def box(n,loc,dim,m,bevel=.02,par=None):
 b.ops.mesh.primitive_cube_add(size=1)
 o=b.context.object;o.name=n;o.parent=par;o.location=loc
 for v in o.data.vertices:v.co=V([v.co[k]*dim[k] for k in range(3)])
 o.data.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Soft actual edges','BEVEL');mod.width=min(bevel,.4*min(dim));mod.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def cylinder(n,loc,r,depth,m,par=None,rx=0):
 b.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=depth);o=b.context.object;o.name=n;o.parent=par;o.location=loc;o.rotation_euler.x=rx;o.data.materials.append(m);return o
def ball(n,loc,dim,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.5);o=b.context.object;o.name=n;o.location=loc;o.scale=dim;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
# --- Complete authored kitchen set, source wall/window/clock and floor landmarks.
env=empty('SOURCE KITCHEN authored set')
mint=mat('Kitchen source mint wall','a8cec6');ceil=mat('Kitchen warm white ceiling','eee9db');trim=mat('Kitchen original white molding','e5e8e5');teal=mat('Kitchen lower teal cabinet','5094a7');tealedge=mat('Kitchen cabinet recessed teal','367887')
tan=mat('Kitchen warm tan upper cupboards','c78649');tandim=mat('Kitchen warm wood edge','ab6c39');stone=mat('Kitchen source gray marble counter','8996a3',.48)
# Subtle source-like gray counter veins, physical shader not source texture copied.
nt=stone.node_tree;n=nt.nodes;lk=nt.links;p=n['Principled BSDF'];noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=9;noise.inputs['Detail'].default_value=3
tc=n.new('ShaderNodeTexCoord');lk.new(tc.outputs['Generated'],noise.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.30;r.color_ramp.elements[0].color=(*rgb('6e8295'),1);r.color_ramp.elements[1].position=.69;r.color_ramp.elements[1].color=(*rgb('bec8cc'),1);lk.new(noise.outputs['Fac'],r.inputs[0]);lk.new(r.outputs[0],p.inputs[0])
floor=mat('Source cream ceramic tiles','dedbd0',.72);grout=mat('Source subtle tile grout','b7b4ab',.8)
box('Tile foundation',(0,-1.0,-.10),(16,12,.20),grout,0,env)
for ix in range(-8,8):
 for iy in range(-6,6):box('Cream floor individual tile',(ix+.5,iy+.5-1,-.027),(.976,.976,.055),floor,.008,env)
# Back wall opening at x -0.85..2.95, z3.52..5.72 (source window); actual wall segments not merged or projection.
wy=3.7;window_x=1.05;w=3.8;zlo=3.48;zhi=5.62
box('Kitchen back wall left',(-4.4,wy,3.65),(7.1,.24,7.3),mint,0,env)
box('Kitchen back wall right',(5.46,wy,3.65),(5.02,.24,7.3),mint,0,env)
box('Kitchen back wall below window',(window_x,wy,zlo/2),(w,.24,zlo),mint,0,env)
box('Kitchen back wall above window',(window_x,wy,(zhi+7.3)/2),(w,.24,7.3-zhi),mint,0,env)
box('Kitchen left wall',(-7.95,-1.0,3.65),(.24,10,7.3),mint,0,env)
box('Kitchen right wall',(7.95,-1.0,3.65),(.24,10,7.3),mint,0,env)
box('Kitchen ceiling',(0,-1.0,7.35),(16,10,.18),ceil,.008,env)
box('Back ceiling crown molding',(0,3.52,7.06),(15.8,.24,.21),trim,.025,env)
box('Floor skirting',(0,3.51,.12),(15.7,.18,.24),trim,.012,env)
# Source sky/field through white actual four-pane window; not generic painted background. Source sky remains stylized.
sky=mat('Window exterior clear source sky','85bbde',.75,emis=True);green=mat('Window exterior source lawn','5ca737',.85,emis=True)
outy=4.12
box('Source window distant blue sky',(window_x,outy,(zhi+zlo)/2+.45),(w+.15,.06,2.7),sky,0,env)
box('Source distant green landscape',(window_x,outy-.04,zlo+.42),(w+.15,.06,.86),green,0,env)
sunmat=mat('Source visible yellow sun disk','fbef9c',.7,emis=True)
cylinder('Source visible sun',(window_x+.80,4.02,zhi-.58),.39,.035,sunmat,env,math.pi/2)
for xx in [window_x-w/2,window_x,window_x+w/2]:
 box('Window white vertical frame',(xx,3.46,(zlo+zhi)/2),(.115,.19,zhi-zlo+.21),trim,.015,env)
for zz in [zlo,(zlo+zhi)/2,zhi]:
 box('Window white horizontal frame',(window_x,3.46,zz),(w+.22,.21,.11),trim,.016,env)
box('Window white sill',(window_x,3.37,zlo-.075),(w+.35,.35,.13),trim,.02,env)
# source upper two tan cabinet groups, lower teal framed cupboards with physical handles
for xx in [-2.40,4.55]:
 box('Warm upper source cupboard',(xx,3.30,5.23),(2.20,.72,1.62),tan,.025,env)
 box('Cupboard subtle warm side', (xx+1.07,3.28,5.23),(.06,.68,1.59),tandim,.008,env)
for xx in [-3.2,-1.6,0.0,1.6,3.2,4.80]:
 box('Teal lower cabinet carcass',(xx,3.04,1.27),(1.57,1.10,2.53),teal,.018,env)
 box('Teal lower cabinet inset panel',(xx,2.47,1.25),(1.36,.065,2.2),tealedge,.035,env)
 box('Teal lower cabinet front panel',(xx,2.413,1.25),(1.19,.055,2.05),teal,.026,env)
 box('Warm drawer fascia',(xx,2.412,2.40),(1.40,.07,.24),tan,.015,env)
 box('Source cabinet handle',(xx+.47,2.36,1.84),(.07,.09,.25),mat('Cabinet warm gray handle','a7aba9'),.014,env)
box('Continuous source gray countertop',(0.80,2.97,2.62),(9.65,1.29,.16),stone,.025,env)
# Source reverse-angle red-heart fridge, source red clock and white dish stack.
fridge=mat('Kitchen source fridge white','dfdfd9',.49);fridgegray=mat('Fridge handle gray','8b9299',.55)
box('White kitchen fridge body',(-5.02,2.77,2.04),(1.76,1.65,4.08),fridge,.055,env)
for zz,hh in [(1.35,2.50),(3.33,1.38)]:
 box('Fridge separate source door',(-5.02,1.91,zz),(1.68,.14,hh),fridge,.035,env)
 box('Fridge actual vertical handle',(-4.51,1.804,zz),(.115,.13,.63 if zz>3 else .82),fridgegray,.022,env)
red=mat('Clock source red rim and heart','c82a2c',.60);white=mat('White plate/clock','f2eee4',.54);black=mat('Clock black hands','171a1d')
# true red heart-shaped mesh on fridge front, not text from source
pts=[(0,0,-.18)]+[(.17*math.sin(math.pi*2*i/32),0,.17*math.cos(math.pi*2*i/32)) for i in range(32)] 
# Parametric textbook heart silhouette in XZ; small flat refrigerator magnet.
xy=[]
for i in range(48):
 t=2*math.pi*i/48;xy.append((.011*16*math.sin(t)**3,-.080,.011*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))))
me=b.data.meshes.new('Source red heart magnet mesh');me.from_pydata(xy,[],[list(range(48))]);me.update();o=link(b.data.objects.new('Fridge source red heart magnet',me));o.parent=env;o.location=(-5.45,1.80,2.54);me.materials.append(red)
clock_x=-3.96;clock_z=5.47
cylinder('Source red wall clock bezel',(clock_x,3.48,clock_z),.46,.14,red,env,math.pi/2)
cylinder('Source white clock face',(clock_x,3.385,clock_z),.415,.08,white,env,math.pi/2)
box('Source clock minute hand',(clock_x,3.32,clock_z+.14),(.035,.045,.27),black,.005,env)
o=box('Source clock hour hand',(clock_x-.085,3.31,clock_z+.047),(.026,.04,.20),black,.005,env);o.rotation_euler.y=math.radians(-58)
cylinder('Source red clock pin',(clock_x,3.28,clock_z),.027,.025,red,env,math.pi/2)
for i in range(4):cylinder('Stacked white source dish',(4.45,2.53,2.73+i*.052),.42,.05,white,env,0)
# Simple source stovetop right next to fridge.
box('Source flat black cooker',(-2.8,2.70,2.735),(1.36,.76,.055),mat('Cooker black','242c35',.48),.016,env)
for xx in [-3.12,-2.48]:cylinder('Stove plain circular element',(xx,2.72,2.775),.25,.03,mat('Hob element','20242b',.5),env,0)
# Source dish fruit. Use actual authorized freely licensed small model files only if preflight added them.
box('Source white fruit tray',(-2.12,2.60,2.76),(1.13,.60,.10),white,.03,env)
def import_food(file,name,pos,dim,colr=None):
 p=P/'preflight/props/cc0-food'/file
 if not p.is_file():return None
 before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(p));added=[o for o in b.data.objects if o not in before];meshes=[o for o in added if o.type=='MESH']
 assert meshes
 # preserve actual source geometry, combine by common parent & normalize physical extent. No homemade fruit if native asset available.
 root=empty(name,pos,env);verts=[o.matrix_world@V(c) for o in meshes for c in o.bound_box]
 mn=V([min(v[i] for v in verts) for i in range(3)]);mx=V([max(v[i] for v in verts) for i in range(3)]);center=(mn+mx)*.5
 for o in meshes:
  wm=o.matrix_world.copy();o.parent=root;o.matrix_parent_inverse=M.Identity(4);wm.translation-=center; o.matrix_basis=wm
  if colr:
   o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(mat(name+' source hue',colr))
 for o in added:
  if o not in meshes:b.data.objects.remove(o,do_unlink=True)
 scale=dim/max(mx-mn);root.scale=(scale,)*3
 return root
import_food('apple.glb','P-FRUIT actual green apple',(-2.50,2.59,2.92),.34,'54b124')
import_food('lemon.glb','P-FRUIT actual yellow lemon',(-2.16,2.59,2.92),.31)
import_food('apple.glb','P-FRUIT actual red apple',(-1.82,2.59,2.92),.33,'d92320')
# Source child seat support, table edge, colorful source simple toy cuboids.
seat=empty('Jax source stool',(-.80,-.05,0),env)
pink=mat('Source child chair pink','d64b86');support=mat('Chair support gray','c4c6c5');yellow=mat('Child table yellow','e6c029');blue=mat('Child toy blue','2677bb');toy_green=mat('Child toy green','47ab55')
box('Source pink seat',(0,0,1.76),(1.82,1.48,.14),pink,.045,seat)
box('Source pink backrest',(0,.70,2.29),(1.90,.15,1.0),pink,.045,seat)
for xx in [-.70,.70]:
 for yy in [-.55,.55]:box('Source stool real support leg',(xx,yy,.82),(.13,.13,1.69),support,.025,seat)
box('Source early yellow table top',(-3.24,-1.75,1.36),(2.7,2.18,.15),yellow,.035,env)
for xx in [-4.25,-2.23]:
 for yy in [-2.55,-.95]:box('Source child table blue leg',(xx,yy,.66),(.15,.15,1.30),blue,.02,env)
box('Small generic red toy on table',(-2.79,-1.82,1.48),(.32,.15,.085),red,.009,env)
box('Source green toy chair back',(.75,-3.15,.90),(.64,.16,1.80),toy_green,.035,env)
box('Source green toy chair seat',(.75,-2.85,.48),(.66,.72,.13),toy_green,.025,env)
for loc,dim,m,angle in [((2.18,-.75,.19),(.72,.62,.36),blue,-8),((2.52,-.65,.50),(.67,.68,.28),yellow,17),((2.08,-.47,.54),(.63,.66,.28),toy_green,-18),((2.52,-.97,.15),(.52,.36,.24),white,5)]:
 o=box('Source simple colored block toy',loc,dim,m,.012,env);o.rotation_euler.z=math.radians(angle)
# --- Physical light rig, neutral Standard and source natural contrast; actual preview determines local corrections.
world=b.data.worlds.new('Author source natural environment');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.19,.24,1);world.node_tree.nodes['Background'].inputs[1].default_value=.65;S.world=world
def area(n,loc,target,watts,size,color=(1,1,1),sizey=None):
 data=b.data.lights.new(n,'AREA');data.energy=watts;data.shape='RECTANGLE' if sizey else 'DISK';data.size=size
 if sizey:data.size_y=sizey
 data.color=color;data.use_shadow=True;o=link(b.data.objects.new(n,data));o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
area('Source soft large frontal diffuse',(-3.5,-4.0,6.6),(0,0,3),870,5.7,(1,.96,.90))
area('Source warm ceiling fill',(1.2,.6,6.95),(0,0,1.2),550,5.9,(1,.98,.94),3.7)
area('Source side diffuse',(4.5,-1.8,4.85),(1,0,2.8),340,4.5,(.92,.97,1))
area('Window physically lit interior',(1.1,3.36,4.6),(0,-2,2.6),260,2.9,(.87,.94,1),1.6)
area('Source local lower mint diffuse',(0,-.6,2.1),(.1,3.45,3.05),135,4.2,(1,.98,.94),2.5)
area('Source localized reverse wall diffuse',(-4.2,.6,4.7),(-4.6,3.45,4.7),70,3.0,(.98,.98,.99))
# Cameras exact source angle/crop plan. Use source landmarks/actual rendered anchor review; no per-shot formal gate.
def camera(n):
 d=b.data.cameras.new(n);d.lens=50;d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.clip_start=.05;d.clip_end=100;o=link(b.data.objects.new(n,d));return o
camA=camera('Scene01 P01 native camera');camB=camera('Scene01 P02 native camera')
def camset(cam,loc,target,lens,frame):
 cam.location=loc;cam.rotation_euler=(V(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame);cam.data.keyframe_insert('lens',frame=frame)
camset(camA,(-.25,-7.4,4.55),(.18,0,4.06),49,0)
camset(camA,(-.18,-5.85,4.47),(.16,0,4.10),55,71)
camset(camB,(3.25,-6.35,4.55),(.00,.02,4.12),51,72)
camset(camB,(3.08,-5.82,4.49),(-.03,.02,4.18),53,129)
for cam in [camA,camB]:
 for obj in (cam,cam.data):
  if obj.animation_data and obj.animation_data.action:
   for fc in obj.animation_data.action.fcurves:
    for kf in fc.keyframe_points:kf.interpolation='LINEAR'
S.timeline_markers.clear()
for f,cam,n in [(0,camA,'SCENE01 angle P01'),(72,camB,'SCENE01 angle P02')]:S.timeline_markers.new(n,frame=f).camera=cam
S.camera=camA
# Source actor pose and locked source identity.
jax.location=(-.85,-.12,2.70);jax.rotation_euler=(0,0,math.radians(1))
mom.location=(1.10,.84,3.0);mom.rotation_euler=(0,0,math.radians(-1))
def rot(o,a):o.rotation_mode='XYZ';o.rotation_euler=tuple(math.radians(q) for q in a)
rot(jl,(-62,6,-3));rot(jr,(-62,-5,3));rot(jrarm,(-8,-30,-3));rot(mrarm,(-7,-27,4));rot(mhead,(0,0,5))
# Actual standalone native special props append. These are separate 3D prop objects, not new body controls.
with b.data.libraries.load(str(P/'preflight/props/scene01-special-props.blend'),link=False) as (src,dst):dst.objects=list(src.objects)
for o in dst.objects:
 if o and o.name not in C.objects:C.objects.link(o)
clip=b.data.objects['P-CLIPPER'];gum=b.data.objects['P-GUM'];blob=b.data.objects['P-GUM blob only'];tail=b.data.objects['P-GUM separate tapered strand']
# Native original hair and same attached gum as one accessory assembly; body and Face holder unchanged.
assembly=empty('Jax original hair and blob tracked attachment')
attach=assembly.constraints.new('COPY_TRANSFORMS');attach.name='Native Face attachment until actual source hair lift';attach.target=jface;attach.target_space='WORLD';attach.owner_space='WORLD'
hairloc=jhair.location.copy();hairrot=jhair.rotation_euler.copy();hairscale=jhair.scale.copy()
jhair.parent=assembly;jhair.location=hairloc;jhair.rotation_euler=hairrot;jhair.scale=hairscale
gum.parent=assembly;gum.location=(-.53,-.045,.78);gum.rotation_euler=(0,0,math.radians(-7));gum.scale=(.97,.97,.97)
clip.parent=marm;clip.rotation_mode='QUATERNION'
# Grip anchored on native distal Mom limb; no new wrist/fingers/controls. Orientation locked local.
palm=V((-.50,-.04,-1.50));propgrip=V((0,0,-.16));cliptip=V((0,0,.555))
rot(marm,(-21,168,-12));b.context.view_layer.update()
desired=Euler((math.radians(-3),math.radians(-18),math.radians(5)),'XYZ').to_quaternion()
clocal=marm.matrix_world.to_quaternion().inverted()@desired;clip.rotation_quaternion=clocal
clip.location=palm-clocal@propgrip
combined=palm+clocal@(cliptip-propgrip)
cuff=V((-.84,-.5,-1.1))
def lin(keys,f):
 if f<=keys[0][0]:return V(keys[0][1])
 if f>=keys[-1][0]:return V(keys[-1][1])
 for (a,x),(z,y) in zip(keys,keys[1:]):
  if a<=f<=z:
   t=(f-a)/(z-a);return V(x).lerp(V(y),t)
def jarm_pose(f):
 return lin([(0,(-24,124,2)),(48,(-24,124,2)),(52,(32,98,-8)),(79,(32,98,-8)),(80,(26,90,-6)),(82,(-7,65,-5)),(85,(-5,40,-5)),(88,(-2,13,-4)),(89,(0,4,-4)),(90,(0,0,-4)),(129,(0,0,-4))],f)
# Fresh source-derived numeric trajectory phase audit: actual native world matrices after every pose.
tracks=[];last_attach=None
pts=tail.data.splines[0].points
for f in range(130):
 S.frame_set(f);S.camera=camA if f<72 else camB
 rot(jarm,jarm_pose(f));rot(jhead,(-2 if f>=82 else 0,0,-17 if 82<=f<=96 else -9 if f>=97 else 1 if f>=72 else 0))
 if f<73:
  rot(marm,(-21,168,-12));mom.rotation_euler.z=math.radians(-1);rot(mhead,(0,0,5));mom.location=(1.10,.84,3)
 else:
  mom.rotation_euler.z=math.radians(-65);rot(mhead,(0,0,-37));mom.location=(1.10,.84,3)
  # Source actual causal near-crown target, existing single arm only. Correct local root positioning
  # through source pose staging if numerical reach/visibility needs repair, never change rig size.
  b.context.view_layer.update()
  crown=jh.matrix_world@V((.03,.30,.55))
  target=crown+V((.025,.06,.09))
  if f<97:target+=V((.0,.08,.08))
  elif f>105:target+=V((.12,.06,.06))
  local_target=mom.matrix_world.inverted()@target-marm.location
  vec=local_target.normalized()
  q=combined.normalized().rotation_difference(vec)
  marm.rotation_mode='QUATERNION';marm.rotation_quaternion=q
  # Same physical grip; aim fitted relative original actor location, retain exact source timing.
  guess=mom.matrix_world@(marm.location+q@combined)
  residual=(target-guess)
  if residual.length>.10:
   # Small root placement correction only across source f73 transition, not body scale. Limit source readable staging.
   delta=residual.normalized()*min(.36,max(0,residual.length-.065));mom.location+=delta
 for o in [jax,mom,jhead,jarm,jrarm,jl,jr,marm,mrarm,mhead]:
  o.keyframe_insert('location',frame=f)
  o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f)
 # When native arm mode changes, bake Mom arm to quaternion for entire source; see after loop conversion.
 if f<73:
  # existing local arm source pose in Quaternion; preserves same exact native transform
  qq=marm.rotation_euler.to_quaternion();marm.rotation_mode='QUATERNION';marm.rotation_quaternion=qq;marm.keyframe_insert('rotation_quaternion',frame=f)
 b.context.view_layer.update()
 if f<=96:last_attach=jface.matrix_world.copy()
 attach.influence=1.0 if f<=96 else 0.0;attach.keyframe_insert('influence',frame=f)
 if f>=97:
  assert last_attach
  base=last_attach.translation;q0=last_attach.to_quaternion();sc=last_attach.to_scale()
  right=camB.matrix_world.to_quaternion()@V((1,0,0));up=camB.matrix_world.to_quaternion()@V((0,1,0))
  off=lin([(97,(.02,.08,0)),(100,(.18,.94,0)),(103,(.70,1.10,.04)),(106,(1.18,.64,.07)),(110,(1.90,-.14,.09)),(112,(2.45,-.61,.10)),(113,(2.85,-1.25,.20)),(129,(5.4,-2.8,.40))],f)
  assembly.location=base-right*off.x+up*off.y+V((0,off.z,0));assembly.rotation_mode='QUATERNION';assembly.rotation_quaternion=Q((0,1,0),math.radians(min(32,(f-97)*2.0)))@q0;assembly.scale=sc
  for prop in ('location','rotation_quaternion','scale'):assembly.keyframe_insert(prop,frame=f)
 tail.hide_render=f>=79;tail.hide_viewport=f>=79;tail.keyframe_insert('hide_render',frame=f);tail.keyframe_insert('hide_viewport',frame=f)
 b.context.view_layer.update()
 if f<79:
  endpoint=jarm.matrix_world@cuff;inv=tail.matrix_world.inverted()
  end=inv@endpoint;start=V((-.29,0,.08))
  for i,pp in enumerate(pts):
   tt=i/(len(pts)-1);v=start.lerp(end,tt)+V((0,-.05*math.sin(tt*math.pi),-.015*math.sin(tt*math.pi)))
   pp.co=(*v,1);pp.keyframe_insert('co',frame=f)
  b.context.view_layer.update()
 data={'ordinal':f,'source_pts':f*256,'source_elapsed':f'{f}/60','JAX_root':list(jax.matrix_world.translation),'MOM_root':list(mom.matrix_world.translation),'camera':list(S.camera.matrix_world.translation),'JAX_native_cuff':list(jarm.matrix_world@cuff),'JAX_native_head_center':list(jh.matrix_world.translation),'MOM_native_clipper_grip':list(clip.matrix_world@propgrip),'MOM_native_clipper_teeth':list(clip.matrix_world@cliptip),'hair_blob_attachment_world':list(assembly.matrix_world.translation),'tail_visible':f<79,'hair_attached':f<=96,'misc_jax':116 if f<38 else 77 if f<82 else 102,'misc_mom':24}
 tracks.append(data)
# Interpolation for original rigid poses: dense source 60fps; source hard cuts and visibility steps.
for obj in [jax,mom,jhead,jarm,jrarm,jl,jr,marm,mrarm,mhead,assembly,tail,tail.data]:
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   for kf in fc.keyframe_points:kf.interpolation='CONSTANT' if ('hide_' in fc.data_path or 'influence' in fc.data_path) else 'LINEAR'
# Canonical source Misc texture binder: preserve native projection/material, switch existing authored source images only.
miscdir=next((P/'source/facepanel').glob('**/textures/Misc'))
def native_img(id,idx,skin):
 key=f'{id} Misc {idx}';im=b.data.images.get(key)
 if im and im.packed_file:im.use_fake_user=True;return im
 src=b.data.images.load(str(miscdir/f'texture.{idx:04d}.png'),check_existing=False);src.scale(384,384);pix=np.empty(384*384*4,np.float32);src.pixels.foreach_get(pix);rgba=pix.reshape(-1,4).copy();b.data.images.remove(src);aa=rgba[:,3:4].copy();rgba[:,:3]=rgba[:,:3]*aa+np.array(rgb(skin),np.float32)*(1-aa);rgba[:,3]=1
 im=b.data.images.new(key,384,384,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.update();im.pack();im.use_fake_user=True;return im
nt=jh.active_material.node_tree;n=nt.nodes;links=nt.links;base=n['Principled BSDF'];m0=n['Native Misc'];m0.image=native_img('JAX_HAIR',116,'efbd79')
i1=n.new('ShaderNodeTexImage');i1.name='Native Misc 77';i1.image=native_img('JAX_HAIR',77,'efbd79');i1.extension='EXTEND'
i2=n.new('ShaderNodeTexImage');i2.name='Native Misc 102';i2.image=native_img('JAX_HAIR',102,'efbd79');i2.extension='EXTEND'
val=n.new('ShaderNodeValue');val.name='Native Misc stepped index';z0=val.outputs[0]
for f,i,mi in [(0,0,116),(38,1,77),(82,2,102)]:
 z0.default_value=i;z0.keyframe_insert('default_value',frame=f);jh['Misc ID']=mi;jh.keyframe_insert(data_path='["Misc ID"]',frame=f)
for thresh,tex,previous in [(.5,i1,m0),(1.5,i2,None)]:
 v=n.new('ShaderNodeMath');v.operation='GREATER_THAN';v.inputs[1].default_value=thresh;links.new(z0,v.inputs[0]);mix=n.new('ShaderNodeMixRGB');links.new(v.outputs[0],mix.inputs[0]);links.new((previous.outputs[0] if previous else last.outputs[0]),mix.inputs[1]);links.new(tex.outputs[0],mix.inputs[2]);last=mix
links.new(last.outputs[0],base.inputs['Base Color'])
for obj in [nt,jh]:
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   for kf in fc.keyframe_points:kf.interpolation='CONSTANT'
# White source crown glint f121+, separate visible VFX on native head, not face layer.
star=mat('Separate source glint white','ffffff',.75,emis=True);gm=b.data.meshes.new('Source crown glint mesh')
v=[(math.cos(t)*(.35 if j%2==0 else .075),0,math.sin(t)*(.35 if j%2==0 else .075)) for j in range(8) for t in [j*math.pi/4]]
gm.from_pydata(v,[],[list(range(8))]);gm.update();gl=link(b.data.objects.new('Source crown shine separate VFX',gm));gm.materials.append(star);gl.parent=jface;gl.location=(0,-.05,.64)
for f,scale in [(0,0),(120,0),(121,.45),(125,.80),(129,1.03)]:
 gl.scale=(scale,)*3;gl.keyframe_insert('scale',frame=f)
# Exact visible source caption timing, native camera overlay text, no audio.
caps=json.loads((P/'research/SCENE01-caption-exact.json').read_text())
fontpath=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
font=b.data.fonts.load(str(fontpath)) if fontpath.is_file() else None
if font:
 try:font.pack()
 except RuntimeError:pass
whitecap=mat('Source caption white','ffffff',.7,emis=True);blackcap=mat('Source caption black outline','030303',.7,emis=True)
def overlay(cam,lo,hi):
 # Parent to active camera; lens-dependent scale and placement keyed every source frame.
 parent=empty(cam.name+' source caption screen anchor',(0,.70,-1.1),cam)
 for cap in caps:
  if cap['last']<lo or cap['first']>hi:continue
  for back,m in [(True,blackcap),(False,whitecap)]:
   d=b.data.curves.new('Caption '+cap['text'],'FONT');d.body=cap['text'];d.align_x='CENTER';d.align_y='CENTER';d.size=1;d.offset=.035 if back else 0;d.extrude=0;d.materials.append(m)
   if font:d.font=font
   ob=link(b.data.objects.new(cam.name+' cap '+cap['text'],d));ob.parent=parent;ob.location=(0,0,-.003 if back else 0)
   for f in sorted({0,max(lo,cap['first']),min(129,min(hi,cap['last'])+1),129}):
    vis=lo<=f<=hi and cap['first']<=f<=cap['last'];ob.hide_render=not vis;ob.hide_viewport=not vis;ob.keyframe_insert('hide_render',frame=f);ob.keyframe_insert('hide_viewport',frame=f)
   if ob.animation_data and ob.animation_data.action:
    for fc in ob.animation_data.action.fcurves:
     for p in fc.keyframe_points:p.interpolation='CONSTANT'
 for f in range(lo,hi+1):
  S.frame_set(f);vhalf=(18/cam.data.lens)*(16/9)*1.10
  parent.location=(0,vhalf*.70,-1.10);parent.scale=(vhalf*.091,)*3
  parent.keyframe_insert('location',frame=f);parent.keyframe_insert('scale',frame=f)
overlay(camA,0,71);overlay(camB,72,129)
# Render config current source exact cadence/aspect, silent. Phone-sized native preview.
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=12;S.render.resolution_x=360;S.render.resolution_y=640;S.render.resolution_percentage=100
S.render.fps=60;S.render.fps_base=1.0;S.frame_start=0;S.frame_end=129;S.render.image_settings.file_format='PNG';S.render.film_transparent=False;S.render.filepath='//scene01-preview.png';S.view_settings.view_transform='Standard';S.view_settings.exposure=-.10;S.view_settings.gamma=1
S.frame_set(0);S.camera=camA
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
assert all(im.packed_file for im in [m0.image,i1.image,i2.image,mh.active_material.node_tree.nodes['Native Misc'].image])
# The output is a genuinely new candidate checkpoint only; no approval inferred.
(O/'scene01-build-track.json').write_text(json.dumps({'source_sha256':l['source']['video']['sha256'],'actual_scene_start_receipt_sha256':a['receipt']['sha256'],'scene_id':'SCENE01','first':0,'last':129,'native_cast_sha256':sha(P/'preflight/cast-native-recovery-R3.blend'),'actual_native_pose_samples':tracks,'source_lock':'single stable JAX and MOM, source V1 current candidate, no QA pass'},indent=2))
b.ops.wm.save_as_mainfile(filepath=str(O/'scene01-native-initial.blend'),compress=True)
print('SCENE01_NATIVE_CANDIDATE_SAVED_NO_RENDER')

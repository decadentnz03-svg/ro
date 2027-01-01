"""Native first scene, Dad's strength; actual source scope only. No render."""
import bpy,math,hashlib,json,sys
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix,Euler
from math import pi,sin,cos,atan2,sqrt
p=Path(__file__).resolve().parent; dadfile,leadfile=map(Path,sys.argv[sys.argv.index('--')+1:])
assert hashlib.sha256(dadfile.read_bytes()).hexdigest()=='62d363bd11a9ce364422d9e2ad0037ac485710b99201294994c72134c6aba557'
assert hashlib.sha256(leadfile.read_bytes()).hexdigest()=='d77cac69dcd504b4696e1aceddf0c38522520e69fbc72235b430e1cabc8da2d6'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='JFCH04 S01 | Keine Kraft mehr';s.frame_start=1;s.frame_end=149;s.render.engine='BLENDER_EEVEE_NEXT';s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=30;s.render.fps_base=1;s['locale']='de-CH';s['status']='PRIVATE PRELOCK — rights held, no render'
s.world=bpy.data.worlds.new('Bright neutral sky');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.70,.81,.95,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.42
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except:pass
def col(n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
cast=col('Cast / native identities');kit=col('House 01 • kitchen');bath=col('House 02 • bathroom');hall=col('House 03 • lounge');props=col('Hero props');camcol=col('Cameras / light')
with bpy.data.libraries.load(str(dadfile),link=False) as (src,dst):
 dst.objects=[n for n in src.objects if n!='Portrait']
for o in dst.objects:
 cast.objects.link(o);o.animation_data_clear()
D=bpy.data.objects['DAD | R6'];assert D.type=='ARMATURE' and len(D.data.bones)==9
with bpy.data.libraries.load(str(leadfile),link=False) as (src,dst):
 chosen=['Redhead','Redhead Head','Redhead Torso','Redhead Left Arm','Redhead Right Arm','Redhead Left Leg','Redhead Right Leg','Redhead | Head','Redhead | Torso','Redhead | Left Arm','Redhead | Right Arm','Redhead | Left Leg','Redhead | Right Leg','Redhead hair','Face.004'];assert set(chosen)<=set(src.objects);dst.objects=chosen
for o in dst.objects:
 cast.objects.link(o);o.animation_data_clear()
J=bpy.data.objects['Redhead'];J.scale=(.90,)*3
for o in J.children:
 o.rotation_mode='XYZ';o.rotation_euler=(0,0,0)
# Native Dad preset facial art, no third-party face texture loaded in Dad-V4.
dadbody=[o for o in D.children if not o.name.startswith(('Showoff','Fine','Nope','Brain freeze','System crash','R6 | Torso','R6 | Left','R6 | Right'))]
face_sets={g:[o for o in D.children if o.name==g or o.name.startswith(g+'.')] for g in ('Showoff','Fine','Nope','Brain freeze','System crash')}
for bone in D.pose.bones:
 bone.rotation_mode='QUATERNION';bone.rotation_quaternion=Quaternion();bone.location=(0,0,0);bone.scale=(1,1,1)
for o in D.children:
 for q in list(o.constraints):o.constraints.remove(q)
D.scale=(1,)*3;bpy.context.view_layer.update()
# Weak form is an explicit reversible native shape key. Actual original strong Basis stays intact.
# Change only transverse width/depth around the same shoulder/hip axes; no length changes / no rig scaling.
def weak_morph(o):
 n=o.name;b=D.pose.bones[o.parent_bone];to=b.matrix.inverted()@D.matrix_world.inverted()@o.matrix_world;back=to.inverted()
 # y is bone length axis; keep every native point's y.
 o.shape_key_add(name='Basis');sk=o.shape_key_add(name='Source_Weakness')
 for v,k in zip(o.data.vertices,sk.data):
  c=to@v.co
  if 'Torso' in n:
   # preserve near-shoulder attachment at the same shoulder pivot; chest/waist thickness is visibly diminished.
   t=max(0,min(1,(c.y+.2)/1.8));fx=.63+.30*t;fz=.54+.15*t
  elif 'Arm' in n:
   u=max(0,min(1,c.y/2.5));fx=.77-.28*u;fz=.68-.22*u
  elif 'Hand' in n:fx=fz=.78
  else:fx=.67;fz=.77
  c.x*=fx;c.z*=fz;k.co=back@c
 sk.value=1
for o in dadbody:
 if o.name.endswith('| sculpt'):weak_morph(o)
for o in D.children:
 for m in o.modifiers:
  if m.type=='SUBSURF':m.levels=min(1,m.levels);m.render_levels=min(1,m.render_levels)
D.scale=(.80,)*3
# Skin and hair materials preserved exactly; approved donored black hair not arbitrarily changed to source brown.
def material(n,c,r=.54,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;v=m.node_tree.nodes.get('Principled BSDF');v.inputs['Base Color'].default_value=(*c,1);v.inputs['Roughness'].default_value=r;v.inputs['Metallic'].default_value=metal;return m
def link(o,c):
 for x in list(o.users_collection):x.objects.unlink(o)
 c.objects.link(o);return o
def box(n,loc,dims,mat,c,bev=.035):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
 if bev:
  m=o.modifiers.new('Practical edge','BEVEL');m.width=min(bev,min(dims)/4);m.segments=2
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return link(o,c)
def ball(n,loc,sizes,m,c):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=9,location=loc);o=bpy.context.object;o.name=n;o.scale=sizes;o.data.materials.append(m);return link(o,c)
def empty(n,c):
 o=bpy.data.objects.new(n,None);c.objects.link(o);return o
warm=material('warm plaster',(.82,.74,.55));mint=material('bath mint',(.38,.73,.67));sage=material('living sage',(.61,.75,.67));white=material('porcelain white',(.91,.91,.87));floorcol=material('limestone',(.78,.76,.69));oak=material('honey oak',(.35,.15,.06));blue=material('kitchen sage-blue',(.17,.38,.46));steel=material('satin appliance',(.72,.78,.80),.32,.16);dark=material('charcoal',(.09,.13,.17));slate=material('slate',(.18,.24,.30));window=material('window',(.46,.69,.86));red=material('scarlet',(.66,.022,.035));brushmat=material('toothbrush blue',(.025,.17,.68));green=material('indoor leaf green',(.09,.28,.12));wood=material('warm solid wood',(.41,.19,.06))
for c,y,wall,floormat in [(kit,0,warm,floorcol),(bath,25,mint,white),(hall,50,sage,oak)]:
 box(c.name+' / floor',(0,y,-.12),(13,11,.24),floormat,c,0)
 box(c.name+' / rear wall',(0,y+5.3,3.75),(13,.27,7.5),wall,c)
 box(c.name+' / plinth',(0,y+5.12,.20),(13,.09,.40),white,c)
 box(c.name+' / window surround',(-3.8,y+5.09,4.4),(3.4,.24,2.7),white,c)
 box(c.name+' / window glass',(-3.8,y+4.95,4.4),(3.12,.1,2.44),window,c)
 for dx in (-1.58,0,1.58):box('window muntin',(-3.8+dx,y+4.86,4.4),(.10,.11,2.52),white,c)
 box('window muntin',(-3.8,y+4.85,4.40),(3.25,.1,.1),white,c)
 for a,(x,yy,z,e,color,sz) in enumerate([(-3,-4,7,1200,(1,.90,.78),5),(4,-2,6.7,820,(.76,.87,1),5),(1,4.2,7.9,650,(1,.94,.85),4)]):
  ld=bpy.data.lights.new(c.name+' / area'+str(a),'AREA');ld.energy=e;ld.shape='DISK';ld.size=sz;ld.color=color;ob=bpy.data.objects.new(ld.name,ld);camcol.objects.link(ob);ob.location=(x,yy+y,z);ob.rotation_euler=(Vector((0,y,2.6))-ob.location).to_track_quat('-Z','Y').to_euler()
# Refrigerator actual open cavity, front-facing toward camera/actor (-Y). Hinged slab stable until Jax opens.
fr=[]
for n,xyz,size in [('cabinet back',(3.2,1.98,2.3),(1.96,.16,4.58)),('cabinet L',(2.26,1.25,2.3),(.14,1.55,4.58)),('cabinet R',(4.14,1.25,2.3),(.14,1.55,4.58)),('cabinet top',(3.2,1.25,4.48),(1.84,1.55,.18)),('cabinet base',(3.2,1.25,.15),(1.84,1.55,.22))]:
 fr.append(box('Refrigerator / '+n,xyz,size,steel,kit))
for z in (1.18,2.18,3.17):box('Refrigerator / EMPTY shelf',(3.2,1.24,z),(1.78,1.44,.064),white,kit)
hinge=empty('Fridge door semantic hinge',props);hinge.location=(4.08,.45,0)
door=box('Fridge hinged closed shell',(-.88,-.10,2.30),(1.78,.18,4.45),steel,props);door.parent=hinge
handle=box('Fridge grab handle',(-1.53,-.27,2.72),(.145,.17,.68),dark,props,.018);handle.parent=hinge
for z in (2.44,3.0):
 o=box('Fridge handle strut',(-1.53,-.19,z),(.10,.14,.11),steel,props);o.parent=hinge
box('Kitchen counter',(0,4.2,1.31),(5.1,1.57,2.58),blue,kit);box('Kitchen worktop',(0,4.2,2.60),(5.28,1.73,.19),slate,kit)
for x in (-1.6,0,1.6):box('Kitchen cupboard', (x,3.39,1.36),(1.51,.075,2.42),blue,kit)
# Basin with inset hollow opening; no invisible solid occupying where hands go.
box('Bathroom vanity',(-.7,27.16,1.20),(3.6,1.32,2.36),white,bath)
for n,loc,sz in [('basin ledge left',(-2.18,27.20,2.45),(.48,1.48,.18)),('basin ledge right',(.78,27.2,2.45),(.48,1.48,.18)),('basin back',(-.7,27.84,2.45),(2.46,.20,.18)),('basin front',(-.7,26.54,2.45),(2.46,.18,.18))]:box(n,loc,sz,white,bath)
box('Bathroom mirror',(-.72,29.97,4.14),(3.2,.10,2.42),window,bath,.04)
box('Bathroom mirror bezel',(-.72,30.06,4.14),(3.35,.06,2.57),steel,bath)
# Brush rests on right side ledge, within visible foreground.
brush=empty('Toothbrush semantic anchor',props);brush.location=(.78,26.63,2.60)
stem=box('Toothbrush / blue handle',(0,0,0),(.58,.105,.085),brushmat,props,.017);stem.parent=brush
head=box('Toothbrush / bristles',(-.30,0,.045),(.18,.14,.14),white,props,.017);head.parent=brush
# Lounge simple backdrop; sign is native readable geometry (German localization).
box('Lounge / sofa base',(-3.4,53.75,.75),(4.2,1.35,.62),blue,hall);box('Lounge / sofa back',(-3.4,54.28,1.55),(4.2,.30,1.25),blue,hall);box('Lounge / TV cabinet',(3.8,53.82,1.0),(3.0,1.30,2.0),oak,hall);box('Lounge / TV frame',(3.8,53.65,3.03),(2.91,.24,2.12),dark,hall);box('Lounge / TV display',(3.8,53.5,3.03),(2.73,.05,1.92),window,hall)
sign=empty('HELP sign semantic anchor',props)
pole=box('Sign / timber handle',(0,0,1.38),(.15,.18,3.60),wood,props,.025);pole.parent=sign
board=box('Sign / white board',(0,0,3.22),(2.65,.12,1.03),white,props,.045);board.parent=sign
t=bpy.data.curves.new('HILFE','FONT');t.body='HILFE!';t.align_x='CENTER';t.align_y='CENTER';t.size=.66;t.extrude=.009
txt=bpy.data.objects.new('Sign / localized text HILFE!',t);props.objects.link(txt);txt.parent=sign;txt.location=(0,-.072,3.22);txt.rotation_euler=(pi/2,0,0);t.materials.append(red)
# No generated sound. Six source-motivated cuts, one montage.
shots=[(1,25,'Fridge effort',(-.30,.23,2.66),(-6.0,-8.6,4.2),33),(26,37,'Grip / effort close',(1.48,.12,2.96),(-4.1,-5.8,3.70),38),(38,53,'Falls back on kitchen floor',(1.15,-.95,2.05),(-5.0,-8.1,3.01),36),(54,84,'The toothbrush',(.72,25.58,2.58),(4.7,17.25,3.88),38),(85,118,'Even the sign',(-.25,50.35,3.35),(-2.0,38.0,4.40),36),(119,149,'Jax / empty fridge',(2.40,.25,2.67),(-3.4,-7.8,3.28),36)]
for lo,hi,n,target,xyz,f in shots:
 cd=bpy.data.cameras.new(n);cd.type='PERSP';cd.lens=f;cd.sensor_fit='HORIZONTAL';cd.clip_end=100
 o=bpy.data.objects.new(n,cd);camcol.objects.link(o);o.location=xyz;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();m=s.timeline_markers.new(n,frame=lo);m.camera=o
 if lo==1:s.camera=o
def clamp(t):return max(0,min(1,t))
def ease(t):t=clamp(t);return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
def key(o,path,f):o.keyframe_insert(data_path=path,frame=f)
def setbone_world(name,direction,rest_contact=None):
 b=D.pose.bones[name];current=b.parent.matrix@b.parent.bone.matrix_local.inverted()@b.bone.matrix_local if b.parent else b.bone.matrix_local
 q=current.to_quaternion();v=q@(rest_contact.normalized() if rest_contact is not None else Vector((0,1,0)))
 wanted=v.rotation_difference(Vector(direction).normalized())@q;b.rotation_quaternion=q.inverted()@wanted;bpy.context.view_layer.update()
# Rig geometry known from actual weak key. Resolve a real selected native vertex for both palm IK endpoints.
hands={}
for side,idx in [('Left',2273),('Right',5122)]:
 b=D.pose.bones[side+' Hand'];o=bpy.data.objects[side+' Hand | sculpt'];sk=o.data.shape_keys.key_blocks['Source_Weakness'];pt=sk.data[idx].co
 hands[side]={'object':o.name,'vertex':idx,'point':tuple(b.matrix.inverted()@D.matrix_world.inverted()@(o.matrix_world@pt))}
contacts=[]
def reach(side,point,n,label,pole_hint=(0,0,-1)):
 # 2-segment analytic contact uses actual armature rest shoulder and wrist-to-palm measured offset, not stretched rig bones.
 arm=D.pose.bones[side+' Arm'];hand=D.pose.bones[side+' Hand'];local=Vector(hands[side]['point']);o=D.matrix_world.inverted()@Vector(point);a=arm.head.copy();v=o-a;L1=arm.bone.length;L2=local.length;d=v.length
 # nearest reachable target with quantitative miss if input is out of reach; caller preflight blocks unexpected miss.
 u=v.normalized();dist=max(abs(L1-L2)+1e-5,min(L1+L2-1e-5,d));pole=Vector(pole_hint)-u*Vector(pole_hint).dot(u)
 if pole.length<.1:pole=Vector((1,0,0))-u*u.x
 pole.normalize();h=(L1**2+dist**2-L2**2)/(2*dist);w=a+u*h+pole*sqrt(max(0,L1**2-h**2))
 setbone_world(side+' Arm',w-a);wrist=D.pose.bones[side+' Hand'].head.copy();goal=a+u*dist
 setbone_world(side+' Hand',goal-wrist,local)
 contacts.append({'frame':n,'label':label,'hand':hands[side]['object'],'vertex':hands[side]['vertex'],'target':list(point),'expected_error_BU':abs(d-dist)*.8})
def pose_reset():
 for b in D.pose.bones:b.rotation_quaternion=Quaternion();b.location=(0,0,0);b.scale=(1,1,1)
 bpy.context.view_layer.update()
def dadmesh_min(names,step=20):
 # Authored pose grounding from actual deformed/sculpted lower body geometry.
 out=[]
 for name in names:
  o=bpy.data.objects[name];s=o.data.shape_keys.key_blocks['Source_Weakness'];w=o.matrix_world
  # min over all exact rest morphed vertices, modifier smoothing can shift support a few millimeters.
  out.append(min((w@v.co).z for v in s.data))
 return min(out)
def orient_dad(xyz,yaw=0,pitch=0):
 D.location=xyz;D.rotation_mode='XYZ';D.rotation_euler=(pitch,0,yaw);pose_reset()
def bone_local(n,rv):
 b=D.pose.bones[n];b.rotation_quaternion=Euler(rv,'XYZ').to_quaternion();bpy.context.view_layer.update()
def set_face(group,n):
 for k,objs in face_sets.items():
  for o in objs:
   o.hide_render=k!=group;key(o,'hide_render',n)
def vis_actor(o,enabled,n):
 o.hide_render=not enabled;key(o,'hide_render',n)
 for ch in o.children_recursive:
  if o==D and (any(ch.name==i or ch.name.startswith(i+'.') for i in face_sets) or ch.name.startswith(('R6 | Torso','R6 | Left','R6 | Right'))):continue
  ch.hide_render=not enabled;key(ch,'hide_render',n)
for n in range(1,150):
 i=next(i for i,(lo,hi,*_) in enumerate(shots) if lo<=n<=hi);lo,hi,*_=shots[i];t=(n-lo)/(hi-lo)
 # All actual posed supports retained. Hidden actors live in separate unoccupied space.
 if n==lo:
  vis_actor(D,i<5,n);vis_actor(J,i==5,n)
  set_face('Nope' if i in (0,1,3) else ('Brain freeze' if i==2 else 'System crash' if i==4 else '__hidden__'),n)
 door_angle=1.28*ease((t-.02)/.30) if i==5 else 0.;hinge.rotation_euler[2]=door_angle;key(hinge,'rotation_euler',n)
 # Default staging: Dad stands and grips a static refrigerator (left palm). Fridge remains closed through failure.
 if i<=1:
  effort=sin(pi*clamp((n-1)/37))
  orient_dad((1.36,-1.68-.105*effort,0),pi)
  D.location.z-=dadmesh_min(['Left Leg | sculpt','Right Leg | sculpt'],1);bpy.context.view_layer.update()
  # target handle near front of bar, not inside solid slab.
  reach('Left',(2.55,.095,2.76),n,'fridge handle',(-1,0,-1))
  bone_local('Right Arm',(.25+.10*effort,0,-.16));bone_local('Head',(.14+.09*effort,0,.035*sin(n*.50)))
 elif i==2:
  # Grip has released at cut. Comedic collapse onto bottom, legs extend along floor, no stretched leg.
  q=ease(t);D.location=(1.38,-1.69-.85*q,0);D.rotation_mode='XYZ';D.rotation_euler=(0,0,pi);pose_reset()
  bone_local('Left Leg',(-pi/2*q,0,0));bone_local('Right Leg',(-pi/2*q,0,0))
  bone_local('Left Arm',(1.10+.24*sin(pi*t),0,-.14));bone_local('Right Arm',(1.30+.08*sin(pi*t),0,.13));bone_local('Head',(-.12*q,0,0))
  D.location.z-=dadmesh_min(['Left Leg | sculpt','Right Leg | sculpt','Torso | sculpt'],1);bpy.context.view_layer.update()
 elif i==3:
  orient_dad((1.92,25.08,0),pi)
  D.location.z-=dadmesh_min(['Left Leg | sculpt','Right Leg | sculpt'],1);bpy.context.view_layer.update()
  reach('Right',(.95,26.63,2.664),n,'toothbrush rests on ledge',(1,0,-1))
  bone_local('Left Arm',(.10+.12*sin(pi*t),0,.12));bone_local('Head',(.24+.05*sin(pi*t),0,0))
 elif i==4:
  # Stage standing in lounge then falling backwards. Source comedic intent: sign overbalances.
  q=ease((t-.34)/.66)
  orient_dad((.78,50.24,.0),0,pitch=.90*q)
  bone_local('Left Leg',(-.24*q,0,0));bone_local('Right Leg',(-.27*q,0,0))
  bone_local('Right Arm',(.44+.70*q,0,.30));bone_local('Head',(-.18*q,0,0))
  D.location.z-=dadmesh_min(['Left Leg | sculpt','Right Leg | sculpt','Torso | sculpt'],1);bpy.context.view_layer.update()
  # The lightweight sign pole is held in left palm; after release, rigid package settles by the side.
  if t<.32:
   gp=Vector((-.65,48.95,2.70));reach('Left',gp,n,'sign timber handle',(-1,0,-1));sign.location=gp-Vector((0,.105,.62));sign.rotation_euler=(0,0,0)
  else:
   k=ease((t-.32)/.68);sign.rotation_euler=Quaternion().slerp((Matrix.Rotation(pi/2,3,'Z')@Matrix.Rotation(-pi/2,3,'X')).to_quaternion(),k).to_euler();sign.location=(-.65,49.055,2.08*(1-k)+.12*k)
   bone_local('Left Arm',(.65+.95*q,0,-.18))
  key(sign,'location',n);key(sign,'rotation_euler',n)
 else:
  # Jax opens the fridge in a reverse setup and turns with a sad, explanatory gesture.
  orient_dad((0,80,0),0)
 for b in D.pose.bones:key(b,'rotation_quaternion',n)
 key(D,'location',n);key(D,'rotation_euler',n)
 # Only actual semantic objects hidden between remote scene cuts; no per-frame disappearance within a beat.
 for h in [sign,*sign.children]:
  h.hide_render=i!=4
  if n==lo:key(h,'hide_render',n)
 for h in [brush,*brush.children]:
  h.hide_render=i!=3
  if n==lo:key(h,'hide_render',n)
 if i==5:
  # Fridge opening from its free edge; reach with the genuine R6 LEFT forearm. Its rounded outer face
  # supplies a continuous contact coordinate. Only for this short reach, adjust lateral balance by the rooted pivot.
  opening=t<=.36
  blend=ease((t-.36)/.38)
  rootyaw=mix(pi-.20,-.27,blend)
  J.rotation_mode='XYZ';J.rotation_euler=(0,0,rootyaw)
  J.location=(1.32,-1.20,2.70) if opening else (release_location.lerp(Vector((1.32,-1.20,2.70)),ease((t-.36)/.64)))
  for b in J.children:
   pose=(0,0,0)
   if b.name.endswith('Head'):pose=(.18+.08*sin(pi*t),0,.13)
   if b.name.endswith('Right Arm'):pose=(-.73*ease((t-.51)/.35),0,0)
   if b.name.endswith('Left Arm'):pose=(-.48*ease((t-.57)/.28),0,0)
   b.rotation_euler=pose
  bpy.context.view_layer.update()
  if opening:
   arm=bpy.data.objects['Redhead Left Arm'];H=Vector((4.08,.45,2.73))+Matrix.Rotation(door_angle,3,'Z')@Vector((-1.53,-.355,0));sh=arm.matrix_world.translation
   horizontal=H-sh;horizontal.z=0
   # Keep the reach within the physical forearm surface. Translation ≤ required root lean, then one anchored foot.
   if horizontal.length>1.42:J.location+=horizontal.normalized()*(horizontal.length-1.42);bpy.context.view_layer.update();sh=arm.matrix_world.translation
   v=(H-sh);d=v.length/.9
   # R6 outer arm side plane x=-1.0 with its real beveled end region excluded; use local y=0.
   if d>=1.0:
    point=Vector((-1,0,-min(1.40,sqrt(max(0,d*d-1)))))
   else:
    point=Vector((-min(.935,sqrt(max(0,d*d-.25))),-.5,0))
   release_location=J.location.copy()
   q=J.matrix_world.to_quaternion();desired=(q@point.normalized()).rotation_difference(v.normalized())@q
   arm.rotation_euler=(q.inverted()@desired).to_euler()
   contacts.append({'frame':n,'label':'Jax opening fridge','hand':'Redhead | Left Arm','vertex':None,'target':list(H),'expected_error_BU':abs(d-point.length)*.9})
  for b in J.children:key(b,'rotation_euler',n)
 else:J.location=(0,90,2.70);J.rotation_euler=(0,0,0)
 key(J,'location',n);key(J,'rotation_euler',n)
for m in bpy.data.materials:
 if m.animation_data:m.animation_data_clear()
 if m.node_tree and m.node_tree.animation_data:m.node_tree.animation_data_clear()
# Keep frame interpolants deterministic and preserve frame-exact cuts.
for a in bpy.data.actions:
 for fc in a.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
s.frame_set(1);s.render.filepath='//github_only';s['source_sha']='a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2';s['scene_native_range']='1–149';s['donor_rights']='Dad targeted donor lineage pending intended use rights; Redhead face explicitly on commercial hold.'
bpy.data.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'JFCH04_S01_native.blend'),compress=True)
(p/'contact-intents.json').write_text(json.dumps({'native_frame_basis':'one-based','actual_contact_vertices':hands,'targets':contacts},indent=2))

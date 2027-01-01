"""Private JFCH01 scene 1. In a CLEAN Blender session append only character hierarchies drawn from the explicitly scoped S1 donor. No inherited animation, staging, camera or image render."""
import bpy, os, json, math, sys, hashlib
from mathutils import Vector
from math import sin,cos,sqrt,pi
from pathlib import Path
base=Path(__file__).resolve().parent
donor=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert hashlib.sha256(donor.read_bytes()).hexdigest()=='d77cac69dcd504b4696e1aceddf0c38522520e69fbc72235b430e1cabc8da2d6'
inv=json.loads((donor.parent/'native-actor-inventory.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; s.name='JFCH01 S01 | Die Reise des Päcklis'; s.frame_start=1;s.frame_end=271
s.render.engine='BLENDER_EEVEE_NEXT'; s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=30
s.render.image_settings.file_format='PNG';s.render.film_transparent=False; s['locale']='de-CH';s['source_frame_mapping']='native n -> source (n-1)*2';s['status']='UNREVIEWED'
s.world=bpy.data.worlds.new('Winter daylight');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.54,.71,.87,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except:pass
def col(n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
actors=col('01 • individuelle native R6-Figuren'); home=col('02 • Haus / Wintergarten'); snow=col('03 • Nachbarhaus / Gartenweg'); gifts=col('04 • Schleifenpaket'); lens=col('05 • Kamera / Licht')
def link(o,c):
 for l in list(o.users_collection): l.objects.unlink(o)
 c.objects.link(o);return o
roles={'J':'Redhead','B':'Brother','M':'Mom','G':'FR01.Grandma','U':'FR01.Uncle','N':'FR01.Neighbor'}
names={o['object'] for role in roles.values() for o in inv[role]}; 
with bpy.data.libraries.load(str(donor),link=False) as (src,dst):dst.objects=sorted(names)
for o in dst.objects:
 assert o is not None
 actors.objects.link(o);o.animation_data_clear()
 for co in list(o.constraints):o.constraints.remove(co)
 o.hide_render=False;o.hide_viewport=False
 # Current donor pose/shot motion is not a rest transform. For rig pivots return to original six-pivot design.
 if o.parent and o.parent.name in roles.values() and o.type=='EMPTY':o.rotation_mode='XYZ';o.rotation_euler=(0,0,0)
for a in list(bpy.data.actions):
 if a.users==0:bpy.data.actions.remove(a)
for m in bpy.data.materials:
 if m.animation_data:m.animation_data_clear()
 if m.node_tree and m.node_tree.animation_data:m.node_tree.animation_data_clear()
r={k:bpy.data.objects[v] for k,v in roles.items()}
parts={k:{p:next(a for a in o.children if a.name.endswith(' '+p)) for p in ['Left Leg','Right Leg','Left Arm','Right Arm','Torso','Head']} for k,o in r.items()}
# Screened once per actor. Plot-only sunglasses are NOT part of Mom's domestic wardrobe.
excluded=set()
for n in ['Mom | blue sunglasses plot variation']:
 obj=bpy.data.objects.get(n)
 if obj:excluded.update([obj,*obj.children_recursive])
for o in excluded:o.hide_render=True
def mat(name,color,rough=.55,metal=0,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if emit:b.inputs['Emission Color'].default_value=(*color,1);b.inputs['Emission Strength'].default_value=emit
 return m
def box(n,loc,dims,m,c=home,b=.045):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b:
  v=o.modifiers.new('subtle softened corners','BEVEL');v.width=min(b,min(dims)/4);v.segments=2;v=o.modifiers.new('face shading','WEIGHTED_NORMAL')
 return link(o,c)
def ball(n,loc,sz,m,c=home):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=loc);o=bpy.context.object;o.name=n;o.scale=sz;o.data.materials.append(m);return link(o,c)
def cone(n,loc,rad,h,m,c=home):
 bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=rad,radius2=0,depth=h,location=loc);o=bpy.context.object;o.name=n;o.data.materials.append(m);return link(o,c)
wood=mat('amber oak',(.37,.17,.067)); oak2=mat('heartwood',(.30,.12,.046));cream=mat('ivory wall',(.79,.72,.55));trim=mat('warm painted moulding',(.90,.88,.77)); evergreen=mat('fir green',(.025,.15,.075));red=mat('cranberry',(.50,.025,.052));gold=mat('aged brass',(.64,.36,.11),.35,.5);cush=mat('blue wool',(.043,.126,.23));rump=mat('pine rug',(.08,.23,.164)); snowmat=mat('dry snow',(.84,.89,.95));siding=mat('house in sage',(.22,.43,.43));glass=mat('winter sky',(.45,.70,.89),.6,0,.18);ribbon=mat('ribbon ochre',(.89,.47,.08),.31,.24);dark=mat('lacquer',(.05,.08,.088))
# Actors 4-5 units tall. Continuous flooring through the doorway, furniture clear of walking axis.
for i in range(15):
 box('oak floor %02d'%i,(-7.65+i*1.08,-.1,-.15),(1.077,12,.30),wood if i%3 else oak2,b=.012)
box('back wall',(.0,5.69,3.65),(17,.26,7.3),cream);box('skirting',(.0,5.43,.21),(17,.13,.42),trim)
for x in [-5.15,3.9]:
 box('window recess',(x,5.47,4.15),(3.1,.15,3.35),dark)
 box('cold winter glass',(x,5.34,4.15),(2.94,.12,3.18),glass)
 for z in [2.49,4.10,5.82]:box('window cross',(x,5.22,z),(3.21,.12,.085),trim)
 for dx in [-1.55,0,1.55]:box('window stile',(x+dx,5.20,4.15),(.11,.13,3.35),trim)
box('woven rug / underlay',(.25,.7,.014),(8.1,3.65,.028),trim)
box('woven rug / pile',(.25,.7,.032),(7.82,3.44,.016),rump)
for x in [-7.45,-4.13]:box('open doorway jamb',(x,1.50,3.1),(.15,.32,6.20),trim)
box('open doorway beam',(-5.79,1.50,6.14),(3.49,.32,.18),trim)
box('entry door swung open',(-7.45,3.03,3.02),(.21,3.06,6.04),cush);ball('door handle',(-7.29,2.0,2.8),(.12,.12,.12),gold)
box('sofa base',(3.7,3.72,1.03),(4.7,1.34,.58),cush);box('sofa back',(3.7,4.34,1.81),(4.7,.31,1.50),cush)
for dx in [-2.17,2.17]:box('sofa arm',(3.7+dx,3.75,1.5),(.38,1.50,.95),cush)
for x in [2.75,4.65]:box('sofa cushion',(x,3.60,1.49),(1.82,1.22,.30),cush)
for x in [1.7,5.7]:
 for y in [3.19,4.2]:box('sofa leg',(x,y,.43),(.18,.18,.86),wood)
for z,rad,h in [(1.8,1.25,2.65),(2.85,1.01,2.24),(3.65,.79,2.00)]:cone('seasonal tree',(0,4.48,z),rad,h,evergreen)
for i in range(15):
 th=2*pi*i*.62;z=1.3+(i%6)*.48;rad=max(.3,1.12-(z-1.3)*.23);ball('glass bauble',(rad*sin(th),4.48+rad*cos(th),z),(.11,.11,.13),[gold,red,trim][i%3])
box('canvas / backing',(-2.15,5.46,4.14),(1.3,.13,1.68),wood);box('winter landscape',(-2.15,5.36,4.14),(1.17,.07,1.55),siding)
# Exterior is a different house, detached by 30 units; snowy path has flat physical support.
for y in [30]:
 box('snow apron',(0,y,.0),(20,12,.12),snowmat,snow);box('slate garden path',(0,y+1,.09),(9,3.6,.06),trim,snow)
 for j in range(13):box('horizontal painted siding',(0,y+5.0,.30+j*.51),(18,.24,.48),siding,snow,b=.024)
 box('neighbour door',(-3.8,y+4.79,2.90),(3.3,.2,5.8),cush,snow)
 for dx in [-1.72,1.72]:box('jamb',(-3.8+dx,y+4.61,2.96),(.17,.16,5.95),trim,snow)
 box('lintel',(-3.8,y+4.61,5.89),(3.6,.16,.19),trim,snow)
 box('picture window',(2.3,y+4.69,3.65),(4.1,.25,2.95),trim,snow);box('blue afternoon reflection',(2.3,y+4.51,3.65),(3.84,.10,2.65),glass,snow)
 for x in [-7.1,6.8]:
  for z,rad,h in [(1.4,1.2,2.3),(2.5,.88,2.0),(3.35,.62,1.7)]:cone('snow fir',(x,y+3,z),rad,h,evergreen,snow);cone('snow tip',(x,y+3,z+.28),rad*.8,h*.76,snowmat,snow)
def light(n,loc,target,pow,size,color):
 data=bpy.data.lights.new(n,'AREA');data.energy=pow;data.shape='DISK';data.size=size;data.color=color;o=bpy.data.objects.new(n,data);lens.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for y in [0,30]:
 light('window key',(2,y-5,9),(-1,y+1,2.4),1450,7,(1,.90,.79));light('cool fill',(-7,y-2,6),(-2,y+2,2.1),890,6,(.72,.83,1));light('ceiling bounce',(0,y+4,8),(0,y,2),800,5,(1,.84,.72))
# Hero prop, kept as one physical box with constant dimensions/decoration.
holder=bpy.data.objects.new('Paket / Bezug',None);gifts.objects.link(holder)
for o in [box('Früchtekuchen / Karton',(0,0,0),(1.30,1.18,1.1),red,gifts,b=.055),box('goldenes Band längs',(0,0,0),(.15,1.19,1.11),ribbon,gifts,b=.009),box('goldenes Band quer',(0,0,0),(1.30,.15,1.11),ribbon,gifts,b=.009)]:
 o.parent=holder
for sig in [-1,1]:
 o=ball('Schleife',(sig*.17,0,.63),(.215,.105,.095),ribbon,gifts);o.parent=holder;o.rotation_euler[1]=sig*-.38
from mathutils import Matrix,Euler
def clamp(v,l=0,h=1):return max(l,min(h,v))
def ss(v):
 v=clamp(v);return v*v*(3-2*v)
def mix(a,b,t):return a+(b-a)*t
keys=tuple(r);scale={'J':.9,'B':.68,'M':.91,'G':.84,'N':.96,'U':.94}
# Parentage and texture topology kept; outfit/identity geometry retains its bind pose.
for k,o in r.items():
 o.scale=(scale[k],)*3;o.rotation_mode='XYZ'
 for ch in [o,*o.children_recursive]:
  if ch in excluded:continue
  ch.hide_render=False
def cam(name,ta,pos,l):
 d=bpy.data.cameras.new(name);d.lens=l;d.sensor_fit='HORIZONTAL';d.sensor_width=36
 o=bpy.data.objects.new(name,d);lens.objects.link(o);o.location=pos;o.rotation_euler=(Vector(ta)-o.location).to_track_quat('-Z','Y').to_euler();return o
shots=[
 (1,25,'Die Türe',(0,.3,2.35),(-1.15,-8.75,3.02),35),
 (26,51,'Das erste Päckli',(0,.0,2.60),(.56,-6.5,3.72),39),
 (52,78,'Keiner mag ihn',(-.05,.58,2.50),(.30,-8.65,3.15),32),
 (79,100,'Mutter schiebt weiter',(0,.05,2.60),(-.81,-6.55,3.50),39),
 (101,130,'Der nächste Empfänger',(.05,.0,2.78),(1.12,-7.66,3.29),39),
 (131,167,'Der Heimweg',(0,30.1,2.55),(.65,20.8,3.45),37),
 (168,188,'Zurück bei Oma',(-.2,30.1,2.42),(.83,21.33,2.82),38),
 (189,214,'Wieder Weihnachten',(0,.08,2.58),(-.25,-6.97,3.18),39),
 (215,234,'Unverkennbar',(.40,.18,2.97),(-1.45,-4.55,3.38),41),
 (235,271,'Damals vor meiner Geburt',(0,.0,2.60),(.58,-7.5,3.34),38)]
# Zoom/perspective deliberate. Full faces only after actual pixels; keep action left/right legible on a small screen.
cams=[]
def kf(o,path,f):o.keyframe_insert(path,frame=f)
for lo,hi,n,target,pos,l in shots:
 c=cam('S01 / '+n,target,pos,l);cams.append(c);m=s.timeline_markers.new(n,frame=lo);m.camera=c
 c.keyframe_insert('location',frame=lo);c.keyframe_insert('rotation_euler',frame=lo)
 d=Vector(target)-Vector(pos);amount=.20 if lo==215 else .12
 c.location=Vector(pos)+d.normalized()*amount;c.keyframe_insert('location',frame=hi);c.keyframe_insert('rotation_euler',frame=hi)
s.camera=cams[0]
# Walking without a hidden knee or prismatic scaling: heel/toe support anchors fixed in world.
# The planted rigid rectangle rocks about heel, briefly lies flat, then rocks about toe.
# This constitutes a rolling rigid R6 stance; pressure-edge test, no claim the whole inclined sole is still.
gait_records=[]
def walk(k,t,stepFrames,count,xstart,yd,dir,ground,n):
 sc=scale[k];d=.18;cycles=min(count-1,int(t//stepFrames));p=clamp((t-cycles*stepFrames)/stepFrames);a=mix(-d,d,p)
 e=.435 # measured flat section of actual bevelled source sole (leg mesh vertex, not bounding box)
 step=sc*(2*e*(1-cos(d))+4*sin(d));h0=xstart-dir*sc*(e*cos(d)-2*sin(d))
 hheel=h0+cycles*dir*step; toe=a>0;anchor=hheel+(dir*2*e*sc if toe else 0);edge=-e if toe else e
 forward=anchor+dir*sc*(edge*cos(a)+2*sin(a));hipz=ground+sc*(2*cos(a)-edge*sin(a));side=-1 if cycles%2==0 else 1
 roll=side*.125*sin(pi*p) # support-side lateral torso shifts a little; opposite hip is elevated
 rz=pi/2*dir;rw=Matrix.Rotation(rz,3,'Z')@Matrix.Rotation(roll,3,'Y')
 hipWorld=Vector((forward,yd+dir*side*.5*sc,hipz));rootWorld=hipWorld-rw@Vector((side*.5*sc,0,-sc))
 legang={'Left Leg':a if side==-1 else -a,'Right Leg':a if side==1 else -a}
 rel={part:(Matrix.Rotation(-roll,3,'Y')@Matrix.Rotation(v,3,'X')).to_euler() for part,v in legang.items()}
 gait_records.append(dict(native=n,actor=k,step=cycles,sub=p,stance='Left Leg' if side==-1 else 'Right Leg',edge_local_y=edge,contact_native_y=yd+dir*side*.5*sc,contact_native_x=anchor,ground=ground,roll_rad=roll))
 return tuple(rootWorld),(0,roll,rz),rel
def arms_edge(sc,a):
 # foremost plane in walking-forward direction and its local z-height.
 return sc*(1.5*sin(a)+.5*abs(cos(a))), sc*(3.5-1.5*cos(a)+(.5 if cos(a)>=0 else -.5)*sin(a))
# Stage typed poses in one evolving native scene. Inactive roles are suppressed by render visibility, not fake witnesses.
for n in range(1,272):
 i=next(i for i,sh in enumerate(shots) if sh[0]<=n<=sh[1]); lo,hi=shots[i][:2];t=(n-lo)/(hi-lo);offset=30 if i in [5,6] else 0;floor=.12 if offset else .040
 pair={0:('G','J'),1:('G','J'),2:('G','J'),3:('M','U'),4:('U','N'),5:('N','G'),6:('N','G'),7:('G','J'),8:('G','J'),9:('G','M')}[i];A,B=pair
 pairXY={}
 for k,side in zip(pair,[-1,1]):pairXY[k]=(side*(.65+1.5*scale[k]),offset+1.5*scale[k])
 show={A,B}
 if i==2:show={'J','M','B'} # Grandma is off-camera during family refusal
 if i==6:show={'G'}
 if i==8:show={'J'}
 if i==0:show={'G','J'}
 state={}
 for k in keys:
  sc=scale[k];side=1 if k==A else -1
  x,y=pairXY.get(k,(11+3*keys.index(k),offset+1.5));dir=side
  if i==2:
   if k=='M':x,y=3.02,2.02;dir=-.47
   if k=='B':x,y=.99,.40;dir=.02
   if k=='J':x,y=-2.55,1.20;dir=.20
  if i==8 and k=='J':x,y=.53,1.22;dir=-.40
  rz=dir*pi/2;rot=(0,0,rz);root=(x,y,floor+3*sc);ll={}
  if i==0 and k=='G':
   root,rot,ll=walk(k,(n-lo),12,2,pairXY[k][0]-2*sc*(.87*(1-cos(.18))+4*sin(.18)),y,1,floor,n)
  if i==5 and k=='N' and n<=141:
   root,rot,ll=walk(k,(n-131),10,1,x-sc*(.87*(1-cos(.18))+4*sin(.18)),y,1,floor,n)
  if i==6 and k=='G':
   root,rot,ll=walk(k,n-lo,10,2,pairXY[k][0],y,-1,floor,n);dir=-1
  arms={'Left Arm':0.,'Right Arm':0.}
  hand='Left Arm' if k==A else 'Right Arm'
  if i in [1,3,4,5,7,9]:
   if k==A: ang=pi/2*(1-.76*ss((t-.62)/.34))
   elif k==B:ang=pi/2*ss((t-.14)/.30)
   else:ang=0.
   arms[hand]=ang
  if i==0:
   if k=='G':arms['Left Arm']=pi/2
   if k=='J':arms['Right Arm']=.55*ss(t)
  if i==2:
   if k=='J':arms['Right Arm']=1.53
   if k=='M':arms['Left Arm']=.28+.78*ss((t-.2)/.50)
   if k=='B':arms['Right Arm']=.2+ .88*ss((t-.28)/.46)
  if i==6 and k=='G':arms['Right Arm']=1.45;hand='Right Arm'
  if i==8 and k=='J':arms['Right Arm']=1.32+.17*ss(t);hand='Right Arm'
  nod=(.030*sin(pi*t) if k in pair else 0)
  if i==2 and k in ['M','B']:nod=-.16*sin(pi*t)
  if i==8 and k=='J':nod=.14*ss(t)
  if i==6 and k=='G':nod=.055*sin(t*3*pi)
  headyaw=(-.27 if k==A else .27)*sin(pi*t); 
  if i==2: headyaw={'J':.42,'B':-.25,'M':-.45}.get(k,0)*ss(t)
  o=r[k];o.location=root;o.rotation_euler=rot;kf(o,'location',n);kf(o,'rotation_euler',n)
  for p,j in parts[k].items():
   if p in ll:pose=ll[p]
   elif p in arms:
    aa=arms[p];yaw=0.
    if i in [1,3,4,5,7,9] and p==hand and k in pair and aa>0:
     # Rigid block has a swept leading bevel; straight shoulder pitch alone pushes into the box before horizontal.
     # Outboard shoulder arc keeps the whole physical cross-section behind the parcel's side until intended touch.
     bound=1.5*sin(aa)+.5*abs(cos(aa));clear=1.5-.030*abs(cos(aa))
     if bound>clear:yaw=(1 if p=='Right Arm' else -1)*math.acos(clamp(clear/bound))
    pose=(Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(-aa,3,'X')).to_euler()
   elif p=='Head':pose=(nod,0,headyaw)
   else:pose=(0,0,0)
   j.rotation_euler=pose;kf(j,'rotation_euler',n)
  if n==lo:
   for ch in [o,*o.children_recursive]:
    ch.hide_render=k not in show or ch in excluded;kf(ch,'hide_render',n)
  state[k]=(Vector(root),rot,arms,hand,sc)
 # Directed holding point: the outer end of the actual rotated forearm, not a floating center socket.
 def giftpos(k):
  p,rot,angles,hand,sc=state[k];a=angles[hand];hs=-1 if hand=='Left Arm' else 1
  front,z=arms_edge(sc,a)
  u=Matrix.Rotation(rot[2],3,'Z');return p+u@Vector((hs*1.5*sc,-front-.65,z-3*sc))
 if i==2 or i==8:gp=giftpos('J')
 elif i==6:gp=giftpos('G')
 elif i==0:gp=giftpos(A)
 else:
  # The 1.1-high box bridges the small adult height difference while both straight palm end faces remain in contact.
  gp=giftpos(A).lerp(giftpos(B),ss((t-.47)/.13))
 holder.location=gp;kf(holder,'location',n)
 holder.rotation_euler[2]=state['J'][1][2]+pi/2 if i in (2,8) else 0;kf(holder,'rotation_euler',n)
# return shot9 historical warmth by changing a real fixture colour, not recycled source pixels.
for l in bpy.data.lights:
 l.keyframe_insert('color',frame=1);l.keyframe_insert('color',frame=234)
 if l.name.startswith('window key'):l.color=(1,.72,.44)
 if l.name.startswith('cool fill'):l.color=(.90,.73,.56)
 l.keyframe_insert('color',frame=235);l.keyframe_insert('color',frame=271)
for ac in bpy.data.actions:
 for fc in ac.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' or fc.data_path=='color' else 'LINEAR'
s.frame_set(1)
s.render.filepath='//_runner_only';s['scene_manifest']='contract.json';s['qa_pending']='Native diagnostic output, no actual witness or lock'
for scr in bpy.data.screens:
 for ar in scr.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_perspective='CAMERA'
# keep only referenced donor materials/images; strip backups and irrelevant unused animation.
bpy.data.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'JFCH01_S01.blend'),compress=True)
(base/'gait-anchors.json').write_text(json.dumps(gait_records,indent=1))
print('S1 native authored without render',len(s.objects),len(cams))

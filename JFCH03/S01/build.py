"""JFCH03 S01 actual opening from new SPELLING source (0..139 output ordinals), no prior scene reuse, no render."""
import bpy as b, math, hashlib,json,sys
from pathlib import Path
from mathutils import Vector as V,Matrix,Quaternion
from math import sin,cos,pi
D=Path(__file__).resolve().parent; OUT=D.parent/'checkpoint'
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
s.name='JFCH03 · Buchstabieren · S01';s.frame_start=1;s.frame_end=140;s.render.fps=30;s.render.fps_base=1;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.engine='BLENDER_EEVEE_NEXT';s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except:pass
def C(n):
 k=b.data.collections.new(n);s.collection.children.link(k);return k
room=C('Architektur · Wohnzimmer');setC=C('Möbel und Fenster');cast=C('Echte Rollen · Familie');toy=C('Buchstaben und Requisiten');FX=C('Emotionsgrafik · original');camC=C('Einstellungen und Licht')
M={}
def rgb(h):
 q=[int(h[i:i+2],16)/255 for i in [0,2,4]];return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in q)
for name,h in [('Mint','ADD6BC'),('Sage','80AA95'),('Ivory','FFF3DE'),('Ochre','E9B652'),('Oak1','C5965D'),('Oak2','CDA36E'),('Oak3','D8AB71'),('Oak4','BC8D5B'),('Grout','966B47'),('Violet','8557B2'),('Purple inset','B283CA'),('Blue','4289D0'),('Orange','DB7544'),('Coral','DE735D'),('Gold','EDBC43'),('Grass','63985D'),('Cream','F6D88E'),('Fur shadow','B98038'),('Nose','3A2B2B'),('Collar','D45049'),('Charcoal','25262E'),('Hair white','EDE7E1'),('Hair shadow','D3CAC2'),('Skin','FFE6CB'),('Blush','DD9386'),('Face','352B2E'),('White','FAF4EA'),('Heart','F26D82')]:
 m=b.data.materials.new(name);m.diffuse_color=(*rgb(h),1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb(h),1);p.inputs['Roughness'].default_value=.64;M[name]=m
def add(n,data,c):
 o=b.data.objects.new(n,data);c.objects.link(o);return o
def empt(n,p,c,pa=None):
 o=add(n,None,c);o.parent=pa;o.location=p;return o
vv0=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
ff0=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(n,p,dim,key,c,bev=.03,pa=None):
 me=b.data.meshes.new(n);me.from_pydata([tuple(v[i]*dim[i]/2 for i in range(3))for v in vv0],[],ff0);me.update();o=add(n,me,c);o.parent=pa;o.location=p;o.data.materials.append(M[key])
 if bev:
  d=o.modifiers.new('Weiche reale Kante','BEVEL');d.width=min(bev,min(dim)*.3);d.segments=2
  o.modifiers.new('Flächennormale','WEIGHTED_NORMAL')
 return o
def ell(n,p,sc,key,c,pa=None):
 N=20;J=12;vv=[];ff=[]
 for j in range(J+1):
  phi=-pi/2+j*pi/J
  for i in range(N):
   a=i*2*pi/N;vv.append((sc[0]*cos(a)*cos(phi),sc[1]*sin(a)*cos(phi),sc[2]*sin(phi)))
 for j in range(J):
  for i in range(N):ff.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 me=b.data.meshes.new(n);me.from_pydata(vv,[],ff);me.update();o=add(n,me,c);o.parent=pa;o.location=p;o.data.materials.append(M[key]);[setattr(f,'use_smooth',True)for f in me.polygons];return o
def textmesh(n,txt,p,sz,key,c,pa=None):
 data=b.data.curves.new(n,'FONT');data.body=txt;data.align_x='CENTER';data.align_y='CENTER';data.size=sz;data.extrude=.0015;data.bevel_depth=0;obj=add(n,data,c);obj.rotation_euler=(pi/2,0,0);obj.location=p;b.context.view_layer.update();mesh=b.data.meshes.new_from_object(obj.evaluated_get(b.context.evaluated_depsgraph_get()))
 m=add(n+' | actual glyph mesh',mesh,c);b.data.objects.remove(obj,do_unlink=True);m.parent=pa;m.location=p;m.rotation_euler=(pi/2,0,0);m.data.materials.append(M[key]);return m
def key(o,prop,f,v):
 setattr(o,prop,v);o.keyframe_insert(data_path=prop,frame=f)
def line(n,p,q,th,mat,c,pa=None):
 a,bb=V(p),V(q);o=box(n,(a+bb)/2,(th,th,(a-bb).length),mat,c,th*.25,pa);o.rotation_euler=(bb-a).to_track_quat('Z','Y').to_euler();return o
# Room coherent geography: central purple double entry, tall paired windows, mint walls. Original house; no imported map.
box('Echtholz-Unterboden',(0,0,-.115),(19.6,15.0,.23),'Grout',room,0)
for j in range(19):
 y=-7.1+j*.775
 for i in range(5):
  x=-7.84+i*3.92
  box('Eiche · Parkett',(x,y,-.025),(3.904,.763,.05),'Oak'+str(1+(j+i*3)%4),room,.008)
box('Mintwand hinten',(0,6.2,4.25),(19.6,.28,8.5),'Mint',room)
box('Mintwand links',(-9.8,0,4.25),(.25,12.4,8.5),'Mint',room)
box('Mintwand rechts',(9.8,0,4.25),(.25,12.4,8.5),'Mint',room)
for x in [-9.61,9.61]:box('Seitliche Fussleiste',(x,0,.24),(.12,12.4,.48),'Ivory',room)
box('Sockel hinter',(0,6.03,.24),(19.5,.18,.48),'Ivory',room)
box('Kronleiste',(0,6.03,8.12),(19.5,.26,.31),'Ivory',room)
box('Türfassung',(0,5.98,3.20),(5.88,.20,6.4),'Ivory',room)
for x in [-1.34,1.34]:
 box('Violette Tür',(x,5.83,2.95),(2.62,.19,5.80),'Violet',room,.05)
 for z in [1.45,4.15]:box('Tür Kassette',(x,5.71,z),(2.0,.10,1.98),'Purple inset',setC,.05)
 xh=.20 if x>0 else -.20;ell('Türknauf',(xh,5.58,2.77),(.11,.11,.11),'Gold',setC)
for x in [-6.75,6.75]:
 box('Fensterfassung',(x,6.0,4.28),(4.12,.19,4.7),'Ivory',room)
 box('Fensterlicht',(x,5.87,4.28),(3.78,.08,4.25),'Blue',setC,.065)
 for xx in [-1,1]:box('Fenstersprosse',(x+xx*.91,5.79,4.28),(.085,.1,4.12),'Ivory',setC)
 box('Fenstersprosse waagrecht',(x,5.79,4.28),(3.68,.1,.09),'Ivory',setC)
 for sg in [-1,1]:box('Terrakotta Vorhang',(x+sg*1.92,5.45,4.38),(.48,.14,4.87),'Coral',setC,.055)
box('Orange Tisch hinten',(-7.0,3.0,1.08),(4.40,1.25,1.89),'Gold',setC,.12)
box('Oranger Tisch Plattenkante',(-7,3,2.10),(4.59,1.36,.19),'Cream',setC,.06)
for i in range(3):box('Schubladen Naht',(-7,2.341,.55+i*.51),(4.15,.055,.028),'Ochre',setC,.006)
# Low violet couch, mostly background right; no source beat on it in S01.
box('Sofa Untergestell',(7.25,3.1,.65),(4.4,2.27,1.25),'Violet',setC,.16)
box('Sofa Sitzbank',(7.25,2.93,1.40),(4.0,1.88,.43),'Purple inset',setC,.10)
box('Sofa Rücken',(7.25,3.93,2.12),(4.5,.47,2.66),'Violet',setC,.14)
for x in [5.18,9.34]:box('Sofa seitlich',(x,2.93,1.8),(.44,2.22,1.57),'Violet',setC,.12)
for x,z in [(6,2.77),(7.45,2.65),(8.68,2.72)]:box('Gelbes Kissen',(x,3.60,z),(1.1,.42,.91),'Gold',setC,.16)
# Actual character placement across a bright source-like room. Canonical lead body imported unchanged.
leadfile=D/'Redhead.blend';assert hashlib.sha256(leadfile.read_bytes()).hexdigest()=='4a38fab770a6f7e6a7e0402f221c1cdabdc6b7f78d9de7b164945c0c6fa844da'
with b.data.libraries.load(str(leadfile),link=False)as(src,dst):dst.collections=['Redhead • intact native R6']
for col in dst.collections:s.collection.children.link(col)
J=b.data.objects['Redhead'];J.location=(-3.25,.9,2.61);J.rotation_euler=(0,0,.10)
# Authentic source-specific little sister: short white fluffy hair, black shirt and white spotted trousers; no previous younger brother/sibling donor replacement.
baby=empt('SISTER03 · jüngere Schwester',(0,-.28,0),cast)
def bp(n,p,pa=None):return empt(n,p,cast,pa or baby)
t=bp('Sister · torso joint',(0,0,1.22));head=bp('Sister · head joint',(0,0,.97),t)
box('Sister · charcoal torso',(0,0,.48),(.99,.54,.96),'Charcoal',cast,.075,t)
# Shirt label is translated and formed from real glyph meshes, not a baked source image.
textmesh('Sister shirt label A','PAPA IST',(0,-.278,.62),.134,'White',cast,t)
textmesh('Sister shirt label B','EIN GORILLA',(0,-.278,.43),.112,'White',cast,t)
ell('Sister · rounded skin head',(0,0,.43),(.48,.43,.46),'Skin',cast,head)
# Oversized white fluffy cap with irregular original lobes and brows. Brow/eyes do not borrow external Misc art.
ell('Sister · silver fluffy crown',(0,.09,.77),(.53,.47,.34),'Hair white',cast,head)
for i,(x,z)in enumerate([(-.37,.57),(-.23,.81),(0,.87),(.22,.81),(.40,.62)]):
 o=ell('Sister hair lock',(x,-.22,z),(.21,.27,.24),'Hair shadow' if i in (0,4) else 'Hair white',cast,head);o.rotation_euler=(0,(i-2)*.19,0)
for x in [-.19,.19]:
 ell('Sister · rosy cheek',(x,-.405,.34),(.091,.016,.052),'Blush',cast,head)
 e=ell('Sister · dark happy eye',(x*.90,-.423,.49),(.05,.025,.069),'Face',cast,head)
 ell('Sister · glint',(x*.90-.012,-.443,.515),(.012,.007,.014),'White',cast,head)
ell('Sister · tiny happy smile',(0,-.433,.307),(.103,.018,.043),'Face',cast,head)
for side in [-1,1]:
 arm=bp('Sister shoulder '+str(side),(side*.58,0,.82),t);box('Sister · black sleeve',(0,0,-.32),(.38,.48,.68),'Charcoal',cast,.055,arm);box('Sister · hand',(0,0,-.77),(.37,.43,.25),'Skin',cast,.055,arm)
 # Full white child shoes/trousers, playful black spots genuine design, not another child costume.
 hip=bp('Sister hip '+str(side),(side*.267,0,1.22));box('Sister · snow leg',(0,0,-.610),(.505,.61,1.22),'White',cast,.055,hip)
 for px,pz in [(-.13,-.88),(.11,-1.02),(.09,-.68)]:ell('Sister · spots',(px,-.307,pz),(.062,.011,.078),'Charcoal',cast,hip)
# DOG source supporting animal, an original native stylized block/rounded-canid, not a cow; misspelling doesn't physically transform.
dog=empt('DOG03 · Hund',(-1.91,-1.88,0),cast)
torso=empt('Dog body pivot',(0,0,1.08),cast,dog);box('Dog body',(0,.17,.23),(.74,1.52,.83),'Cream',cast,.19,torso)
neck=empt('Dog head pivot',(0,-.54,.45),cast,torso)
ell('Dog head',(0,-.27,.18),(.48,.45,.50),'Cream',cast,neck);ell('Dog muzzle',(0,-.68,.03),(.34,.25,.22),'Cream',cast,neck);ell('Dog black nose',(0,-.862,.078),(.135,.085,.075),'Nose',cast,neck)
for x in [-.225,.225]:
 ell('Dog eye',(x,-.605,.31),(.057,.026,.064),'Nose',cast,neck)
 ear=ell('Dog droopy ear',(x*1.95,-.22,.09),(.14,.27,.40),'Fur shadow',cast,neck);ear.rotation_euler.y=x*.7
for x in [-.25,.25]:
 for y in [-.44,.68]:box('Dog foot',(x,y,.48),(.24,.29,.96),'Cream',cast,.065,dog)
tail=empt('Dog tail pivot',(0,.94,.34),cast,torso);line('Dog tail',(0,0,0),(0,.69,.63),.19,'Cream',cast,tail)
box('Dog red collar',(0,-.48,.48),(.57,.15,.17),'Collar',cast,.04,torso);ell('Dog tag',(0,-.61,.40),(.097,.042,.125),'Gold',cast,torso)
# Genuine approved dad rig & exact active geometry. No Dad-V4 weak sculpt mutation from EP04 is used.
df=D/'Dad-V4.blend';assert hashlib.sha256(df.read_bytes()).hexdigest()=='62d363bd11a9ce364422d9e2ad0037ac485710b99201294994c72134c6aba557'
with b.data.libraries.load(str(df),link=False)as(src,dst):dst.objects=[n for n in src.objects if n!='Portrait']
for o in dst.objects:cast.objects.link(o);o.animation_data_clear()
dad=b.data.objects['DAD | R6'];assert len(dad.data.bones)==9
# Preserve active geometric shape. Neutral pose then downward arm target, fixed body scale relative to other figures.
dad.location=(4.25,1.2,0);dad.scale=(.99,)*3;dad.rotation_euler=(0,0,-.065)
for p in dad.pose.bones:p.rotation_mode='QUATERNION';p.rotation_quaternion=Quaternion((1,0,0,0));p.location=(0,0,0);p.scale=(1,1,1)
for o in dad.children:
 if o.name.startswith('Showoff'):o.hide_render=False;o.hide_viewport=False
 # canonical inactive face sets and hidden scaffolds remain as source; do not enable unrelated layers.
 for mod in o.modifiers:
  if mod.type=='SUBSURF':mod.levels=min(mod.levels,1);mod.render_levels=min(mod.render_levels,1)
# Solve desired hand posture via native rest bone axis; no new joints and no stretching.
arm_targets={}
for name,sign in [('Left Arm',-1),('Right Arm',1)]:
 p=dad.pose.bones[name];rest=p.bone.matrix_local.to_3x3().normalized();rest_dir=rest@V((0,1,0))
 arm_targets[name]=[(1,V((sign*.25,-.08,-1.0))), (43,V((sign*.32,-.14,-1))), (58,V((sign*.55,-.20,-1))), (75,V((sign*.30,-.15,-1))), (82,V((sign*.25,-.08,-1))), (120,V((sign*.38,-.10,-1))), (140,V((sign*.23,-.07,-1)))]
 for f,q in arm_targets[name]:key(p,'rotation_quaternion',f,rest.inverted().to_quaternion()@rest_dir.rotation_difference(q.normalized())@rest.to_quaternion())
# Actual foot support shifts dad ROOT once (no visible vertical sliding).
b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
feet=[b.data.objects[n] for n in ['Left Leg | sculpt','Right Leg | sculpt']]
lo=min((o.evaluated_get(dg).matrix_world@v.co).z for o in feet for v in o.evaluated_get(dg).data.vertices);dad.location.z-=lo
# Mom included only through verified exact recovered actor when available, no fabricated canonical substitute.
mom=None
if (D/'MOM_REAL.blend').is_file():
 assert hashlib.sha256((D/'MOM_REAL.blend').read_bytes()).hexdigest()=='37207253587f72417419da44ea1e97d3477a972172ef352f747fb5c4cde13a4a'
 with b.data.libraries.load(str(D/'MOM_REAL.blend'),link=False)as(src,dst):dst.objects=src.objects[:]
 for o in dst.objects:
  if o.name not in cast.objects:cast.objects.link(o)
 moms=[o for o in dst.objects if o.parent is None and o.type in ['EMPTY','ARMATURE']]
 assert len(moms)==1,moms
 mom=moms[0];mom.location.x=1.5;mom.location.y=3.9;mom.rotation_euler.z=.08
 s.frame_set(1);b.context.view_layer.update()
 # one fixed support placement; no animated scale. Actual source rig geometry/face unchanged.
 d=b.context.evaluated_depsgraph_get();msh=[o for o in mom.children_recursive if o.type=='MESH' and not o.hide_render]
 low=min((o.evaluated_get(d).matrix_world@v.co).z for o in msh for v in o.evaluated_get(d).data.vertices);mom.location.z-=low
# Lead and sister actor action: children stand, point at toys, express bemused affection; no root glides or fake gait.
for n in range(140):
 f=n+1;u=n/30
 if mom:
  key(b.data.objects['Mom Head'],'rotation_euler',f,(.03+(.11 if 82<=n<115 else 0),0,-.19 if 82<=n<115 else -.08))
  for side,sg in [('Left',-1),('Right',1)]:
   aa=b.data.objects['Mom '+side+' Arm'];a=.10+.08*sin(u*2.1) if n<82 else .15+.09*sin(u*4)
   key(aa,'rotation_euler',f,(-a*(1.8 if n>=82 else .5),0,sg*.025))
 for side,sg in [('Left',-1),('Right',1)]:
  j=b.data.objects['Redhead '+side+' Arm'];amt=.18+.40*sin(u*2.7+sg*.7)**2 if n<41 else (.15 if n<115 else .45+.20*sin((n-115)*pi/24)**2)
  key(j,'rotation_euler',f,(-.18*amt,0,sg*amt))
  j2=b.data.objects['Sister shoulder '+str(sg)];rot=.22+.46*sin(u*3.7+sg*.6)**2 if n<82 else .74+.16*sin((n-82)*.14)
  key(j2,'rotation_euler',f,(-.12,0,sg*rot))
 key(head,'rotation_euler',f,(.06*sin(u*4),.055*sin(u*3),.13*sin(u*3.6)))
 key(b.data.objects['Redhead Head'],'rotation_euler',f,(.04,0,-.19-.09*sin(u*.9)))
 key(neck,'rotation_euler',f,(.025,0,.12*sin(u*3)))
 key(tail,'rotation_euler',f,(0,0,.38*sin(u*8.5)))
# Real readable wooden children's blocks. Each cube and raised glyph is a physical child of the same anchor.
palette=['Coral','Gold','Blue','Grass','Violet']
def block(n,char,cc,pos,size=.92):
 root=empt(n,pos,toy);box(n+' body',(0,0,0),(size,size,size),'Ivory',toy,.07,root)
 # coloured beveled outside rim, raised matching letter as real mesh
 surf=box(n+' inset rim',(0,-size/2-.007,0),(size*.89,.045,size*.89),cc,toy,.035,root)
 box(n+' inner pale face',(0,-size/2-.036,0),(size*.72,.018,size*.72),'Ivory',toy,.025,root)
 textmesh(n+' letter',char,(0,-size/2-.047,0),size*.58,cc,toy,root)
 return root
def vis(root,f,on):
 for o in [root,*root.children_recursive]:
  o.hide_render=not on;o.keyframe_insert(data_path='hide_render',frame=f);o.hide_viewport=not on;o.keyframe_insert(data_path='hide_viewport',frame=f)
# Opening alphabet pile; source editorial flying toy blocks. Make each arc end on physically supported surface and stop.
letters='ZDHVAKBCEFGILMNOPQRSTW'
opening=[]
for i,ch in enumerate(letters[:16]):
 cc=palette[i%5];row=0 if i<9 else 1;idx=i if row==0 else i-9
 # row behind separated from front, not an unsupported floating stack.
 pos=((-4.44+idx*1.11) if row==0 else (-4.05+idx*1.35),(-5.20 if row==0 else -4.02),.46)
 r=block('Opening alphabet '+str(i),ch,cc,pos);opening.append(r);vis(r,1,True);vis(r,43,False)
 for f in [1,9,17,26,34,42]:
  u=(f-1)/41;z=.46 if i<9 else .46+((.9+.42*(i%3))*sin(pi*u))
  # each jumping rear block rises where it starts, no intersection with front pile
  key(r,'location',f,(pos[0],pos[1],z));key(r,'rotation_euler',f,((.18 if i>8 else .0)*sin(pi*u),(.23 if i>8 else .0)*sin(2*pi*u),(.31 if i>8 else .04)*sin(pi*u)))
# Dog labelled KUH: source COW gag; localized German keeps the wrong animal label. Dad labelled MAMA: source MOM gag.
wrong=[]
for kind,word,x0,y,start,end in [('Hund falsch','KUH',-3.60,-4.13,43,58),('Papa falsch','MAMA',1.94,-3.55,59,82)]:
 for i,ch in enumerate(word):
  r=block(kind+' '+str(i),ch,palette[(i+1)%5],(x0+1.10*i,y,.46));wrong.append(r)
  vis(r,1,False);vis(r,start,True);vis(r,end+1,False)
  # One source block flips down into line by visible reveal. Final text faces lens; floor at z=0.
  for f,zz,ang in [(start,1.18 if i==len(word)-1 else .46,.42 if i==len(word)-1 else 0),(min(start+6,end),.46,0),(end,.46,0)]:
   key(r,'location',f,(x0+1.10*i,y,zz));key(r,'rotation_euler',f,(ang,0,0))
# Original 3D heart motifs as directly source-motivated affection graphic (not soundtrack), appear in reaction setup only.
def heart(n,sz=.23):
 verts=[];faces=[]
 for z in [-.028,.028]:
  for j in range(36):
   t=2*pi*j/36;verts.append((sz*16*sin(t)**3/16,z,sz*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/17))
 for i in range(36):faces.append((i,(i+1)%36,36+(i+1)%36,36+i))
 faces.extend([tuple(reversed(range(36))),tuple(range(36,72))]);me=b.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();o=add(n,me,FX);o.data.materials.append(M['Heart']);return o
for i,(x,z)in enumerate([(-1.05,2.65),(1.12,2.95),(-.73,3.54),(1.0,3.75)]):
 o=heart('Affection heart '+str(i),.27+.045*(i%2));o.location=(x,-.8,z);vis(o,1,False);vis(o,83,True);vis(o,116,False)
 for f in [83,94,106,120,140]:
  u=(f-83)/57;key(o,'location',f,(x+.17*sin(u*2*pi+i),-.80,z+.66*u));key(o,'rotation_euler',f,(0,.12*sin(u*pi+i),.2*sin(u*2*pi+i)))
# Native cinematic camera setups sourced from actual n0,42,58,82,115. No image plate or disconnected pilot.
def camera(n,p,a,l):
 cd=b.data.cameras.new(n);cd.lens=l;cd.sensor_fit='VERTICAL';cd.sensor_height=32;cd.clip_start=.05;cd.clip_end=110;o=add(n,cd,camC);o.location=p;o.rotation_euler=(V(a)-o.location).to_track_quat('-Z','Y').to_euler();return o
c0=camera('01 · Lernspiel',(-.25,-16.3,4.9),(.72,1.05,3.15),22)
c1=camera('02 · Hund ist KUH',(-1.8,-11.2,3.30),(-1.77,-1.0,1.95),27.5)
c2=camera('03 · Papa ist MAMA',(5.8,-13.4,4.2),(4.0,.2,3.4),28)
c3=camera('04 · So süss',(1.35,-10.6,3.65),(1.65,.12,2.8),25.5)
c4=camera('05 · Familie sagt nicht Nein',(-.25,-17.3,4.9),(.78,1.08,3.2),22.5)
for f,o in [(1,c0),(43,c1),(59,c2),(83,c3),(116,c4)]:s.timeline_markers.new(o.name,frame=f).camera=o
s.camera=c0;s.world=b.data.worlds.new('Helles Tageslicht');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.78,.88,1,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.68
def light(n,p,e,sz,col,look):
 l=b.data.lights.new(n,'AREA');l.energy=e;l.shape='DISK';l.size=sz;l.color=col;o=add(n,l,camC);o.location=p;o.rotation_euler=(V(look)-o.location).to_track_quat('-Z','Y').to_euler()
light('Fenster Tageslicht',(-7,-4,9.0),1900,7.5,(1.0,.87,.72),(0,1,2));light('Diffuse Front',(5,-5,8),1550,7.0,(.8,.90,1),(0,1,2));light('Rim',(0,4.8,8.8),1100,5,(1.,.90,.81),(0,.2,2.5))
for a in b.data.actions:
 for fc in a.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path in ('hide_render','hide_viewport') else 'LINEAR'
s['locale']='de-CH';s['episode']='JFCH03';s['source_sha256']='05acb9d2396d2bfea2790c73658cde6716e25ed40852de3a5a9be644bdb1d7fb';s['source_ordinals']='0..279 original 60FPS, output ordinals 0..139 exact 30FPS map';s['stage']='actual first scene prelock, never rendered';s['mom_status']='Loaded recovered canonical base; new scene independent review pending' if mom else 'MOM_REAL canonical donor recovery pending; no substitute; cannot render all required scene roles yet.'
s.frame_set(1);b.context.view_layer.update();s.render.filepath='//never-render-locally/';b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(OUT/'JFCH03_S01_native.blend'),compress=True)
print('S01 actual native',len(s.objects),'objects',s.frame_end,'frames; no local render',s['mom_status'])

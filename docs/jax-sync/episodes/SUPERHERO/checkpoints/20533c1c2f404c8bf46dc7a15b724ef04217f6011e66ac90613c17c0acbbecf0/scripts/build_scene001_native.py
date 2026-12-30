"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Authorized full semantic Scene001 V1 recovery. Native R6/Misc source only, six angles in one scene."""
from pathlib import Path
import bpy as b,math,json,sys,hashlib,random,struct,bmesh
import numpy as np
from mathutils import Vector as V, Matrix as M
E=Path(__file__).resolve().parents[1];P=E/'preflight';N=E/'scene001';N.mkdir(exist_ok=True)
L=json.loads((E/'SUPERHERO-recovery-scene-ledger.json').read_text());A=L['scenes'][0]['v1_attempts'][0];assert A['attempt_started_utc'] and A['receipt'] and all(A['authorization'][k]['decision']=='PASS' for k in ('qa5_review','review'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(E/A['receipt']['path'])==A['receipt']['sha256']
native=P/'SUPERHERO-recovery-preflight-cast.blend';assert sha(native)=='65de5208763d657681bf58434fc4fc7f821138e579535da778b9f4604319f781'
b.ops.wm.open_mainfile(filepath=str(native),use_scripts=False);S=b.context.scene
S.render.engine='BLENDER_EEVEE_NEXT';S.render.resolution_x=540;S.render.resolution_y=960;S.render.resolution_percentage=100;S.render.fps=30;S.frame_start=1;S.frame_end=102
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.eevee.taa_render_samples=12;S.eevee.use_shadows=True
S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0
b.context.preferences.filepaths.save_version=0
for o in list(S.objects):
 if o.type in ('LIGHT','CAMERA') and (o.name.startswith('Cast ') or o.name.startswith('Preflight')):b.data.objects.remove(o,do_unlink=True)
roles=json.loads((P/'recovery-native-build-proof.json').read_text())['role_order']
opening=['Hero','BlondeFan','BrunetteFan','BlueFan','WhiteFan','Statue']
for r in roles:
 for o in [b.data.objects[r],*b.data.objects[r].children_recursive]:o.hide_render=(r not in opening);o.hide_viewport=False
 if r not in opening:b.data.objects[r].location=(80+5*roles.index(r),40,3)
def material(n,hex,rough=.62,metal=0):
 c=tuple((int(hex[i:i+2],16)/255)**2.2 for i in [0,2,4]);m=b.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
def set_mat(o,m):
 if m:o.data.materials.append(m)
 return o
def box(n,p,d,m,parent=None,bevel=0):
 x,y,z=[v/2 for v in d];verts=[(i*x,j*y,k*z) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
 faces=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
 me=b.data.meshes.new(n+' mesh');me.from_pydata(verts,[],faces);me.update();o=b.data.objects.new(n,me);S.collection.objects.link(o);o.parent=parent;o.location=p;set_mat(o,m)
 if bevel:
  q=o.modifiers.new('Source small edge bevel','BEVEL');q.width=min(bevel,min(d)*.22);q.segments=2
 return o
def sphere(n,p,d,m,parent=None,ico=False):
 if ico:b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.5)
 else:b.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.5)
 o=b.context.object;o.name=n;o.parent=parent;o.location=p
 for v in o.data.vertices:v.co=V([v.co[i]*d[i] for i in range(3)])
 for poly in o.data.polygons:poly.use_smooth=True
 return set_mat(o,m)
def empty(n,p=(0,0,0),parent=None):
 o=b.data.objects.new(n,None);S.collection.objects.link(o);o.parent=parent;o.location=p;return o
def rod(n,a,c,w,m,parent=None):
 a,c=V(a),V(c);o=box(n,(a+c)/2,(w,w,(c-a).length),m,parent,.012);o.rotation_euler=(c-a).to_track_quat('Z','Y').to_euler();return o
def text(n,txt,p,size,mat,parent=None,outline=None):
 font=b.data.curves.new(n,'FONT');font.body=txt;font.size=size;font.align_x='CENTER';font.align_y='CENTER';font.extrude=0
 fp='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
 if Path(fp).exists():font.font=b.data.fonts.load(fp,check_existing=True)
 font.materials.append(mat);obj=b.data.objects.new(n,font);S.collection.objects.link(obj);obj.parent=parent;obj.location=p;obj.rotation_euler.x=math.pi/2
 if outline:
  q=obj.copy();q.data=obj.data.copy();q.name=n+' source outline';S.collection.objects.link(q);q.parent=parent;q.location=V(p)+V((0,.032,0));q.data.offset=.035*size;q.data.materials.clear();q.data.materials.append(outline)
 return obj
def key(o,prop,f):
 o.keyframe_insert(data_path=prop,frame=f+1)
def set_visible(o,value,f):
 o.hide_render=not value;key(o,'hide_render',f)
def angle(v):return math.radians(v)
def keytransform(o,f,loc=None,rot=None,scale=None):
 if loc is not None:o.location=loc;key(o,'location',f)
 if rot is not None:o.rotation_euler=rot;key(o,'rotation_euler',f)
 if scale is not None:o.scale=scale;key(o,'scale',f)
# Source physical world, no generic downloaded city.
grey=material('Source lit pale concrete','c7c6c2',.86);ringmat=material('Source muted terracotta plaza band','b66f58',.82)
green=material('Source short low green verge','4a863c',.9);terr=material('Source terrace pale blue-grey','acb6b5',.78)
glass=material('Source pale blue glass panel','87b8d9',.43,.06);fr=material('Source thin pale window frame','dce4e3',.64);wall=material('Source grey concrete framing','8daab9',.73)
cream=material('Source tan brick facade','bd926b',.86);windowblue=material('Source cyan window inserts','91bbd4',.7);dark=material('Source black trim','1b2227',.7);white=material('Source cream painted store facade','efece3',.8)
goldmat=material('Source yellow public sign','f5df1f',.65);redtext=material('Source red 2D title','c41416',.69);purewhite=material('Source white lettering','fffcf2',.66)
def surface_noise(m,a,c,scale=9,strength=.07,dist=.03):
 nt=m.node_tree;pr=nt.nodes['Principled BSDF'];tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=3
 ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*[x**2.2 for x in a],1);ramp.color_ramp.elements[1].color=(*[x**2.2 for x in c],1);nt.links.new(tex.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs['Color'],pr.inputs['Base Color'])
 if strength:
  bm=nt.nodes.new('ShaderNodeBump');bm.inputs['Strength'].default_value=strength;bm.inputs['Distance'].default_value=dist;nt.links.new(tex.outputs['Fac'],bm.inputs['Height']);nt.links.new(bm.outputs['Normal'],pr.inputs['Normal'])
surface_noise(grey,(.72,.74,.74),(.87,.87,.84),11,.06,.018)
surface_noise(ringmat,(.63,.34,.25),(.82,.55,.43),46,.12,.022)
# explicit brick texture through generated per-object coordinates
nt=cream.node_tree;pr=nt.nodes['Principled BSDF'];tx=nt.nodes.new('ShaderNodeTexBrick');tx.inputs['Color1'].default_value=(.42,.24,.112,1);tx.inputs['Color2'].default_value=(.68,.42,.24,1);tx.inputs['Mortar'].default_value=(.51,.45,.36,1);tx.inputs['Scale'].default_value=48;tx.inputs['Mortar Size'].default_value=.025;tx.inputs['Brick Width'].default_value=.55;tx.inputs['Row Height'].default_value=.25
tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');comb=nt.nodes.new('ShaderNodeCombineXYZ');nt.links.new(tc.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs['X'],comb.inputs['X']);nt.links.new(sep.outputs['Z'],comb.inputs['Y']);nt.links.new(comb.outputs['Vector'],tx.inputs['Vector']);nt.links.new(tx.outputs['Color'],pr.inputs['Base Color'])
ground=box('PLAZA actual support surface z=0',(0,7,-.12),(126,95,.24),grey)
# Ring mesh top surface z=.008, separate actual terracotta band, no black tiny outlines.
def annulus(n,c,outer,inner,z,m):
 v=[];f=[]
 for i in range(160):
  a=i*math.tau/160
  for r in (outer,inner):v.append((c[0]+r*math.cos(a),c[1]+r*math.sin(a),z))
 for i in range(160):j=(i+1)%160;f.append((2*i,2*j,2*j+1,2*i+1))
 me=b.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=b.data.objects.new(n,me);S.collection.objects.link(o);o.data.materials.append(m);return o
annulus('PLAZA terracotta source circular band',(0,9.55),11,9.48,.009,ringmat)
# Source paved joints subtle physically modeled lines; don't over-clutter
joint=material('Paving subtle seam','b3b7b5',.9)
for x in range(-35,36,5):box('Paving seam',(x,-13,.011),(.015,35,.003),joint)
for y in range(-28,14,5):box('Paving seam',(0,y,.011),(70,.014,.003),joint)
basez=2.881
box('Source elevated terrace under statue',(0,16.5,basez/2),(31,6.0,basez),terr,bevel=.055)
box('Terrace green verge behind monument',(0,20.03,basez+.1),(31,1.15,.20),green,bevel=.04)
# Low sidewalk surface and source building panels behind sculpture
box('Source city glass central building',(0,25,22),(37,5,44),wall,bevel=.045)
for ix in range(-8,9):
 x=ix*2.13
 for iz in range(0,15):
  z=3.75+iz*2.58
  box('Glazing source pane',(x,22.44,z),(2.04,.10,2.49),glass)
for x in [-18.5,-17.8,17.8,18.5]:box('Source grey vertical structural frame',(x,22.24,21.5),(.47,.45,43),wall)
for ix in range(-8,9):box('Thin vertical window division',(ix*2.13+1.065,22.38,22),(.065,.08,40),fr)
for z in np.arange(2.46,42,2.58):box('Thin horizontal window division',(0,22.38,float(z)),(36,.08,.065),fr)
# actual source flanking brick buildings, distinct facades and windows
for side in [-1,1]:
 cx=side*29.1
 box('Source flanking tan brick multi-storey building',(cx,25.2,19),(21.2,7,38),cream,bevel=.03)
 for row in range(12):
  for col in range(4):
   x=cx+(col-1.5)*4.6;z=4.8+row*3.0
   box('White window recessed trim',(x,21.64,z),(2.50,.16,2.36),fr)
   box('Pale blue glass inset',(x,21.53,z),(2.24,.075,2.12),windowblue)
 for z in [2.8,36.2]:box('Quiet horizontal masonry trim',(cx,21.5,z),(20.9,.22,.18),wall)
 # source actual shop front
 box('Ground-level source shop',(cx,19.8,1.55),(12.0,3,3.1),white,bevel=.025)
 signmat=material('Source books blue' if side>0 else 'Source shop green','2874ba' if side>0 else '2bb08c',.7)
 box('Source blue/green awning face',(cx,18.18,3.23),(12,.22,.78),signmat)
 if side>0:text('BOOKS source title','BOOKS',(cx,18.02,3.23),.63,purewhite)
 for k in range(10):
  box('Store canopy source alternating stripe',(cx+(k-4.5)*1.18,17.80,2.91),(1.18,1.05,.20),signmat if k%2 else white)
 for k in [-3.2,0,3.2]:box('Store front glass',(cx+k,18.24,1.43),(2.52,.085,2.24),glass)
# Source neighboring low shrubs and planter boxes, no blank horizons.
shrub=material('Source polygonal clipped shrubs','459935',.84)
surface_noise(shrub,(.15,.44,.09),(.32,.65,.17),13,.09,.01)
for x,y in [(-14,1.9),(14,2.4),(-13,9.3),(14,9.8),(-20,16),(20,16)]:
 box('Small source low stone planter',(x,y,.22),(2.35,2.25,.44),terr,bevel=.07)
 sphere('Source clipped polygonal topiary',(x,y,1.12),(2.1,2.0,1.65),shrub,ico=True)
# Billboard physical yellow rectangle with black trim and actual 2D letters; prior source same sign.
board_y=22.05;board_z=22.25
box('Physical black frame billboard',(0,board_y,board_z),(20.0,.30,9.5),dark,bevel=.035)
box('Physical yellow title panel',(0,board_y-.185,board_z),(19.55,.18,9.05),goldmat)
text('OUR HERO source physical title','OUR HERO!',(0,board_y-.315,18.55),2.12,redtext,outline=purewhite)
# Copy actual native live Hero original face & hair into physical display. No new expression geometry.
hero=b.data.objects['Hero'];hero.location=(0,0,3);hero.rotation_euler=(0,0,0)
head=b.data.objects['Hero | Head'];hj=head.parent;anchor=next(o for o in hj.children if o.name.startswith('Face'))
portrait=empty('SOURCE PHYSICAL HERO DISPLAY',(0,21.03,23.14));portrait.scale=(3.42,)*3
ph=head.copy();ph.data=head.data.copy();ph.name='Display | source native Hero Head';S.collection.objects.link(ph);ph.parent=portrait;ph.location=(0,0,0);ph.active_material=head.active_material.copy();ph.active_material.node_tree.nodes.active.image=b.data.images['Hero Misc 130']
ph.hide_render=False
for o in anchor.children:
 q=o.copy()
 if o.data:q.data=o.data.copy()
 q.name='Display | '+o.name;S.collection.objects.link(q);q.parent=portrait;q.location=o.location.copy();q.rotation_euler=o.rotation_euler.copy();q.scale=o.scale.copy();q.hide_render=False
# Locked source physical sculpture, identical body topology/Pivots; larger source sculpture scale intentional.
st=b.data.objects['Statue'];st.location=(0,13.77,basez+3*2.3589);st.scale=(2.3589,)*3;st.rotation_euler=(0,0,0)
for s,r in [(-1,'Left'),(1,'Right')]:
 b.data.objects['Statue '+r+' Arm'].rotation_euler.y=angle(-s*33)
# Source golden foil fine actual surface response only, existing wardrobe atlas unchanged.
for part in ('Torso','Left Arm','Right Arm','Left Leg','Right Leg'):
 o=b.data.objects['Statue | '+part];m=o.active_material.copy();m.name='Statue source foil response '+part;o.active_material=m;nt=m.node_tree;pr=nt.nodes['Principled BSDF']
 n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=37;n.inputs['Detail'].default_value=4;n.inputs['Roughness'].default_value=.75
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.29;bump.inputs['Distance'].default_value=.075;nt.links.new(n.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],pr.inputs['Normal']);pr.inputs['Metallic'].default_value=.18;pr.inputs['Roughness'].default_value=.42
# Surrounding source crowd facing Hero, source original up placards attached at real distal endpoint.
fan_layout={'BlondeFan':(-4.5,.1,3,80),'BrunetteFan':(-6.25,2.1,3,67),'BlueFan':(4.5,.16,3,-80),'WhiteFan':(6.5,2.5,3,-62)}
sign_colors=[material('Pink fan card','e483cf'),material('Pale poster card','d9d5a6'),material('Yellow fan card','ded446'),material('Lilac fan card','b8a2d8')]
for i,(r,(x,y,z,a)) in enumerate(fan_layout.items()):
 u=b.data.objects[r];u.location=(x,y,z);u.rotation_euler.z=angle(a)
 hold=b.data.objects[r+' Right Arm'];hold.rotation_euler.x=angle(-145);hold.rotation_euler.y=angle(-8)
 b.context.view_layer.update()
 # Native arm distal location actually measured in scene, grip root linked to arm joint.
 end=hold.matrix_world@V((.5,0,-1.4));signroot=empty(r+' | physical grip placard',end);signroot.parent=hold;signroot.matrix_parent_inverse=hold.matrix_world.inverted();signroot.location=end
 # Keep board upright in world while following static actual attached native grip.
 signroot.rotation_euler=(0,0,angle(-a*.15));shaft=box(r+' placard shaft',(0,0,.6),(.08,.08,1.2),dark,signroot)
 card=box(r+' source flat sign',(0,0,1.5),(1.65,.095,1.18),sign_colors[i],signroot,bevel=.02)
 words=['OUR HERO','HERO','HERO','MARRY ME'][i]
 text(r+' actual sign letters',words,(0,-.068,1.5),.21,redtext,signroot)
# Figure native arm joints are original; animate only source movements.
la=b.data.objects['Hero Left Arm'];ra=b.data.objects['Hero Right Arm'];hh=b.data.objects['Hero Head']
for f in [0,15,16,28,29,53,54,55,66,67,76,77,78,79,80,84,85,86,87,88,89,90,93,94,101]:
 if f<=66:
  l=(angle(0),angle(11),0);r=(angle(0),angle(-11),0)
 elif f<=84:
  l=(angle(-77),angle(8),angle(23));r=(angle(-76),angle(-9),angle(-25))
 elif f==85:
  l=(0,angle(11),0);r=(0,angle(-11),0)
 elif f==86:
  l=(angle(-28),angle(8),angle(8));r=(0,angle(-11),0)
 elif f==87:
  l=(angle(-61),angle(6),angle(7));r=(0,angle(-11),0)
 elif f==88:
  l=(angle(-80),angle(3),angle(2));r=(0,angle(-11),0)
 else:
  l=(angle(-90),0,0);r=(0,angle(-11),0)
 keytransform(la,f,rot=l);keytransform(ra,f,rot=r);keytransform(hh,f,rot=(angle(-2 if 54<=f<=66 else 0),0,0))
# Source blue/black actual grand piano (large authored furniture); source case curved.
piano=empty('PIANO source main assembly',(-1.365,3.023,0))
pblack=material('Source black grand case lacquer','0b1018',.30,.08);pedge=material('Source piano black lid edge','10141c',.38,.08);brass=material('Source subtle brass hinge','c8ad64',.43,.45);ivory=material('Source ivory small key strip','dfddd2',.44)
def prism(n,outline,z0,z1,m,par):
 v=[(x,y,z) for z in (z0,z1) for x,y in outline];n0=len(outline);f=[tuple(reversed(range(n0))),tuple(range(n0,2*n0))]
 f.extend((i,(i+1)%n0,(i+1)%n0+n0,i+n0) for i in range(n0))
 me=b.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=b.data.objects.new(n,me);S.collection.objects.link(o);o.parent=par;o.data.materials.append(m)
 q=o.modifiers.new('Rounded authored grand small edge','BEVEL');q.width=.075;q.segments=3
 return o
outline=[(-4.48,-1.45),(-4.48,1.44),(1.8,1.67),(3.1,1.46),(4.0,.94),(4.48,.12),(4.28,-.78),(3.57,-1.38),(2.1,-1.54)]
case=prism('PIANO massive curved grand case',outline,1.36,2.09,pblack,piano)
lid=prism('PIANO actual broad raised grand lid',outline,2.12,2.28,pedge,piano);lid.rotation_euler.x=angle(9)
box('PIANO source thin keyboard detail',(-4.15,-1.65,1.98),(.5,.15,.17),ivory,piano,bevel=.02)
for x in [-2.55,.4]:box('PIANO source small brass hinge',(x,-1.52,2.10),(.21,.09,.075),brass,piano)
legs=[]
for i,(x,y) in enumerate([(-3.65,-1.0),(-3.5,1.02),(3.65,.30)]):
 leg=box(f'PIANO MAIN LEG {i+1}',(x,y,.725),(.24,.26,1.25),pblack,piano,bevel=.04)
 foot=box(f'PIANO MAIN FOOT {i+1}',(x,y,.048),(.39,.38,.096),pedge,piano,bevel=.01);legs.extend([leg.name,foot.name])
box('PIANO bottom central pedal',(-3.16,0,.25),(.33,.38,.18),brass,piano,bevel=.02)
for f,z in [(0,24),(76,24),(77,16.5),(78,5.65),(79,0),(101,0)]:keytransform(piano,f,loc=(-1.365,3.023,z))
for o in [piano,*piano.children_recursive]:
 set_visible(o,False,0);set_visible(o,False,76);set_visible(o,True,77);set_visible(o,True,101)
# Source dust at actual contact, modest low physical volume at floor.
dustmat=material('Source local pale impact dust','d9d9d0',.95)
nt=dustmat.node_tree;pr=nt.nodes['Principled BSDF'];pr.inputs['Alpha'].default_value=.47;dustmat.surface_render_method='DITHERED'
for i,(x,y,z) in enumerate([(-3.25,2.63,.73),(1.65,2.78,.69),(-.8,3.95,.52)]):
 o=sphere(f'PIANO SOURCE DUST {i+1}',(x,y,z),(2.9,2.25,1.39),dustmat,ico=True)
 for f in [0,78]:set_visible(o,False,f)
 for f,scale in [(79,.16),(80,.39),(82,.78),(84,1),(87,.83),(90,.45),(91,.18)]:
  set_visible(o,True,f);keytransform(o,f,scale=(scale,scale,scale*.68),loc=(x+(f-79)*(-.025 if i==0 else .06),y,z+(f-79)*.027))
 set_visible(o,False,92)
# Actual source small detached case fragments visible late; named support proof below.
fragments=[]
for i,(loc,dim,rot) in enumerate([((2.2,3.1,.42),(.13,.20,.81),(0,.50,-.4)),((2.7,3.45,.26),(.82,.16,.16),(.1,.15,.2)),((-2.95,3.2,.25),(.65,.11,.14),(0,.24,-.5)),((1.6,2.8,.08),(.32,.18,.10),(0,.10,.3))]):
 o=box(f'PIANO DETACHED SOURCE FRAGMENT {i+1}',loc,dim,pedge if i!=2 else ivory,bevel=.015);o.rotation_euler=rot;fragments.append(o)
 for f in [0,89]:set_visible(o,False,f)
 for f in range(90,102):
  o.location=(loc[0]+.017*(f-90)*(1 if i%2 else -1),loc[1]+.019*(f-90),max(.1,loc[2]+.12*max(0,1-(f-90)/8)))
  o.rotation_euler=(rot[0]+.03*(f-90),rot[1]-.03*(f-90),rot[2]+.01*(f-90))
  b.context.view_layer.update();mn=min((o.matrix_world@v.co).z for v in o.data.vertices)
  if mn<.015:o.location.z+=.015-mn
  keytransform(o,f,loc=o.location.copy(),rot=o.rotation_euler.copy());set_visible(o,True,f)
# Actual downloaded CC0 cash geometry: isolate highest connected native component, preserve UV/materials.
before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(P/'props/banknote-stack-v1-blender-compatible.glb'));new=[o for o in b.data.objects if o not in before];candidates=[]
for o in new:
 if o.type!='MESH':continue
 b.context.view_layer.update();adj={v.index:set() for v in o.data.vertices}
 for ed in o.data.edges:
  x,y=ed.vertices;adj[x].add(y);adj[y].add(x)
 # Exact geometric vertex coincidences across donor UV seam are grouped for component detection only.
 bypos={}
 for v in o.data.vertices:
  k=tuple(round(float(x),6) for x in (o.matrix_world@v.co));bypos.setdefault(k,[]).append(v.index)
 for vv in bypos.values():
  for v in vv:adj[v].update(set(vv)-{v})
 seen=set()
 for i in adj:
  if i in seen:continue
  stack=[i];group=set()
  while stack:
   j=stack.pop()
   if j in seen:continue
   seen.add(j);group.add(j);stack.extend(adj[j]-seen)
  if len(group)>30:
   zz=[(o.matrix_world@o.data.vertices[j].co).z for j in group];candidates.append((sum(zz)/len(zz),o,group))
assert candidates
print('SOURCE DONOR actual connected bundle sizes',[(round(x,5),len(z)) for x,y,z in candidates],flush=True)
_,donor,keep=max(candidates,key=lambda x:x[0]);cashme=donor.data.copy();cashme.transform(donor.matrix_world)
bm=bmesh.new();bm.from_mesh(cashme);bm.verts.ensure_lookup_table();bm.verts.index_update();bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in keep],context='VERTS');bm.to_mesh(cashme);bm.free()
assert len(cashme.vertices)>20
vs=[v.co.copy() for v in cashme.vertices];mn=V([min(v[k] for v in vs) for k in range(3)]);mx=V([max(v[k] for v in vs) for k in range(3)]);ctr=(mn+mx)*.5
# Source one bundle long along x; actual donor basis orientation retained with dimension normalization.
cashme.transform(M.Diagonal(V((1.82/max(mx.x-mn.x,1e-6),.76/max(mx.y-mn.y,1e-6),.036/max(mx.z-mn.z,1e-6),1)))@M.Translation(-ctr))
for o in new:b.data.objects.remove(o,do_unlink=True)
cash=b.data.objects.new('CASH actual CC0 donor single banknote bundle',cashme);S.collection.objects.link(cash);cash['source_donor_sha256']=sha(P/'props/banknote-stack-v1-lod0.glb');cash['component_vertices']=len(cashme.vertices)
for f in [0,84]:set_visible(cash,False,f)
for f in range(85,102):
 S.frame_set(f+1);b.context.view_layer.update()
 # actual evaluated native left distal support: near distal end upper surface on native arm
 o=b.data.objects['Hero | Left Arm'];p0=la.matrix_world@V((-.5,0,-1.4))
 vv=[o.matrix_world@v.co for v in o.data.vertices];closest=sorted(vv,key=lambda v:(v-p0).length)[:14];top=max(v.z for v in closest)
 support=V((p0.x+.27,p0.y+.10,top+.018))
 # Source actual early bundle falls in from source left, briefly cropped during source camera push.
 if f<93:
  t=(f-85)/8;loc=V((-5.10+3.96*t,-1.35+.45*t,9.2-5.36*t));rot=(angle(27*(1-t)),angle(-18*(1-t)),angle(-33*(1-t)))
 else:loc=support;rot=(0,0,angle(-3))
 keytransform(cash,f,loc=loc,rot=rot);set_visible(cash,True,f)
# Source pennants on actual facade, ordinary physical paper. No copied external image.
colors=['e84255','289fb9','f1cd32','39b55b','bd73c9'];paper=[material('Source paper '+x,x,.82) for x in colors]
for i in range(18):
 x=-18+i*2.1
 me=b.data.meshes.new('Source triangular flag');me.from_pydata([(-.68,0,.2),(.68,0,.2),(0,0,-.76)],[],[(0,1,2)]);me.update();o=b.data.objects.new('Source festive bunting',me);S.collection.objects.link(o);o.location=(x,21.80,17.45);o.data.materials.append(paper[i%5])
rr=random.Random(162)
for i in range(37):
 start=(rr.uniform(-15,15),rr.uniform(2,20),rr.uniform(3.3,26.0));o=box(f'Source colored paper {i+1}',start,(rr.uniform(.12,.30),.014,rr.uniform(.20,.44)),paper[i%5]);rot=[rr.uniform(-.7,.7),rr.uniform(-.4,.4),rr.uniform(-.8,.8)]
 for f in [0,15,28,53,66,84,101]:
  p=(start[0]+.015*f, start[1]-.012*f, start[2]-.077*f)
  if p[2]<.05:p=(p[0],p[1],.05)
  keytransform(o,f,loc=p,rot=(rot[0]+.035*f,rot[1]+.052*f,rot[2]+.025*f))
# Source white paper crossing statue lenses and later green piece. Actual small objects.
whitepaper=material('Source white paper glint','f5f2df',.86)
for i in range(3):
 o=box('Statue actual white crossing '+str(i),(0,12.13,13.6),(.43+.11*i,.018,.70+.10*i),whitepaper)
 set_visible(o,False,37);set_visible(o,True,38);set_visible(o,True,47);set_visible(o,False,48)
 for f in [38,41,45,47]:
  t=(f-38)/9
  keytransform(o,f,loc=(-.85+1.1*t+.25*i,12.05-.03*i,15.08-1.77*t+.18*i),rot=(0,angle(-20+22*i+31*t),angle(15*i+16*t)))
o=box('Statue source green falling paper',(0,12.05,14.8),(.46,.016,.65),paper[3])
set_visible(o,False,44);set_visible(o,True,45);set_visible(o,False,52)
keytransform(o,45,loc=(-.65,12.03,14.8),rot=(0,.2,0));keytransform(o,51,loc=(.67,11.9,11.7),rot=(0,-.6,.2))
# Real source sky and local directional/contact lighting. Avoid global brightness grade.
S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.47,.70,.93,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.44
def light(n,typ,p,target,energy,size=5,color=(1,1,1)):
 d=b.data.lights.new(n,typ);d.energy=energy;d.color=color;d.use_shadow=True
 if typ=='AREA':d.shape='DISK';d.size=size
 if typ=='SUN':d.angle=angle(4)
 o=b.data.objects.new(n,d);S.collection.objects.link(o);o.location=p;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
sun=light('Source coherent broad daylight SUN','SUN',(11,-15,25),(-1,4,0),2.28,color=(1,.973,.93))
keylight=light('Source neutral soft actor face fill','AREA',(0,-10,11),(0,0,3.7),1400,8,(1,.99,.97))
light('Source physical portrait directional face and board shadow','AREA',(5,10,33),(0,22,23),1550,7,(1,.99,.94))
# Source f87 sleeve moment: localized real area light linked to existing original arm, no texture/wardrobe replacement.
sleeve_light=light('Source f87 brief neutral sleeve reflection','AREA',(-2.7,-3.8,4.65),(-1.4,-1.0,3.3),0,1.4,(1,1,1))
try:
 coll=b.data.collections.new('Native source f87 sleeve receiver');coll.objects.link(b.data.objects['Hero | Left Arm']);sleeve_light.light_linking.receiver_collection=coll
except Exception as ex:print('SLEEVE LIGHT LINK unavailable:',str(ex),flush=True);sleeve_light.data.energy=0
for f,e in [(0,0),(86,0),(87,230),(88,0),(101,0)]:sleeve_light.data.energy=e;sleeve_light.data.keyframe_insert(data_path='energy',frame=f+1)
# Source-only measured camera constraints in 540×960, robust anchor fits not noisy per-frame color solver.
D=json.loads((E/'source-spec/SCENE001-recovery-source-landmark-diagnostics.json').read_text())['frames']
def boxcand(f,k,default):
 a=D[f]['diagnostic_candidates'].get(k,[]);return a[0]['bbox'] if a else default
def mid(q):return (q[0]+q[2])*.5
def projected(q,pts):
 x,y,z,yaw,pitch,F=q;eye=np.array([x,y,z]);r=np.array([math.cos(yaw),-math.sin(yaw),0]);d=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)]);u=np.cross(r,d)
 p=np.array(pts)-eye;dep=np.maximum(p@d,1e-3)
 return np.column_stack((270+F*(p@r)/dep,480-F*(p@u)/dep))
def fit(init,matches,delta):
 q=np.array(init,dtype=float);init=np.array(init,float);pts=[x[0] for x in matches];xy=np.array([x[1] for x in matches]);w=np.array([x[2] for x in matches])[:,None]
 reg=np.array([1.5,1.2,2,45,45,.06])
 def fun(x):return np.concatenate((((projected(x,pts)-xy)*w).ravel(),reg*(x-init)))
 for z in range(60):
  val=fun(q);J=np.empty((len(val),6))
  for k,h in enumerate([.025,.025,.025,.0004,.0004,.7]):
   test=q.copy();test[k]+=h;J[:,k]=(fun(test)-val)/h
  step=np.linalg.lstsq(np.concatenate([J,np.eye(6)*.12]),np.concatenate([-val,np.zeros(6)]),rcond=None)[0]
  step=np.clip(step,[-1.0,-2,-1,-.05,-.04,-70],[1,2,1,.05,.04,70])
  nq=np.clip(q+step,[-16,-60,1,-.78,-.76,300],[16,-5,25,.78,.70,2400])
  if np.linalg.norm(fun(nq))>np.linalg.norm(val):nq=(q+nq)*.5
  if np.linalg.norm(nq-q)<.003:break
  q=nq
 return q.tolist()
goldfeet=(0,13.77,basez);goldface=(0,12.52,basez+4.58*2.3589);goldhair=(0,13.5,basez+5.60*2.3589);goldwaist=(0,12.6,basez+2*2.3589)
herofeet=(0,-.1,0);herosh=(0,-.48,4.0);heroface=(0,-.55,4.50);herohair=(0,-.15,5.46);chin=(0,-.53,4.06)
porthair=(0,20.3,26.15);portchin=(0,19.9,21.20);portcenter=(0,19.9,23.28)
def solve(f,init):
 s=D[f]['shot'];m=[]
 def add(world,xy,w=1):m.append((world,xy,w))
 if s==1:
  hb=boxcand(f,'hero_body_dark_candidates',[150,620,390,880]);gb=boxcand(f,'statue_gold_body_candidates',[90,215,470,530]);gh=boxcand(f,'statue_head_gold_candidates',[220,180,345,250])
  add(herofeet,(mid(hb),hb[3]),1.6);add(herosh,(mid(hb),hb[1]+2),1.3);add(goldfeet,(mid(gb),gb[3]),1.3);add(goldface,(mid(gh),(gh[1]+gh[3])/2),1.0);add((0,22,17.55),(270,140),.4)
 elif s==2:
  hh1=boxcand(f,'portrait_hair_dark_candidates',[115,240,420,440]);sk=boxcand(f,'portrait_skin_candidates',[140,310,400,530]);bq=boxcand(f,'plaque_gold_candidates',[0,250,539,740]);gg=boxcand(f,'statue_visible_gold_candidates',[245,820,460,959])
  add(porthair,(mid(hh1),hh1[1]),1.1);add(portchin,(mid(sk),sk[3]),1.15);add((0,21.8,17.55),(270,bq[3]),1.1);add(goldhair,(mid(gg),gg[1]),.8)
 elif s==3:
  gq=boxcand(f,'statue_dark_glasses_candidates',[210,230,333,300]);lq=boxcand(f,'gold_statue_lower_candidates',[60,640,500,959]);pq=boxcand(f,'portrait_dark_hair_candidates',[170,90,375,205])
  add(goldface,(mid(gq), (gq[1]+gq[3])/2),1.2);add(goldwaist,(mid(lq),lq[1]),1.25);add(porthair,(mid(pq),pq[1]),.6);add((0,12.8,basez+4*2.3589),(270,410),.6)
 elif s==4:
  hb=boxcand(f,'hero_body_dark_candidates',[40,474,500,959]);hq=boxcand(f,'hero_hair_dark_candidates',[160,270,370,430]);sk=boxcand(f,'face_skin_candidates',[175,360,385,473])
  add(herosh,(mid(hb),hb[1]),1.4);add(herohair,(mid(hq),hq[1]),1.1);add(chin,(mid(sk),sk[3]),1.1)
  if f==54:add(herofeet,(mid(hb),hb[3]),1.25)
  else:add((0,-.3,2),(270,895),.5)
 elif s==5:
  h=boxcand(f,'hero_body_dark_candidates',[130,540,430,844]);hh1=boxcand(f,'hero_hair_dark_candidates',[190,400,435,540]);gq=boxcand(f,'statue_gold_and_shadow_candidates',[238,0,539,426])
  add(herofeet,(mid(h),min(h[3],880)),1.35);add(herosh,(mid(h),max(510,h[1])),1.1);add(herohair,(mid(hh1),min(hh1[1],430)),.8);add(goldfeet,(420, min(455,gq[3])),.9)
 else:
  h=boxcand(f,'hero_body_dark_candidates',[80,360,500,959]);hq=boxcand(f,'hero_hair_dark_candidates',[145,180,400,373]);sk=boxcand(f,'face_skin_candidates',[185,240,405,405])
  # Source exact face/head bounds are robust anchoring; source torso h may merge with source black piano. Avoid solver leaps.
  add(herohair,(mid(hq),hq[1]),1.15);add(chin,(mid(sk),sk[3]),1.1);add(herosh,(270, max(385,min(510,h[1]+60))),.7)
  if f==85:add(herofeet,(270,811),1.15)
  else:add((0,-.4,2),(275,905),.45)
 return fit(init,m,None)
# Hand anchors using known historical actual source camera directions, then bounded actual source-based fit.
keys={
0:(0,-27,9.5,0,-.045,820),1:(0,-22,8.5,0,-.035,875),5:(0,-20.2,8.3,0,-.035,880),15:(0,-19.8,8.1,0,-.03,895),
16:(-3,-1.5,12,.04,.30,820),18:(-2.5,-.4,11,.045,.32,860),22:(-1.8,.0,11,.045,.33,880),28:(-1.2,.0,10.8,.035,.35,890),
29:(-.6,-3.5,5.6,.035,.43,720),41:(-.4,-3.2,5.4,.02,.45,770),53:(-.2,-3.0,5.35,.01,.48,790),
54:(0,-14,7.7,0,-.09,840),55:(0,-10.2,7.25,0,-.08,1040),66:(0,-9.8,7.1,0,-.08,1080),
67:(4,-13.286,8.53,-.24,-.16,920),76:(3.7,-13,8.4,-.22,-.15,930),78:(3.68,-12.95,8.38,-.22,-.15,935),79:(3.55,-12.9,8.3,-.21,-.16,935),80:(3.5,-12.9,8.2,-.21,-.15,940),84:(3.238,-12.45,8.09,-.2,-.14,955),
85:(-5.06,-18.58,8.42,.25,-.11,1200),86:(-3.69,-14.21,6.82,.24,-.08,1200),87:(-3.42,-13.21,6.52,.22,-.07,1200),89:(-3.34,-12.95,6.37,.22,-.055,1200),95:(-3.31,-12.88,6.33,.22,-.055,1200),101:(-3.31,-12.88,6.33,.20,-.05,1240)}
# Keep physically continuous source camera path; individual noisy candidate fit never directly jumps.
fitted={}
for f,init in keys.items():
 # Scene S002/S003 camera is nearer scenery than actor; our fit implementation bounds y<=-5, adapt valid initial and fit.
 init=list(init);init[1]=min(-5,init[1])
 q=solve(f,init)
 # Blend slightly toward historically source-oriented initial to stabilize constrained 3D scene fit.
 wt=.87 if f<=15 or 54<=f<=84 else .79
 q=(np.array(q)*wt+np.array(init)*(1-wt)).tolist();fitted[f]=q
print('CAMERA FIT ANCHORS',json.dumps(fitted),flush=True)
camdata=b.data.cameras.new('Scene001 source perspective camera');camdata.type='PERSP';camdata.sensor_fit='HORIZONTAL';camdata.sensor_width=36;camdata.clip_start=.05;camdata.clip_end=300
cam=b.data.objects.new('Scene001 source camera',camdata);S.collection.objects.link(cam);S.camera=cam
ranges=[(0,15),(16,28),(29,53),(54,66),(67,84),(85,101)];camrows=[]
for f in range(102):
 a,c=next(x for x in ranges if x[0]<=f<=x[1]);ks=[x for x in fitted if a<=x<=c];lo=max(x for x in ks if x<=f);hi=min(x for x in ks if x>=f);t=(f-lo)/(hi-lo) if hi!=lo else 0
 q=np.array(fitted[lo])*(1-t)+np.array(fitted[hi])*t
 x,y,z,yaw,pitch,F=q;cam.location=(x,y,z);dr=V((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)));cam.rotation_euler=dr.to_track_quat('-Z','Y').to_euler();camdata.lens=float(F)*36/540
 key(cam,'location',f);key(cam,'rotation_euler',f);camdata.keyframe_insert(data_path='lens',frame=f+1);camrows.append(dict(ordinal=f,parameters=list(q),world_eye=list(cam.location),lens_mm=camdata.lens))
# All actual key interpolation linear; camera exact source cuts are isolated frames, not cross-dissolve. Hide state discrete.
for action in b.data.actions:
 for fc in action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT' if fc.data_path in ('hide_render','energy') else 'LINEAR'
# Native original stage cast before/after mesh fingerprint; actual reopened track generated separately.
S.frame_set(1);b.context.view_layer.update()
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:
  try:im.pack()
  except:pass
assert all(im.packed_file for im in b.data.images if ' Misc ' in im.name)
S.render.filepath='//renders/f';out=N/'SCENE001-recovery-V1-native-R1.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
proof=dict(scene_id='SUPERHERO-SCENE001',native_scene_sha256=sha(out),native_scene_bytes=out.stat().st_size,source_sha256=L['source']['video']['sha256'],receipt=A['receipt'],scene_declared_range=[0,101],camera_track=camrows,actor_roles=opening,statue_surface_z=basez,main_piano_support_parts=legs,detached_piano_fragments=[o.name for o in fragments],cash_donor_sha256=cash['source_donor_sha256'],cash_isolated_native_component_vertices=cash['component_vertices'],actual_built_assets=['Source self-authored plaza, glass/brick architecture, shop, physical sculpture/display, flags/paper, actual native piano, actual CC0 cash single component'],global_shadows=S.eevee.use_shadows,source_face_original_native_packed=['Hero Misc 130','Hero Misc 16','Hero Misc 139','Statue Misc 139'],native_base_cast_sha256=sha(native),source_visual_qa_pending=True)
(N/'native-build-R1-proof.json').write_text(json.dumps(proof,indent=2));print('NATIVE SCENE SAVED',out,sha(out),out.stat().st_size,flush=True)

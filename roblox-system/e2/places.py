"""Further EP02 places. Public asset IDs are checked in e2/cache and accompanying source.json."""
import sys,math,random
from pathlib import Path
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E));from station import *
SCHOOL='dbc97b1e744348bdb01f440bc5d472e2';SCHOOL_EXT='3f7134458bc341b7bbc539a4b8bcec31';BUS='6be9de75c7724f28b68d43871e37d6e5';HOUSE='b28c8bb308974218900b9749afaf032f';CAR='ffcf987149df4e528ebf1e2dec6a9f8a';BAKE='0e402dac6be14fe98700183b4f19f132'
def walltext(string,at,size,color,angle=0):
 ob=flat(string,at,size,color);ob.rotation_euler.z=RAD(angle);return ob
def ground_surface(ob):
 old=ob.users_collection[0];collection(G).objects.link(ob);return ob
def grain(n,h,secondary,scale=8):
 m=mat(n,h);nt=m.node_tree;pr=nt.nodes.get('Principled BSDF');coord=nt.nodes.new('ShaderNodeTexCoord');no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=3.0;nt.links.new(coord.outputs['Object'],no.inputs['Vector'])
 ramp=nt.nodes.new('ShaderNodeValToRGB');from common import lm
 ramp.color_ramp.elements[0].position=.20;ramp.color_ramp.elements[0].color=lm(secondary);ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=lm(h);nt.links.new(no.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],pr.inputs['Base Color']);return m
def snow_banks(points):
 sn=mat('Fresh windblown snow','#e2ecf0',.83)
 for (x,y,z),(w,d,h) in points:
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,z));o=bpy.context.object;o.name='Snow drifts';o.scale=(w,d,h);o.data.materials.append(sn);relocate(o,collection('EP02 • Snow'));[setattr(p,'use_smooth',True) for p in o.data.polygons]
def physical_snow_particles(seed=7,count=100):
 random.seed(seed);snow=mat('Flakes','#edf7ff')
 mesh=bpy.data.meshes.new('Snow crystal billows');vs=[];fs=[]
 for i in range(count):
  x=random.uniform(-10,10);y=random.uniform(-2,16);z=random.uniform(.2,10);r=random.uniform(.013,.032);s=len(vs);vs.extend([(x-r,y,z),(x+r,y,z),(x,y+r,z+r),(x,y-r,z-r)]);fs.extend([(s,s+1,s+2),(s,s+3,s+1)])
 mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new('Sparse tracks of falling snow',mesh);collection('EP02 • Snow').objects.link(o);mesh.materials.append(snow);return o
def settinglight(s,place):
 look('bright')
 sun=next(o for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='SUN');sun.rotation_euler=Vector((10,20,-28)).to_track_quat('-Z','Y').to_euler();sun.data.energy=4.4;sun.data.color=(1,.84,.68);s.view_settings.exposure=.25
 if place in ('school-cold','mountain','icecream','snowhome'):
  sun.data.energy=2.3;sun.data.color=(.78,.86,1.0);s.view_settings.exposure=.12
 if place.startswith('school'):
  lamp('Classroom daylight',(11.85,3,3.4),(4,2,1.4),1400,(.75,.85,1),5);lamp('Soft reflected classroom fill',(3,-2.8,4.6),(4,3.6,1),750,(1,.85,.66),4)
def school(snow=False):
 obs=gltf(SCHOOL,'EP02 • School Classroom (CC BY)')
 for o in list(obs):
  if 'osteri' in o.name: # avoid reproducing unrelated portrait inside a fictional school
   bpy.data.objects.remove(o,do_unlink=True);continue
  if 'Plane.016' in o.name:ground_surface(o)
  if snow and 'Desk' in o.name:
   lo,hi=bbox([o]);d=hi-lo
   if d.x>.85 and d.y>.85 and 1.19<hi.z<1.60:
    block('Snow on desk',(.9*d.x,.84*d.y,.044),((lo.x+hi.x)/2,(lo.y+hi.y)/2,hi.z+.022),mat('Desk snow','#e0ecf0'),bev=.025)
 green=mat('Blackboard green','#345957');manila=mat('School card','#ebe1b5');ink=mat('Lesson ink','#35535a')
 block('Teacher board pinup',(3.22,.08,.78),(4.2,-3.91,3.20),green,bev=.035);walltext('THUNG LŨNG • LỚP 5',(4.2,-3.856,3.28),.24,manila,180);walltext('ĐỌC BẢN ĐỒ ĐỊA HÌNH',(4.2,-3.856,3.02),.131,manila,180)
 # Gate on internal camera-friendly wall and floor, independently materialed for classroom.
 for x in (-.73,.73):block('Door lining',(.13,.17,2.6),(x-.80,-3.87,1.31),mat('School door trim','#e1d2a9'))
 gate=empty('Door pivot',(-1.46,-3.88,0));panel=block('Classroom access door',(1.32,.075,2.48),(-.8,-3.87,1.28),mat('School door blue','#4d7a84'),bev=.035);bpy.context.view_layer.update();parent(panel,gate)
 pp=block('Room plate',(.56,.03,.25),(-.8,-3.80,1.98),manila);bpy.context.view_layer.update();parent(pp,gate);ob=walltext('5A',(-.8,-3.774,1.98),.14,ink,180);bpy.context.view_layer.update();parent(ob,gate)
 knob=sphere('School-side brass knob',(-.34,-3.72,1.03),(.092,.08,.091),mat('Magic brass','#d7aa52',.27,.67));bpy.context.view_layer.update();parent(knob,gate)
 # World-space anchors based on measured school mesh; no actor placed on a desk.
 seats={'teacher':(4.2,-2.25),'minh':(2.02,-.90),'binh':(5.55,-.64),'classmates':(1.8,1.6),'door':(-.25,-2.35)}
 for k,(x,y) in list(seats.items()):seats[k]=(x,y,ground(x,y,z_start=.45,collection_name=G))
 if snow:
  snow_banks([((12.7,7.55,.55),(1.4,4,1.55)),((12.7,-.4,.56),(1.5,3.2,1.76))])
 return seats,gate
def mountain():
 snow=grain('Alpine snow','#e7eff4','#c9d8e2',.96);road=grain('Snow-mixed asphalt','#737b7f','#525f66',17)
 surface('Slope under road',(0,9,-.05),90,90,snow,2,G)
 # Winding cut with a surveyed line of posts and a scar deliberately off-centre.
 verts=[];faces=[]
 for i in range(52):
  y=-23+i*1.18;x=2.6*math.sin((y+6)*.089)+.038*y;z=.018+.008*(y+23)
  verts.extend([(x-2.50,y,z),(x+2.50,y,z)])
  if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
 me=bpy.data.meshes.new('Mountain road cut');me.from_pydata(verts,[],faces);me.update();obj=bpy.data.objects.new('Actual curved roadway',me);collection(G).objects.link(obj);me.materials.append(road)
 bark=mat('Wood safety posts','#806a54')
 for i in range(10):
  y=-10+i*3.8;x=2.6*math.sin((y+6)*.089)+.038*y
  block('Timber road post',(.14,.15,.90),(x+2.71,y,.47+.006*(y+23)),bark,bev=.025);block('Painted road post top',(.15,.155,.18),(x+2.71,y,.84+.006*(y+23)),mat('Reflective post','#ada36c'))
 snow_banks([((-4+i*1.55,11+abs(i-3)*.5,.1), (2.95,2.30,1.28+(.65 if i==3 else 0))) for i in range(7)]+[((-11,11,1.0),(6,17,4.5)),((13,20,1.0),(7,13,7)),((6,36,2),(22,9,10)),((-20,23,2),(12,11,8.5))])
 bus=gltf(BUS,'EP02 • School bus (CC BY)');move_to(bus,(.25,4,0),2.75);z=ground(.25,4,z_start=.9,collection_name=G);move_to(bus,(.25,4,z),2.75)
 common_world.TREE=PINE;random.seed(23);pts=[(-13+random.uniform(-3,0),i*3-7,0) for i in range(11)]+[(13+random.uniform(0,4),i*3.8-3,0) for i in range(9)]
 tr=common_world.tree_scatter(pts);inst=next(n for n in tr.modifiers[0].node_group.nodes if n.type=='INSTANCE_ON_POINTS');inst.inputs['Scale'].default_value=(2.3,2.3,2.3)
 return physical_snow_particles()
def bakery():
 obs=gltf(BAKE,'EP02 • Bakery CC BY Oleaf');move_to(obs,(0,2.5,.01),4.48)
 surface('Bakery grounds',(0,4,0),36,36,pbr('concrete_pavement_02','Bakery CC0 pavement'),2.0,G)
 return obs
def valley():
 surface('Blanket of snow',(1,9,0),96,96,grain('Valley snow','#dfecf1','#c7d8de',.9),2,G)
 for i,(x,y,h,rot) in enumerate([(-1.2,4.2,4.5,-12),(7.2,8.8,4.12,10),(-8,12,4.4,19),(1.8,17.4,4.1,-32)]):
  obs=gltf(HOUSE,'EP2 • Valley house '+str(i));rotate(obs,rot);move_to(obs,(x,y,.02),h);snow_banks([((x-.6,y-1.2,.2),(4.5,2,.75+i*.2))])
 return None
def gaming_room():
 wall=grain('Bedroom blue','#427788','#345f72',.7);floor=grain('Pine plank','#b68658','#987148',3);cream=mat('Linen','#eee5cb');slate=mat('Case carbon','#293840')
 surface('Floor in gaming bedroom',(0,1.1,0),9,9,floor,2,G);block('Bedroom back wall',(7.5,.15,3.5),(0,3.2,1.7),wall);block('Window side',(.15,6,3.5),(3.7,.17,1.7),wall)
 block('Writing desk',(2.8,.9,.14),(-.3,2.12,.94),floor,bev=.08)
 for x in (-1.5,.9):block('Desk trestle',(.13,.78,.89),(x,2.14,.45),slate,bev=.03)
 block('Screen enclosure',(1.18,.095,.70),(-.52,2.40,1.5),slate,bev=.035);block('Original game scene, sky',(1.07,.012,.59),(-.52,2.336,1.51),mat('Pixel sky','#66a1b5'))
 for i,co in enumerate(['#394865','#5c8273','#679658']):
  for j in range(5):
   w=.21;h=.08+((i*7+j*3)%6)*.018;block('Printed/onscreen game hills',(w,.008,h),(-.94+j*.212,2.329-i*.008,1.3+h/2+i*.02),mat('Pixel slope '+str(i),co))
 for x in (-.60,.38):block('Chair cushion',(.52,.55,.105),(x,.99,.49),mat('Chair fabric','#bc724b'),bev=.05);block('Chair back',(.52,.10,.55),(x,.73,.76),mat('Chair fabric','#bc724b'),bev=.055)
 for i in range(4):
  block('Shelf',(1.38,.32,.07),(1.86,2.99,1.09+i*.47),cream)
  for j in range(4):block('Books',(.10+.017*j,.21,.24+.035*((i+j)%3)),(1.37+j*.17,2.95,1.245+i*.47),mat('Book '+str((j+i)%3),['#dc9260','#52727e','#b48d51'][(j+i)%3]),bev=.009)
 for side in [-1,1]:
  o=sphere('Controller curved grip',(-.32+side*.11,1.89,1.095),(.068,.131,.049),slate);o.rotation_euler.z=side*.27
 ob=block('Controller console',(.244,.14,.062),(-.32,1.91,1.115),slate,bev=.03)
 for dx in [-.07,.07]:cyl('Thumb stick',.026,.025,(-.32+dx,1.902,1.153),cream)
 return {}
def golf():
 gr=pbr('leafy_grass','Golf CC0 natural grass',tint=(.76,1.12,.63,1));surface('Golf green',(0,6,0),75,75,gr,2.5,G)
 for x,y,r,col in [(2.5,9,3.5,'#c6ad75'),(-2,6,3.2,'#79a85e')]:
  ob=sphere('Golf course feature',(x,y,.008),(r,r*.72,.035),mat('Golf '+col,col))
 pole=mat('Flagpole','#e8e2c8');cyl('Pin at green',.024,2.14,(0,3.05,1.07),pole);block('Triangular flag proxy',(.45,.018,.22),(.22,3.05,1.97),mat('Red pennant','#c95435'));sphere('Golf ball',(-.35,.9,.036),(.036,.036,.036),pole)
 common_world.TREE=PINE;tree=common_world.tree_scatter([(-5,5,0),(4,9,0),(-7,12,0),(7,12,0),(14,8,0),(-12,6,0)]);ins=next(n for n in tree.modifiers[0].node_group.nodes if n.type=='INSTANCE_ON_POINTS');ins.inputs['Scale'].default_value=(1.8,1.8,1.8)
def icecream():
 dark=mat('Teal gelateria','#3a6e72');tile=grain('Cream porcelain','#e0d6c0','#cec4ad',7);metal=mat('Polished metal','#a9c0c0',.22,.48)
 surface('Tile ice cream floor',(0,1.7,0),9,9,tile,2.0,G);block('Ice cream back wall',(7,.15,3.3),(0,3.18,1.6),dark)
 block('Gelato cabinet',(3.18,.94,1),(0,1.61,.50),mat('Cabinet mahogany','#9b6047'),bev=.045);block('Gelato rim',(3.3,1,.08),(0,1.60,1.035),metal,bev=.035)
 for i,c in enumerate(['#b47a61','#cfb8a0','#c98f90','#96aa79','#c9b771']):
  x=-1.20+i*.60;block('Chilled inset tray',(.53,.63,.065),(x,1.65,1.10),metal,bev=.03)
  for j in range(6):sphere('Gelato crest',(x-.14+(j%3)*.14,1.54+j//3*.16,1.162),(.095,.11,.073),mat('Gelato '+c,c))
 block('Printed menu board',(1.7,.05,.91),(0,3.04,2.15),mat('Unlit board','#274348'));flat('KEM THUNG LŨNG',(0,3.007,2.36),.17,tile);flat('MẤT ĐIỆN',(0,3.007,2.02),.15,tile)
def station_additions(setup,part):
 wax=mat('Ticket cream','#f4e5c5');nav=mat('Railway enamel','#24494f');brass=mat('Brass trim','#cca35d',.32,.49);wood=mat('Worn oak','#885c3c');note=[]
 if setup in ('timetable','route','closed','call','help'):
  for x in (-4.84,-2.54):block('Timetable post',(.10,.12,2.5),(x,6.75,1.57),wood)
  block('Timetable backing',(2.59,.13,1.18),(-3.69,6.75,2.06),nav,bev=.04);flat('GA ĐÈO MÂY',(-3.69,6.676,2.42),.195,wax)
  for i,tx in enumerate(['06:15  ĐỒI THÔNG','08:40  LÀNG BÊN','12:20  THUNG LŨNG']):flat(tx,(-3.69,6.673,2.18-i*.18),.116,wax)
 if setup in ('route','closed','call','help','rescue'):
  block('Road sign post',(.13,.16,2.05),(6.1,6,1.37),wood);block('To next village',(1.72,.08,.39),(6.08,5.96,2.10),nav,bev=.025);flat('LÀNG BÊN  →',(6.08,5.907,2.1),.148,wax)
 if 17<=part<=22:
  snow_banks([((-4.4,6.71,.35),(1.39,.54,.19)),((3.9,6.54,.35),(.87,.46,.12)),((7.12,7.27,.35),(2.2,1.2,.3)),((-6.3,7.8,.35),(1.4,.8,.45))])
  lamp('Warming station porch practical',(-1,7.33,3.6),(-1,4.9,1.2),200,(1,.69,.30),2.2)
 if setup=='rescue':
  cc=gltf(CAR,'EP02 • Rescue car')
  import os
  if os.getenv('EP02_REPAIR_RESCUE')=='1':
   from rescue_grounding import place
   place(cc)
  else:
   move_to(cc,(-7.4,5.4,.35),1.53);rotate_about(cc,(-7.4,5.4,.35),25)
 if setup in ('spring','clockwork','pastries','binh'):
  block('Shelter board',(.99,.08,.48),(-3.9,7.1,1.93),nav);flat('NƠI TRÚ ẨN',(-3.9,7.04,1.93),.119,wax)
  for i in range(10):
   x=-5.9+.12*i;y=5.55+math.sin(i)*.16;sphere('Spring flowers',(x,y,1.18+.04*(i%3)),(.047,.046,.047),mat('Spring flower '+str(i%2),['#da9669','#d3b743'][i%2]))
 if setup in ('pastries','binh'):
  for x in (-.23,.24):
   o=block('Paper bag',(.32,.19,.40),(x,5.50,1.13),mat('Kraft paper','#c69361'),bev=.015);note.append(o)
   for dx in (-.068,.061):ob=sphere('Fresh baked roll',(x+dx,5.50,1.35),(.064,.07,.15),mat('Baked crust','#bd753e'));ob.rotation_euler.y=dx*3;note.append(ob)
 return note
def rotate_about(obs,at,degrees):
 v=Vector(at);mt=Matrix.Translation(v)@Matrix.Rotation(RAD(degrees),4,'Z')@Matrix.Translation(-v)
 for o in obs:o.matrix_world=mt@o.matrix_world
 bpy.context.view_layer.update()
def portal_station(n,setup):
 # Reversible doorway on station platform, district-school cues IN opening; relays on true 3D geometry.
 px=-.74;py=4.46;z=.35;wood=mat('Warehouse oak','#956341');cream=mat('Shelter trim','#d9c49e');enamel=mat('Door to class teal','#527980');sky=mat('School board echo','#2e5558')
 for side in (-1,1):block('Platform return door jamb',(.135,.19,2.52),(px+side*.78,py,z+1.26),wood,bev=.02)
 block('Lintel above passage',(1.71,.20,.16),(px,py,z+2.55),wood,bev=.025)
 hinge=empty('Platform door hinge',(px-.71,py,0))
 for o in [block('Swinging warehouse door',(1.42,.078,2.42),(px,py,z+1.23),wood,bev=.025),block('Warehouse panel',(.99,.043,1.59),(px,py-.067,z+1.29),mat('Grain door dark','#81553c'),bev=.025)]:
  bpy.context.view_layer.update();parent(o,hinge)
 knob=sphere('Removable station-side grip',(px+.51,py-.151,z+1.02),(.095,.084,.094),mat('Original brass knob','#cca057',.28,.7));bpy.context.view_layer.update();parent(knob,hinge)
 for f,val in [(1,96 if setup!='openwide' else 30),(max(2,n//2),84 if setup=='warehouse' else 95),(n,0 if setup=='warehouse' else 105)]:
  hinge.rotation_euler.z=RAD(val);hinge.keyframe_insert('rotation_euler',frame=f)
 # School through portal, built to camera sightline only; enclosing side walls and actual scaled desks instanced from licensed class.
 # Door to station remains visible in reverse views; no photographic source or compositor key.
 if setup in ('last','unhook','warehouse','openwide','queue'):
  curtain=block('Return classroom wall',(2.64,.09,2.48),(px,py+2.5,z+1.24),cream)
  board=block('Class board in doorway',(1.55,.07,.71),(px,py+2.44,z+1.5),sky)
  portalitems=[curtain,board]
  for dx in (-1.16,1.16):portalitems.append(block('School side wall',(.08,2.19,2.46),(px+dx,py+1.33,z+1.23),enamel))
  # Seats in the reverse view are from the exact shared classroom mesh. Isolate TWO desks; do not import a flat illustration.
  obs=gltf(SCHOOL,'EP02 • Repeat classroom desks through door');keep=[o for o in obs if o.name.endswith(' • Desk') or o.name.endswith(' • Desk.001')];others=[o for o in obs if o not in keep]
  for o in others:bpy.data.objects.remove(o,do_unlink=True)
  if keep:
   move_to(keep,(px,py+1.46,z),.82);portalitems+=keep
   lo,hi=bbox(keep);portalitems.append(block('Snowbank on desks',(min(.98,(hi-lo).x*.85),min(.54,(hi-lo).y*.83),.04),(px,py+1.46,hi.z+.022),mat('Cold white','#e8f4f9'),bev=.018))
  if setup=='warehouse':
   for o in portalitems:
    o.hide_render=False;o.keyframe_insert('hide_render',frame=1);o.hide_render=True;o.keyframe_insert('hide_render',frame=n)
 if setup=='unhook':
  # Camera side removable knob detaches from the hinge and travels towards Minh's palm.
  for f,scale in [(1,1),(max(2,int(n*.68)),1),(n,.04)]:
   knob.scale=(.095*scale,.084*scale,.094*scale);knob.keyframe_insert('scale',frame=f)
 return (px,py,z),knob

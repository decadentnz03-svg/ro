"""Dựng theo place. Chỉ asset môi trường đã quy nguồn + hình học nguyên tác."""
import bpy,math,random
from pathlib import Path
from mathutils import Vector,Matrix
from common import collection,gltf,bbox,move_to,material,camera,ground,relocate
from reference_world import pbr,surface,rotate,PathFont
from rigs import FK,pose
from animation import camera_path
R=math.radians
UID=dict(cart='6cdfd5e2e5ec4ff5a2b18b8820dd5f07',tent='98fad9fbc0104380811244b1e9962fcf',stall='ffaabf87bb024b48b240909632e0b524',shop='548d4a0e62b54efcab4483fb6d0c3611',row='370ca970f4cd4c638f95fe17617d0bc1',tree='9d14f5bc63d94f49b23e94128bf797c0')
M={};P={};T={}
def reset():
 M.clear();P.clear();T.clear()
def mat(c):
 if c not in M:M[c]=material('Màu • '+c,c)
 return M[c]
def block(n,size,loc,c,bev=0):
 m=mat(c) if isinstance(c,str) else c
 key=(m.name,tuple(size),bev)
 if key not in T:
  x,y,z=[v/2 for v in size];vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
  me=bpy.data.meshes.new(n);me.from_pydata(vs,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update();me.materials.append(m);T[key]=me
 o=bpy.data.objects.new(n,T[key]);collection('Décor').objects.link(o);o.location=loc
 if bev:
  mod=o.modifiers.new('Góc bo','BEVEL');mod.width=bev;mod.segments=2;o.modifiers.new('Pháp tuyến','WEIGHTED_NORMAL')
 return o
def ico(n,loc,scale,c):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=loc);o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(mat(c));return o
def line(n,coords,rad,c):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=rad;cu.bevel_resolution=1;s=cu.splines.new('POLY');s.points.add(len(coords)-1)
 for pt,v in zip(s.points,coords):pt.co=(*v,1)
 o=bpy.data.objects.new(n,cu);collection('Décor').objects.link(o);cu.materials.append(mat(c));return o
def textflat(s,at,size,c):
 cu=bpy.data.curves.new(s,'FONT');cu.body=s;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=0;cu.bevel_depth=0;cu.font=PathFont();o=bpy.data.objects.new(s,cu);collection('Décor').objects.link(o);o.location=at;o.rotation_euler.x=math.pi/2;cu.materials.append(mat(c));return o
def fascia(s,x,y,z,w,col='#193f50',h=.58):
 block('Mảng bảng in',(w,.07,h),(x,y,z),col,.015);textflat(s,(x,y-.041,z),min(h*1.15,w/(len(s)*.54)),'#fff3cc')
def real(key,at,height,rot=0):
 if key not in P:
  nm='Nguồn CC BY '+key;meshes=gltf(UID[key],nm);bpy.context.view_layer.update()
  if key=='row':rotate(meshes,-90)
  move_to(meshes,(0,0,0),1)
  c=collection(nm)
  if len(meshes)>40:
   bpy.ops.object.select_all(action='DESELECT')
   for ob in meshes:ob.select_set(True)
   bpy.context.view_layer.objects.active=meshes[0];bpy.ops.object.join()
  bpy.context.scene.collection.children.unlink(c);P[key]=c
 ob=bpy.data.objects.new('Asset thật • '+key,None);collection('Décor').objects.link(ob);ob.instance_type='COLLECTION';ob.instance_collection=P[key];ob.location=at;ob.scale=(height,)*3;ob.rotation_euler.z=R(rot);ob['uid']=UID[key];return ob
def sunsky():
 s=bpy.context.scene;world=bpy.data.worlds.new('Nắng trưa xanh');s.world=world;world.use_nodes=True;n=world.node_tree.nodes;l=world.node_tree.links
 bg=n.get('Background');geom=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(geom.outputs['Generated'],sep.inputs[0]);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=0;r.color_ramp.elements[0].color=(.31,.61,.98,1);r.color_ramp.elements[1].position=.82;r.color_ramp.elements[1].color=(.033,.32,.81,1);l.new(sep.outputs['Z'],r.inputs[0]);l.new(r.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.8
 d=bpy.data.lights.new('Nắng xiên','SUN');d.energy=3.2;d.angle=R(2);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.rotation_euler=(R(33),R(-28),R(-32))
 for nm,loc,energy,col in [('Fill',(-1,-5,7),650,(1,.93,.81)),('Viền',(3,5,6),800,(1,.9,.69))]:
  q=bpy.data.lights.new(nm,'AREA');q.energy=energy;q.color=col;q.shape='DISK';q.size=7;o=bpy.data.objects.new(nm,q);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def bunting(y,z,phase=0):
 points=[(-10+i,y,z+.008*(i-10)**2-.65) for i in range(21)]
 line('Dây cờ hội',points,.014,'#304249')
 cols=['#ee554a','#ffbd34','#147c98','#fff0b7','#e4784f']
 for i in range(20):
  x,yy,zz=points[i];me=bpy.data.meshes.new('Cờ tam giác');me.from_pydata([(x+.1,y,zz),(x+.75,y,zz+.01),(x+.46,y-.1,zz-.55)],[],[(0,1,2)]);me.materials.append(mat(cols[(i+phase)%5]));o=bpy.data.objects.new('Cờ màu',me);collection('Décor').objects.link(o)
def station(place,act):
 sunsky();rng=random.Random(111)
 # Camera nhìn từ trục -Y; sidewalk staging ở giữa, các góc trường–chợ dùng topology riêng.
 asphalt=pbr('asphalt_02','Mặt asphalt');pave=pbr('concrete_pavement_02','Bê tông');grass=pbr('leafy_grass','Cỏ')
 surf=surface("Nền nhân vật",(0,0,0),38,22,grass if place=='garden' else pave,2.1,group='Sàn')
 surface("Lòng đường",(0,-14,-.04),80,7,asphalt,3,group='Sàn')
 for x in range(-26,28,4):block('Vạch tim',(1.7,.13,.023),(x,-14,-.02),'#e8ac39')
 for i in range(7):block('Sơn qua đường',(.5,3,.02),(-5+i*.9,-11.4,-.024),'#f0f2e8')
 for x in (-18,0,18):real('row',(x,16,0),8.3,0)
 for x,y,h in [(-9,6,5.1),(10,8,5.8),(-15,8,5.9),(16,6.5,4.2)]:real('tree',(x,y,0),h,(x*7)%360)
 if place in ('shop','road','flower','garden'):
  real('shop',(-2.6,6.1,0),5.35);real('cart',(3.9,2.8,.01),2.05,-19);real('tent',(-7.5,2.6,0),2.8,90)
  for x in (-7.3,5.7):block('Bồn cây',(1.05,1.05,.32),(x,3.2,.16),'#ab6650',.05);real('tree',(x,3.2,.32),2.5,x*6)
  fascia('VẼ TƯỜNG VÀ VẼ CỬA' if act=='newsign' else 'TIỆM PHẤN  •  SỐ 08',-2.1,3.05,2.95,4.4)
  if place=='garden':
   for i in range(4):
    for j in range(3):ico('Rau xanh',(-2.8+i*.7,1.1+j*.48,.22),(.23,.24,.3),'#4a9958')
   for x in range(-4,3):block('Rào vườn',(.14,.12,.86),(x*.7,2.7,.43),'#ceb290')
  if place=='flower':
   for i in range(16):
    x=-1.7+i%4*.47;y=1.3+i//4*.34
    line('Cành',[(x,y,0),(x,y,.68)],.023,'#438c58');ico('Hoa',(x,y,.76),(.19,.18,.2),['#f2ac33','#f66475','#ec6f43'][i%3])
 elif place in ('school','class'):
  surface('Sân tập',(0,2,.008),14,11,pbr('leafy_grass','Cỏ sân trường'),1.8,group='Sàn')
  for x in (-5.5,5.5):line('Khung thành',[(x,2.4,0),(x,2.4,1.8),(x,4.8,1.8),(x,4.8,0)],.07,'#ecf0ea')
  for y in (-1.1,5.9):block('Biên sân',(11,.08,.012),(0,y,.02),'#f1f4db')
  block('Trục sân',(.07,7,.011),(0,2.4,.019),'#f1f4db')
  fascia('TRƯỜNG TIỂU HỌC BỜ SÔNG',0,7,3.2,7,'#24566a')
  for x in (-3.4,0,3.2):block('Ghế sân trường',(2.1,.52,.12),(x,5.75,.47),'#9a623e');block('Bệ ghế',(1.2,.29,.42),(x,5.75,.21),'#697c7a')
  if place=='class':
   block('Ghế Tùng',(.74,.78,.11),(1.5,.92,.42),'#c48d60');block('Lưng ghế',(.74,.09,.72),(1.5,1.29,.76),'#e1aa75');block('Chân ghế',(.44,.43,.4),(1.5,.94,.2),'#546878')
 else:
  # Quảng trường hình quạt, chừa trục thoát chính; không copy phố cũ.
  for x,y,rot,h,kind in [(-5.1,3.1,-12,2.55,'stall'),(4.1,3.4,10,2.85,'tent'),(-1.1,8.2,4,2.35,'cart'),(7.1,6.1,-18,2.5,'stall'),(-7.4,7.1,40,3.1,'tent')]:real(kind,(x,y,0),h,rot)
  fascia('KẸO BÔNG',4.1,1.95,2.35,2.4,'#aa3f50');fascia('CHỢ MÙA HÈ',-4.8,1.6,2.4,2.8,'#a44636')
  for yy in (4.5,8.2):bunting(yy,4.6,round(yy))
  block('Sân khấu',(6,3,.54),(1.3,8,.27),'#815e4d');fascia('LỄ HỘI MÙA HÈ',1.3,6.51,3.75,5.3,'#0d6b79',.73)
  for x in (-1.2,3.8):block('Truss sân khấu',(.1,.12,3.8),(x,6.6,1.9),'#4b606a')
  if place in ('maze','sweet','fair'):
   for x,y,sz in [(-4.3,1.5,(.16,3,2)),(-5.4,3.2,(2.3,.16,2)),(4.2,4.7,(.16,3.1,2)),(3.0,6.1,(2.6,.16,2)),(-1.8,5,(2.4,.16,2))]:
    block('Mê cung phấn',sz,(x,y,1.01),'#dfe6e2',.035)
 if place!='garden':
  for x in (-8.2,8.5):
   block('Cột đèn',(.12,.13,3.65),(x,.3,1.825),'#34535e');block('Đèn phố',(.56,.48,.25),(x,.3,3.6),'#f8de99',.06)
 bpy.context.view_layer.update()

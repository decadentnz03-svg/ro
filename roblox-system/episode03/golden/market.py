"""Bối cảnh quầy mới. Module dùng chung với tập, dựng từ các hàm và nguồn của roblox-system."""
import bpy,math,random
from mathutils import Vector
from common import collection,material,ground,lm
from reference_world import pbr,surface
from scene_parts import block,ico,line,real,textflat,mat,R
import scene_parts as st
st.UID['leaf_canopy']='0adf522a14634f4fab0252233ab5f48a'
def mesh(n,verts,faces,mats,indices=None):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update()
 for m in mats:me.materials.append(mat(m) if isinstance(m,str) else m)
 if indices:
  for f,i in zip(me.polygons,indices):f.material_index=i
 o=bpy.data.objects.new(n,me);collection('Décor').objects.link(o);return o
def world():
 s=bpy.context.scene;s.world=bpy.data.worlds.new('Trời quang không mây • chân trời sương xa');s.world.use_nodes=True
 n=s.world.node_tree.nodes;l=s.world.node_tree.links;n.clear()
 coord=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(coord.outputs['Generated'],sep.inputs[0]);ab=n.new('ShaderNodeMath');ab.operation='ABSOLUTE';l.new(sep.outputs['Z'],ab.inputs[0]);r=n.new('ShaderNodeValToRGB');l.new(ab.outputs[0],r.inputs[0])
 el=r.color_ramp.elements;el[0].position=0;el[0].color=lm('#c1e4ef');el[1].position=1;el[1].color=lm('#2077b1')
 for t,c in [(.06,'#a0d7eb'),(.16,'#80c7e7'),(.32,'#50add7'),(.55,'#2989c6')]:el.new(t).color=lm(c)
 sky=n.new('ShaderNodeBackground');l.new(r.outputs['Color'],sky.inputs['Color']);sky.inputs[1].default_value=1.05
 ambient=n.new('ShaderNodeBackground');ambient.inputs['Color'].default_value=(.45,.58,.69,1);ambient.inputs[1].default_value=.47
 ray=n.new('ShaderNodeLightPath');mix=n.new('ShaderNodeMixShader');l.new(ray.outputs['Is Camera Ray'],mix.inputs[0]);l.new(ambient.outputs[0],mix.inputs[1]);l.new(sky.outputs[0],mix.inputs[2]);out=n.new('ShaderNodeOutputWorld');l.new(mix.outputs[0],out.inputs[0])
 sun=bpy.data.lights.new('Nắng chính • từ trái mặt tiền','SUN');sun.energy=3.25;sun.color=(1,.91,.81);sun.angle=R(3.2)
 o=bpy.data.objects.new(sun.name,sun);s.collection.objects.link(o);o.rotation_euler=(R(35),R(-25),R(-52))
 area=bpy.data.lights.new('Hắt từ trời • không đèn sân khấu','AREA');area.energy=230;area.size=5;area.color=(.84,.93,1);o=bpy.data.objects.new(area.name,area);s.collection.objects.link(o);o.location=(1,-4,4.2);o.rotation_euler=(Vector((-.2,.42,1))-o.location).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.12
def qtop(name,x,y,z,w,d,wood):
 o=surface(name,(x,y,z),w,d,wood,1.05,group='Décor');return o
def table(name,cx,cy,w,d,z,wood,frame='#786044'):
 for x in (cx-w/2+.06,cx+w/2-.06):
  for y in (cy-d/2+.055,cy+d/2-.055):block(name+' • chân',(.075,.075,z),(x,y,z/2),frame,.005)
 for x in (cx-w/2+.06,cx+w/2-.06):block(name+' • giằng',(.055,d-.06,.065),(x,cy,.23),frame,.004)
 block(name+' • cạnh bàn',(w,d,.061),(cx,cy,z-.026),'#926846',.006)
 qtop(name+' • gỗ thớ dọc',cx,cy,z+.006,w-.012,d-.012,wood)
def canopy():
 # Tấm bạt sân hội tự dựng có độ võng, đường may và khung thật. Không extrude mặt chữ.
 x0,x1=-1.65,.85;y0,y1=-.60,1.22;nx,ny=20,8;verts=[];faces=[]
 for j in range(ny+1):
  y=y0+(y1-y0)*j/ny;zg=2.20+.34*j/ny
  for i in range(nx+1):
   t=i/nx;u=j/ny;z=zg-.075*math.sin(math.pi*t)-.042*math.sin(math.pi*u);verts.append((x0+(x1-x0)*t,y,z))
 for j in range(ny):
  for i in range(nx):
   p=j*(nx+1)+i;faces.append((p,p+1,p+nx+2,p+nx+1))
 cloth=material('Canvas đỏ dâu • màu sạch, rough 0.86','#b74438',.86);n=cloth.node_tree.nodes;l=cloth.node_tree.links;c=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeTexNoise');v.inputs['Scale'].default_value=128;v.inputs['Detail'].default_value=1;l.new(c.outputs['Generated'],v.inputs[0]);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.09;b.inputs['Distance'].default_value=.001;l.new(v.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],n.get('Principled BSDF').inputs['Normal'])
 ob=mesh('Mái canvas cạnh quầy',verts,faces,[cloth]);ob.modifiers.new('Bề dày vải','SOLIDIFY').thickness=.003
 for i in (0,5,10,15,20):line('Đường may mái',[tuple(verts[j*(nx+1)+i][k]+(.003 if k==2 else 0) for k in range(3)) for j in range(ny+1)],.002,'#c2674e')
 vs=[];fs=[]
 for i in range(nx+1):
  x,y,z=verts[i];vs.extend([(x,y-.004,z),(x,y-.011,z-.14-.018*math.cos(6*math.pi*i/nx))])
 for i in range(nx):fs.append((2*i,2*i+1,2*i+3,2*i+2))
 mesh('Yếm vải',vs,fs,[cloth])
 for x in (x0+.04,x1-.04):
  for y,h in [(y0+.05,2.19),(y1-.04,2.53)]:block('Trụ khung bạt',(.043,.043,h),(x,y,h/2),'#515b50',.004)
 line('Ống trước mái',[(x0,y0,2.155),(x1,y0,2.155)],.016,'#8b8476')
def bowl(n,at,r,metal):
 x,y,z=at;vs=[];fs=[];segments=40
 rings=[(.04*r,0),(.6*r,.012),(.85*r,.04),(r,.09),(1.01*r,.104),(.965*r,.109),(.89*r,.069),(.52*r,.026),(.07*r,.017)]
 for radius,h in rings:
  for i in range(segments):
   t=2*math.pi*i/segments;vs.append((x+radius*math.cos(t),y+radius*math.sin(t),z+h))
 for j in range(len(rings)-1):
  for i in range(segments):
   k=j*segments+i;k2=j*segments+(i+1)%segments;fs.append((k,k2,k2+segments,k+segments))
 return mesh(n,vs,fs,[metal])
def loaf(n,x,y,z,t,shade):
 # Bánh mì dài có rãnh, không dùng quả cầu faceted trông như cục gỗ.
 sx,sy,sz=.198,.071,.061
 nr,ns=12,22;v=[];f=[]
 for j in range(nr+1):
  u=math.pi*j/nr;xx=-sx*math.cos(u);radius=max(.008,math.sin(u)**.68)
  for i in range(ns):
   a=2*math.pi*i/ns;yy=sy*radius*math.cos(a);zz=sz*radius*math.sin(a)
   v.append((x+xx*math.cos(t)-yy*math.sin(t),y+xx*math.sin(t)+yy*math.cos(t),z+max(-sz*.63,zz)))
 for j in range(nr):
  for i in range(ns):k=j*ns+i;k2=j*ns+(i+1)%ns;f.append((k,k2,k2+ns,k+ns))
 crust=material('Vỏ bánh nướng '+n+str(t),shade,.88);nd=crust.node_tree.nodes;l=crust.node_tree.links;noise=nd.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5;noise.inputs['Detail'].default_value=2;coord=nd.new('ShaderNodeTexCoord');l.new(coord.outputs['Generated'],noise.inputs['Vector']);ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=lm('#be7938');ramp.color_ramp.elements[1].color=lm(shade);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],nd.get('Principled BSDF').inputs['Base Color'])
 o=mesh(n,v,f,[crust])
 for poly in o.data.polygons:poly.use_smooth=True
 for off in (-.10,-.03,.041,.102):
  pts=[]
  for k in range(6):
   dx=off+(k-2.5)*.006;dy=(k-2.5)*.013;h=sz*((max(.001,1-(dx/sx)**2))**.34)*max(0,1-(dy/sy)**2)**.5
   pts.append((x+dx*math.cos(t)-dy*math.sin(t),y+dx*math.sin(t)+dy*math.cos(t),z+h+.001))
  line('Đường rạch vỏ bánh',pts,.0065,'#fbd49b')
def cotton(x,y,z,col):
 line('Bâton de barbe à papa',[(x,y,z),(x+.012,y+.005,z+.36)],.006,'#b89869')
 for j in range(3):
  a=j*2.5;bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1.0,location=(x+math.cos(a)*.02,y+math.sin(a)*.024,z+.29+j*.052));puff=bpy.context.object;puff.name='Kẹo bông trên que';puff.scale=(.080-j*.007,.078-j*.007,.089)
  c=material('Kẹo bông mịn '+str(j),col,.94);puff.data.materials.append(c)
  for poly in puff.data.polygons:poly.use_smooth=True
def build_market():
 world();stone=pbr('cobblestone_pavement','Đá tự nhiên • quầy hội',tint=(.83,.89,.91,1))
 # G4: chỉ giảm tương phản / độ gồ của đá quầy, giữ ron và AO thật, không chỉnh grade chung.
 pn=stone.node_tree.nodes;pl=stone.node_tree.links;pr=pn.get('Principled BSDF')
 inp=pr.inputs['Base Color'];old=inp.links[0].from_socket;soft=pn.new('ShaderNodeMixRGB');soft.blend_type='MIX';soft.inputs[0].default_value=.22;soft.inputs[2].default_value=lm('#a4a294');pl.new(old,soft.inputs[1]);pl.new(soft.outputs[0],inp)
 for nx in pn:
  if nx.type=='NORMAL_MAP':nx.inputs['Strength'].default_value=.145
 wood=pbr('wood_table','Bàn gỗ thật • Poly Haven',tint=(.95,.86,.73,1));grass=pbr('leafy_grass','Vạt cỏ ven chợ',tint=(.44,.83,.42,1));asphalt=pbr('asphalt_02','Đường asphalt')
 # Sàn chống see-through, đá nhìn cận chỉ chiếm vùng hoạt động. Xa hơn là lối qua đường và triền vườn.
 surface('Lối đá dưới quầy',(0,0,0),31,14,stone,2.4,group='Sàn')
 surface('Đất vườn bên dốc',(0,17,-.10),120,58,grass,4.5,group='Sàn')
 surface('Mặt đường yên',(0,8.05,-.045),48,3.0,asphalt,3.2,group='Sàn')
 for x in range(-16,18,3):block('Bó lề vát',(2.96,.17,.17),(x,6.36,-.005),'#a8ad9f',.018)
 for x in (-1.8,-.69,.36,1.5,2.4):
  block('Rãnh thoát sàn',(.026,1.04,.008),(x,2.25,-.020),'#677264')
 for x,y,h,ang in [(-4.0,4.1,4.85,-12),(3.1,6.6,5.60,32),(-1.9,9.9,6.8,132),(6.4,9.0,6.4,-70),(-6.8,9.1,7.6,36),(6,15,8.2,170),(0,19,8.6,-25),(-11.2,14,8.1,60)]:
  real('tree',(x,y,-.04 if y<7 else -.085),h,ang)
 # A/B G2: đổi riêng set dressing / occlusion, không đổi đèn/grade/roughness hòng tô bù.
 for x,y,h,ang in [(-2.7,5.15,5.5,27),(.80,8.1,6.9,112),(4.3,10.1,6.1,-38),(-5.2,13.1,7.6,167)]:
  real('leaf_canopy',(x,y,-.035 if y<7 else -.08),h,ang)
 # Nguồn glTF chỉ khai báo baseColorTexture; mặc định metallicFactor=1 làm cây tối kiểu kim loại.
 # Ghi các giá trị *đã đọc trong Blender* trước/sau thay vì suy roughness từ pixel.
 adjusted=set()
 for ob in st.P['leaf_canopy'].objects:
  if ob.type!='MESH':continue
  for m in ob.data.materials:
   if not m or m.name in adjusted or not m.use_nodes:continue
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr:
    adjusted.add(m.name);m['golden_g4_metallic_original']=float(pr.inputs['Metallic'].default_value)
    pr.inputs['Metallic'].default_value=0.0;pr.inputs['Roughness'].default_value=.83;pr.inputs['Specular IOR Level'].default_value=.26
 real('shop',(-8.8,12.2,-.095),5.7,18);real('row',(16.7,29.5,-.09),12.5,-21)
 # Dãy nhà ở xa, không dùng atlas 512 cho vật cận; xe bánh mì thật ở kích thước đời thực.
 cart=real('cart',(-.70,.53,0),1.94,-5)
 # Dỡ đúng chiếc mái cũ của xe (CC BY) khi thay bằng bạt canvas mới, không xếp hai mái.
 import bmesh
 for ob in st.P['cart'].objects:
  if ob.type!='MESH':continue
  bm=bmesh.new();bm.from_mesh(ob.data);upper=[v for v in bm.verts if (ob.matrix_world@v.co).z>.873]
  if upper:bmesh.ops.delete(bm,geom=upper,context='VERTS');bm.to_mesh(ob.data);ob.data.update()
  bm.free()
 # Giữ kính nhưng không để dither xanh biến thức ăn bên trong thành khối sữa đục ban ngày.
 for ob in st.P['cart'].objects:
  if ob.type!='MESH':continue
  for m in ob.data.materials:
   if not m or 'glass' not in m.name.lower() or not m.use_nodes:continue
   pr=m.node_tree.nodes.get('Principled BSDF')
   if pr is not None:
    for lnk in list(pr.inputs['Alpha'].links):m.node_tree.links.remove(lnk)
    pr.inputs['Alpha'].default_value=.065;pr.inputs['Roughness'].default_value=.16;pr.inputs['Specular IOR Level'].default_value=.18;pr.inputs['Base Color'].default_value=(.80,.91,.90,1)
    if 'Transmission Weight' in pr.inputs:pr.inputs['Transmission Weight'].default_value=0.0
    m.surface_render_method='BLENDED'
 canopy()
 for x in (-1.55,-.10):block('Đế chân đỡ sàn',(.10,.10,.027),(x,-.50,.0135),'#777a68',.01)
 metal=material('Thép khay bán hàng','#b6c0ba',.31);metal.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.64
 table('Quầy giao bánh',.47,-.28,1.14,.52,.90,wood,frame='#495b4e')
 # Trục ngang quầy: khay bánh trái; kẹo bông, menu và dụng cụ mua hàng bên phải.
 bowl('Khay bánh nướng',(.26,-.34,.906),.365,metal)
 for i,(xx,yy,zz,t) in enumerate([(.22,-.48,.995,.06),(.30,-.34,1.001,-.19),(.20,-.20,1.004,.12),(.23,-.39,1.087,-.35),(.30,-.25,1.093,-.17)]):loaf('Bánh giòn',xx,yy,zz,t,['#f7c978','#fbd286','#f1bc65'][i%3])
 for k in range(3):
  x=.67+k*.068;y=-.41+(k%2)*.06
  block('Ly đứng đựng que',(.085,.095,.13),(x,y,.971),'#ebd7b7',.008);cotton(x,y,.98,['#e8a1aa','#d9c3a7','#dfa79b'][k])
 # Bảng in không tự phát sáng; nằm ở sát quầy, giữ mặt tiền cart gốc.
 # Mảng yếm nằm DƯỚI mặt bàn; bảng giá không chắn khay bánh và không giả phát sáng.
 block('Yếm quầy gỗ sơn mịn',(.99,.034,.392),(.49,-.53,.651),'#b8523e',.005)
 block('Gờ yếm',(.99,.045,.023),(.49,-.533,.849),'#99724e',.003)
 block('Thẻ giá gỗ',(.45,.018,.174),(.70,-.556,.687),'#365447',.004)
 textflat('BÁNH NÓNG',(.70,-.567,.711),.062,'#fff2cf');textflat('KẸO BÔNG',(.70,-.567,.657),.043,'#edce99')
 # Cạnh gần: góc bàn nhận đồ tạo overlap chứ không hàng cờ chạy ngang framing.
 table('Bàn nhận đồ',1.17,-1.23,.62,.53,.72,wood,frame='#776747')
 for j in range(3):block('Giấy gói',(.23,.16,.004),(1.05+j*.025,-1.29+j*.018,.731+j*.005),'#e5cfa1')
 # Bàn xa thật và lối vào hội hơi chéo.
 table('Bàn bên vườn',1.52,4.55,1.4,.58,.76,wood)
 for x in (-.3,2.05):block('Trụ quầy xa',(.055,.06,2.15),(x,4.7,1.075),'#776351')
 line('Mép lều quầy xa',[(-.5,4.7,2.15),(.2,4.7,2.10),(1.2,4.7,2.10),(2.3,4.7,2.15)],.052,'#9aa779')
 # Phần phụ: không lặp cờ khắp nơi, chỉ ba cờ nhỏ gắn trên sợi dây sau cây.
 line('Dây ba cờ',[(1.65,4.62,2.97),(2.7,4.7,2.76),(4.2,4.88,2.97)],.009,'#7d806d')
 for j,(xx,yy,zz,col) in enumerate([(2.3,4.67,2.83,'#ae6a42'),(2.69,4.7,2.77,'#d3a64c'),(3.08,4.75,2.81,'#477c78')]):mesh('Cờ nhỏ',[(xx,yy,zz),(xx+.28,yy,zz+.016),(xx+.14,yy-.04,zz-.29)],[(0,1,2)],[col])
 bpy.context.view_layer.update()
 return dict(cart=cart,anchors={'cart':[-.66,.51,1.05],'tray':[.23,-.32,1.01],'canopy':[-.4,-.6,2.15],'tree':[-1.9,9.9,4.4],'prep':[1.06,-1.22,.72]})

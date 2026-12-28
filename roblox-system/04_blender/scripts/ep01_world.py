"""Episode 01 only: distinct river neighbourhood, old cinema, school sports hall, safe ridge.
Real licensed glTF, PBR textures, named anchors. No prior town map used.
"""
import bpy,math,random,numpy as np
from mathutils import Vector,Matrix
from common import ROOT,AS,collection,material,lm,gltf,bbox,move_to,ground,camera
from reference_world import pbr,surface,text,cyl,rotate
from world import tree_scatter
from public_r6 import make_actor,set_actor
GROUND='01 • Walkable surfaces'
GYM='04 • Sports hall interior'
GYMOUT='04 • Sports hall exterior'
UID={'villa':'ba52e385eaf6407481fed1b1ede4649e','house':'b28c8bb308974218900b9749afaf032f','cinema':'29f2043486564313a0013efa056ba2f3','school':'3f7134458bc341b7bbc539a4b8bcec31','gym':'75f33c76ba75493a9154c98c3c04d02b','bridge':'28f575ae2ddd4caab4f017b16c306b8c','pine':'dc3fbd9205cf4027a4455d1f415e0478','props':'8013d8e6af4645d1a7c3d5b24054bfc8','shop':'548d4a0e62b54efcab4483fb6d0c3611','car':'ffcf987149df4e528ebf1e2dec6a9f8a'}
UNIT={};DYNAMIC={};LIGHTS={};ACTORS={};MARKS={};MATS={}
GYM_BASE=Vector((13,-31,1.00));GYM_SAFE=Vector((14,38,7.18))
def mat(name,col,rough=.7):
 if name not in MATS:MATS[name]=material(name,col,rough)
 return MATS[name]
def box(name,size,at,m,group,rot=0):
 me=UNIT.get(m.name) if 'masonry CC0' not in m.name else None
 if me is None:
  me=bpy.data.meshes.new('Block • '+m.name);me.from_pydata([(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)],[],[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]);me.update();me.materials.append(m)
  if 'masonry CC0' in m.name:
   uv=me.uv_layers.new()
   for poly in me.polygons:
    normal=poly.normal;axis=max(range(3),key=lambda x:abs(normal[x]));dims=[i for i in range(3) if i!=axis]
    for li in poly.loop_indices:
     v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(v[dims[0]]*size[dims[0]]/2,v[dims[1]]*size[dims[1]]/2)
  else:UNIT[m.name]=me
 o=bpy.data.objects.new(name,me);collection(group).objects.link(o);o.location=at;o.scale=size;o.rotation_euler.z=math.radians(rot);return o
def rect(name,b,z,m,tile=2,group=GROUND):
 x1,x2,y1,y2=b;return surface(name,((x1+x2)/2,(y1+y2)/2,z),x2-x1,y2-y1,m,tile,group)
def mesh_surface(name,verts,faces,m,uvs,group=GROUND):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();uv=me.uv_layers.new()
 for f in me.polygons:
  if f.normal.z<-.01:f.flip()
 for l in me.loops:uv.data[l.index].uv=uvs[l.vertex_index]
 ob=bpy.data.objects.new(name,me);collection(group).objects.link(ob);me.materials.append(m);return ob
def river_y(x):return 1.2*math.sin(x/22)
def hill(x,y):return max(.10,min(7.0,(y-7.5)*.40))
def terrain():
 grass=pbr('leafy_grass','CC0 valley grass',tint=(.50,.78,.44,1))
 road=pbr('asphalt_02','CC0 lane asphalt',tint=(.74,.82,.88,1));pav=pbr('concrete_pavement_02','CC0 slabs',tint=(.86,.92,.98,1));MATS.update(grass=grass,road=road,pav=pav)
 # Continuous sloped terrain north of the meandering river, southern floodplain level.
 xs=list(range(-100,111,3));vs=[];uv=[];fs=[]
 for i,x in enumerate(xs):
  by=river_y(x)-5.5
  for j,y in enumerate([-85,-42,-18,by]):
   vs.append((x,y,.025));uv.append((x/3,y/3))
  if i:
   for j in range(3):fs.append(((i-1)*4+j,i*4+j,i*4+j+1,(i-1)*4+j+1))
 mesh_surface('South riverbank floodplain',vs,fs,grass,uv)
 vs=[];uv=[];fs=[];ys=[0,4,9,14,19,24,35,54,90]
 for i,x in enumerate(xs):
  start=river_y(x)+5.5
  for j,dy in enumerate(ys):
   y=start+dy;vs.append((x,y,hill(x,y)));uv.append((x/3,y/3))
  if i:
   for j in range(len(ys)-1):
    k=len(ys);fs.append(((i-1)*k+j,i*k+j,i*k+j+1,(i-1)*k+j+1))
 mesh_surface('Ridge terrain',vs,fs,grass,uv)
 # A continuous, physically UV-scaled water surface clipped by terrain above it.
 w=mat('River teal water','#2c6d80',.23);n=w.node_tree.nodes;l=w.node_tree.links;pr=n.get('Principled BSDF');pr.inputs['Metallic'].default_value=.17
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.4;noise.inputs['Detail'].default_value=2.2
 tc=n.new('ShaderNodeTexCoord');l.new(tc.outputs['Generated'],noise.inputs['Vector']);bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.11;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],pr.inputs['Normal'])
 wat=rect('River surface that rises',(-110,115,-85,90),-.60,w,9,'02 • Water');DYNAMIC['water']=wat
 # Actual banks; textured curved road with sidewalk and kerb. Use sampled Catmull–Rom.
 lane=[(-55,-13),(-42,-11.0),(-31,-11.9),(-19,-11.3),(-7,-12.3),(7,-13.1),(19,-15.0),(34,-17.0),(57,-18.3),(84,-20)]
 ribbon('South street',lane,6.2,.07,road,False)
 ribbon('North sidewalk',lane,2.1,.165,pav,False,offset=4.15);ribbon('South sidewalk',lane,2.1,.165,pav,False,offset=-4.15)
 stripe=mat('Road stripe','#e9e2c7')
 pts=smooth(lane);dist=0;nextd=2.5
 for a,b in zip(pts,pts[1:]):
  le=(b-a).length
  if dist+le>=nextd:
   v=a+(b-a)*(nextd-dist)/le;d=b-a;box('Road center stripe',(2.0,.10,.014),(v.x,v.y,.082),stripe,GROUND,math.degrees(math.atan2(d.y,d.x)));nextd+=4.7
  dist+=le
 # Connecting road toward the historic bridge and ridge.
 ribbon('Bridge approach south',[(5,-13.0),(5,-8.5),(5,-6.5)],5.2,.075,road,False)
 ridge=[(5,6.9),(5,12),(3,17),(-.5,22),(-3,29),(-3,36),(8,47),(31,50)]
 ribbon('Climbing ridge road',ridge,5.7,.065,road,True)
 ribbon('Ridge sidewalk',ridge,1.85,.17,pav,True,4.0)
 # Forecourts staged with clear paths and no tiled planes at identical heights.
 for name,bounds in [('Family entry',(-36,-23,-19.0,-13)),('Old cinema forecourt',(-21.2,-10.5,-17.5,-13.4)),('Convenience forecourt',(-9.9,1,-17.9,-14.4)),('Electric shop forecourt',(1,10.5,-19.3,-15)),('School forecourt',(3.8,61,-20.8,-17.0)),('Hotel forecourt',(-49,-27,-27.2,-24.2))]:
  rect(name,bounds,.18,pav,2)
 rect('Hill community square',(-22,33,27,52),7.03,pav,2)
 return lane
def smooth(ps,sub=8):
 p=[Vector(v) for v in ps];out=[]
 for i in range(len(p)-1):
  p0=p[max(0,i-1)];p1=p[i];p2=p[i+1];p3=p[min(len(p)-1,i+2)]
  for j in range(sub):
   t=j/sub;out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t))
 return out+[p[-1]]
def ribbon(n,points,width,z,m,ascending,offset=0.0):
 vs=[];fs=[];uv=[];pts=smooth(points);dist=0
 for i,p in enumerate(pts):
  if i:dist+=(p-pts[i-1]).length
  d=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized();nor=Vector((-d.y,d.x))
  for side in [-width/2+offset,width/2+offset]:
   a=p+nor*side;zz=z+(hill(a.x,a.y) if ascending else 0);vs.append((a.x,a.y,zz));uv.append((side/2,dist/2))
  if i:fs.append((2*i-2,2*i-1,2*i+1,2*i))
 return mesh_surface(n,vs,fs,m,uv)
def import_at(uid,group,pos,height,angle=0,remove=()):
 obs=gltf(uid,group)
 for ob in list(obs):
  if any(x in ob.name.split(' • ')[-1] for x in remove):obs.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
 if angle:rotate(obs,angle)
 move_to(obs,pos,height)
 return obs
def clone(obs,at,name,angle=0,height=None):
 bpy.context.view_layer.update();lo,hi=bbox(obs);center=Vector(((hi.x+lo.x)/2,(hi.y+lo.y)/2,lo.z))
 factor=height/(hi.z-lo.z) if height else 1
 tr=Matrix.Translation(Vector(at))@Matrix.Rotation(math.radians(angle),4,'Z')@Matrix.Scale(factor,4)@Matrix.Translation(-center);out=[]
 for o in obs:
  dst=o.copy();dst.data=o.data;dst.name=name+' • '+o.name;collection(name).objects.link(dst);dst.matrix_world=tr@o.matrix_world;out.append(dst)
 bpy.context.view_layer.update();return out
def sign(label,loc,width,angle=180,group='03 • Signs',color='#2176a7',size=.28):
 board=mat('Sign enamel '+color,color,.53);letter=mat('Flat printed ivory','#fff5df',.77);pr=letter.node_tree.nodes.get('Principled BSDF');pr.inputs['Emission Color'].default_value=lm('#fff5df');pr.inputs['Emission Strength'].default_value=.17
 box(label+' plate',(width,.08,.50),loc,board,group,angle)
 a=math.radians(angle);at=Vector(loc)+Vector((math.sin(a)*.041,-math.cos(a)*.041,0))
 obj=text(label,at,size,letter,(math.pi/2,0,a),group);obj.data.extrude=0;obj.data.bevel_depth=0
 return [obj,bpy.data.objects[label+' plate']]
def emissive(name,color,day=.03,night=1.0):
 m=mat(name,color,.45);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=lm(color);p.inputs['Emission Strength'].default_value=day;m['night_strength']=night;return m
def point(n,loc,energy,col=(1,.66,.32),shadow=False):
 d=bpy.data.lights.new(n,'POINT');d.energy=0;d.color=col;d.shadow_soft_size=.48;d.use_shadow=shadow
 o=bpy.data.objects.new(n,d);collection('Lighting').objects.link(o);o.location=loc;LIGHTS[n]=(o,energy);return o
def bookmark(name,objs):
 bpy.context.view_layer.update();DYNAMIC[name]=[(o,o.matrix_world.copy()) for o in objs]
def shop_window_material():
 # Same glass regions identified in original CC-BY atlas; generated mask has no source pixels.
 N=512;a=np.zeros((N,N,4),dtype=np.float32);a[:,:,3]=1
 def fill(x0,y0,x1,y1,f):
  a[N-round(y1*N/1024):N-round(y0*N/1024),round(x0*N/1024):round(x1*N/1024),:3]=f
 for x0,x1 in [(169,225),(239,296),(438,493),(512,567),(721,778),(790,853)]:
  for y0,y1 in [(619,688),(703,767)]:fill(x0,y0,x1,y1,1)
 for x0,x1 in [(91,220),(236,348),(671,793),(810,934)]:
  for y0,y1 in [(222,384),(402,443)]:fill(x0,y0,x1,y1,.67)
 im=bpy.data.images.new('Original window-only UV mask',width=N,height=N,alpha=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(a.flatten());im.pack()
 for m in bpy.data.materials:
  if not m.use_nodes or 'storefront_1' not in m.name or 'side' in m.name:continue
  n=m.node_tree.nodes;l=m.node_tree.links;pr=next((x for x in n if x.type=='BSDF_PRINCIPLED'),None)
  if not pr or not pr.inputs['Base Color'].is_linked:continue
  src=pr.inputs['Base Color'].links[0].from_socket;mask=n.new('ShaderNodeTexImage');mask.image=im;mask.name='Glass UV mask'
  mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.name='Window mood factor';mul.inputs[1].default_value=.65;l.new(mask.outputs[0],mul.inputs[0])
  mx=n.new('ShaderNodeMixRGB');mx.inputs[2].default_value=lm('#ffd972');l.new(src,mx.inputs[1]);l.new(mul.outputs[0],mx.inputs[0]);l.new(mx.outputs[0],pr.inputs['Base Color'])
  pr.inputs['Emission Color'].default_value=lm('#ffd271');l.new(mul.outputs[0],pr.inputs['Emission Strength'])
def buildings():
 pale=mat('Clean warm stone','#c5b6a0');steel=mat('Painted navy metal','#37495b',.48);wood=mat('Warm wood','#765332')
 villa=import_at(UID['villa'],'03 • An family house',(-30,-22,.18),6.2,180)
 cottage=import_at(UID['house'],'03 • Demo house',(-43,-18.4,.15),5.8,180)
 # Buildings' original façades remain with actual textures. Different orientation/setback instead of rows.
 clone(villa,(-49,-27,.15),'03 • West house',26,6.0)
 clone(cottage,(-22,-28,.15),'03 • House behind lane',-15,5.2)
 clone(villa,(-33,-34,.16),'03 • Side road home',20,6.0)
 clone(cottage,(31,-22,.15),'03 • School neighbor',-16,5.0)
 bookmark('demo_house',cottage)
 # Unique old cinema model; replace original marquee text by a fresh flat Vietnamese sign.
 cinema=import_at(UID['cinema'],'03 • Old cinema',(-15,-20,.18),7.6,180,('Text.001','Text.002','Text'))
 # Original marquee face is on northern frontage after rotation.
 signage=sign('RẠP BÌNH MINH',(-15,-17.10,5.77),5.15,180,'03 • Cinema sign','#285d8e',.36)
 cinema+=signage
 # Stylized original movie reel icon, no copyrighted logo.
 reel=cyl('Cinema reel icon',.46,.08,(-15,-17.17,6.48),steel,(math.pi/2,0,0),'03 • Cinema sign');cinema.append(reel)
 for i in range(5):
  a=i*2*math.pi/5;cinema.append(cyl('Film reel bright circle',.085,.10,(-15+.25*math.cos(a),-17.13,6.48+.25*math.sin(a)),pale,(math.pi/2,0,0),'03 • Cinema sign'))
 bookmark('cinema_low',cinema)
 # Pre-create intact hill cinema using exact transform delta so lettering stays consistent.
 shifted=[]
 for o in cinema:
  q=o.copy();q.data=o.data;collection('03 • Cinema on ridge').objects.link(q);q.matrix_world=Matrix.Translation(Vector((-4,51,6.94)))@o.matrix_world;shifted.append(q)
 bookmark('cinema_high',shifted)
 shop=import_at(UID['shop'],'03 • Corner grocery',(-4.8,-19,.17),5.7,180)
 sign('TẠP HÓA HOA MAI',(-4.8,-15.96,2.83),4.45,180,'03 • Grocery sign','#287f77',.31)
 electric=clone(shop,(5.4,-21.6,.17),'03 • Dad electrical shop',0,5.7)
 sign('TIỆM ĐIỆN AN', (5.4,-18.58,2.83),4.1,180,'03 • Electrical shop sign','#2379ad',.33)
 H=clone(villa,(-39,-31,.18),'03 • Riverside hotel',0,8.1)
 sign('KHÁCH SẠN SÔNG',(-39,-24.6,3.6),5.6,180,'03 • Hotel sign','#176f98',.35)
 # Forty-eight literal bulbs around the roof eaves; real story count.
 h0,h1=bbox(H);bulb=emissive('Hotel warm bulbs','#ffd778',.18,3.0)
 for j in range(48):
  t=j/48*4;edge=int(t)%4;f=t-int(t)
  x=(h0.x+.2)+(h1.x-h0.x-.4)*(f if edge==0 else 1 if edge==1 else 1-f if edge==2 else 0)
  y=(h0.y+.2)+(h1.y-h0.y-.4)*(0 if edge==0 else f if edge==1 else 1 if edge==2 else 1-f)
  box('Hotel roof bulb %02d'%j,(.14,.14,.20),(x,y,h1.z-1.58),bulb,'03 • Hotel roof decoration')
 # School is an independent licensed full school asset, positioned next to the actual gym.
 school=import_at(UID['school'],'03 • School real exterior',(48,-35,.12),3.7,180)
 sign('TRƯỜNG TIỂU HỌC BÌNH MINH',(42,-21.8,3.1),7.1,180,'03 • School sign','#247fa6',.32)
 # Ridge district: spaced houses and salvaged buildings, varied orientation.
 clone(villa,(-29,33,7.08),'03 • Ridge home west',-17,5.9);clone(cottage,(-8,43,7.08),'03 • Ridge home middle',17,5.4);clone(villa,(32,36,7.08),'03 • Ridge home east',20,6.2)
 clone(shop,(-29,44,7.08),'03 • Ridge bakery',0,5.6);sign('TIỆM BÁNH NẮNG',(-29,47.16,9.94),4.1,180,'03 • Bakery sign','#c26b30',.31)
 # Real bridge scaled on its actual deck axis, low enough for rising river.
 br=gltf(UID['bridge'],'03 • Old stone bridge');rotate(br,90);lo,hi=bbox(br);c=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));T=Matrix.Translation(Vector((5,river_y(5),-.04)))@Matrix.Diagonal((.85,.76,.26,1))@Matrix.Translation(-c)
 for o in br:o.matrix_world=T@o.matrix_world
 bpy.context.view_layer.update()
 # Story clues printed on flat surfaces. Selectively lit façades at night.
 lam=emissive('Home window glass','#f7bb61',.10,1.6)
 shop_window_material()
 # Original small battery/candy props in front of actual grocery façade; print at physical scale.
 for xx,yy,label in [(-2.75,-15.30,'PIN'),(5.7,-17.95,'PIN')]:
  box('Product stand',(1.2,.47,.77),(xx,yy,.56),wood,'03 • Shop props')
  for i in range(4):
   x0=xx-.44+i*.28
   box('Battery box',(.24,.19,.30),(x0,yy,1.10),mat('Battery paper','#f2c24f'),'03 • Shop props')
   t=text(label,(x0,yy+.097,1.12),.087,steel,(math.pi/2,0,math.pi),'03 • Shop props');t.data.extrude=0;t.data.bevel_depth=0
 return villa,cottage,cinema,shop
def gym():
 obs=gltf(UID['gym'],GYM);floor=next(o for o in obs if 'Floor_38' in o.name);flo,fhi=bbox([floor])
 center=Vector(((flo.x+fhi.x)/2,(flo.y+fhi.y)/2,flo.z));tr=Matrix.Translation(GYM_BASE)@Matrix.Scale(.05,4)@Matrix.Translation(-center)
 for o in obs:o.matrix_world=tr@o.matrix_world
 bpy.context.view_layer.update()
 # The source anime asset has baked daytime sunlight and skyline. Keep actual hoops,
 # beams, court dimensions and walls; replace incompatible baked surfaces with CC0 wood and physical panes.
 woodfloor=pbr('wood_floor','Real gym hardwood • CC0',tint=(.93,.82,.67,1));wall=mat('Gym warm neutral plaster','#d3c5b1');panel=mat('Gym warm wood lower panel','#95613d')
 metal=mat('Gym mullion dark blue','#506778');glass=emissive('Inside window blue glass','#8baec4',.08,.16)
 for ob in obs:
  if 'Floor_38' in ob.name:
   ob.data.materials.clear();ob.data.materials.append(woodfloor);uv=ob.data.uv_layers.active or ob.data.uv_layers.new()
   for poly in ob.data.polygons:poly.material_index=0
   for li in ob.data.loops:
    v=ob.matrix_world@ob.data.vertices[li.vertex_index].co;uv.data[li.index].uv=(v.x/1.7,v.y/1.7)
  if any(x in ob.name for x in ['Wall_Far_39','Wall_Near_40','Wall_Left_41','Wall_Right_42']):
   ob.data.materials.clear();ob.data.materials.append(wall)
   for poly in ob.data.polygons:poly.material_index=0
 x,y,z=GYM_BASE;cream=mat('Court painted ivory','#f2edd6');blue=mat('Court painted blue','#367d99')
 # Physical sports markings, not sunlight baked into an image.
 for dx in [-6.9,6.9]:box('Side line',(.055,21.0,.006),(x+dx,y,z+.005),cream,GYM)
 for dy in [-10.5,10.5,0]:box('End center line',(13.8,.055,.006),(x,y+dy,z+.005),cream,GYM)
 for dy in [-8.6,8.6]:
  box('Key line',(3.5,.055,.006),(x,y+dy,z+.006),blue,GYM)
  for dx in [-1.75,1.75]:box('Key boundary',(.055,3.6,.006),(x+dx,y+math.copysign(8.75,dy),z+.006),blue,GYM)
 for i in range(48):
  a=i*math.pi*2/48;b=(i+1)*math.pi*2/48;v1=Vector((x+1.65*math.cos(a),y+1.65*math.sin(a),z+.006));v2=Vector((x+1.65*math.cos(b),y+1.65*math.sin(b),z+.006));d=v2-v1
  box('Center circle paint',(d.length,.044,.006),(v1+v2)*.5,blue,GYM,math.degrees(math.atan2(d.y,d.x)))
 # Side walls gain actual paneling and window mullions. Leave north reveal wall camera opening.
 for side in [-1,1]:
  xx=x+side*7.46
  box('Interior wood wainscot',(.055,22.8,1.34),(xx,y,z+.67),panel,GYM)
  for j in range(5):
   yy=y-8.4+j*4.2
   box('Interior night window',(.035,3.1,2.05),(xx-side*.055,yy,z+4.75),glass,GYM)
   for dz in [-1.02,0,1.02]:box('Window horizontal steel',(.055,3.16,.050),(xx-side*.087,yy,z+4.75+dz),metal,GYM)
   for off in [-1.53,-.77,0,.77,1.53]:box('Window vertical steel',(.055,.045,2.08),(xx-side*.087,yy+off,z+4.75),metal,GYM)
 for signv in [-1,1]:
  yy=y+signv*11.25
  box('Interior end wood base',(14.9,.055,1.34),(x,yy,z+.67),panel,GYM)
  if signv<0:
   for j in range(4):
    xx=x-5.4+j*3.5
    box('End cool night pane',(2.85,.035,2.05),(xx,yy+.06,z+4.6),glass,GYM)
    for dx in [-1.43,0,1.43]:box('End steel frame',(.05,.055,2.07),(xx+dx,yy+.085,z+4.6),metal,GYM)
    for dz in [-1.025,0,1.025]:box('End steel cross',(2.9,.055,.05),(xx,yy+.085,z+4.6+dz),metal,GYM)
 # Model is actual detailed indoor basketball court. Exterior cladding is bespoke architecture around it.
 brick=pbr('brick_wall_001','Gym masonry CC0',tint=(.84,.79,.71,1))
 pale=mat('Gym concrete trim','#adb6bc');steel=mat('Gym blue steel','#35566e');roof=mat('Gym standing seam roof','#566b78',.58)
 win=emissive('Gym golden window interior','#82a6be',.08,1.30)
 x,y,z=GYM_BASE;group=GYMOUT
 # Outside four wall sides clad, upper bands of clean windows (the source interior remains intact).
 for side in [-1,1]:
  xx=x+side*7.78
  box('Masonry long wall lower',(.18,23.6,2.65),(xx,y,z+1.325),brick,group)
  box('Masonry long wall upper',(.18,23.6,2.25),(xx,y,z+6.25),brick,group)
  for i in range(7):
   yy=y-10.3+i*3.35;box('Masonry long mullion',(.19,.44,2.6),(xx,yy,z+3.95),pale,group)
   if i<6:box('Window glowing upper pane',(.05,2.8,2.48),(xx+side*.11,yy+1.67,z+3.95),win,group)
  for zz in [z+2.68,z+5.26]:box('Horizontal trim',(.28,23.8,.15),(xx,y,zz),pale,group)
 for side in [-1,1]:
  yy=y+side*11.80
  # Main door opening at center, actual source model interior behind it.
  for dx in [-4.3,4.3]:box('Gym end masonry',(6.8,.20,3.0),(x+dx,yy,z+1.5),brick,group)
  box('Masonry end upper',(15.7,.20,2.18),(x,yy,z+6.34),brick,group)
  for i in range(4):
   xx=x-5.7+i*3.8
   box('Upper window divider',(.30,.25,2.6),(xx,yy,z+4.1),pale,group)
   # North upper window opening kept transparent for reveal shot.
   if side<0:box('End warm window',(3.28,.055,2.12),(xx+1.7,yy-.13,z+4.0),win,group)
  box('Door frame header',(2.9,.30,.25),(x,yy,z+2.65),steel,group)
  for side2 in [-1,1]:box('Door frame post',(.17,.26,2.8),(x+side2*1.45,yy,z+1.4),steel,group)
  if side==1:
   sign('NHÀ THỂ CHẤT',(x,yy+.13,z+6.04),6.6,180,'04 • Sports hall exterior','#1e78a6',.40)
  # Physical stairs to the raised flood-safe entry (not part of moving gym).
  if side==1:
   for k in range(4):box('Entry stair tread',(3.9,.54,.24),(x,yy+.32+k*.53,z-.12-k*.23),pale,GROUND)
 # actual roof silhouette: shallow pitched roof as dressing over source beams.
 box('Gym roof slab',(16.1,24.1,.38),(x,y,z+7.55),roof,group)
 # Source floor raycasts at z=1.0, anchors checked before lift.
 # Mezzanine film set for An's upper-window reveal.
 box('Upper observation landing',(5.0,3.5,.20),(x,y+9.4,z+3.15),pale,GYM)
 box('Landing back railing',(5.0,.12,.1),(x,y+7.65,z+4.10),steel,GYM)
 for i in range(3):box('Observation stair rail',(.08,.08,.95),(x-2.4+i*2.4,y+7.65,z+3.72),steel,GYM)
 # Original teacher table/cup, story continuity during lift.
 table=mat('Teacher desk wood','#a37952');white=mat('Ceramic cup','#ecf0ed',.4)
 box('Teacher table top',(1.65,.74,.10),(x+3.6,y-3,z+.85),table,GYM)
 for dx in [-.65,.65]:
  for dy in [-.28,.28]:box('Table leg',(.10,.10,.82),(x+3.6+dx,y-3+dy,z+.41),steel,GYM)
 cup=cyl('Teacher white cup',.10,.17,(x+3.8,y-3,z+.985),white,group=GYM)
 # Amber lamps in the windows put warm pools on the real indoor hardwood.
 for i,yy in enumerate([y-8.8,y-4,y+1,y+7.8]):
  point('Gym window %02d'%i,(x-6.6,yy,z+3.1),110,(1,.67,.35));point('Gym window right %02d'%i,(x+6.6,yy,z+3.1),110,(1,.67,.35))
 for i,yy in enumerate([y-6,y+2,y+8]):point('Gym ceiling %02d'%i,(x,yy,z+6.0),230,(1,.86,.72),True)
 for i,yy in enumerate([y-5,y+4]):
  d=bpy.data.lights.new('Gym soft ceiling '+str(i),'AREA');d.energy=0;d.color=(1,.91,.79);d.size=5.0
  o=bpy.data.objects.new(d.name,d);collection('Lighting').objects.link(o);o.location=(x,yy,z+6.5);LIGHTS[d.name]=(o,460)
 # Digital wall clock authored flat print; update text body from pure frame function.
 clock=sign('09:40',(x-1.8,y+10.9,z+5.5),2.5,0,GYM,'#152c46',.45)[0];DYNAMIC['clock']=clock
 DYNAMIC['gym_window_wall']=next(o for o in obs if 'Wall_Far_39' in o.name)
 lights=[o for o,e in LIGHTS.values() if o.name.startswith('Gym')]
 bookmark('gym',[o for c in [collection(GYM),collection(GYMOUT)] for o in c.objects]+lights)
 return cup
def vegetation_and_props():
 # Actual model props, selected by name instead of displaying an asset catalog grid.
 objs=gltf(UID['props'],'05 • Licensed street props');sub={'bench':['Wood Bench_36','Bench Support_37'],'light':['Street Light_54'],'post':['Post Box_55'],'hydrant':['Fire Hydrant_52']}
 spots={'bench':(-22,-15.9,.86),'light':(-23,-14.7,3.4),'post':(-10,-15.5,1.0),'hydrant':(1.1,-15.0,.70)};keep=set();proto={}
 for k,parts in sub.items():
  sel=[o for o in objs if any(p in o.name for p in parts)]
  if not sel:continue
  xx,yy,hh=spots[k];move_to(sel,(xx,yy,.18),hh);keep.update(sel);proto[k]=sel
 for o in objs:
  if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
 lamps=[(-37,-14.6),(-19,-14.9),(-8,-15.7),(8,-16.5),(23,-18.5),(36,-20.6),(5,8.5),(-5,29.5),(25,49)]
 for i,(xx,yy) in enumerate(lamps):
  zz=hill(xx,yy)+.17 if yy>6 else .17
  if 'light' in proto:clone(proto['light'],(xx,yy,zz),'05 • Street lamp '+str(i),0,3.4)
  point('Town lamp %02d'%i,(xx,yy,zz+3.05),160)
 for i,(xx,yy) in enumerate([(-11,-16.2),(1,-17.9),(25,-21.5),(-12,27.5),(25,47.5)]):
  if 'bench' in proto:clone(proto['bench'],(xx,yy,hill(xx,yy)+.17 if yy>6 else .18),'05 • Bench '+str(i),0,.82)
 # CC BY game-ready pine foliage. Trees scaled and placed outside camera/route; physical ground by hill height.
 pts=[];rng=random.Random(918)
 for x in range(-56,64,5):
  if abs(x-5)<5:continue
  yy=river_y(x)+6.5+rng.uniform(.1,2.2);pts.append((x+rng.uniform(-.8,.8),yy,hill(x,yy)))
 for x in range(-65,78,6):
  for yy in [53,61]:
   pts.append((x+rng.uniform(-1.2,1.2),yy+rng.uniform(-1.3,1.3),7.0))
 for xx,yy in [(-38,-17),(-24,-16.6),(-10,-16.8),(2,-18.2),(22,-20.7),(37,-21.9),(-45,-32),(-26,-29),(8,23),(-20,26)]:pts.append((xx,yy,hill(xx,yy) if yy>6 else .08))
 # Original world.tree_scatter accepts only default asset; use licensed pine by explicit source GN.
 pine=gltf(UID['pine'],'05 • Pine source');move_to(pine,(0,0,0),5.0)
 bpy.ops.object.select_all(action='DESELECT')
 for o in pine:o.select_set(True)
 bpy.context.view_layer.objects.active=pine[0];bpy.ops.object.join();src=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);src.location=(-300,-300,-50)
 me=bpy.data.meshes.new('Pine positions');me.from_pydata(pts,[],[]);me.update();o=bpy.data.objects.new('Real CC BY pine instances',me);collection('05 • Vegetation').objects.link(o)
 ng=bpy.data.node_groups.new('Pine instances','GeometryNodeTree');ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 ni=ng.nodes.new('NodeGroupInput');no=ng.nodes.new('NodeGroupOutput');info=ng.nodes.new('GeometryNodeObjectInfo');info.inputs['Object'].default_value=src;info.inputs['As Instance'].default_value=True;ins=ng.nodes.new('GeometryNodeInstanceOnPoints');ng.links.new(ni.outputs['Geometry'],ins.inputs['Points']);ng.links.new(info.outputs['Geometry'],ins.inputs['Instance']);ng.links.new(ins.outputs['Instances'],no.inputs['Geometry'])
 rand=ng.nodes.new('FunctionNodeRandomValue');rand.data_type='FLOAT_VECTOR';rand.inputs[0].default_value=(.72,.72,.8);rand.inputs[1].default_value=(1.35,1.35,1.5);ng.links.new(rand.outputs[0],ins.inputs['Scale'])
 mod=o.modifiers.new('Forest GN actual asset','NODES');mod.node_group=ng
 # Real small car reused as rescue vehicle without real-world agency branding.
 car=gltf(UID['car'],'05 • Rescue car');lo,hi=bbox(car)
 if hi.y-lo.y>hi.x-lo.x:rotate(car,90)
 move_to(car,(6.8,10.3,hill(6.8,10.3)+.09),1.45)
 clone(car,(-12.5,-12.7,.09),'05 • Parked car',180,1.45)
 amber=emissive('Rescue amber roof','#ffb045',.1,2.8);box('Rescue beacon',(.37,.35,.13),(6.8,10.3,hill(6.8,10.3)+1.55),amber,'05 • Rescue car')
 point('Rescue amber',(6.8,10.3,hill(6.8,10.3)+1.6),85,(1,.52,.15))
def lighting():
 s=bpy.context.scene;w=bpy.data.worlds.new('Poly Haven sky + night');w.use_nodes=True;s.world=w;t=w.node_tree;n=t.nodes;n.clear();l=t.links
 env=n.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(str(AS/'polyhaven/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky.hdr'),check_existing=True)
 hue=n.new('ShaderNodeHueSaturation');hue.inputs['Saturation'].default_value=1.27;l.new(env.outputs[0],hue.inputs['Color'])
 mx=n.new('ShaderNodeMixRGB');mx.name='DAY_NIGHT';mx.inputs[1].default_value=(.015,.034,.095,1);l.new(hue.outputs[0],mx.inputs[2])
 bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.83;l.new(mx.outputs[0],bg.inputs[0]);out=n.new('ShaderNodeOutputWorld');l.new(bg.outputs[0],out.inputs['Surface'])
 for name,angles,color,energy,shadow in [('Day key',(31,-36,-29),(1,.94,.86),3.8,True),('Day bounce',(-23,35,148),(.80,.90,1),.82,False)]:
  d=bpy.data.lights.new(name,'SUN');d.energy=energy;d.color=color;d.angle=math.radians(1.0);d.use_shadow=shadow;o=bpy.data.objects.new(name,d);collection('Lighting').objects.link(o);o.rotation_euler=Vector((.38,-.50,-.78) if name=='Day key' else (-.22,-.45,-.86)).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=.16
 # Camera-relative fill for readable night faces, not a permanent relighting of all city lights.
 d=bpy.data.lights.new('Shot face fill','AREA');d.energy=0;d.color=(.77,.87,1);d.size=4.3;d.use_shadow=False;o=bpy.data.objects.new('Shot face fill',d);collection('Lighting').objects.link(o)
 for n,p,e in [('Home glow',(-30,-17.7,2.2),100),('Grocery glow',(-4,-15.7,2.1),120),('Cinema forecourt',(-15,-15.8,3.1),80),('Dad shop glow',(5.4,-18.0,2.3),130),('Cinema hill sign',(-19,36.0,12.9),250),('Cinema hill doorway',(-19,35.8,9.3),180)]:point(n,p,e)
def set_lighting(mood,eye,target,gymdark=False,flash=0):
 s=bpy.context.scene;night=mood in ('night','storm','dawnnight','interior');rev=s.get('ep01_style_A04',False);d=bpy.data.lights['Day key'];d.energy=((.22 if mood=='interior' else .70)+flash if night else (3.45 if rev else 4.10));d.color=(.49,.65,1) if night else ((1,.97,.92) if rev else (1,.94,.86))
 b=bpy.data.lights['Day bounce'];b.energy=(.10 if mood=='interior' else .37) if night else (.72 if rev else 1.05);b.color=(.45,.61,.92) if night else ((.84,.91,1) if rev else (.80,.90,1))
 mix=s.world.node_tree.nodes['DAY_NIGHT'];mix.inputs[0].default_value=0 if night else 1
 for o,e in LIGHTS.values():
  o.data.energy=e if night else 0
  if gymdark and o.name.startswith('Gym'):o.data.energy=0
 for m in bpy.data.materials:
  if not m.use_nodes or 'night_strength' not in m:continue
  p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Strength'].default_value=m['night_strength'] if night and not (gymdark and m.name.startswith('Gym')) else .03
  if m.name=='Gym golden window interior':
   p.inputs['Base Color'].default_value=lm('#d6a256' if night and not gymdark else '#829fb2');p.inputs['Emission Color'].default_value=lm('#ffd27d' if night else '#829fb2')
 for m in bpy.data.materials:
  if m.use_nodes and 'Window mood factor' in m.node_tree.nodes:
   revised=any(n.name.startswith('Night-only amber') for n in m.node_tree.nodes)
   m.node_tree.nodes['Window mood factor'].inputs[1].default_value=(.85 if night else 0.0) if revised else (1.05 if night else .58)
 f=bpy.data.objects['Shot face fill'];f.location=Vector(eye)+Vector((0,0,.50));f.rotation_euler=(Vector(target)-f.location).to_track_quat('-Z','Y').to_euler();f.data.energy=(175 if mood=='interior' else 100) if night else 35
def anchors():
 # Stage coordinates measured against terrain and actual gym-floor geometry.
 a={'street':(-31,-15),'an_home':(-31,-15.7),'dad_home':(-28.5,-15.4),'grocery':(-5.7,-14.5),'grocery_friend':(-4.0,-14.8),'electric':(5.1,-17.2),'electric_dad':(6.4,-17.4),
 'cinema':(-15.4,-14.6),'cinema_dad':(-14.2,-14.8),'empty_plot':(-15,-19),'empty_dad':(-16.1,-18.2),'grandma':(20,-18.4),'child_school':(18.8,-18.4),'school_entrance':(13,-16.8),'guard':(15,-17.7),'ridge':(-2.5,34.8),'ridge_dad':(-.7,34.9),'ridge_friend':(-4.1,36.5),'ridge_customer':(-3,39),
 'rescue':(5.5,10.2),'river_bank':(2,-8),'demo_giant':(-43,-12.0),'giant_bridge':(4,8.6)}
 for k,(x,y) in a.items():
  try:z=ground(x,y,z_start=12,collection_name=GROUND)+.012
  except ValueError:z=(hill(x,y) if y>6 else .18)+.012
  MARKS[k]=Vector((x,y,z))
 # Physical indoor court floor actual imported asset; no guessed ground.
 for k,(x,y) in {'gym_an':(11.8,-28.7),'gym_dad':(13.6,-28.8),'gym_teacher':(15.3,-33),'gym_child':(9.7,-29.0),'gym_guard':(12.0,-21.5),'gym_view':(12.8,-21.9),'gym_view_dad':(14.4,-22.0),'gym_cup':(16.5,-34.0)}.items():
  if k.startswith('gym_view'):z=ground(x,y,z_start=6,collection_name=GYM)+.012
  else:z=ground(x,y,z_start=GYM_BASE.z+.22,collection_name=GYM)+.012
  MARKS[k]=Vector((x,y,z))
 for i in range(12):
  x=9.0+(i%4)*2.42;y=-32.6-(i//4)*2.1
  z=ground(x,y,z_start=GYM_BASE.z+.22,collection_name=GYM)+.012
  MARKS['gym_crowd%d'%i]=Vector((x,y,z))
 for i in range(8):
  x=-16+(i%4)*2.0;y=31+(i//4)*3.0
  MARKS['ridge_crowd%d'%i]=Vector((x,y,ground(x,y,12,GROUND)+.012))
 # Bathroom miniature production film set (camera only; textured actual surfaces and original fixtures).
 bath=(80,-32,0);pav=MATS['pav'];wall=mat('Bathroom blue tile','#b0d4d8');porc=mat('Ceramic white','#eef4ee')
 rect('Bathroom tiled floor',(77,83,-35,-29),.15,pav,1,GROUND)
 for xx in [77,83]:box('Bathroom sidewall',(.16,6,3.2),(xx,-32,1.75),wall,'06 • Bathroom')
 box('Bathroom far wall',(6,.16,3.2),(80,-29,1.75),wall,'06 • Bathroom')
 box('Bathroom sink base',(.77,.53,.76),(81,-30.3,.53),porc,'06 • Bathroom');box('Bathroom counter basin',(1,.67,.14),(81,-30.3,.97),porc,'06 • Bathroom')
 box('Bathroom mirror',(.84,.025,1.1),(81,-29.13,1.75),mat('Mirror blue','#8ab4c6',.18),'06 • Bathroom')
 box('Bathroom switch',(.12,.03,.14),(78.2,-29.14,1.3),porc,'06 • Bathroom')
 point('Bathroom lamp',(80,-30.2,2.65),220,(1,.86,.68));MARKS['bath_mother']=Vector((78.6,-30.5,ground(78.6,-30.5,2,GROUND)+.012))
 for k,v in MARKS.items():
  o=bpy.data.objects.new('Anchor • '+k,None);collection('Anchors').objects.link(o);o.location=v;o.empty_display_size=.25
def build(include_cast=True):
 bpy.ops.wm.read_factory_settings(use_empty=True);UNIT.clear();MATS.clear();DYNAMIC.clear();LIGHTS.clear();ACTORS.clear();MARKS.clear()
 terrain();buildings();gym();vegetation_and_props();lighting();bpy.context.view_layer.update();anchors()
 if not include_cast:
  cam=camera('EP01 • Story camera',(0,-13,3),(0,-20,1.8),30);cam.data.clip_end=300;bpy.context.scene.camera=cam
  return bpy.context.scene,cam
 data={'AN':('#e0b17a','#2d8a88','#334559','#5a3426',1.72),
 'BA':('#be8553','#de9241','#263642','#49372e',1.91),
 'MA':('#d7a172','#cf735f','#465971','#603d33',1.76),
 'NGOAI':('#e2b88e','#7897a7','#343e56','#a6a4a0',1.68),
 'CO':('#e0b889','#d9b44d','#506985','#423226',1.78),
 'GUARD':('#b88455','#455b78','#293c4a','#49372a',1.88),
 'CHILD':('#e2b677','#d48270','#324d6b','#623e26',1.33),
 'GIANT':('#3b5573','#293b57','#24364e','#1f2f41',17.0)}
 for name,(skin,shirt,pants,hair,h) in data.items():ACTORS[name]=make_actor(name,skin,shirt,pants,hair,h,monster=name=='GIANT')
 palette=['#8aab5b','#d18b58','#4c82ad','#b988b4','#347b78','#c0a055']
 for i in range(12):ACTORS['C%d'%i]=make_actor('C%d'%i,['#ddb17e','#bb845c','#e1c09b'][i%3],palette[i%len(palette)],'#344c63','#523b2b',1.5+(i%3)*.12)
 cam=camera('EP01 • Story camera',(0,-13,3),(0,-20,1.8),30);cam.data.clip_end=300;bpy.context.scene.camera=cam
 return bpy.context.scene,cam

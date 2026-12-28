"""Original street corner informed by the user's visual reference, licensed modular models and PBR maps."""
import bpy,math
from pathlib import Path
from mathutils import Vector,Matrix
from common import ROOT,AS,collection,material,cube,gltf,bbox,move_to,relocate,ground,lm
from world import tree_scatter,PROPS
SHOP='548d4a0e62b54efcab4483fb6d0c3611';TWIN='4038dd25616d420989b11c65a57fd35b';ROW='370ca970f4cd4c638f95fe17617d0bc1'
def pbr(uid,name,repeat=1,tint=(1,1,1,1),rough=.8):
 m=material(name,'#ffffff',rough);n=m.node_tree.nodes;l=m.node_tree.links;pr=n.get('Principled BSDF');c=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(repeat,repeat,repeat);l.new(c.outputs['UV'],mp.inputs['Vector'])
 d=AS/'polyhaven'/uid
 for fn,soc,cs in [('diff','Base Color','sRGB'),('normal','Normal','Non-Color'),('rough','Roughness','Non-Color')]:
  texture=n.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(str(d/(fn+'.jpg')),check_existing=True);texture.image.colorspace_settings.name=cs;l.new(mp.outputs['Vector'],texture.inputs['Vector'])
  if fn=='normal':
   nom=n.new('ShaderNodeNormalMap');nom.inputs['Strength'].default_value=.32;l.new(texture.outputs['Color'],nom.inputs['Color']);l.new(nom.outputs['Normal'],pr.inputs[soc])
  elif fn=='diff':
   mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=tint;l.new(texture.outputs['Color'],mul.inputs[1]);l.new(mul.outputs[0],pr.inputs[soc])
  else:l.new(texture.outputs['Color'],pr.inputs[soc])
 return m
def surface(name,at,w,d,mat,tile=2.0,group='01 • Pavement'):
 # Explicit UV in metres; every sidewalk tile repeat is physical rather than stretched.
 v=[(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,d/2,0),(-w/2,d/2,0)];me=bpy.data.meshes.new(name);me.from_pydata(v,[],[(0,1,2,3)]);me.update();uv=me.uv_layers.new()
 for loop in me.loops:
  x,y,_=v[loop.vertex_index];uv.data[loop.index].uv=((x+w/2)/tile,(y+d/2)/tile)
 o=bpy.data.objects.new(name,me);collection(group).objects.link(o);o.location=at;o.data.materials.append(mat);return o
def rotate(objs,ang):
 mat=Matrix.Rotation(math.radians(ang),4,'Z')
 for o in objs:o.matrix_world=mat@o.matrix_world
 bpy.context.view_layer.update()
def text(label,loc,size,mat,rot=(math.pi/2,0,0),group='03 • Stage Dressed'):
 f=bpy.data.curves.new(label,'FONT');f.body=label;f.align_x='CENTER';f.align_y='CENTER';f.size=size;f.extrude=.002
 path=PathFont()
 if path:f.font=path
 o=bpy.data.objects.new(label,f);collection(group).objects.link(o);o.location=loc;o.rotation_euler=rot;f.materials.append(mat);return o
def PathFont():
 from pathlib import Path
 p=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
 return bpy.data.fonts.load(str(p),check_existing=True) if p.is_file() else None
def cyl(n,r,depth,at,mat,rotation=(0,0,0),group='03 • Stage Dressed'):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=depth,location=at,rotation=rotation);o=bpy.context.object;o.name=n;relocate(o,collection(group));o.data.materials.append(mat);return o
def setup_ground():
 pavement=pbr('concrete_pavement_02','Concrete slabs • CC0',tint=(.8,.92,1.1,1))
 road=pbr('asphalt_02','Asphalt • CC0',tint=(.73,.83,.96,1))
 grass=pbr('leafy_grass','Grass • CC0',tint=(.7,1.05,.7,1))
 curb=material('Curb — neutral concrete','#aeb6bc')
 surface('Road asphalt',(0,-4.1,-.015),80,5.9,road,4)
 surface('Near pavement',(0,1.0,.14),80,4.3,pavement,2)
 surface('Opposite pavement',(0,-8.1,.14),80,2.1,pavement,2)
 surface('Grass strip north',(0,5.5,.12),85,6,grass,2.5)
 surface('Grass across the road',(0,-12,.10),85,7,grass,2.5)
 for y in (-1.17,-7.06):cube('Curb face',(80,.19,.15),(0,y,.065),curb,'01 • Pavement')
 for x in range(-34,35,4):cube('Center stripe',(2.05,.1,.012),(x,-4.1,.002),material('Road marking','#efe4c3'),'01 • Pavement')
def atlas_pad(shop):
 root=AS/'sketchfab'/SHOP
 for ob in shop:
  for m in ob.data.materials:
   if m is None or not m.use_nodes:continue
   for n in m.node_tree.nodes:
    if n.type=='TEX_IMAGE' and n.image and 'storefront_1' in n.image.name:
     original=Path(bpy.path.abspath(n.image.filepath)).name
     if original.startswith('padded-'):continue
     f=root/('padded-'+original)
     if f.is_file():n.image=bpy.data.images.load(str(f),check_existing=True);n.extension='EXTEND'

def warm_glass(shop):
 for ob in shop:
  for mat in ob.data.materials:
   if mat is None or 'storefront_1_side' in mat.name:continue
   if not mat.use_nodes:continue
   n=mat.node_tree.nodes;l=mat.node_tree.links
   if n.get('Glass Emission Mask'):continue
   pr=next((x for x in n if x.type=='BSDF_PRINCIPLED'),None)
   if pr is None or not pr.inputs['Base Color'].is_linked:continue
   path=AS/'sketchfab'/SHOP/'window-emission-mask.png'
   if not path.exists():raise FileNotFoundError('Run make_window_mask.py.')
   t=n.new('ShaderNodeTexImage');t.name='Glass Emission Mask';t.image=bpy.data.images.load(str(path),check_existing=True);t.image.colorspace_settings.name='Non-Color'
   src=pr.inputs['Base Color'].links[0].from_socket;mix=n.new('ShaderNodeMixRGB');mix.inputs[2].default_value=lm('#ffd54e')
   mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.75;l.new(t.outputs[0],mul.inputs[0]);l.new(mul.outputs[0],mix.inputs[0]);l.new(src,mix.inputs[1]);l.new(mix.outputs[0],pr.inputs['Base Color']);pr.inputs['Emission Color'].default_value=lm('#ffd35b');l.new(mul.outputs[0],pr.inputs['Emission Strength'])
def clean_recess(shop):
 # Recolor narrow original mesh returns where the atlas edge produced a glaring white UV seam.
 stone=material('Neutral stone door return','#8f9599')
 for o in shop:
  if not any(m and m.name.startswith('storefront_1') and not 'side' in m.name for m in o.data.materials):continue
  o.data.materials.append(stone);idx=len(o.data.materials)-1
  for poly in o.data.polygons:
   c=poly.center
   if abs(poly.normal.x)>.72 and .065<abs(c.x)<.125 and c.y<-.31 and c.z<.38:poly.material_index=idx
def main_buildings():
 shops=gltf(SHOP,'02 • Tiệm Đồng Hồ')
 move_to(shops,(2.4,6.5,.14),6.2);atlas_pad(shops);warm_glass(shops);clean_recess(shops)
 twins=gltf(TWIN,'02 • Nhà phố góc')
 rotate(twins,-90);move_to(twins,(-8.4,7.5,.14),8.8)
 rows=gltf(ROW,'02 • Dãy phố xa')
 rotate(rows,-90);move_to(rows,(23,8.5,.14),8.1)
 # reuse modular shop as opposite block; original model CC BY, no repeated whole map.
 op=gltf(SHOP,'02 • Nhà đối diện');rotate(op,180);move_to(op,(-1.5,-14,.14),5.2);atlas_pad(op)
 op2=gltf(TWIN,'02 • Khu nhà bên kia đường');rotate(op2,90);move_to(op2,(12.8,-14,.14),7.9)
 return shops
def stage_props():
 objs=gltf(PROPS,'03 • Street Props')
 subsets={'bench':['Wood Bench_36','Bench Support_37'],'light':['Street Light_54'],'post':['Post Box_55'],'hydrant':['Fire Hydrant_52']}
 spots={'bench':(-2.9,2.25,.9),'light':(-3.95,.1,3.35),'post':(4.9,2.45,1.05),'hydrant':(2.65,-.95,.78)}
 keep=set()
 for key,ns in subsets.items():
  ss=[o for o in objs if any(n in o.name for n in ns)]
  if not ss:raise RuntimeError(key+' missing')
  x,y,h=spots[key];z=ground(x,y,z_start=2,collection_name='01 • Pavement')
  move_to(ss,(x,y,z),h);keep.update(ss)
 for o in objs:
  if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
 # Tree asset actual CC-BY on named nodes, add foliage depth at near corner and background.
 tree_scatter([(-5.2,2.7,.14),(6.8,2.75,.14),(-9.5,-9.5,.12),(9.5,-9.8,.12),(19.5,-9.4,.12),(27.5,2.65,.14)])
 # Original sign tells the visual idea, not copied reference or copyrighted newspaper.
 navy=material('Deep blue bus sign','#13507a',.43);ivory=material('Warm white lettering','#f7f0df');orange=material('Timetable amber','#ffb33b')
 steel=material('Bus stop steel','#26343c',.35)
 x,y=1.62,.18
 sign_before=set(bpy.data.objects)
 cyl('Bus stop post',.045,2.66,(x,y,1.47),steel)
 cube('Bus stop sign',(1.07,.10,.82),(x,y,1.82),navy)
 text('BẾN GIỜ',(x,y-.066,2.02),.185,ivory)
 text('TUYẾN 07',(x,y-.066,1.81),.131,orange)
 text('07:17',(x,y-.066,1.61),.205,ivory)
 bpy.context.view_layer.update();sign_matrix=Matrix.Translation(Vector((x,y,0)))@Matrix.Rotation(math.radians(-65),4,'Z')@Matrix.Translation(Vector((-x,-y,0)))
 for ob in [o for o in bpy.data.objects if o not in sign_before]:ob.matrix_world=sign_matrix@ob.matrix_world
 cube('Shop title border',(3.6,.10,.47),(2.4,3.27,2.92),navy)
 text('TIỆM ĐỒNG HỒ',(2.4,3.20,2.94),.245,ivory)
 # Original circular clock symbol on facade; lower foreground transit sign carries readable time.
 cx,cy,cz=2.4,3.35,3.53;cyl('Clock trim',.36,.10,(cx,cy,cz),steel,(math.pi/2,0,0));cyl('Clock face',.32,.11,(cx,cy-.03,cz),ivory,(math.pi/2,0,0))
 for i in range(12):
  a=math.radians(i*30);cube('Hour tick',(.028,.015,.055),(cx+.26*math.sin(a),cy-.095,cz+.26*math.cos(a)),steel).rotation_euler.y=a
 for i,ang in enumerate([102,218.5]):
  a=math.radians(ang);L=.24 if i==0 else .16
  ob=cube('Clock hand',(.032,.025,L),(cx+.5*L*math.sin(a),cy-.11,cz+.5*L*math.cos(a)),steel);ob.rotation_euler.y=a
def build_reference_world():
 setup_ground();main_buildings();stage_props()
 points={'hero':(-.58,.63),'friend':(3.7,2.10),'passerby':(7.0,-8.1),'street':(.35,-3.4),'stop':(1.88,.37)}
 marks={}
 for k,(x,y) in points.items():
  z=ground(x,y,z_start=2,collection_name='01 • Pavement')+.012
  marks[k]=(x,y,z);ob=bpy.data.objects.new('Anchor '+k,None);collection('Anchors').objects.link(ob);ob.location=marks[k]
 return marks

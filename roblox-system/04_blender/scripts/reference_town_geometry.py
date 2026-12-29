"""Original reference-town house/tree/ground modules. Imported physical objects retain exact source meshes."""
from __future__ import annotations
import bpy,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[3]
ART=ROOT/'roblox-system/reference_town/assets'
SRC=json.loads((ART/'source_manifest.json').read_text())['sources']
SOURCES={s['id']:s for s in SRC}
TEX=json.loads((ART/'texture_manifest.json').read_text())
PROJ_URL='https://github.com/decadentnz03-svg/ro/tree/roblox/reference-town-production/roblox-system/04_blender/scripts'
def srgb(hexcode):
 s=hexcode.strip('#');v=[int(s[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4 for q in v)+(1.0,)
def bounds(objs):
 pts=[o.matrix_world@Vector(v) for o in objs if o.type=='MESH' for v in o.bound_box]
 assert pts
 return [min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]
def color_mat(name,color,rough=.8,emit=0.0,metal=0.0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=srgb(color);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Specular IOR Level'].default_value=.26
 if emit:
  p.inputs['Emission Color'].default_value=srgb(color);p.inputs['Emission Strength'].default_value=emit
 m.diffuse_color=srgb(color);return m
def tex_mat(name,asset,repeat,kind,tint=None):
 m=color_mat(name,'#ACABA1',.84);n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 tr=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeMapping');mapping.inputs['Scale'].default_value=(repeat,repeat,repeat);l.new(tr.outputs['Object'],mapping.inputs['Vector'])
 def image(role):
  row=next(x for x in TEX if x['asset']==asset and x['role']==role);f=ART/'textures'/row['filename'];assert f.exists(),'Missing exact texture '+f.name
  node=n.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(f),check_existing=True);node.extension='REPEAT';l.new(mapping.outputs['Vector'],node.inputs['Vector']);return node
 diff=image('Diffuse')
 if kind=='grass':
  bw=n.new('ShaderNodeRGBToBW');l.new(diff.outputs['Color'],bw.inputs['Color']);r=n.new('ShaderNodeValToRGB')
  r.color_ramp.elements[0].position=.03;r.color_ramp.elements[0].color=srgb('#398429')
  r.color_ramp.elements[1].position=.47;r.color_ramp.elements[1].color=srgb('#94D66A')
  l.new(bw.outputs[0],r.inputs[0]);l.new(r.outputs['Color'],p.inputs['Base Color'])
 else:
  hsv=n.new('ShaderNodeHueSaturation');hsv.inputs['Saturation'].default_value=.87 if kind=='oak' else 1.06 if kind=='wood' else .25
  hsv.inputs['Value'].default_value=1.32 if kind=='oak' else 1.85 if kind=='wood' else 1.35
  l.new(diff.outputs['Color'],hsv.inputs['Color'])
  if tint:
   mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.28;mul.inputs[2].default_value=srgb(tint);l.new(hsv.outputs[0],mul.inputs[1]);l.new(mul.outputs[0],p.inputs['Base Color'])
  else:l.new(hsv.outputs[0],p.inputs['Base Color'])
 normal=image('nor_gl');normal.image.colorspace_settings.name='Non-Color';nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.38 if kind=='grass' else .13 if kind in ('oak','wood') else .22;l.new(normal.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],p.inputs['Normal'])
 p.inputs['Roughness'].default_value=.92 if kind in ('grass','road') else .66
 return m
class Builder:
 def __init__(self):
  self.declared=[];self.objects={};self.light_plan=[];self.import_model_ids=set();self.groups={}
  self.M={}
  for k,h,r in [('sage','#97AB91',.91),('trim','#A04C21',.81),('roof','#16C9E4',.72),('roof_edge','#087FAC',.85),('slate','#354962',.91),('slate_block','#151F32',.94),('frame','#513614',.82),('frame_edge','#344556',.9),('door','#A46B32',.83),('white','#F5F4EA',.91),('living','#B4D0DA',.92),('bed','#D0C9F3',.93),('bath','#D2E9E4',.88),('pave','#D1D1C8',.93),('curb','#B2BAC0',.94),('yellowline','#D9B243',.85),('glass_inside','#A0D1E5',.45),('brown','#AC632D',.83),('hill','#8EA6AF',.95),('hill_dark','#527389',.95),('snow','#DBE4E7',.97)]:
   self.M[k]=color_mat('H01_'+k,h,r)
  self.M['yellowglass']=color_mat('House_window_warm_emission','#FFF057',.42,1.8)
  self.M['grass']=tex_mat('Real_GRASS_leafy_grass_local_green','leafy_grass',.85,'grass')
  self.M['wood_living']=tex_mat('Real_Wood_Floor_warm','wood_floor',.62,'wood','#E3B87C')
  self.M['wood_bed']=tex_mat('Real_Oak_Planks_bed','oak_wood_planks',.66,'oak')
  self.M['asphalt']=tex_mat('Real_Asphalt_02','asphalt_02',.61,'road','#98A8BB')
  self.M['bath_floor']=color_mat('Bath_floor_clean','#D4D8D3',.82)
 def add_decl(self,o,cl,sem,item,purpose,**fields):
  if o.name in self.objects:raise RuntimeError('Duplicate object '+o.name)
  self.objects[o.name]=o;o['asset_key']=fields.pop('asset_key','authored:'+o.name)
  self.declared.append({'object':o.name,'class':cl,'semantic':sem,'physical_item':item,'purpose':purpose,**fields});return o
 def mesh(self,name,vs,fs,mats,mi=None,cl='structure',sem='wall_shell',item='H01 architecture',purpose='structural shell',collection=None,**prov):
  me=bpy.data.meshes.new(name+'.mesh');me.from_pydata(vs,[],fs);me.update()
  for m in mats:me.materials.append(self.M[m] if isinstance(m,str) else m)
  if mi is not None:
   for p,i in zip(me.polygons,mi):p.material_index=i;p.use_smooth=False
  o=bpy.data.objects.new(name,me);(collection or bpy.context.scene.collection).objects.link(o)
  return self.add_decl(o,cl,sem,item,purpose,**prov)
 def boxes(self,name,boxes,mats,cl='structure',sem='wall_shell',item='H01 architecture',purpose='structural shell',collection=None,**prov):
  vs=[];fs=[];mi=[]
  for lo,hi,colors in boxes:
   x,y,z=lo;X,Y,Z=hi;off=len(vs)
   if min(X-x,Y-y,Z-z)<=.0001:continue
   vs.extend([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)])
   fs.extend(tuple(off+i for i in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
   mi.extend([colors]*6 if isinstance(colors,int) else colors)
  if not fs:raise RuntimeError('Empty boxes '+name)
  return self.mesh(name,vs,fs,mats,mi,cl,sem,item,purpose,collection,**prov)
 def box(self,name,lo,hi,mat,cl='structure',sem='wall_shell',item='H01 architecture',purpose='structural shell',**prov):
  return self.boxes(name,[(lo,hi,0)],[mat],cl,sem,item,purpose,**prov)
 def prism(self,name,base,top,mats,cl='structure',sem='roof_shell',item='H01 architecture',purpose='architectural roof form'):
  n=len(base);vs=base+top;fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];mi=[1 if len(mats)>1 else 0,0]+[1 if len(mats)>1 else 0]*n
  return self.mesh(name,vs,fs,mats,mi,cl,sem,item,purpose)
 def point_light(self,name,pos,energy,color='#FFD681',radius=.22,kind='POINT',target=None,size=1.0,shadow=True):
  d=bpy.data.lights.new(name,kind);d.energy=energy;d.color=srgb(color)[:3];d.use_shadow=shadow
  if kind=='POINT':d.shadow_soft_size=radius
  if kind=='AREA':d.shape='DISK';d.size=size
  o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o);o.location=pos
  if target:o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
  return o
 def lit(self,obj,kind,why,lamp=None):
  d={'object':obj.name,'kind':kind,'active_ranges':[[1,12]],'why':why}
  if lamp:d['light_object']=lamp.name
  self.light_plan.append(d)
 def import_item(self,source_id,prefix,pos,scale=1.0,yaw=0.0,sem='furniture',purpose='',colors=None,top_z=None,light_spec=None):
  source=SOURCES[source_id];path=ROOT/source['model_file']
  assert path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==source['model_sha256']
  before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(path));new=[o for o in bpy.data.objects if o not in before]
  meshes=[o for o in new if o.type=='MESH'];assert meshes
  names={o:o.name for o in meshes};valid=set(source['blender_source_geometry'])
  # Blender suffixes may arise from repeat imports. Preserve pristine source object binding.
  for o in meshes:
   original=names[o]
   if original not in valid:
    original=original.rsplit('.',1)[0]
   assert original in valid,(source_id,names[o],valid)
   o.name=prefix+'__'+original
   self.add_decl(o,'small_prop',sem,prefix,purpose,source_id=source_id,source_object=original,asset_key=source_id+':'+original)
   if colors:
    for slot in o.material_slots:
     m=slot.material
     if not m:continue
     base=m.name.split('.')[0]
     if base not in colors:continue
     setting=colors[base];h,e=setting if isinstance(setting,tuple) else (setting,0)
     replacement=color_mat(prefix+'_'+base,h,.82 if e==0 else .45,e)
     # Material slot only; original vertex/loop/polygon topology unchanged.
     slot.material=replacement
  root=bpy.data.objects.new(prefix+'_mount',None);bpy.context.scene.collection.objects.link(root)
  for o in [q for q in new if q.parent is None]:
   mat=o.matrix_world.copy();o.parent=root;o.matrix_world=mat
  root.scale=scale if isinstance(scale,tuple) else (scale,)*3;root.rotation_euler.z=math.radians(yaw);bpy.context.view_layer.update()
  lo,hi=bounds(meshes);root.location+=Vector((pos[0]-(lo[0]+hi[0])/2,pos[1]-(lo[1]+hi[1])/2,(top_z-hi[2]) if top_z is not None else pos[2]-lo[2]))
  bpy.context.view_layer.update();lo,hi=bounds(meshes)
  if light_spec:
   # User-requested real emission + point light physically at the fixture shade.
   energy=light_spec.get('energy',25);f=light_spec.get('fraction',.8);center=((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]+(hi[2]-lo[2])*f)
   lamp=self.point_light(prefix+'_real_light',center,energy,light_spec.get('color','#FFE1A0'),radius=light_spec.get('radius',.22))
   for o in meshes:self.lit(o,'fixture_light','positive warm physical light belongs to actual imported fixture',lamp)
  self.import_model_ids.add(source_id);self.groups[prefix]={'objects':[o.name for o in meshes],'lo':lo,'hi':hi,'source_id':source_id,'target_center':list(pos),'scale':list(root.scale),'yaw':yaw}
  return root,meshes
 def wall(self,name,axis,c,u0,u1,z0,z1,holes,thick=.22,outer_side=0,inside_func=None,outer='sage'):
  us=sorted({u0,u1,*[v for a,b,d,e in holes for v in (a,b)],*([.65,.81] if axis=='y' and u0<.65<u1 else [])})
  zs=sorted({z0,z1,z0+.96,*[v for a,b,d,e in holes for v in (d,e)]})
  mats=[outer,'white','living','bed','bath'];bs=[]
  for a,b in zip(us,us[1:]):
   u=(a+b)/2
   if b<=u0 or a>=u1:continue
   for d,e in zip(zs,zs[1:]):
    if e<=z0 or d>=z1:continue
    z=(d+e)/2
    if any(A<u<B and D<z<E for A,B,D,E in holes):continue
    a1,b1=max(a,u0),min(b,u1);d1,e1=max(d,z0),min(e,z1)
    inside=1 if z<z0+.96 else mats.index(inside_func(u) if inside_func else 'living')
    idx=[inside]*6
    if outer_side:
     idx[(2 if outer_side<0 else 4) if axis=='y' else (5 if outer_side<0 else 3)]=0
    if axis=='y':lo=(a1,c-thick/2,d1);hi=(b1,c+thick/2,e1)
    else:lo=(c-thick/2,a1,d1);hi=(c+thick/2,b1,e1)
    bs.append((lo,hi,idx))
  return self.boxes(name,bs,mats,'structure','wall_shell','H01 architecture','complete wall enclosure around actual door and glazing openings')
 def window(self,name,axis,c,u,z,w,h,side,interior_mat='glass_inside'):
  t=.22;ru=.085;m=.061
  # frame sits proud at exterior, genuine depth through wall; glazing recessed inside profile.
  U=u-w/2;V=u+w/2;Z=z;H=z+h;thick=.15
  def b(a,b,d,e,dep,dep2,col=0):
   lo=(a,dep,d) if axis=='y' else (dep,a,d);hi=(b,dep2,e) if axis=='y' else (dep2,b,e);return (lo,hi,col)
  face=c+side*.125;dep=min(face-.055,face+.055);dep2=max(face-.055,face+.055)
  frame=[b(U-.06,U+ru,Z-.045,H+.045,dep,dep2),b(V-ru,V+.06,Z-.045,H+.045,dep,dep2),b(U+ru,V-ru,Z-.045,Z+ru,dep,dep2),b(U+ru,V-ru,H-ru,H+.045,dep,dep2),b(u-m/2,u+m/2,Z+ru,H-ru,dep,dep2),b(U+ru,V-ru,(Z+H)/2-m/2,(Z+H)/2+m/2,dep,dep2)]
  fo=self.boxes(name+'_frame',frame,['frame'],'structure','opening_frame','H01 architecture','recessed four-light sash with physical mullions')
  # dark slate perimeter band outside frame; not a 2D sticker.
  band=.034;dp=min(face-.035,face+.035);dq=max(face-.035,face+.035)
  self.boxes(name+'_slate_trim',[b(U-.12,U-.06,Z-.10,H+.10,dp,dq),b(V+.06,V+.12,Z-.10,H+.10,dp,dq),b(U-.06,V+.06,Z-.10,Z-.045,dp,dq),b(U-.06,V+.06,H+.045,H+.10,dp,dq)],['frame_edge'],'structure','opening_frame','H01 architecture','structural exterior sash border')
  # Actual glass in wall opening, one material on outer face and pearl-blue inside face.
  outer_face=(2 if side<0 else 4) if axis=='y' else (5 if side<0 else 3)
  idx=[1]*6;idx[outer_face]=0
  glass=self.boxes(name+'_glazing',[b(U+ru,V-ru,Z+ru,H-ru,c-.022,c+.022,idx)],['yellowglass',interior_mat],'structure','glazing_surface','H01 architecture','physical glazing plane seated in opened wall; exterior warm luminous panes')
  self.lit(glass,'window_glow','reference-style visible yellow exterior panes with real connected emission')
  # actual warm light source behind pane plus an exterior-facing subtle warm spill.
  pos=(u,c+side*.145,z+h*.42) if axis=='y' else (c+side*.145,u,z+h*.42)
  target=(u,c+side*2,z+.3) if axis=='y' else (c+side*2,u,z+.3)
  light=self.point_light(name+'_warm_spill',pos,20,'#FFD16B',kind='AREA',target=target,size=.72)
  return fo,glass,light
 def doorway(self,name,axis,c,u,width,z,h,front_side=-1,open_deg=82,mat='door'):
  U=u-width/2;V=u+width/2;t=.20;r=.075
  def b(a,b,d,e,dep,dep2):return ((a,dep,d),(b,dep2,e),0) if axis=='y' else ((dep,a,d),(dep2,b,e),0)
  self.boxes(name+'_jamb',[b(U-r,U+.016,z,z+h+r,c-.15,c+.15),b(V-.016,V+r,z,z+h+r,c-.15,c+.15),b(U+.016,V-.016,z+h-.02,z+h+r,c-.15,c+.15)],['trim' if name.endswith('entry') else 'white'],'structure','opening_frame','H01 architecture','physical passage jamb and header')
  # Panel pivots about the left hinge, swings into the room; opening remains physically clear.
  length=width-.08;thick=.045;hinge=U+.045
  angle=math.radians(open_deg*(1 if front_side<0 else -1))
  def xy(X,Y):
   return (hinge+X*math.cos(angle)-Y*math.sin(angle),c+X*math.sin(angle)+Y*math.cos(angle)) if axis=='y' else (c+X*math.sin(angle)+Y*math.cos(angle),hinge+X*math.cos(angle)-Y*math.sin(angle))
  vs=[(*xy(X,Y),Z) for Z in (z+.018,z+h-.045) for X,Y in [(0,-thick/2),(length,-thick/2),(length,thick/2),(0,thick/2)]]
  self.mesh(name+'_open_panel',vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[mat],[0]*6,'structure','opening_frame','H01 architecture','hinged architectural access panel held open for physical walkthrough')
 def house(self,prefix='H01',furnished=True):
  p=prefix;X=3.4;Y=4.7;floor=.34;top=3.0
  self.box(p+'_foundation',(-X,-Y,0),(X,Y,.30),'slate','structure','foundation','H01 architecture','raised actual house base')
  # Dark recessed masonry accents particular to the source stylized base, not repeated full-wall noise.
  bs=[]
  for side in (-1,1):
   for i,x in enumerate([-2.95,-2.15,-1.28,-.45,.57,1.48,2.40,2.97]):
    zz=.09 if (i+side)%2 else .19
    yy=side*(Y+.007)
    bs.append(((x-.145,yy-.013,zz-.045),(x+.145,yy+.013,zz+.045),0))
   for i,y in enumerate([-3.9,-2.9,-1.7,-.4,.85,2.1,3.45,4.1]):
    zz=.095 if i%2 else .19;xx=side*(X+.008)
    bs.append(((xx-.013,y-.14,zz-.045),(xx+.013,y+.14,zz+.045),0))
  self.boxes(p+'_foundation_insets',bs,['slate_block'],'structure','foundation','H01 architecture','small contrasting structural masonry insets')
  # Floors: actual upper surface continuous; hall path from entry to rear room thresholds.
  self.box(p+'_hall_floor',(-1.52,-4.48,.30),(2.42,1.10,floor),'wood_living','structure','floor_slab','H01 architecture','open common floor route to bedroom and bathroom thresholds')
  self.box(p+'_living_floor',(-3.18,-4.48,.30),(-1.52,.85,floor),'wood_living','structure','floor_slab','H01 architecture','living room actual floor slab')
  self.box(p+'_kitchen_floor',(2.42,-4.48,.30),(3.18,.85,floor),'wood_living','structure','floor_slab','H01 architecture','kitchen actual floor slab')
  self.box(p+'_bedroom_floor',(-3.18,1.10,.30),(.65,4.48,floor),'wood_bed','structure','floor_slab','H01 architecture','bedroom actual oak floor')
  self.box(p+'_bath_floor',(.81,1.10,.30),(3.18,4.48,floor),'bath_floor','structure','floor_slab','H01 architecture','bathroom actual floor')
  self.box(p+'_bed_threshold_left',(-3.18,.85,.30),(-1.52,1.10,floor),'wood_bed','structure','floor_slab','H01 architecture','continuous threshold surface')
  self.box(p+'_bath_threshold_right',(2.42,.85,.30),(3.18,1.10,floor),'bath_floor','structure','floor_slab','H01 architecture','continuous threshold surface')
  # Header/door/window real openings. Front gable house independent original plan.
  front=[(-.15-.54,-.15+.54,floor,floor+2.15),(-2.02-.59,-2.02+.59,floor+.93,floor+2.08),(2.00-.59,2.00+.59,floor+.93,floor+2.08)]
  back=[(-1.9-.59,-1.9+.59,floor+.93,floor+2.08),(2.0-.4,2.0+.4,floor+1.30,floor+2.10)]
  west=[(-2.1-.59,-2.1+.59,floor+.93,floor+2.08),(2.6-.59,2.6+.59,floor+.93,floor+2.08)]
  east=[(-1.0-.59,-1.0+.59,floor+.93,floor+2.08),(2.75-.40,2.75+.40,floor+1.3,floor+2.10)]
  self.wall(p+'_front_wall','y',-Y,-X,X,floor,top,front,outer_side=-1,inside_func=lambda u:'living')
  self.wall(p+'_back_wall','y',Y,-X,X,floor,top,back,outer_side=1,inside_func=lambda u:'bed' if u<.73 else 'bath')
  self.wall(p+'_west_wall','x',-X,-Y+.11,Y-.11,floor,top,west,outer_side=-1,inside_func=lambda u:'living' if u<.93 else 'bed')
  self.wall(p+'_east_wall','x',X,-Y+.11,Y-.11,floor,top,east,outer_side=1,inside_func=lambda u:'living' if u<.93 else 'bath')
  self.doorway(p+'_entry','y',-Y,-.15,1.08,floor,2.15,-1,84)
  for name,ax,c,u,z,w,h,sgn in [('front_left','y',-Y,-2.02,floor+.93,1.18,1.15,-1),('front_right','y',-Y,2.,floor+.93,1.18,1.15,-1),('rear_bed','y',Y,-1.9,floor+.93,1.18,1.15,1),('rear_bath','y',Y,2.,floor+1.30,.8,.80,1),('west_living','x',-X,-2.1,floor+.93,1.18,1.15,-1),('west_bed','x',-X,2.6,floor+.93,1.18,1.15,-1),('east_kitchen','x',X,-1.,floor+.93,1.18,1.15,1),('east_bath','x',X,2.75,floor+1.3,.8,.80,1)]:
   self.window(p+'_'+name,ax,c,u,z,w,h,sgn)
  # Actual two rear rooms, divider passage openings.
  innerholes=[(-.9-.50,-.9+.50,floor,floor+2.12),(1.95-.48,1.95+.48,floor,floor+2.12)]
  self.wall(p+'_room_divider','y',.93,-3.18,3.18,floor,2.86,innerholes,thick=.16,inside_func=lambda u:'living')
  # Thin real painted back face panels on rear side of divider, avoid openings.
  us=[-3.18,-1.40,-.40,.65,.81,1.47,2.43,3.18]
  for i,(a,b) in enumerate(zip(us,us[1:])):
   u=(a+b)/2;mt='bed' if u<.73 else 'bath'
   if any(A<u<B for A,B,D,E in innerholes):continue
   self.box(f'{p}_rear_partition_finish_{i}',(a,1.011,floor+.96),(b,1.024,2.85),mt,purpose='interior upper painted partition finish')
  self.wall(p+'_bath_partition','x',.73,1.01,4.59,floor,2.86,[],thick=.16,inside_func=lambda u:'bath')
  self.doorway(p+'_bed_access','y',.93,-.9,1.0,floor,2.12,-1,88,'white')
  self.doorway(p+'_bath_access','y',.93,1.95,.96,floor,2.12,-1,84,'white')
  self.box(p+'_ceiling',(-3.18,-4.48,2.91),(3.18,4.48,3.04),'white','structure','roof_shell','H01 architecture','physical ceiling covers all rooms')
  # Corner posts, eaves trim, base trim are real wood geometry.
  bs=[]
  for x in (-X,X):
   for y in (-Y,Y):
    bs.append(((x-.11,y-.11,.26),(x+.11,y+.11,top+.10),0))
  self.boxes(p+'_timber_posts',bs,['trim'],'structure','structural_column','H01 architecture','corner timber trim and load-bearing silhouette')
  bs=[((-X-.05,-Y-.145,.30),(X+.05,-Y-.105,.42),0),((-X-.05,Y+.105,.30),(X+.05,Y+.145,.42),0),((-X-.145,-Y,.30),(-X-.105,Y,.42),0),((X+.105,-Y,.30),(X+.145,Y,.42),0)]
  self.boxes(p+'_timber_base',bs,['trim'],'structure','opening_frame','H01 architecture','clean timber base trim')
  # Gable triangle façade front/back; cyan roof slopes along X, ridge parallel depth Y.
  ridge=5.02;overX=3.75;overY=5.05
  for side in (-1,1):
   y=side*Y;y2=y-side*.22
   tri=[(-X,y,top),(X,y,top),(0,y,ridge-.12)];tri2=[(-X,y2,top),(X,y2,top),(0,y2,ridge-.12)]
   self.prism(p+('_gable_front' if side<0 else '_gable_back'),tri,tri2,['sage','sage'],sem='wall_shell',purpose='original gable triangular structural wall')
  for side in (-1,1):
   def roofZ(x):return ridge-(ridge-top)*abs(x)/overX
   # Continuous weather-tight layer, then full thickness colored roof panels, both physical.
   a=0;b=side*overX;low=[(a,-overY,roofZ(a)-.135),(b,-overY,roofZ(b)-.135),(b,overY,roofZ(b)-.135),(a,overY,roofZ(a)-.135)]
   up=[(v[0],v[1],v[2]+.105) for v in low]
   if side<0:low=list(reversed(low));up=list(reversed(up))
   self.prism(f'{p}_roof_under_{side}',low,up,['roof_edge','roof_edge'])
   count=9;dy=2*overY/count
   for j in range(count):
    y0=-overY+j*dy+.018;y1=-overY+(j+1)*dy-.018
    e=b-(.022 if j%3==1 else 0)*side
    low=[(a,y0,roofZ(a)-.018),(e,y0,roofZ(e)-.018),(e,y1,roofZ(e)-.018),(a,y1,roofZ(a)-.018)]
    up=[(v[0],v[1],v[2]+.112) for v in low]
    if side<0:low=list(reversed(low));up=list(reversed(up))
    self.prism(f'{p}_roof_panel_{side}_{j:02}',low,up,['roof','roof_edge'])
  self.box(p+'_ridge_cap',(-.10,-overY-.03,ridge+.035),(.10,overY+.03,ridge+.15),'roof_edge','structure','roof_shell','H01 architecture','physical narrow ridge cap')
  # Porch and steps physically align with front door.
  self.box(p+'_porch_landing',(-1.02,-5.38,0),(.72,-4.70,floor),'pave','structure','stair_structure','H01 architecture','raised entrance landing')
  self.box(p+'_porch_step',(-1.02,-5.73,0),(.72,-5.38,.17),'pave','structure','stair_structure','H01 architecture','lower physical approach step')
  if furnished:
   # Scale imported game assets to human dimensions while leaving source mesh topology unchanged.
   self.import_item('q_couch_medium1',p+'_living_sofa',(-2.62,-2.00,floor),.49,90,'sofa','seating in common room',{'Couch_Blue':'#E0A2AE','Black':'#6A4C42'})
   self.import_item('q_carpet_1',p+'_living_rug',(-.87,-1.80,floor+.005),.91,0,'decoration','rug under common living seating',{'DarkRed':'#368FB5','LightOrange':'#A8DEE5'})
   self.import_item('q_table',p+'_living_table',(-.68,-1.95,floor+.026),.56,0,'table','wood coffee table in open common room',{'DarkWood':'#A36A34','Wood':'#C38A4D'})
   self.import_item('q_houseplant_1',p+'_living_plant',(2.85,-3.88,floor),.80,0,'plant_pot','one planted pot in the corner',{'Black':'#EBEEE3','Brown':'#5E3F21','Plant_Green':'#4AA55A'})
   self.import_item('q_bed_single',p+'_bed',(-2.10,3.12,floor),.52,180,'furniture','bed in separate sleeping room',{'Red':'#91B7C4','DarkRed':'#668F9F','Wood':'#9D6D3D','White':'#F9F4E9','Grey':'#E4DECD'})
   self.import_item('q_carpet_round',p+'_bedroom_rug',(-.70,2.55,floor+.005),.76,0,'decoration','round bedroom rug',{'DarkRed':'#419FC0','LightOrange':'#ECEDE7'})
   self.import_item('q_nightstand',p+'_bedside',(-1.32,4.02,floor),1.00,0,'cabinet','bedside storage')
   # Place actual desk light on the actual source nightstand upper surface.
   bedside=self.groups[p+'_bedside'];self.import_item('q_light_desk',p+'_bedside_light',(-1.32,4.02,bedside['hi'][2]),.90,0,'lamp_fixture','actual licensed bedside light',{'White':('#FFF0BD',.65)},light_spec={'energy':18,'fraction':.78,'color':'#FFE1A0'})
   self.import_item('q_drawer_1',p+'_bedroom_drawer',(.12,3.95,floor),.51,0,'cabinet','bedroom storage',{'Wood':'#E7E7DF','Wood_Dark':'#C0B8A7','Wood_Light':'#F2F1E9'})
   self.import_item('q_kitchen_sink',p+'_kitchen_sink',(2.88,-2.25,floor),.52,90,'appliance','kitchen sink for functional kitchen',{'Kitchen':'#E8EEE5','KitchenTop':'#AAAFA8'})
   self.import_item('q_kitchen_oven',p+'_kitchen_oven',(2.88,-1.25,floor),.54,90,'appliance','kitchen cooking fixture',{'Kitchen':'#D7DBD5','KitchenTop':'#A4A69F'})
   self.import_item('q_kitchen_fridge',p+'_kitchen_fridge',(2.78,-.22,floor),.56,90,'appliance','refrigerator along kitchen wall',{'White':'#F6F5EF','Black':'#343D40'})
   self.import_item('q_bathroom_sink',p+'_bath_sink',(2.84,2.02,floor),.56,90,'appliance','bathroom basin',{'White':'#F5F7F2'})
   self.import_item('q_bathroom_toilet',p+'_bath_toilet',(2.58,3.91,floor),.49,180,'appliance','bathroom toilet',{'White':'#F4F1E9'})
   for room,xy,energy in [('living',(-.9,-1.9),55),('bed',(-1.3,2.6),42),('bath',(2.0,2.8),32)]:
    self.import_item('q_light_ceilingsingle',p+'_'+room+'_ceiling_light',(xy[0],xy[1],0),.75,0,'lamp_fixture','actual licensed ceiling lighting fixture',{'Light':('#FFF2B8',1.4)},top_z=2.91,light_spec={'energy':energy,'fraction':.19,'color':'#FFE8BB','radius':.45})
  # Supplemental actual soft daylight into the rooms through actual physical openings.
  for name,pos,target,energy,size in [('living_day',(-2.08,-4.40,1.78),(-1.1,-1.65,1.4),105,1.15),('bed_day',(-1.9,4.40,1.78),(-1.6,2.5,1.5),75,1.08),('kitchen_day',(3.24,-1.0,1.78),(1.65,-1.3,1.4),60,.9),('bath_day',(2.,4.42,1.9),(2,2.5,1.4),36,.65)]:
   self.point_light(p+'_'+name,pos,energy,'#E9F4FF',kind='AREA',target=target,size=size)
  return self
 def tree(self,name,x,y,z,height,typ='broad',seed=1,collection=None,shade=0):
  # Independent faceted branch geometry. Reference measurements: Tree1=4.099m/195v; Tree4=6.850m/374v.
  rng=random.Random(seed);vs=[];fs=[];mi=[]
  def beam(a,b,r0,r1,n=7):
   a=Vector(a);b=Vector(b);u=(b-a).normalized();p=u.cross(Vector((0,1,0)))
   if p.length<.05:p=u.cross(Vector((1,0,0)))
   p.normalize();q=u.cross(p).normalized();k=len(vs)
   for center,r in ((a,r0),(b,r1)):
    for i in range(n):
     v=center+(p*math.cos(2*math.pi*i/n)+q*math.sin(2*math.pi*i/n))*r
     vs.append(tuple(v))
   fs.append(tuple(k+i for i in reversed(range(n))));mi.append(0);fs.append(tuple(k+n+i for i in range(n)));mi.append(0)
   for i in range(n):fs.append((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i));mi.append(0)
  H=height
  if typ=='broad':
   beam((x,y,z),(x+.07*H,y+.015*H,z+.55*H),.055*H,.029*H)
   branches=[(-.25,.04,.71),(.23,-.10,.75),(.09,.21,.74),(-.04,-.18,.82)]
   for bx,by,bz in branches:beam((x+.035*H,y,z+.32*H),(x+bx*H,y+by*H,z+bz*H),.034*H,.016*H,6)
  else:beam((x,y,z),(x+.025*H,y,z+.98*H),.045*H,.014*H)
  insp='q_tree1' if typ=='broad' else 'q_tree4';iname='Tree1' if typ=='broad' else 'Tree4'
  trunk=self.mesh(name+'_trunk',vs,fs,['brown'],mi,'authored_tree','tree_trunk',name,'original varied tapering trunk and branch connections',collection,inspiration_source_id=insp,inspiration_object=iname,modeling_decision='Measured source height/branch shape; authored independent taper with irregular Y connections, no mesh duplication')
  vs=[];fs=[];mi=[]
  leafmats=[color_mat(name+'_leaf_'+str(i),h,.95) for i,h in enumerate((['#57AE36','#75CE3D','#328635','#8BD94A'] if shade==0 else ['#268557','#3AAB65','#1F6948','#67C77C']))]
  def lobe(cx,cy,cz,rx,ry,h,n=7,tiers=False):
   start=len(vs);phi=rng.uniform(0,math.pi)
   # No spherical primitives; elongated asymmetric polygon rings with uneven facets.
   if tiers:levels=[(-.30,1.0),(.04,.78),(.68,.18)]
   else:levels=[(-.40,.58),(-.05,1.0),(.48,.58)]
   for k,(v,r) in enumerate(levels):
    ang=phi+.21*k
    for i in range(n):
     a=ang+2*math.pi*i/n;noise=rng.uniform(.79,1.17)
     vs.append((cx+math.cos(a)*rx*r*noise+(.08*rx*k),cy+math.sin(a)*ry*r*noise,cz+h*(v+rng.uniform(-.07,.07))))
   vs.append((cx+.19*rx,cy-.11*ry,cz+h*(.82 if tiers else .70)))
   fs.append(tuple(start+i for i in reversed(range(n))));mi.append(2)
   for ring in (0,1):
    for i in range(n):
     a=start+ring*n+i;b=start+ring*n+(i+1)%n;c=b+n;d=a+n
     fs.extend([(a,b,c),(a,c,d)]);mi.extend([rng.choice((0,0,1,2,3)),rng.choice((0,1,1,2,3))])
   for i in range(n):fs.append((start+2*n+i,start+2*n+(i+1)%n,start+3*n));mi.append(1 if i%3 else 3)
  if typ=='broad':
   for bx,by,bz,rx,ry,hh in [(0,.02,.80,.29,.21,.30),(-.21,.04,.69,.19,.16,.25),(.23,-.10,.74,.20,.17,.25),(.08,.22,.73,.18,.17,.26),(-.04,-.18,.75,.20,.17,.29)]:
    lobe(x+bx*H,y+by*H,z+bz*H,rx*H,ry*H,hh*H,7)
  else:
   for k in range(5):
    frac=.30+.13*k;r=H*(.26-.039*k)
    lobe(x+.015*H*k,y+.009*H*k,z+frac*H,r,r*.89,H*.22,8,True)
  canopy=self.mesh(name+'_canopy',vs,fs,leafmats,mi,'authored_tree','tree_canopy',name,'original non-spherical angular canopy in layered foliage silhouette',collection,inspiration_source_id=insp,inspiration_object=iname,modeling_decision='Source tree geometry and reference proportions inform independent irregular planar rings/tier overlaps with varied silhouette; no copied mesh, no sphere')
  return trunk,canopy
 def ground(self,x,y):
  d=max(abs(x),abs(y));a=max(0,min(1,(d-17)/19));return a*(.42*math.sin(.20*x+.15*y)+.51*math.sin(.13*y-.09*x)+.22*math.cos(.35*x))
 def terrain(self):
  # Actual textured near ground, natural height variation begins outside home footprint.
  N=44;size=114;vs=[];fs=[]
  for j in range(N+1):
   y=-size/2+j*size/N
   for i in range(N+1):
    x=-size/2+i*size/N;vs.append((x,y,self.ground(x,y)-.012))
  for j in range(N):
   for i in range(N):
    q=j*(N+1)+i;fs.append((q,q+1,q+N+2,q+N+1))
  land=self.mesh('H01_terrain',vs,fs,['grass'],[0]*len(fs),'terrain','terrain_surface','residential land','continuous textured terrain supporting lawn and road')
  self.box('H01_road',(-38,-17.3,0),(38,-11.0,.048),'asphalt','path','road_surface','approach street','connected two-lane residential roadway')
  self.box('H01_sidewalk',(-38,-10.95,.01),(38,-9.38,.12),'pave','path','sidewalk_surface','approach street','continuous walkable concrete sidewalk')
  self.box('H01_road_curb',(-38,-11.05,.015),(38,-10.94,.14),'curb','path','curb','approach street','physical curb separation')
  dashes=[((i,-14.21,.048),(i+1.9,-14.09,.055),0) for i in range(-36,38,5)]
  self.boxes('H01_road_lane_marks',dashes,['yellowline'],'path','road_marking','approach street','authored painted road center marking')
  self.box('H01_entry_walk',(-.85,-9.5,.02),(.55,-5.70,.13),'pave','path','path_surface','house entry route','actual sidewalk-to-entry walkway')
  # Connected path approach (walk slab to first step) includes actual walkway vertices.
  self.box('H01_entry_path_link',(-.85,-9.5,.00),(.55,-5.38,.025),'pave','path','path_surface','house entry route','continuous lower entry path substrate')
  # Side/back low path, actual walking surfaces, not a network built from fake road ribbons.
  self.box('H01_side_walk',(3.75,-5.80,.015),(4.68,4.95,.075),'pave','path','path_surface','house side access','residential side footway')
  return land
 def ridge(self,name,center,theta,seed):
  rng=random.Random(seed);vs=[];fs=[];mi=[];n=15
  # Multi-ridge landform with real slope and ridge line, not cones or backdrop wall.
  for j,(dep,amp) in enumerate([(-16,.10),(-4,.67),(5,1.0),(16,.54),(27,.10)]):
   for i in range(n):
    a=-40+80*i/(n-1);base=7+4.2*math.sin(.36*i+seed)+2.7*math.sin(.87*i+.3*seed)+rng.uniform(-1.3,1.3)
    z=max(.3,base*amp+amp*8.0);q=Vector((a,dep,z));ang=math.radians(theta);vs.append((center[0]+math.cos(ang)*q.x-math.sin(ang)*q.y,center[1]+math.sin(ang)*q.x+math.cos(ang)*q.y,q.z))
  for j in range(4):
   for i in range(n-1):
    q=j*n+i
    for tri in [(q,q+1,q+n+1),(q,q+n+1,q+n)]:
     fs.append(tri);h=sum(vs[k][2] for k in tri)/3;mi.append(2 if h>12.6 else 0 if h>8 else 1)
  return self.mesh(name,vs,fs,['hill','hill_dark','snow'],mi,'terrain','hill','distant landform','original faceted landscape ridge with varied slope and snow-cap palette')
 def forest(self,terrain,seed=774):
  rng=random.Random(seed)
  # Foreground originals add human-scale context without blocking house.
  trees=[]
  for name,x,y,h,shade in [('H01_lime_A',-6.5,-.9,4.7,0),('H01_teal_B',6.6,5.1,5.2,1),('H01_lime_C',-7.3,6.0,4.35,0),('H01_teal_D',8.3,-6.4,4.6,1)]:
   trees.append(self.tree(name,x,y,self.ground(x,y),h,'broad',rng.randrange(10000),shade=shade))
  # Author-source guidance GN instancing on real terrain geometry. Source tree variants have
  # named audited canopy/trunk meshes and are not connected round-sphere components.
  group=bpy.data.node_groups.new('H01_AuthorGeometryNodeForest','GeometryNodeTree')
  group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
  group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  nodes=group.nodes;links=group.links;ni=nodes.new('NodeGroupInput');no=nodes.new('NodeGroupOutput');join=nodes.new('GeometryNodeJoinGeometry');links.new(ni.outputs['Geometry'],join.inputs['Geometry'])
  for idx,typ in enumerate(('broad','pine','pine')):
   col=bpy.data.collections.new('Native_original_tree_variant_'+str(idx))
   proto=self.tree('H01_GN_'+typ+'_'+str(idx),0,0,0,4.2 if typ=='broad' else 7.4+idx*1.2,typ,seed+idx,collection=col,shade=idx%2)
   # Points live in the same world, never show as geometry; connected to source terrain's modifier.
   pts=[]
   for n in range(36 if typ=='broad' else 75):
    for attempt in range(60):
     x=rng.uniform(-52,52);y=rng.uniform(-52,52)
     if max(abs(x),abs(y))<15 or -19.0<y<-9.0 or (abs(x)<8 and abs(y)<22):continue
     # Denser woodland north/back and off-street edges; preserve approach view.
     if y<0 and rng.random()<.65:continue
     pts.append((x,y,self.ground(x,y)-.01));break
   pm=bpy.data.meshes.new('Forest_points_'+str(idx));pm.from_pydata(pts,[],[]);pm.update()
   po=bpy.data.objects.new('Forest_points_source_'+str(idx),pm);bpy.context.scene.collection.objects.link(po);po.hide_render=True;po.hide_viewport=False
   pi=nodes.new('GeometryNodeObjectInfo');pi.inputs['Object'].default_value=po;pi.inputs['As Instance'].default_value=False
   ci=nodes.new('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=col
   ci.inputs['Separate Children'].default_value=False;ci.inputs['Reset Children'].default_value=False
   ins=nodes.new('GeometryNodeInstanceOnPoints');links.new(pi.outputs['Geometry'],ins.inputs['Points']);links.new(ci.outputs['Instances'],ins.inputs['Instance'])
   rn=nodes.new('FunctionNodeRandomValue');rn.data_type='FLOAT';next(q for q in rn.inputs if q.name=='Min' and q.enabled).default_value=.78;next(q for q in rn.inputs if q.name=='Max' and q.enabled).default_value=1.22;rn.inputs['Seed'].default_value=seed+idx;links.new(rn.outputs['Value'],ins.inputs['Scale'])
   links.new(ins.outputs['Instances'],join.inputs['Geometry'])
  links.new(join.outputs['Geometry'],no.inputs['Geometry']);mod=terrain.modifiers.new('Authored original tree instancing','NODES');mod.node_group=group
  return trees

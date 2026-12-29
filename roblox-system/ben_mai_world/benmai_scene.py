"""Bến Mai: new persistent, procedural geography + licensed authored asset models.
Uses shared common.gltf/bbox/move_to/ground/camera and reference_world.pbr.
No characters, no source-video pixels/audio. All coordinates metres.
"""
import bpy,math,random,json,sys,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path[:0]=[str(ROOT/'04_blender/scripts'),str(ROOT/'06_qa/cinematic')]
from common import collection,relocate,gltf,bbox,move_to,material,camera,ground,cube,lm
from reference_world import pbr,PathFont
from animation import camera_path
R=random.Random(8312)
AS=ROOT/'04_blender/assets'
U={'bridge':'58691a67ba774f2bbccff7ce8f85d1d8','house':'76b36c015ac3400d8539fc6f7f22d1bd','city':'d5cbc471d20c4c9da31c3df656648916','pine':'7a67d4d78f76412faf3ecc2d99b3c85d','forest':'f05281817911405fb6dd269505f4c547','canopy':'0adf522a14634f4fab0252233ab5f48a'}
META={};LAY={};GEOM={};TEMPL={};VAR={};SURF='Ground · Bến Mai'
ZONES={};PATHS={};WATER=.30;DECK=5.70;HERO=1.85;PID='ben-mai-valley';TOKEN='BM01_revision_B_single_scene_seed8312'
def covname(o):return o.name
def rec(key):
 if key in META:return META[key]
 uid=U.get(key,key);p=AS/('sketchfab' if key in U else 'polyhaven')/uid/'source.json'
 if p.is_file():META[key]=json.loads(p.read_text())
 else:
  META[key]={'name':'Original geometry','author':'Bến Mai world','license':'original','url':'https://github.com/decadentnz03-svg/ro/tree/roblox/ben-mai-world-proof/roblox-system/ben_mai_world'}
 return META[key]
def register(o,role,key):
 m=rec(key);o['world_role']=role;o['asset_key']=key
 LAY[o.name]={'object':o.name,'asset_key':key,'role':role,'source_url':m['url'],'license':m['license'],'author':', '.join(m['author']) if isinstance(m['author'],list) else m['author']};GEOM[o.name]=o
 return o
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def river(y):return 6.4*math.sin(y/47)+4.5*math.sin(y/25)
def half(y):return 14.6+1.4*math.sin(y/52)+.7*math.sin(y/19)
def ridge(x,y,cx,cy,wx,wy,h):
 return h*math.exp(-((x-cx)/wx)**2-((y-cy)/wy)**2)
def elev(x,y):
 d=abs(x-river(y));bank=half(y)
 # Rolling, continuous terrain: no decorative isolated cone mountains. Hills fade into broad slopes.
 base=5.70+.42*math.sin(x*.08)+.34*math.sin(y*.067)+.20*math.sin(x*.19+y*.12)
 flat=1-smooth((max(abs(x)-65,abs(y)-30))/32)
 base=base*(1-flat)+DECK*flat
 hills=(ridge(x,y,-136,85,56,79,39)+ridge(x,y,150,99,76,67,52)+ridge(x,y,120,-112,64,54,41)+ridge(x,y,-147,-120,66,78,54)
   +ridge(x,y,-275,190,112,130,105)+ridge(x,y,-60,355,145,110,140)+ridge(x,y,180,320,160,115,104)+ridge(x,y,368,20,124,178,140)
   +ridge(x,y,203,-300,118,135,105)+ridge(x,y,-245,-310,160,150,124)+ridge(x,y,-460,-20,157,168,151)+ridge(x,y,90,490,220,140,102))
 # Keep settlement flat enough for a walkable connected deck. River remains cut through mountains.
 hillweight=smooth((max(abs(x)-65,abs(y)-25))/55)*smooth((d-bank-6)/18)
 land=base+hills*hillweight
 if d<bank-1.2:return -2.35+.21*math.sin(y*.17+x*.3)+.10*d
 if d<bank+6.7:return -.6+(land+.6)*smooth((d-bank+1.2)/7.9)
 return land
def mesh(n,verts,faces,mats,role,key,coll=SURF,uvscale=4):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update()
 for m in mats:me.materials.append(m)
 if uvscale:
  uv=me.uv_layers.new(name='Metres')
  for l in me.loops:
   v=me.vertices[l.vertex_index].co;uv.data[l.index].uv=(v.x/uvscale,v.y/uvscale)
 o=bpy.data.objects.new(n,me);collection(coll).objects.link(o)
 return register(o,role,key)
def tint(m,name,mult,normal=None):
 nmat=m.copy();nmat.name=name
 if not nmat.use_nodes:nmat.diffuse_color=tuple(nmat.diffuse_color[i]*mult[i] for i in range(3))+(nmat.diffuse_color[3],);return nmat
 n=nmat.node_tree.nodes;l=nmat.node_tree.links;p=next((x for x in n if x.type=='BSDF_PRINCIPLED'),None)
 if not p:return nmat
 b=p.inputs['Base Color']
 if b.is_linked:
  src=b.links[0].from_socket;mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*mult,1);l.new(src,mix.inputs[1]);l.new(mix.outputs[0],b)
 else:b.default_value=tuple(min(1,b.default_value[i]*mult[i]) for i in range(3))+(b.default_value[3],)
 p.inputs['Emission Strength'].default_value=0
 if normal is not None:
  for v in n:
   if v.type=='NORMAL_MAP':v.inputs['Strength'].default_value=normal
 return nmat
def getmat(key,label,mult,normal=.19):
 m=pbr(key,label,tint=(*mult,1))
 for n in m.node_tree.nodes:
  if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=normal
 return m
def ground_mesh():
 # One continuous material, NOT per-face brown/green tiles. Real CC0 texture detail recolored to a lush game palette.
 g=getmat('leafy_grass','Continuous grass • real texture, coherent green',(.85,1.08,.8),.15)
 n=g.node_tree.nodes;l=g.node_tree.links;pr=n.get('Principled BSDF')
 tex=next(x for x in n if x.type=='TEX_IMAGE' and x.image and x.image.name.startswith('diff'))
 gray=n.new('ShaderNodeRGBToBW');l.new(tex.outputs['Color'],gray.inputs[0])
 greens=n.new('ShaderNodeValToRGB');greens.color_ramp.elements[0].position=.08;greens.color_ramp.elements[0].color=lm('#398144');greens.color_ramp.elements[1].position=.57;greens.color_ramp.elements[1].color=lm('#8abe51');l.new(gray.outputs[0],greens.inputs[0])
 coord=n.new('ShaderNodeTexCoord');broad=n.new('ShaderNodeTexNoise');broad.inputs['Scale'].default_value=.037;broad.inputs['Detail'].default_value=2;l.new(coord.outputs['Object'],broad.inputs['Vector'])
 var=n.new('ShaderNodeValToRGB');var.color_ramp.elements[0].color=(.70,.81,.65,1);var.color_ramp.elements[1].color=(1.12,1.10,1.08,1);l.new(broad.outputs['Fac'],var.inputs[0])
 mod=n.new('ShaderNodeMixRGB');mod.blend_type='MULTIPLY';mod.inputs[0].default_value=.46;l.new(greens.outputs[0],mod.inputs[1]);l.new(var.outputs[0],mod.inputs[2])
 rock=n.new('ShaderNodeTexImage');rock.image=bpy.data.images.load(str(AS/'polyhaven'/'rock_face'/'diff.jpg'),check_existing=True);l.new(coord.outputs['UV'],rock.inputs['Vector'])
 rg=n.new('ShaderNodeRGBToBW');l.new(rock.outputs['Color'],rg.inputs[0]);rr=n.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].color=lm('#68726c');rr.color_ramp.elements[1].color=lm('#b4b8a6');l.new(rg.outputs[0],rr.inputs[0])
 attr=n.new('ShaderNodeVertexColor');attr.layer_name='Smooth Shore + Rock';mix=n.new('ShaderNodeMixRGB');l.new(attr.outputs['Color'],mix.inputs[0]);l.new(mod.outputs[0],mix.inputs[1]);l.new(rr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],pr.inputs['Base Color'])
 def patch(name,coords,far):
  vs=[(x,y,elev(x,y)) for y in coords for x in coords];nn=len(coords);faces=[]
  for j in range(nn-1):
   y=(coords[j]+coords[j+1])*.5
   for i in range(nn-1):
    x=(coords[i]+coords[i+1])*.5
    if far and -120<x<120 and -120<y<120:continue
    a=j*nn+i;faces.append((a,a+1,a+1+nn,a+nn))
  o=mesh(name,vs,faces,[g],'horizon' if far else 'terrain','leafy_grass',uvscale=4.5)
  ca=o.data.color_attributes.new(name='Smooth Shore + Rock',type='FLOAT_COLOR',domain='POINT')
  for i,(x,y,z) in enumerate(vs):
   d=abs(x-river(y))-half(y);slope=.5*math.hypot(elev(x+1,y)-elev(x-1,y),elev(x,y+1)-elev(x,y-1))
   # Soft vertex transition along wet banks and only occasional steep exposed strata high on hills.
   v=max(.79*smooth((3.7-d)/4.5),.30*smooth((slope-.58)/.75)*smooth((z-48)/45))
   ca.data[i].color=(v,v,v,1)
  for f in o.data.polygons:f.use_smooth=True
  return o
 patch('Valley terrain · one continuous heightfield',list(range(-120,121,2)),False)
 coords=sorted(set(list(range(-720,721,8))+[-120,120]));patch('Surrounding mountain terrain · far horizon',coords,True)
 # Water strip cut by matching river centerline instead of flat plane under whole town.
 ys=list(range(-720,721,3));vs=[]
 for y in ys:vs.extend([(river(y)-half(y)+.35,y,WATER),(river(y)+half(y)-.35,y,WATER)])
 fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(ys)-1)]
 m=material('River blue-green · moving ripple','#428eaa',.30);n=m.node_tree.nodes;l=m.node_tree.links;pr=n.get('Principled BSDF');pr.inputs['Metallic'].default_value=.06
 c=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeMapping');l.new(c.outputs['UV'],mapping.inputs['Vector']);mapping.inputs['Scale'].default_value=(1.05,.8,1)
 for f,v in [(1,0),(360,.16)]:mapping.inputs['Location'].default_value=(0,v,0);mapping.inputs['Location'].keyframe_insert('default_value',frame=f)
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=4.2;noise.inputs['Detail'].default_value=2.2;noise.inputs['Roughness'].default_value=.55;l.new(mapping.outputs[0],noise.inputs['Vector'])
 cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.20;cr.color_ramp.elements[0].color=lm('#397d93');cr.color_ramp.elements[1].position=.83;cr.color_ramp.elements[1].color=lm('#61aabb');l.new(noise.outputs['Fac'],cr.inputs[0]);l.new(cr.outputs[0],pr.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.035;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],pr.inputs['Normal'])
 mesh('Connected meandering river',vs,fs,[m],'water','original-water','River',uvscale=4)
def densify(points,step=1):
 out=[]
 for a,b in zip(points,points[1:]):
  dx,dy=b[0]-a[0],b[1]-a[1];k=max(1,math.ceil(math.hypot(dx,dy)/step))
  out.extend([(a[0]+dx*j/k,a[1]+dy*j/k) for j in range(k)])
 out.append(points[-1]);return out
def ribbon(name,points,width,mat,key,level=None,role='path',offset=.07):
 pts=densify(points);vs=[]
 for i,(x,y) in enumerate(pts):
  a=Vector(pts[max(0,i-1)]);b=Vector(pts[min(len(pts)-1,i+1)]);d=(b-a).normalized();n=Vector((-d.y,d.x))
  for sign in (-1,1):
   xx=x+sign*n.x*width/2;yy=y+sign*n.y*width/2
   z=level(x,y) if level else elev(xx,yy)
   # No floating pavement. Local ramps/level pads are explicit geometry on terrain.
   vs.append((xx,yy,z+offset))
 fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pts)-1)]
 o=mesh(name,vs,fs,[mat],role,key,uvscale=3.3);PATHS[name]=(points,width)
 return o
def prop_cube(name,size,loc,mat,role='foreground',key='original-prop'):
 o=cube(name,size,loc,mat,'Street furniture');return register(o,role,key)
def load_bridge():
 objs=gltf(U['bridge'],'Bridge asset · xplanepilot');lo,hi=bbox(objs);h=(hi.z-lo.z)*44/(hi.x-lo.x);move_to(objs,(0,0,DECK-10.29),h)
 assert len(objs)==1
 o=objs[0];o.name='Stone bridge · actual CC BY 3 arches'
 for i,m in enumerate(o.data.materials):
  if m:o.data.materials[i]=tint(m,'Bridge stone natural',(.88,.95,1.03),.24)
 register(o,'bridge','bridge')
 bpy.context.view_layer.update()
 return o
def join_template(objs,name,height=1):
 # Only within actual authored model groups; join retains UV, source slot/material.
 move_to(objs,(0,0,0),height)
 bpy.ops.object.select_all(action='DESELECT')
 for x in objs:x.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 if len(objs)>1:bpy.ops.object.join()
 o=bpy.context.object
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 o.data.name=name;o.data.use_fake_user=True;TEMPL[name]=o.data
 bpy.data.objects.remove(o,do_unlink=True)
 return TEMPL[name]
def models():
 # Source clusters: midcity asset was laid out as kit on a grid; each building separated.
 allb=gltf(U['city'],'Source Midcity')
 groups={}
 for o in allb:
  stem=o.name.split(' • ')[-1].split('.')[0];groups.setdefault(stem,[]).append(o)
 for k,objs in groups.items():join_template(objs,'city'+k)
 allh=gltf(U['house'],'Source house');join_template(allh,'house')
 allp=gltf(U['pine'],'Source pine');join_template(allp,'pine')
 allf=gltf(U['forest'],'Source forest')
 groups={}
 for o in allf:
  n=o.name.split(' • ')[-1]
  if n.startswith('grass'):k='grass'
  elif n.startswith('tree large'):k='broadleaf'
  elif n.startswith('tree small'):k='smalltree'
  elif n.startswith('Cylinder.001_3'):k='tree2'
  elif n.startswith('Cylinder.003_4'):k='tree3'
  elif n.startswith('Cylinder.002_5'):k='pine2'
  elif n.startswith('Cylinder_2'):k='tree1'
  elif n.startswith('Plane.016_6'):k='shrub'
  else:raise RuntimeError(n)
  groups.setdefault(k,[]).append(o)
 for k,objs in groups.items():join_template(objs,k)
 co=gltf(U['canopy'],'Source dense canopy');base=join_template(co,'canopy_source')
 for k,ratio in [('canopy_hi',.32),('canopy_mid',.075),('canopy_far',.025)]:
  obj=bpy.data.objects.new(k,base.copy());collection('LOD scratch').objects.link(obj);bpy.context.view_layer.objects.active=obj;obj.select_set(True)
  mod=obj.modifiers.new('Derived licensed geometry LOD','DECIMATE');mod.ratio=ratio
  bpy.ops.object.modifier_apply(modifier=mod.name);obj.data.name=k;obj.data.use_fake_user=True;TEMPL[k]=obj.data;bpy.data.objects.remove(obj,do_unlink=True)
def instance(template,loc,height,yaw,role,key,variant=0,fac=(1,1,1),name=None):
 k=(template,variant,fac)
 if k not in VAR:
  me=TEMPL[template].copy();me.name=template+' material variant '+str(variant)
  for i,m in enumerate(me.materials):
   if m:
    actual_fac=fac
    if key=='house':
     if 'Window' in m.name:actual_fac=(1,1,1)
     elif 'Roof' in m.name:actual_fac=(fac[0]*.88,fac[1]*.84,fac[2]*.83)
    me.materials[i]=tint(m,m.name+' local '+str(variant),actual_fac)
    if key=='canopy':
     for n in me.materials[i].node_tree.nodes if me.materials[i].use_nodes else []:
      if n.type=='BSDF_PRINCIPLED':n.inputs['Roughness'].default_value=.87;n.inputs['Specular IOR Level'].default_value=.22
  VAR[k]=me
 o=bpy.data.objects.new(name or (template+' · '+str(len(LAY))),VAR[k]);collection('Geography · '+role).objects.link(o);o.location=loc;o.scale=(height,)*3;o.rotation_euler.z=math.radians(yaw);register(o,role,key);LAY[o.name]['material_variant']='palette-'+str(variant)+'-'+str(tuple(round(x,3) for x in fac));return o
def place_buildings():
 palettes=[(1.22,.79,.66),(.90,1.07,1.20),(1.03,1.15,.88),(1.19,.93,.75),(1.07,1.06,.95),(.95,.99,1.08)]
 foundation=material('Terrace foundations masonry','#9da9a0',.80)
 def plot(o):
  bpy.context.view_layer.update();lo,hi=bbox([o]);xs=[lo.x+.12,(lo.x+hi.x)/2,hi.x-.12];ys=[lo.y+.12,(lo.y+hi.y)/2,hi.y-.12]
  levels=[elev(x,y) for x in xs for y in ys];bottom=min(levels)-.16;top=max(levels)+.04
  o.location.z+=top-lo.z
  # Plinth/retaining foundation fits footprint. No buildings sitting in river or unsupported downhill corner.
  if top-bottom>.22:
   base=prop_cube('Foundation '+o.name,((hi.x-lo.x)*.98,(hi.y-lo.y)*.98,top-bottom),((lo.x+hi.x)/2,(lo.y+hi.y)/2,(top+bottom)/2),foundation,'building')
  bpy.context.view_layer.update()
 # Narrow terrace-oriented commercial frontage, varied parcels/split alleys. Correct overlaps/road intrusion from A.
 rows=[('cityObject_4',-54.0,12.3,5.5,0),('cityObject_8',-35.0,14.7,5.8,0),('cityObject_23',-23.5,19.1,5.5,0),
       ('cityObject_27',-38.0,-16.7,5.0,180),('cityObject_34',-55.0,-14.7,5.3,180),('cityObject_38',-72.0,15.7,5.3,-6),
       ('cityObject_30',-78.8,-21.2,6.8,168),('cityObject_41',-28.8,-19.4,4.6,180),('cityObject_12',-67.5,36.4,5.2,12),
       ('cityObject_44',-42.0,38.4,4.7,8),('cityObject_48',-78.1,-45.9,6.4,-20)]
 for i,(k,x,y,h,yaw) in enumerate(rows):
  o=instance(k,(x,y,elev(x,y)),h,yaw,'building','city',i%6,palettes[i%6],name='Nhà phố • '+str(i+1).zfill(2));plot(o)
 # Houses cluster against lower, walkable ridge slopes, not random on steep isolated hills.
 for i,(x,y,r) in enumerate([(41,12,160),(54,16,173),(67,25,144),(82,35,112),(42,-14,15),(57,-17,-3),(78,-20,20),(82,6,-2),(91,31,40),(62,42,-28),(37,48,37),(77,52,-35)]):
  o=instance('house',(x,y,elev(x,y)),4.0+(i%3)*.23,r,'building','house',i%6,palettes[(i+2)%6],name='Nhà đồi • '+str(i+1).zfill(2));plot(o)
def plant(template,x,y,h,yaw,variant=0):
 facs=[(.91,1.11,.79),(.78,1.02,.80),(1.08,1.12,.77)]
 return instance(template,(x,y,elev(x,y)-.13),h,yaw,'vegetation','canopy' if template.startswith('canopy_') else ('pine' if template=='pine' else 'forest'),variant%3,facs[variant%3])
def plant_world():
 # Deliberately placed broadleaf trees near camera; clusters, gaps framing views.
 close=[(-47,7.3,7.2),(-30,8.1,6.3),(-26,-8.2,6.1),(-60,-7.6,7.7),(-18,20.5,6.8),(-28,23.2,6.4),(-31,39,7.5),
        (25,10.5,6.4),(25,-11.5,7.0),(39,24,7.6),(55,32,7.0),(64,33,8.0),(62,-31,7.6),(43,-27,8.3),(42,-45,9.4)]
 for i,(x,y,h) in enumerate(close):plant('canopy_hi' if i%4!=0 else 'pine',x,y,h,R.uniform(0,360),i)
 # Place full mid/far canopy bands, not a background screen or perfectly aligned row.
 for i in range(530):
  if i<230:x,y=R.uniform(-210,210),R.uniform(-190,210)
  else:
   angle=R.uniform(0,math.tau);radius=R.uniform(180,530);x,y=math.cos(angle)*radius,math.sin(angle)*radius
  d=abs(x-river(y))
  if d<half(y)+5 or (abs(y)<43 and -100<x<102):continue
  # Clear main trail and hill residential core.
  if x>15 and x<105 and -65<y<65:continue
  if abs(y)<7 and abs(x)<120:continue
  if R.random()>.76+.19*math.sin(x*.045+y*.035):continue
  h=R.uniform(6.0,12.4) if i<230 else R.uniform(9,15.5)
  template=R.choices(['canopy_mid' if i<230 else 'canopy_far','pine','pine2'],[8,1,1])[0]
  plant(template,x,y,h,R.uniform(0,360),i)
 # Mid-depth forest approach around the trail.
 for i in range(58):
  x=R.uniform(25,125);y=R.uniform(-118,-36)
  # Reserve winding walking trail / clear verge.
  if math.hypot(x-58,y+43)<8 or x>42 and x<60 and y>-75:continue
  plant(R.choice(['canopy_mid','canopy_mid','canopy_mid','pine']),x,y,R.uniform(6.2,11.3),R.uniform(0,360),i)
 # Bands of actual broadleaf canopies staggered in dense natural clumps along near slopes.
 # Clear settlement, river ribbon and the trail corridor; open a few views through close trees.
 for cx,cy,wx,wy in [(-124,83,45,42),(128,93,42,40),(110,-104,40,38),(-128,-99,38,36),(-50,95,22,36),(58,85,22,33)]:
  for ix in range(-int(wx),int(wx),9):
   for iy in range(-int(wy),int(wy),10):
    if (ix/wx)**2+(iy/wy)**2>1 or R.random()<.22:continue
    x=cx+ix+R.uniform(-3,3);y=cy+iy+R.uniform(-3,3)
    if abs(x-river(y))<half(y)+7:continue
    plant('canopy_far' if math.hypot(x,y)>115 else 'canopy_mid',x,y,R.uniform(7,13),R.uniform(0,360),ix+iy)
 for i,(x,y,h) in enumerate([(49,-43,7.8),(63,-42,7.6),(46,-52,9.3),(62,-57,8.8),(40,-65,10.2),(65,-69,9.7),(-49,7.6,6.6),(-62,8.5,7.5),(-16,26,6.8),(37,9.8,6.6),(51,29,6.0)]):
  plant('canopy_hi',x,y,h,R.uniform(0,360),i)
 # Very low shrubs and grass in clumps away from paths.
 for i in range(110):
  x,y=R.choice([(-18.5,21),(24,-14),(58,27),(53,-43),(-32,8)])
  x+=R.uniform(-5,5);y+=R.uniform(-5,5)
  if abs(y)<6 or abs(x-river(y))<half(y)+1.8:continue
  plant('shrub' if i%7==0 else 'grass',x,y,R.uniform(.45,.88) if i%7==0 else R.uniform(.15,.32),R.uniform(0,360),i)
def make_paths():
 road=getmat('asphalt_02','Asphalt actual',(.74,.83,.83),.14)
 pave=getmat('concrete_pavement_02','Paving actual',(.98,.98,.94),.13)
 trail=getmat('grass_path_2','Trail texture actual',(.95,.97,.82),.24)
 rect=lambda x,y:DECK-.02 if abs(x)<65 and abs(y)<7 else elev(x,y)
 ribbon('West approach road',[(-110,-7),(-80,-3),(-60,0),(-39,0),(-21.0,0)],7.2,road,'asphalt_02',rect,offset=.03)
 ribbon('East approach road',[(21.0,0),(37,0),(55,4),(72,13),(86,18),(97,13),(98,0),(84,-8),(65,-9),(45,-4),(37,0)],7.2,road,'asphalt_02',lambda x,y:DECK-.02 if x<54 else elev(x,y),offset=.03)
 for s in (-1,1):
  ribbon('West sidewalk '+str(s),[(-95,-2+s*4.55),(-70,-1+s*4.6),(-39,s*4.6),(-21.12,s*3.8)],1.8,pave,'concrete_pavement_02',lambda x,y:elev(x,y),offset=.09)
  ribbon('East sidewalk '+str(s),[(21.1,s*3.8),(38,s*4.6),(55,4+s*4.6),(72,13+s*4.6),(86,18+s*4.6),(96,13+s*4.6)],1.65,pave,'concrete_pavement_02',offset=.09)
 # Named trail physically connects bridge gate to riverside, then curves alongside river.
 qx=river(20)-half(20)-2.9
 ribbon('Quay Walk',[(-21,0),(-23,7),(-19,14),(qx,20),(river(36)-half(36)-3,36)],2.6,pave,'concrete_pavement_02',offset=.09)
 ribbon('Hill Park Path',[(21,0),(37,0),(48,12),(58,27),(68,43)],2.6,trail,'grass_path_2',offset=.09)
 ribbon('Forest Trail',[(21,0),(34,-14),(42,-24),(55,-40),(52,-63),(49,-78),(60,-100)],2.9,trail,'grass_path_2',offset=.09)
 # A small side lane, and a second riverfront walk on the opposite bank: real map design precedent.
 ribbon('Commercial side lane',[(-46.0,0),(-46.0,-9),(-45.2,-22),(-40.0,-32)],3.0,road,'asphalt_02',offset=.06)
 ribbon('Commercial upper walkway',[(-44,3.6),(-44,9),(-44,24),(-40,31)],1.7,pave,'concrete_pavement_02',offset=.07)
 ribbon('East Riverside Footpath',[(21,0),(river(-10)+half(-10)+4.2,-10),(river(-22)+half(-22)+4.5,-22),(28,-31),(40,-35),(55,-40)],2.2,pave,'concrete_pavement_02',offset=.10)
 # Paved embankment overlook / pocket with modest retaining structure, follows bank.
 qz=elev(qx,20)+.12
 ribbon('Quay overlook terrace',[(qx-1.2,18.4),(qx-1.0,20.5),(qx-.8,23.4)],3.3,pave,'concrete_pavement_02',level=lambda x,y:qz,offset=.015)
 terrace_bottom=min(elev(qx+.65,18.4),elev(qx+.85,23.4))-.20
 retaining=material('Quay retaining stone','#9ca59d',.81)
 if qz>terrace_bottom+.10:
  prop_cube('Quay terrace retaining',(1.4,5.2,qz-terrace_bottom),(qx+.1,20.9,(qz+terrace_bottom)/2),retaining,'foreground')
 # Stone steps down from terrace to a landing near the water; physically supported steps, no lone floating planes.
 base_x=qx-.0;lo_x=river(20)-half(20)+.35;steps=13;stepw=(lo_x-base_x)/steps
 for j in range(steps):
  xx=base_x+(j+.5)*stepw;top=qz-(qz-.62)*(j+1)/steps;low=min(top-.13,elev(xx,20)-.14)
  prop_cube('Quay stone step '+str(j),(stepw+.025,2.0,top-low),(xx,20,(top+low)/2),retaining,'path')
 prop_cube('Small landing by water',(2.0,3.1,.22),(lo_x+.4,20,.49),retaining,'path')
 # Quay marker posts and shop front planters; geometry is original, textures licensed.
 stone=material('Curb stone warm grey','#b9b9a9',.78);steel=material('River dark steel','#394d4c',.67);wood=material('Board warm muted wood','#745342',.78);trim=material('Marking ivory','#eee5ce',.76)
 for x in range(-95,-22,5):
  z=DECK+.018;prop_cube('Road center stripe '+str(x),(2.0,.11,.018),(x,0,z),trim,'prop')
 for x in range(27,64,5):
  y=max(0,(x-37)*.21);z=elev(x,y)+.06;prop_cube('Road center east '+str(x),(1.85,.1,.014),(x,y,z),trim,'prop')
 for i,(x,y) in enumerate([(-44,7.3),(-34,7.75),(-50,-6.9),(-28,-6.7),(33,8.1),(44,9.9),(58,31),(-20,18)]):
  z=elev(x,y)
  prop_cube('Low masonry planter '+str(i),(1.4,.85,.38),(x,y,z+.19),stone,'foreground')
  prop_cube('Planter soil '+str(i),(1.19,.63,.035),(x,y,z+.386),wood,'foreground')
  # Rough wood/metal bench shape authored in this world. Not claimed external model.
  if i%2==0:
   prop_cube('Bench seat '+str(i),(1.3,.38,.085),(x+1.2,y,z+.48),wood,'foreground')
   for a in (-.48,.48):prop_cube('Bench support '+str(i)+str(a),(.075,.30,.42),(x+1.2+a,y,z+.24),steel,'foreground')
 for i,y in enumerate(range(8,46,5)):
  x=river(y)-half(y)-1.8
  z=elev(x,y);prop_cube('Quay bollard '+str(i),(.16,.16,.77),(x,y,z+.385),steel,'foreground')
 # Vietnamese flat sign readable at realistic height, not extruded.
 def sign(n,txt,x,y,z,yaw):
  col=material(n+' background','#2c615e',.77);iv=material(n+' lettering','#f4eacb',.8)
  sign=prop_cube(n,(3.15,.095,.56),(x,y,z),col,'landmark');sign.rotation_euler.z=math.radians(yaw)
  f=bpy.data.curves.new(n+' flat','FONT');f.body=txt;f.align_x='CENTER';f.align_y='CENTER';f.size=.27;f.extrude=0;f.bevel_depth=0;f.font=PathFont()
  o=bpy.data.objects.new(n+' letters',f);collection('Street furniture').objects.link(o);o.location=Vector((x,y,z))+Matrix.Rotation(math.radians(yaw),3,'Z')@Vector((0,-.052,0));o.rotation_euler=(Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.pi/2,3,'X')).to_euler();o.data.materials.append(iv)
 sign('Shop sign · flat','CHỢ BẾN MAI',-36.5,6.0,DECK+2.75,0)
 sign('Quay sign · flat','BẾN MAI',-18.5,11.4,elev(-18.5,11.4)+1.65,-45)
 # sign supports for actual street fixtures
 for x,y in [(-38.0,6.1),(-35.0,6.1),(-19.5,11.5),(-17.4,10.5)]:
  z=elev(x,y);prop_cube('Sign support '+str(x),(.09,.09,2.75 if x<-30 else 1.8),(x,y,z+(1.375 if x<-30 else .9)),steel,'prop')
 ZONES.update(market=(-39,0,DECK+.03),bridge_gate=(-21,0,DECK),quay=(qx,20,elev(qx,20)+.09),east_bank=(21,0,DECK),hill_park=(58,27,elev(58,27)+.09),forest_edge=(55,-40,elev(55,-40)+.09))
def lights():
 s=bpy.context.scene;s.world=bpy.data.worlds.new('Bến Mai bright sky actual HDRI');s.world.use_nodes=True
 n=s.world.node_tree.nodes;l=s.world.node_tree.links;bg=n.get('Background');bg.inputs['Strength'].default_value=.88
 d=AS/'polyhaven'/'kloofendal_48d_partly_cloudy_puresky';im=next(iter(d.glob('*.hdr')),None) or next(iter(d.glob('*.exr')))
 tex=n.new('ShaderNodeTexEnvironment');tex.image=bpy.data.images.load(str(im));l.new(tex.outputs['Color'],bg.inputs['Color'])
 sun=bpy.data.lights.new('Midday sun','SUN');sun.energy=3.3;sun.angle=math.radians(2.5);o=bpy.data.objects.new('Midday sun',sun);s.collection.objects.link(o);o.rotation_euler=(math.radians(26),math.radians(-33),math.radians(-115))
 s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.look='None';s.view_settings.exposure=.15
 s.render.engine='BLENDER_EEVEE_NEXT';s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=25;s.render.fps=24;s.eevee.taa_render_samples=8;s.eevee.use_raytracing=False;s.render.use_motion_blur=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
def build():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 lights();ground_mesh();load_bridge();make_paths();models();place_buildings();plant_world()
 for k,pos in ZONES.items():
  ob=bpy.data.objects.new('Zone '+k,None);collection('Zones persistent').objects.link(ob);ob.location=pos
 bpy.context.view_layer.update()
 return bpy.context.scene

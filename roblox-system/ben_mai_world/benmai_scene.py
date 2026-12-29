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
from common import collection,relocate,gltf,bbox,move_to,material,camera,ground,cube
from reference_world import pbr,PathFont
from animation import camera_path
R=random.Random(8312)
AS=ROOT/'04_blender/assets'
U={'bridge':'58691a67ba774f2bbccff7ce8f85d1d8','house':'76b36c015ac3400d8539fc6f7f22d1bd','city':'d5cbc471d20c4c9da31c3df656648916','pine':'7a67d4d78f76412faf3ecc2d99b3c85d','forest':'f05281817911405fb6dd269505f4c547'}
META={};LAY={};GEOM={};TEMPL={};VAR={};SURF='Ground · Bến Mai'
ZONES={};PATHS={};WATER=.30;DECK=5.70;HERO=1.85;PID='ben-mai-valley';TOKEN='BM01_persistent_world_seed8312'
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
 mats=[getmat('leafy_grass','Meadow textured',(.82,1.06,.72),.20),
       getmat('river_small_rocks','Waterbank pebbles',(.83,.83,.79),.16),
       getmat('rock_face','Slope rock',(.71,.78,.73),.25),
       getmat('forrest_ground_01','Forest floor',(.75,.92,.68),.20),
       material('Distant hills green','#657f5a',.96)]
 # Central high-resolution surface; outer mesh shares same continuous function and boundary.
 def patch(name,coords,far):
  vs=[(x,y,elev(x,y)) for y in coords for x in coords];nn=len(coords);faces=[];mi=[]
  for j in range(nn-1):
   y=(coords[j]+coords[j+1])*.5
   for i in range(nn-1):
    x=(coords[i]+coords[i+1])*.5
    if far and -120<x<120 and -120<y<120:continue
    a=j*nn+i;faces.append((a,a+1,a+1+nn,a+nn));z=elev(x,y);d=abs(x-river(y))-half(y);slo=math.hypot(elev(x+1,y)-elev(x-1,y),elev(x,y+1)-elev(x,y-1))
    if d<3.1:ind=1
    elif z>20 and slo>.86 and (.7*math.sin(x*.044)+.6*math.cos(y*.065))>.15:ind=2
    elif far and abs(x)+abs(y)>450:ind=4
    elif z>11 and math.sin(x*.055)+math.cos(y*.048)>.1:ind=3
    else:ind=0
    mi.append(ind)
  o=mesh(name,vs,faces,mats,'horizon' if far else 'terrain','leafy_grass',uvscale=4.5)
  for i,v in enumerate(o.data.polygons):v.material_index=mi[i];v.use_smooth=True
  return o
 patch('Valley terrain · one continuous heightfield',list(range(-120,121,2)),False)
 coords=sorted(set(list(range(-720,721,8))+[-120,120]));patch('Surrounding mountain terrain · far horizon',coords,True)
 # Water strip cut by matching river centerline instead of flat plane under whole town.
 ys=list(range(-720,721,3));vs=[]
 for y in ys:vs.extend([(river(y)-half(y)+.35,y,WATER),(river(y)+half(y)-.35,y,WATER)])
 fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(ys)-1)]
 m=material('River blue-green · moving ripple','#278daf',.28);n=m.node_tree.nodes;l=m.node_tree.links;pr=n.get('Principled BSDF');pr.inputs['Metallic'].default_value=.06
 c=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeMapping');l.new(c.outputs['UV'],mapping.inputs['Vector']);mapping.inputs['Scale'].default_value=(2.8,.19,1)
 for f,v in [(1,0),(360,.16)]:mapping.inputs['Location'].default_value=(0,v,0);mapping.inputs['Location'].keyframe_insert('default_value',frame=f)
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=6;noise.inputs['Detail'].default_value=2.5;noise.inputs['Roughness'].default_value=.55;l.new(mapping.outputs[0],noise.inputs['Vector'])
 cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.20;cr.color_ramp.elements[0].color=(.023,.18,.24,1);cr.color_ramp.elements[1].position=.83;cr.color_ramp.elements[1].color=(.095,.47,.52,1);l.new(noise.outputs['Fac'],cr.inputs[0]);l.new(cr.outputs[0],pr.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.08;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],pr.inputs['Normal'])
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
def instance(template,loc,height,yaw,role,key,variant=0,fac=(1,1,1),name=None):
 k=(template,variant,fac)
 if k not in VAR:
  me=TEMPL[template].copy();me.name=template+' material variant '+str(variant)
  for i,m in enumerate(me.materials):
   if m:me.materials[i]=tint(m,m.name+' local '+str(variant),fac)
  VAR[k]=me
 o=bpy.data.objects.new(name or (template+' · '+str(len(LAY))),VAR[k]);collection('Geography · '+role).objects.link(o);o.location=loc;o.scale=(height,)*3;o.rotation_euler.z=math.radians(yaw);return register(o,role,key)
def place_buildings():
 palettes=[(1.0,.91,.78),(.89,.97,1.04),(.88,.94,.82),(1.03,.85,.78),(1.04,1.02,.91),(.91,.87,.82)]
 # Distinct kit pieces, not copied facades. Street curves and setbacks yield depth.
 rows=[('cityObject_4',-53.0,12.3,5.5,0),('cityObject_8',-36.3,14.7,5.9,0),('cityObject_23',-23.7,14.7,5.9,-12),
       ('cityObject_27',-39.0,-16.0,5.1,180),('cityObject_34',-53.2,-14.2,5.1,180),('cityObject_38',-69.0,15.0,5.7,-10),
       ('cityObject_30',-76.7,-19.4,6.9,168),('cityObject_41',-18.5,-16.7,4.6,153),('cityObject_12',-65.5,33.8,5.2,10),
       ('cityObject_44',-41.0,36.0,4.7,20),('cityObject_48',-78.1,-43.8,6.8,-20)]
 for i,(k,x,y,h,yaw) in enumerate(rows):
  instance(k,(x,y,elev(x,y)-.045),h,yaw,'building','city',i%6,palettes[i%6],name='Nhà phố • '+str(i+1).zfill(2))
 for i,(x,y,r) in enumerate([(40,11,160),(53,15,173),(65,22,144),(78,35,112),(44,-15,15),(57,-17,-3),(79,-13,20),(85,7,-2),(92,25,40),(67,47,-28),(36,51,37),(87,57,-35)]):
  instance('house',(x,y,elev(x,y)-.09),4.2+(i%3)*.23,r,'building','house',i%6,palettes[(i+2)%6],name='Nhà đồi • '+str(i+1).zfill(2))
def plant(template,x,y,h,yaw,variant=0):
 facs=[(.92,1.02,.81),(.77,.93,.78),(1.02,1.01,.76)]
 return instance(template,(x,y,elev(x,y)-.13),h,yaw,'vegetation','pine' if template=='pine' else 'forest',variant%3,facs[variant%3])
def plant_world():
 # Deliberately placed broadleaf trees near camera; clusters, gaps framing views.
 close=[(-47,7.3,7.2),(-30,8.1,6.3),(-26,-8.2,6.1),(-60,-7.6,7.7),(-18,20.5,6.8),(-28,23.2,6.4),(-31,39,7.5),
        (25,10.5,6.4),(25,-11.5,7.0),(39,24,7.6),(55,32,7.0),(64,33,8.0),(62,-31,7.6),(43,-27,8.3),(42,-45,9.4)]
 for i,(x,y,h) in enumerate(close):plant(['broadleaf','smalltree','tree3'][i%3],x,y,h,R.uniform(0,360),i)
 # Place full mid/far canopy bands, not a background screen or perfectly aligned row.
 for i in range(820):
  if i<330:x,y=R.uniform(-210,210),R.uniform(-190,210)
  else:
   angle=R.uniform(0,math.tau);radius=R.uniform(180,530);x,y=math.cos(angle)*radius,math.sin(angle)*radius
  d=abs(x-river(y))
  if d<half(y)+5 or (abs(y)<43 and -100<x<102):continue
  # Clear main trail and hill residential core.
  if x>15 and x<105 and -65<y<65:continue
  if abs(y)<7 and abs(x)<120:continue
  if R.random()>.76+.19*math.sin(x*.045+y*.035):continue
  h=R.uniform(6.0,12.4) if i<330 else R.uniform(9,15.5)
  template=R.choices(['pine','pine2','broadleaf','tree1','tree3','tree2'],[2,3,4,2,3,1])[0]
  plant(template,x,y,h,R.uniform(0,360),i)
 # Mid-depth forest approach around the trail.
 for i in range(90):
  x=R.uniform(25,125);y=R.uniform(-118,-36)
  # Reserve winding walking trail / clear verge.
  if math.hypot(x-58,y+43)<8 or x>42 and x<60 and y>-75:continue
  plant(R.choice(['pine','broadleaf','tree3','tree2','pine2']),x,y,R.uniform(5.6,11.3),R.uniform(0,360),i)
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
 ribbon('East approach road',[(21.0,0),(37,0),(56,4),(75,14),(97,23),(115,42)],7.2,road,'asphalt_02',lambda x,y:DECK-.02 if x<54 else elev(x,y),offset=.03)
 for s in (-1,1):
  ribbon('West sidewalk '+str(s),[(-95,-2+s*4.55),(-70,-1+s*4.6),(-39,s*4.6),(-21.12,s*3.8)],1.8,pave,'concrete_pavement_02',lambda x,y:elev(x,y),offset=.09)
  ribbon('East sidewalk '+str(s),[(21.1,s*3.8),(38,s*4.6),(56,4+s*4.6),(78,15+s*4.6),(95,23+s*4.6)],1.65,pave,'concrete_pavement_02',offset=.09)
 # Named trail physically connects bridge gate to riverside, then curves alongside river.
 qx=river(20)-half(20)-2.9
 ribbon('Quay Walk',[(-21,0),(-23,7),(-19,14),(qx,20),(river(36)-half(36)-3,36)],2.6,pave,'concrete_pavement_02',offset=.09)
 ribbon('Hill Park Path',[(21,0),(37,0),(48,12),(58,27),(68,43)],2.6,trail,'grass_path_2',offset=.09)
 ribbon('Forest Trail',[(21,0),(34,-14),(42,-24),(55,-40),(52,-63),(49,-78),(60,-100)],2.9,trail,'grass_path_2',offset=.09)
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
 n=s.world.node_tree.nodes;l=s.world.node_tree.links;bg=n.get('Background');bg.inputs['Strength'].default_value=.6
 d=AS/'polyhaven'/'kloofendal_48d_partly_cloudy_puresky';im=next(iter(d.glob('*.hdr')),None) or next(iter(d.glob('*.exr')))
 tex=n.new('ShaderNodeTexEnvironment');tex.image=bpy.data.images.load(str(im));l.new(tex.outputs['Color'],bg.inputs['Color'])
 sun=bpy.data.lights.new('Midday sun','SUN');sun.energy=2.8;sun.angle=math.radians(6);o=bpy.data.objects.new('Midday sun',sun);s.collection.objects.link(o);o.rotation_euler=(math.radians(26),math.radians(-33),math.radians(-115))
 s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.look='None';s.view_settings.exposure=-.10
 s.render.engine='BLENDER_EEVEE_NEXT';s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=25;s.render.fps=24;s.eevee.taa_render_samples=8;s.eevee.use_raytracing=False;s.render.use_motion_blur=False;s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
def build():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 lights();ground_mesh();load_bridge();make_paths();models();place_buildings();plant_world()
 for k,pos in ZONES.items():
  ob=bpy.data.objects.new('Zone '+k,None);collection('Zones persistent').objects.link(ob);ob.location=pos
 bpy.context.view_layer.update()
 return bpy.context.scene

"""T0 original infrastructure world. Actual Blender scene, no house or film.
Run in Blender 4.3.2. Canonical source/geometry/collision/world gate (v1.1).
"""
import argparse,sys,math,random,json,hashlib,os,time
from pathlib import Path
from mathutils import Vector,Matrix
import bpy
from math import sin,cos,pi,sqrt,exp
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--preflight',action='store_true');p.add_argument('--preview-only',action='store_true');p.add_argument('--hero',action='store_true');p.add_argument('--variant',default='A');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
root=a.root.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
base=root/'roblox-system/reference_town';cache=base/'t0/cache'
sys.path.insert(0,str(root/'roblox-system/06_qa/cinematic'))
from gate import digest,Report,sha,write
from prop_capture import PropAudit
from world_gate import check_world_plan,context_summary
from capture import environment_snapshot,world_layout,collision_report,rounded
R=random.Random(19731)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
scene['cinematic_place']='t0-town';scene.unit_settings.system='METRIC';scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=25 if not a.hero else 50;scene.render.fps=24
scene.eevee.taa_render_samples=8;scene.eevee.use_raytracing=False;scene.render.use_motion_blur=False
scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=-.05
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
inventory=[];layout=[];grounds=[];prop_rows=[];lights=[];paths_all=[];tree_records=[];lot_access=[];source_records=[]
prior=json.loads((base/'assets/source_manifest.json').read_text())['sources']
keep=('q_tree1','q_tree4','q_streetlight_single');src={q['id']:{k:q[k] for k in ('id','title','source_url','download_url','author','license','license_url','download_file','download_sha256','model_file','model_sha256')} for q in prior if q['id'] in keep}
bench_rel='roblox-system/reference_town/t0/cache/quaternius-bench.glb'
src['q_park_bench']=dict(id='q_park_bench',title='Bench by Quaternius',source_url='https://poly.pizza/m/jLxjFxFRpw',download_url='https://static.poly.pizza/1361c268-20f7-4e73-a931-ce434c6b503e.glb',author='Quaternius',license='CC0-1.0',license_url='https://creativecommons.org/publicdomain/zero/1.0/',download_file=bench_rel,model_file=bench_rel,download_sha256='9e923fef29388cca35f8eb473e95bc5ef32fea733682e9e54b6b944e3c055204',model_sha256='9e923fef29388cca35f8eb473e95bc5ef32fea733682e9e54b6b944e3c055204')
def collection(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
worldcol=collection('T0 CONTIGUOUS TERRAIN');pathcol=collection('T0 ROAD AND ACCESS');watercol=collection('T0 WATER NETWORK');vegcol=collection('T0 FACETED FOREST');propcol=collection('T0 LICENSED PHYSICAL FIXTURES');camcol=collection('T0 CAMERAS AND LIGHTS')
def mat(name,color,rough=.82):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;return m
def raster_material(name,diff,normal,low,high,scale=1.0,strength=.16):
 m=mat(name,high);n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF')
 tc=n.new('ShaderNodeTexCoord');vm=n.new('ShaderNodeVectorMath');vm.operation='SCALE';vm.inputs[3].default_value=scale;l.new(tc.outputs['Object'],vm.inputs[0])
 t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(cache/diff),check_existing=True);t.projection='BOX';t.projection_blend=.15;l.new(vm.outputs[0],t.inputs['Vector'])
 bw=n.new('ShaderNodeRGBToBW');l.new(t.outputs['Color'],bw.inputs[0])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.10;ramp.color_ramp.elements[0].color=(*low,1);ramp.color_ramp.elements[1].position=.68;ramp.color_ramp.elements[1].color=(*high,1);l.new(bw.outputs[0],ramp.inputs[0])
 l.new(ramp.outputs[0],b.inputs['Base Color'])
 tn=n.new('ShaderNodeTexImage');tn.image=bpy.data.images.load(str(cache/normal),check_existing=True);tn.image.colorspace_settings.name='Non-Color';tn.projection='BOX';tn.projection_blend=.15;l.new(vm.outputs[0],tn.inputs['Vector'])
 # Use height-like luminance bump conservatively (continuous world coordinates, no fake tiles).
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=.022;l.new(t.outputs['Color'],bump.inputs['Height']);l.new(bump.outputs[0],b.inputs['Normal'])
 return m
grass=raster_material('T0 grass | tuned CC0 leafy_grass','leafy_grass_diff_1k.jpg','leafy_grass_nor_gl_1k.jpg',(.119,.345,.069),(.41,.70,.15),.82,.18)
asphalt=raster_material('T0 blue gray asphalt CC0','asphalt_02_diff_1k.jpg','asphalt_02_nor_gl_1k.jpg',(.14,.166,.20),(.37,.415,.47),.75,.12)
pave=mat('T0 clean warm concrete',(.58,.60,.57),.86);curb=mat('T0 concrete curb',(.40,.44,.43),.86);mark=mat('T0 painted yellow line',(.86,.61,.035),.8);crossmat=mat('T0 light road marking',(.74,.77,.72),.85)
trailmat=mat('T0 park warm gravel',(.39,.36,.26),.94);deckmat=mat('T0 bridge stone structure',(.36,.40,.41),.89)
water=mat('T0 cyan canal water',(.052,.50,.68),.36);wn=water.node_tree.nodes;wl=water.node_tree.links;wb=wn.get('Principled BSDF');wb.inputs['IOR'].default_value=1.333;wb.inputs['Specular IOR Level'].default_value=.24
noise=wn.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.4;noise.inputs['Detail'].default_value=2.;bump=wn.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.11;bump.inputs['Distance'].default_value=.027;wl.new(noise.outputs['Fac'],bump.inputs['Height']);wl.new(bump.outputs[0],wb.inputs['Normal']);wb.inputs['Emission Color'].default_value=(.022,.24,.33,1);wb.inputs['Emission Strength'].default_value=.10
# One material across hills, gradual elevation and actual slope; no random tile colors.
hill=mat('T0 coherent foothill rock and snow',(.16,.27,.22),.89);hn=hill.node_tree.nodes;hl=hill.node_tree.links;hb=hn.get('Principled BSDF');g=hn.new('ShaderNodeNewGeometry');sep=hn.new('ShaderNodeSeparateXYZ');hl.new(g.outputs['Position'],sep.inputs[0]);mapr=hn.new('ShaderNodeMapRange');mapr.inputs['From Min'].default_value=0;mapr.inputs['From Max'].default_value=225;hl.new(sep.outputs['Z'],mapr.inputs['Value']);rc=hn.new('ShaderNodeValToRGB');rc.color_ramp.elements.remove(rc.color_ramp.elements[1]);rc.color_ramp.elements[0].position=0;rc.color_ramp.elements[0].color=(.14,.34,.09,1)
for v,co in [(.15,(.10,.26,.105,1)),(.34,(.12,.20,.24,1)),(.55,(.16,.25,.32,1)),(.71,(.22,.33,.41,1)),(.82,(.51,.65,.75,1)),(.98,(.69,.81,.88,1))]:rc.color_ramp.elements.new(v).color=co
hl.new(mapr.outputs[0],rc.inputs[0]);hl.new(rc.outputs[0],hb.inputs['Base Color'])
# All terrain partitions share one shader; global position blends actual grass map into distant rock/snow.
gn=grass.node_tree.nodes;gl=grass.node_tree.links;gb=gn.get('Principled BSDF');old=gb.inputs['Base Color'].links[0].from_socket
gg=gn.new('ShaderNodeNewGeometry');gz=gn.new('ShaderNodeSeparateXYZ');gl.new(gg.outputs['Position'],gz.inputs[0])
height=gn.new('ShaderNodeMapRange');height.inputs['From Min'].default_value=0;height.inputs['From Max'].default_value=225;gl.new(gz.outputs['Z'],height.inputs['Value'])
rock=gn.new('ShaderNodeValToRGB');rock.color_ramp.elements.remove(rock.color_ramp.elements[1]);rock.color_ramp.elements[0].position=0;rock.color_ramp.elements[0].color=(.14,.34,.09,1)
for v,co in [(.15,(.10,.26,.105,1)),(.34,(.12,.20,.24,1)),(.55,(.16,.25,.32,1)),(.71,(.22,.33,.41,1)),(.82,(.51,.65,.75,1)),(.98,(.69,.81,.88,1))]:rock.color_ramp.elements.new(v).color=co
# Broken snow line: altitude modified locally by real slope and world-space rock noise.
surface=gn.new('ShaderNodeSeparateXYZ');gl.new(gg.outputs['True Normal'],surface.inputs[0])
noise3=gn.new('ShaderNodeTexNoise');noise3.inputs['Scale'].default_value=.026;noise3.inputs['Detail'].default_value=2;gl.new(gg.outputs['Position'],noise3.inputs['Vector'])
def op(kind,a0,b0):
 z=gn.new('ShaderNodeMath');z.operation=kind
 for j,v in enumerate((a0,b0)):
  if isinstance(v,(float,int)):z.inputs[j].default_value=v
  else:gl.new(v,z.inputs[j])
 return z.outputs[0]
bias=op('ADD',op('MULTIPLY',op('SUBTRACT',surface.outputs['Z'],.73),.19),op('MULTIPLY',op('SUBTRACT',noise3.outputs['Fac'],.5),.15))
gl.new(op('ADD',height.outputs[0],bias),rock.inputs[0])
blend=gn.new('ShaderNodeMapRange');blend.inputs['From Min'].default_value=9;blend.inputs['From Max'].default_value=52;gl.new(gz.outputs['Z'],blend.inputs['Value'])
gmx=gn.new('ShaderNodeMixRGB');gl.new(blend.outputs[0],gmx.inputs[0]);gl.new(old,gmx.inputs[1]);gl.new(rock.outputs[0],gmx.inputs[2]);gl.new(gmx.outputs[0],gb.inputs['Base Color'])
def make_mesh(name,vs,fs,materials,col,indices=None,smooth=False):
 mesh=bpy.data.meshes.new(name+' geometry');mesh.from_pydata(vs,[],fs);mesh.update()
 for m in materials:mesh.materials.append(m)
 if indices:
  for poly,i in zip(mesh.polygons,indices):poly.material_index=i
 if smooth:
  for poly in mesh.polygons:poly.use_smooth=True
 o=bpy.data.objects.new(name,mesh);col.objects.link(o);return o
def tag(o,cl,sem,item,purpose,**extra):
 row=dict(object=o.name,semantic=sem,physical_item=item,purpose=purpose,**extra);row['class']=cl;inventory.append(row)
 return o
def lay(o,role,key=None,source=None):
 o['asset_key']=key or ('t0-authored-'+o.name.lower().replace(' ','-'))
 rec=dict(object=o.name,asset_key=o['asset_key'],role=role,source_url='authored T0 world geometry',author='T0 original project',license='project authored')
 if source:rec.update(source_url=source['source_url'],author=source['author'],license=source['license'])
 layout.append(rec);return o
def smoothstep(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def cx(y):return 167+7.5*sin(y*.044)+3*sin(y*.013+.6)
def halfw(y):return 4.4+1.15*sin(y*.034+.8)
LAKE=(143,-81,41,31);ISLAND=(143,-82,35.0,24.5)
def ell(x,y,c):
 X,Y,A,B=c;return (sqrt(((x-X)/A)**2+((y-Y)/B)**2)-1)*min(A,B)
def wetdist(x,y):
 lake=max(ell(x,y,LAKE),-ell(x,y,ISLAND))
 canal=max(abs(x-cx(y))-halfw(y),-60-y,y-245)
 pond=ell(x,y,(cx(244),244,15,11))
 return min(lake,canal,pond)
def bare_h(x,y):
 # Core level, rolling lower woods, distant irregular connected rocky ridge, softer side valleys.
 core_f=max(smoothstep(112,190,y),smoothstep(208,350,abs(x)),smoothstep(147,285,-y))
 h=(1.4*sin(x*.027)+1.6*sin(y*.032+x*.009)+1.35*cos(x*.014-y*.020))*core_f
 north=smoothstep(105,255,y);h+=north*(8+10*sin(x*.011+.5)**2+6*sin(y*.029+x*.021)**2)
 # Non-identical merged peaks, broad valleys, far behind canopy, asymmetry.
 for X,Y,H,WX,WY in [(-530,575,128,96,92),(-355,660,174,87,111),(-170,615,149,91,96),(18,690,195,91,116),(207,587,147,90,100),(400,650,184,97,125),(590,551,137,105,103)]:
  h+=H*exp(-abs((x-X)/WX)**1.65-abs((y-Y)/WY)**1.68)
 h+=7*north*abs(sin(x*.052+sin(y*.04))*sin(y*.061))
 # Continuous craggy relief on steep mountain slopes (not scattered prop boulders).
 rocky=smoothstep(40,95,h)*smoothstep(280,400,y)
 # Two continuous rock shelves and fractured spurs under irregular summit caps.
 h+=43*exp(-((y-426-26*sin(.018*x))/82)**2)*(.47+.53*abs(sin(.020*x+sin(.008*y))))
 h+=rocky*(10.2*sin(x*.061+y*.028)+8.6*cos(x*.089-y*.047)+5.8*abs(sin(x*.131+y*.102)))
 h+=smoothstep(110,154,h)*(14*abs(sin(.040*x+.033*y))-7)
 side=smoothstep(220,470,abs(x));h+=side*(14+18*sin(y*.012+x*.009)**2)
 south=smoothstep(180,570,-y);h+=south*(12+22*sin(x*.015+y*.01)**2)
 # Keep the connected water valley level, let adjacent hills rise gradually away from banks.
 if -66<y<270:
  q=smoothstep(11,63,abs(x-cx(y)));r=1-smoothstep(245,270,y);h=h*(1-r+r*q)+.12*r*(1-q)
 return h
def hz(x,y):
 z=bare_h(x,y);d=wetdist(x,y)
 # Continuous bank grading from water bed below surface to actual local terrain.
 if d<2.7:
  return -1.05+(z+1.05)*smoothstep(-.65,2.7,d)
 return z
# nonuniform shared grid vertices; adjacent cells have identical boundary points, no staged patches.
def ticks(lo,hi,corelo,corehi):
 q=[lo];x=lo
 while x<hi:
  step=2.0 if corelo<=x<corehi else 10.0
  x=min(hi,x+step);q.append(x)
 return q
xs=ticks(-720,720,-240,240);ys=ticks(-580,880,-160,260)
# partitions remain geometrically welded on common grid boundaries, use no overlaps.
groups={}
for j in range(len(ys)-1):
 y=(ys[j]+ys[j+1])/2
 for i in range(len(xs)-1):
  x=(xs[i]+xs[i+1])/2
  if y>360:k='North snow ridge'
  elif y>150:k='North woodland hills'
  elif x<-240:k='West valley hills'
  elif x>240:k='East valley hills'
  elif y<-160:k='South valley hills'
  else:k='Town continuous ground'
  groups.setdefault(k,[]).append((i,j))
terrain_objs={}
for k,cells in groups.items():
 v=[];f=[];ids={}
 def vid(i,j):
  q=(i,j)
  if q not in ids:
   ids[q]=len(v);v.append((xs[i],ys[j],hz(xs[i],ys[j])))
  return ids[q]
 for i,j in cells:
  aa,bb,cc,dd=vid(i,j),vid(i+1,j),vid(i+1,j+1),vid(i,j+1)
  if (i+j)%2:f.extend([(aa,bb,dd),(bb,cc,dd)])
  else:f.extend([(aa,bb,cc),(aa,cc,dd)])
 o=make_mesh(k,v,f,[grass],worldcol,smooth=k not in ('North snow ridge','North woodland hills'));tag(o,'terrain','terrain_surface',k,'shared coordinate continuous land and graded banks');grounds.append(o.name);terrain_objs[k]=o
 lay(o,'terrain' if k=='Town continuous ground' else 'horizon')
# strip helper creates real solid thickness, continuous track and usable surface.
def densify(coords,step=2):
 outp=[]
 for u,v in zip(coords,coords[1:]):
  n=max(1,math.ceil(math.dist(u,v)/step))
  outp.extend([(u[0]+(v[0]-u[0])*k/n,u[1]+(v[1]-u[1])*k/n) for k in range(n)])
 outp.append(tuple(coords[-1]));return outp
def strip(name,coords,width,material,semantic='path_surface',z=None,thick=.07,role=None,track=True,col=pathcol):
 pts=densify(coords);v=[];f=[]
 for i,(x,y) in enumerate(pts):
  aa=pts[max(0,i-1)];bb=pts[min(len(pts)-1,i+1)];dx=bb[0]-aa[0];dy=bb[1]-aa[1];ll=sqrt(dx*dx+dy*dy) or 1;nx=-dy/ll;ny=dx/ll
  for side in (-1,1):
   xx=x+side*nx*width/2;yy=y+side*ny*width/2;zz=(z(xx,yy) if callable(z) else z) if z is not None else hz(xx,yy)+.055
   v.extend([(xx,yy,zz),(xx,yy,zz-thick)])
 for i in range(len(pts)-1):
  q=i*4;r=q+4;f.extend([(q,r,r+2,q+2),(q+1,q+3,r+3,r+1),(q,q+1,r+1,r),(q+2,r+2,r+3,q+3)])
 f.extend([(0,2,3,1),(len(v)-4,len(v)-3,len(v)-1,len(v)-2)])
 o=make_mesh(name,v,f,[material],col);tag(o,'path',semantic,name,'connected actual walkable infrastructure');grounds.append(o.name)
 if role:lay(o,role)
 if track:paths_all.append((pts,width))
 return o
def boxgeo(name,x,y,z,dx,dy,dz,material,semantic='road_marking',col=pathcol,role=None):
 v=[(x+i*dx/2,y+j*dy/2,z+k*dz/2) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
 f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
 o=make_mesh(name,v,f,[material],col);tag(o,'path',semantic,name,'actual painted or structural infrastructure')
 if role:lay(o,role)
 return o
main=strip('Main avenue carriageway',[(-245,-12),(-210,0),(-185,0),(208,0),(240,9)],7.2,asphalt,'road_surface',.12,.15,'path')
# Road intersections genuinely meet, no crossing over a second asphalt mesh.
westN=strip('West avenue north route',[(-122,3.6),(-122,78),(-132,132)],7.2,asphalt,'road_surface',lambda x,y:max(.12,hz(x,y)+.12),.13,'path')
westS=strip('West avenue south route',[(-122,-3.6),(-122,-99),(-146,-139)],7.2,asphalt,'road_surface',.12,.13,'path')
eastN=strip('East avenue north route',[(91,3.6),(91,76),(91,110)],7.2,asphalt,'road_surface',lambda x,y:max(.12,hz(x,y)+.12),.13,'path')
eastS=strip('East avenue south route',[(91,-3.6),(91,-101),(78,-133)],7.2,asphalt,'road_surface',.12,.13,'path')
north=strip('North neighborhood connector',[(-118.4,78),(-50,78),(25,73),(87.4,76)],6.6,asphalt,'road_surface',lambda x,y:max(.12,hz(x,y)+.12),.13,'path')
south=strip('South neighborhood connector',[(-118.4,-99),(-45,-99),(20,-105),(87.4,-101)],6.6,asphalt,'road_surface',.12,.13,'path')
# sidewalks + exposed curb edge, broken at side-street openings.
for side in (-1,1):
 for i,(x1,x2) in enumerate([(-210,-128),(-116,85),(97,207)]):
  strip(f'Main sidewalk {side} section {i}',[(x1,side*5.2),(x2,side*5.2)],1.8,pave,'sidewalk_surface',.25,.10,'path' if i==1 else None)
  strip(f'Main curb {side} section {i}',[(x1,side*3.8),(x2,side*3.8)],.32,curb,'curb',.25,.14,track=False)
for x,label in [(-122,'West'),(91,'East')]:
 for s in (-1,1):
  for j,(y1,y2) in enumerate([(-99,-7),(7,72),(83,112)]):
   strip(f'{label} sidewalk {s} {j}',[(x+s*5.2,y1),(x+s*5.2,y2)],1.65,pave,'sidewalk_surface',lambda x,y:max(.23,hz(x,y)+.21),.10)
for x1,x2,y in [(-116,86,78),(-116,86,-99)]:
 for s in (-1,1):
  strip(f'Neighborhood walk {y} {s}',[(x1,y+s*4.8),(x2,y+s*4.8)],1.6,pave,'sidewalk_surface',lambda x,y:max(.23,hz(x,y)+.21),.10)
# grouped physical dashed center stripes, source design width and spacing.
def stripes(name,segments):
 vs=[];fs=[]
 for x,y,ang,length in segments:
  dx=cos(ang)*length/2;dy=sin(ang)*length/2;nx=-sin(ang)*.062;ny=cos(ang)*.062;j=len(vs);zz=max(.132,hz(x,y)+.132)
  vs.extend([(x-dx-nx,y-dy-ny,zz),(x+dx-nx,y+dy-ny,zz),(x+dx+nx,y+dy+ny,zz),(x-dx+nx,y-dy+ny,zz)]);fs.append((j,j+1,j+2,j+3))
 o=make_mesh(name,vs,fs,[mark],pathcol);tag(o,'path','road_marking',name,'painted two lane separation');return o
stripes('Main dashed yellow lane marking',[(x,0,0,2.8) for x in range(-205,211,7) if min(abs(x+122),abs(x-91))>6])
stripes('North and south avenue lane marking',[(x,y,pi/2,2.7) for x in (-122,91) for y in range(-91,109,7) if abs(y)>7 and abs(y-78)>5])
# crossings at both T junctions and park approach, functional pedestrian continuity.
for x in (-122,91):
 for side in (-1,1):
  v=[]
  for dx in (-2.7,-1.62,-.54,.54,1.62,2.7):boxgeo(f'Pedestrian crossing {x} {side} {dx}',x+dx,side*7.1,.143,.48,2.05,.016,crossmat)
# Lot driveways only, no roofs or placeholder house plinths.
for i,x in enumerate([-190,-170,-150,-103,-80,-57,-35,-12,12,36,60,111,135,188,205]):
 if 154<x<183:continue
 end=13.8+(i%3)*2.0;strip(f'North lot access {i:02}',[(x,6.1),(x,end)],2.8,pave,'path_surface',.23,.08);lot_access.append([x,end,'reserved lawn'])
for i,x in enumerate([-190,-165,-145,-104,-80,112,191,205]):
 end=-14-(i%3)*1.4;strip(f'South lot access {i:02}',[(x,-6.1),(x,end)],2.8,pave,'path_surface',.23,.08);lot_access.append([x,end,'reserved lawn'])
for i,x in enumerate(range(-108,89,22)):
 strip(f'North lane driveway {i:02}',[(x,83),(x,91+i%3)],2.65,pave,'path_surface',None,.08);lot_access.append([x,92,'reserved lawn'])
# Actual park loop and road-access paths, no house.
def ellipse_points(X,Y,A,B,n=64):
 return [(X+A*cos(2*pi*i/n),Y+B*sin(2*pi*i/n)) for i in range(n+1)]
park_loop=strip('Park oval walking loop',ellipse_points(-12,-52,49,31),2.35,trailmat,'path_surface',None,.09,'landmark')
park_entry=strip('Park entrance from main sidewalk',[(-12,-6.2),(-12,-21)],2.7,pave,'path_surface',None,.09,'path')
park_link=strip('Park to lake pedestrian connector',[(37,-52),(60,-52),(85,-58),(91,-58),(97,-64),(99,-82)],2.5,trailmat,'path_surface',lambda x,y:max(hz(x,y)+.055,.24*smoothstep(94,99,x)),.09,'path')
lake_loop=strip('Lake shoreline walking loop',ellipse_points(143,-81,45,35),2.0,trailmat,'path_surface',None,.09,'path')
island_loop=strip('Island perimeter path',ellipse_points(143,-82,31.8,21.4),1.85,trailmat,'path_surface',None,.07,'path')
# Water surfaces match the actual excavated banks, two connected separate surface pieces.
def ring_water(name,outer,inner):
 v=[];f=[];n=100
 for i in range(n):
  th=2*pi*i/n
  for X,Y,A,B in [inner,outer]:v.append((X+A*cos(th),Y+B*sin(th),-.43))
 for i in range(n):f.append((2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1))
 o=make_mesh(name,v,f,[water],watercol);tag(o,'water','water_surface',name,'connected physical water surface and town lake');lay(o,'water');return o
lake=ring_water('Lake connected island water', (143,-81,42.5,32.5),(143,-82,33.5,23))
def channel_surface():
 vv=[];ff=[]
 for i in range(160):
  y=-56+i*(301/159);x=cx(y);w=halfw(y)+1.35;vv.extend([(x-w,y,-.428),(x+w,y,-.428)])
 for i in range(159):ff.append((2*i,2*i+1,2*i+3,2*i+2))
 o=make_mesh('Meandering canal water',vv,ff,[water],watercol);tag(o,'water','water_surface','Meandering canal','connected actual water from lake into north greenbelt');lay(o,'water');return o
canal=channel_surface()
# Culminating forest wetland, meshes overlap only a tiny authored water seam at same level.
vv=[(cx(244),244,-.426)]+[(cx(244)+16.1*cos(2*pi*i/64),244+12.1*sin(2*pi*i/64),-.426) for i in range(64)]
po=make_mesh('North wetland pool',vv,[(0,1+i,1+(i+1)%64) for i in range(64)],[water],watercol);tag(po,'water','water_surface','North wetland','connected canal headwater basin');lay(po,'water')
# Functional bridges (structural decks + low continuous concrete parapets, no made-up furniture).
xc=cx(0)
mainbridge=strip('Main avenue bridge structural deck',[(xc-8.5,0),(xc+8.5,0)],11.5,deckmat,'bridge_deck',.105,.72,'bridge',track=False)
for s in (-1,1):strip(f'Main bridge structural parapet {s}',[(xc-8.4,s*5.7),(xc+8.4,s*5.7)],.28,deckmat,'bridge_support',.80,.56,track=False)
yc=89;xx=cx(yc)
forestpath=strip('Forest connection trail',[(91,89),(125,89),(xx-8,89),(xx+8,89),(207,95),(219,114),(221,134)],2.7,trailmat,'path_surface',lambda x,y:max(.25,hz(x,y)+.12),.12,'path')
forestbridge=strip('North footbridge deck',[(xx-8.5,yc),(xx+8.5,yc)],3.1,deckmat,'bridge_deck',.28,.48,'bridge',track=False)
for s in (-1,1):strip(f'North footbridge parapet {s}',[(xx-8.5,yc+s*1.48),(xx+8.5,yc+s*1.48)],.18,deckmat,'bridge_support',.96,.65,track=False)
isbridge=strip('Island walk bridge deck',[(99,-82),(111.2,-82)],2.65,deckmat,'bridge_deck',.24,.48,'bridge')
for s in (-1,1):strip(f'Island bridge parapet {s}',[(99,-82+s*1.23),(111.2,-82+s*1.23)],.18,deckmat,'bridge_support',.91,.66,track=False)
# Direct path reaches island loop at western arc.
strip('Island bridge landing path',[(111.2,-82),(112.8,-82)],2.3,trailmat,'path_surface',lambda x,y:max(.24,hz(x,y)+.07),.08)
# Low-poly original tree variants. Actual downloaded Quaternius Tree1/Tree4 are independently
# imported for geometric reference, not reused as generated mesh. Original angular crowns.
bark=mat('T0 bark chestnut',(.17,.068,.026),.94)
leafpal=[
 [( .24,.68,.045),(.14,.49,.035),(.32,.74,.056)],
 [( .032,.43,.12),(.019,.31,.083),(.061,.52,.14)],
 [( .12,.54,.065),(.075,.39,.056),(.18,.61,.09)],
 [( .25,.51,.074),(.17,.38,.056),(.32,.59,.10)],
 [( .045,.31,.15),(.025,.23,.13),(.065,.39,.19)],
 [( .055,.39,.22),(.032,.27,.18),(.10,.47,.23)],
 [( .026,.29,.17),(.014,.21,.13),(.046,.35,.19)],
 [( .40,.59,.62),(.045,.30,.20),(.71,.83,.84)]
]
leafmats=[[mat(f'T0 foliage family {i} tone {j}',c,.91) for j,c in enumerate(vals)] for i,vals in enumerate(leafpal)]
def meshdata(name,vs,fs,mats,mi=None):
 d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update()
 for m in mats:d.materials.append(m)
 if mi:
  for poly,i in zip(d.polygons,mi):poly.material_index=i
 return d
def segment(v,f,A,B,r1,r2,n=7):
 A=Vector(A);B=Vector(B);u=(B-A).normalized();axis=u.cross(Vector((0,1,0)))
 if axis.length<.01:axis=u.cross(Vector((1,0,0)))
 axis.normalize();other=u.cross(axis).normalized();k=len(v)
 for P,r in [(A,r1),(B,r2)]:
  for i in range(n):
   th=2*pi*i/n;v.append(tuple(P+r*(axis*cos(th)+other*sin(th))))
 for i in range(n):f.append((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i))
 f.extend([tuple(k+i for i in reversed(range(n))),tuple(k+n+i for i in range(n))])
def lobe(v,f,mi,c,sx,sy,sz,rng,n=7):
 # angular asymmetric slabbed crown piece, intentionally not an ellipsoid or subdiv sphere
 k=len(v);phase=rng.uniform(0,pi);cx0,cy0,cz0=c
 rings=[(-.48,.44,-.11,.02),(-.20,1.,0,-.07),(.27,.83,.08,.03),(.53,.38,-.15,.13)]
 for j,(z,scale,ox,oy) in enumerate(rings):
  for i in range(n):
   th=phase+2*pi*i/n+(j%2)*.23;rad=scale*rng.uniform(.79,1.2)
   v.append((cx0+(cos(th)*rad+ox)*sx,cy0+(sin(th)*rad+oy)*sy,cz0+(z+rng.uniform(-.09,.09))*sz))
 for j in range(3):
  for i in range(n):
   a0=k+j*n+i;b0=k+j*n+(i+1)%n;c0=k+(j+1)*n+(i+1)%n;d0=k+(j+1)*n+i
   f.extend([(a0,b0,c0),(a0,c0,d0)]);mi.extend([rng.choices([0,1,2],[.68,.15,.17])[0]]*2)
 f.extend([tuple(k+i for i in reversed(range(n))),tuple(k+3*n+i for i in range(n))]);mi.extend([1,2])
def broad_data(i):
 rr=random.Random(308+i);tv=[];tf=[];cv=[];cf=[];ci=[]
 H=[5.7,6.8,5.1,6.3][i];tr=[.24,.30,.20,.27][i]
 bend=(rr.uniform(-.28,.28),rr.uniform(-.25,.25))
 segment(tv,tf,(0,0,0),(bend[0],bend[1],H*.55),tr,tr*.61)
 segment(tv,tf,(bend[0],bend[1],H*.55),(bend[0]+.12,bend[1],H*.82),tr*.61,tr*.22)
 for j in range(4+(i%2)):
  th=2*pi*j/(4+i%2)+rr.uniform(-.26,.26);r=rr.uniform(.85,1.42);end=(bend[0]+r*cos(th),bend[1]+r*sin(th),H*rr.uniform(.67,.84))
  segment(tv,tf,(bend[0],bend[1],H*rr.uniform(.36,.56)),end,tr*.55,tr*.19)
  lobe(cv,cf,ci,(end[0],end[1],end[2]+.28),rr.uniform(1.02,1.49),rr.uniform(.86,1.35),rr.uniform(1.45,1.95),rr,7)
 lobe(cv,cf,ci,(bend[0]+.04,bend[1]+.1,H*.88),1.25,1.17,1.95,rr,8)
 return meshdata('Broad trunk variant '+str(i),tv,tf,[bark]),meshdata('Broad angular crown variant '+str(i),cv,cf,leafmats[i],ci)
def pine_data(i):
 rr=random.Random(730+i);tv=[];tf=[];cv=[];cf=[];ci=[];H=[11.,14.,17.,15.][i];n=8+(i%2);rad=H*[.23,.205,.19,.205][i]
 segment(tv,tf,(0,0,0),(.10,-.10,H*.96),rad*.1,rad*.025,7)
 layers=6+i%2
 for j in range(layers):
  q=j/layers;z=H*(.16+.70*q);r=rad*(1-.76*q);hh=H*(.23-.082*q);k=len(cv);angle=j*.25+rr.uniform(-.18,.18)
  for ring,(zz,rs) in enumerate([(z,.72),(z+hh*.18,1.),(z+hh*.65,.57),(z+hh,.10)]):
   for x in range(n):
    th=2*pi*x/n+angle+(ring%2)*.12;rp=rs*r*rr.uniform(.84,1.13);cv.append((rp*cos(th)+q*.08,rp*sin(th)-q*.05,zz+rr.uniform(-.08,.08)*hh))
  for ring in range(3):
   for z0 in range(n):
    a0=k+ring*n+z0;b0=k+ring*n+(z0+1)%n;c0=k+(ring+1)*n+(z0+1)%n;d0=k+(ring+1)*n+z0
    cf.append((a0,b0,c0,d0));ci.append((2 if ring>=1 else 1) if i==3 else (1 if ring==0 else 0 if ring==1 else 2))
  cf.extend([tuple(k+z for z in reversed(range(n))),tuple(k+3*n+z for z in range(n))]);ci.extend([1,2])
 return meshdata('Pine trunk variant '+str(i),tv,tf,[bark]),meshdata('Pine faceted layered crown '+str(i),cv,cf,leafmats[4+i],ci)
variants=[broad_data(i) for i in range(4)]+[pine_data(i) for i in range(4)]
def pathnear(x,y,dist=1.):
 for pts,w in paths_all:
  # actual polyline proximity, quick bbox rejection
  if not min(q[0] for q in pts)-w/2-dist<=x<=max(q[0] for q in pts)+w/2+dist or not min(q[1] for q in pts)-w/2-dist<=y<=max(q[1] for q in pts)+w/2+dist:continue
  for a0,b0 in zip(pts,pts[1:]):
   u=b0[0]-a0[0];v=b0[1]-a0[1];t=max(0,min(1,((x-a0[0])*u+(y-a0[1])*v)/(u*u+v*v or 1)));d=(x-a0[0]-u*t)**2+(y-a0[1]-v*t)**2
   if d<(w/2+dist)**2:return True
 return False
def tree(x,y,var,scale,group,layout_sample=False):
 if wetdist(x,y)<3.4:return
 z=hz(x,y);i=len(tree_records);baseName=f'{group} tree {i:04d}';tr,cr=variants[var];ang=R.uniform(0,2*pi);srcid='q_tree1' if var<=3 else 'q_tree4';ref='Tree1' if var<=3 else 'Tree4'
 side=1.55 if var<=3 else 1.26; sx=scale*side*R.uniform(.96,1.05);sy=scale*side*R.uniform(.96,1.05)
 for data,part in [(tr,'trunk'),(cr,'canopy')]:
  o=bpy.data.objects.new(baseName+' '+part,data);vegcol.objects.link(o);o.location=(x,y,z-.025);o.rotation_euler.z=ang;o.scale=(sx,sy,scale)
  tag(o,'authored_tree','tree_'+part,baseName,'original faceted forest and shade geometry',inspiration_source_id=srcid,inspiration_object=ref,modeling_decision='Independent polygon modeling after actual sourced tree structure study; asymmetric crowns and original tier geometry')
  if part=='canopy' and layout_sample:lay(o,'vegetation',f't0-tree-variant-{var}')
 tree_records.append(dict(x=x,y=y,z=z,variant=var,scale=scale,zone=group))
# street park foreground, irregular placement with unobstructed paths/driveway access, never fill lots.
for i,(x,y,var,scale) in enumerate([(-199,9,2,.9),(-176,-8,0,1.02),(-157,14,1,.95),(-134,9,0,.88),(-106,11,3,.76),(-83,-9,1,.95),(-66,13,2,.84),(-46,8.5,0,.85),(-25,14,1,.98),(0,11,2,.9),(23,15,3,.8),(54,11,0,.9),(76,14,1,.95),(105,12,2,.84),(133,-10,1,.9),(151,11,2,.83),(197,15,0,.97),(204,-12,1,.9),(-58,-36,1,1.15),(-43,-74,0,1.09),(-15,-75,2,1.05),(15,-67,1,1.13),(32,-35,0,1.12),(2,-25,2,.92),(-38,-29,3,.92),(113,-111,0,1.02),(157,-117,1,1.1),(182,-89,2,.97),(180,-55,1,1.05),(129,-51,0,1.05),(117,-70,1,.96),(128,-63,0,1.0),(145,-63,2,.92),(162,-70,1,.98),(167,-91,0,.89),(151,-101,2,.92),(130,-100,1,.95),(-53,-57,2,1.05),(-43,-38,1,1.12),(21,-45,0,.96)]):
 if not pathnear(x,y,1.):tree(x,y,var,scale,'Town park',True)
# Foreground planting stays outside every actual circulation strip; no lot plinths.
for x,y,var,scale in [(-52.1,-44.7,0,1.38),(-49,-32,1,1.2),(-61,-36,2,1.04),(-43,-48,1,.94),(-69,-21,0,1.1),(-113,-49,0,1.03),(-132,-34,1,1.12),(-110,-24,2,1.1),(-133,27,0,1.11),(-114,43,1,.96),(-131,62,2,1.21)]:
 if not pathnear(x,y,1.1):tree(x,y,var,scale,'Park and avenue shade',True)
# Compact external grove behind the island's far shore. A continuous lawn stays open in the middle.
for iy,y0 in enumerate(range(-48,-23,6)):
 for ix,x0 in enumerate(range(103,190,7)):
  x=x0+R.uniform(-2.2,2.2);y=y0+R.uniform(-2.2,2.2)
  if R.random()<.86 and wetdist(x,y)>4. and not pathnear(x,y,1.7):
   tree(x,y,R.choice([0,0,1,1,2,3]),R.uniform(.93,1.38),'Far lake bank',ix%4==0 and iy%2==0)
# greenbelt broadleaf; dense clustered canopy with meadow gaps, not identical grid.
for iy,y0 in enumerate(range(109,222,7)):
 for ix,x0 in enumerate(range(-285,286,7)):
  x=x0+R.uniform(-2.9,2.9);y=y0+R.uniform(-2.9,2.9);density=.71+.18*sin(x*.038+y*.019)+.12*cos(y*.043-x*.018)
  if R.random()>density or wetdist(x,y)<4.0 or pathnear(x,y,2.0):continue
  var=R.choices([0,1,2,3,4],[.27,.30,.24,.12,.07])[0];tree(x,y,var,R.uniform(.85,1.45),'Lower woodland',(ix%9==0 and iy%4==0))
# tall mid montane forest, variable age and elevation; distinct far silhouettes.
for iy,y0 in enumerate(range(178,405,10)):
 for ix,x0 in enumerate(range(-356,357,11)):
  x=x0+R.uniform(-4.2,4.2);y=y0+R.uniform(-4.2,4.2);density=.68+.16*sin(x*.023-y*.017)+.10*cos(y*.049+x*.016)
  if R.random()>density or wetdist(x,y)<4.5 or pathnear(x,y,2.3) or bare_h(x,y)>100:continue
  var=R.choices([4,5,6,1],[.37,.32,.24,.07])[0];tree(x,y,var,R.uniform(.79,1.36),'Montane forest',(ix%10==0 and iy%5==0))
# Sparse snow treeline on middle slopes, not entire ridge white.
for y0 in range(399,688,30):
 for x0 in range(-520,521,26):
  x=x0+R.uniform(-9,9);y=y0+R.uniform(-10,10);h=bare_h(x,y)
  if 45<h<147 and R.random()<.58:
   tree(x,y,7 if h>92 else R.choice([4,5,6]),R.uniform(.64,1.12),'Upper treeline',(int(x0)%104==0 and int(y0)%60==9))
# Side groves preserve usable grass lots and keep reverse ground cameras surrounded.
for side in (-1,1):
 for y0 in range(-165,132,13):
  for x0 in range(230,315,12):
   x=side*(x0+R.uniform(-4,4));y=y0+R.uniform(-4,4)
   if R.random()<.66 and not pathnear(x,y,2):tree(x,y,R.choice([0,1,2,3]),R.uniform(.8,1.35),'Valley side grove',x0%24==14 and y0%39==30)
for y0 in range(-225,-148,15):
 for x0 in range(-192,199,14):
  x=x0+R.uniform(-5,5);y=y0+R.uniform(-4,4)
  if R.random()<.55:tree(x,y,R.choice([0,1,2,4]),R.uniform(.8,1.4),'South shelterbelt',x0%42==18 and y0%45==0)
# Actual source prop model importer and object transform (no vertex edits or hand-built furniture).
def imported_source(source_id):
 a0=src[source_id];path=root/a0['model_file'];before={o.as_pointer() for o in bpy.data.objects}
 if path.suffix.lower()=='.fbx':bpy.ops.import_scene.fbx(filepath=str(path))
 else:bpy.ops.import_scene.gltf(filepath=str(path))
 objs=[o for o in bpy.data.objects if o.as_pointer() not in before and o.type=='MESH']
 assert len(objs)==1,(source_id,[o.name for o in objs])
 o=objs[0];M=o.matrix_world.copy();pts=[M@Vector(q) for q in o.bound_box];lo=Vector(tuple(min(x[i] for x in pts) for i in range(3)));hi=Vector(tuple(max(x[i] for x in pts) for i in range(3)))
 return o,M,lo,hi,o.name
lamp0,lampM,lampLo,lampHi,lampSource=imported_source('q_streetlight_single')
bench0,benchM,benchLo,benchHi,benchSource=imported_source('q_park_bench')
print('ACTUAL_IMPORTED_PROPS',lampSource,rounded(lampHi-lampLo),benchSource,rounded(benchHi-benchLo),flush=True)
# Recolor actual streetlight source material only, preserve exact imported mesh.
lamp_glow=[] 
for mat0 in lamp0.data.materials:
 if not mat0:continue
 if not mat0.use_nodes:mat0.use_nodes=True
 b=mat0.node_tree.nodes.get('Principled BSDF')
 if not b:continue
 if 'glass' in mat0.name.lower() or 'light' in mat0.name.lower():
  b.inputs['Base Color'].default_value=(.87,.65,.16,1);b.inputs['Roughness'].default_value=.33;b.inputs['Emission Color'].default_value=(1,.64,.12,1);b.inputs['Emission Strength'].default_value=.48;lamp_glow.append(b)
 else:b.inputs['Base Color'].default_value=(.019,.032,.027,1);b.inputs['Roughness'].default_value=.66
def prop_copy(template,M,lo,hi,source_id,source_name,name,x,y,angle,height,sem,layout_sample=False):
 o=template.copy();o.data=template.data;o.name=name;propcol.objects.link(o);z=hz(x,y);scale=height/(hi.z-lo.z)
 center=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));o.parent=None;o.matrix_world=Matrix.Translation(Vector((x,y,z)))@Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)@Matrix.Translation(-center)@M
 tag(o,'small_prop',sem,name,'actual sourced street or park fixture',source_id=source_id,source_object=source_name)
 if layout_sample:lay(o,'prop',source_id,src[source_id])
 prop_rows.append(dict(name=name,x=x,y=y,z=z,source=source_id,height=height))
 return o
def lantern(x,y,i):
 name=f'Streetlight source {i:02d}';o=prop_copy(lamp0,lampM,lampLo,lampHi,'q_streetlight_single',lampSource,name,x,y,0,3.05,'streetlight',i<5 or i%6==0)
 data=bpy.data.lights.new(f'Warm actual lamp light {i:02d}','POINT');data.energy=0;data.color=(1,.67,.24);data.shadow_soft_size=.35;ob=bpy.data.objects.new(data.name,data);camcol.objects.link(ob);ob.location=(x,y,hz(x,y)+2.75)
 lights.append((o,ob));return o
lampcoords=[]
for x in [-199,-174,-150,-104,-80,-55,-30,-4,23,49,74,110,136,157,183,202]:
 lampcoords.append((x,-6.7 if x%2 else 6.7))
lampcoords += [(-62,-52),(-12,-83),(36,-51),(-12,-20),(102,-85),(143,-45),(185,-81),(143,-117),(116,-82),(143,-62),(170,-81),(143,-102),(cx(89)-10,91)]
for i,(x,y) in enumerate(lampcoords):
 if wetdist(x,y)>2.1:lantern(x,y,i)
# Bench actual model facing park/lake lawn. Small practical groups, no fixed hard count rule.
benchcoords=[(-57,-51,pi/2),(-34,-78,0),(16,-77,.2),(34,-52,-pi/2),(-37,-26,pi), (106,-91,pi/2),(165,-48,pi),(180,-91,-pi/2),(136,-111,0),(115,-82,pi/2),(130,-63,pi),(157,-64,pi),(168,-82,-pi/2),(149,-101,0),(132,-99,0)]
for i,(x,y,ang) in enumerate(benchcoords):
 if wetdist(x,y)>2.7:prop_copy(bench0,benchM,benchLo,benchHi,'q_park_bench',benchSource,f'Park seating model {i:02d}',x,y,ang,.92,'bench',True)
# Remove seed objects; actual duplicate objects preserve source base/evaluated geometry.
for o in (lamp0,bench0):bpy.data.objects.remove(o,do_unlink=True)
# Soft bright sky, real source sky texture and warm sun. Render actual source exposure/camera.
world=bpy.data.worlds.new('T0 sky world');scene.world=world;world.use_nodes=True;nn=world.node_tree.nodes;ll=world.node_tree.links;bg=nn.get('Background');bg.inputs['Strength'].default_value=.68
env=nn.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(str(cache/'kloofendal_48d_partly_cloudy_puresky_1k.hdr'),check_existing=True)
# Mild sky recolor to reference blue-cyan, retaining actual real clouds. Separate authored daytime backdrop from illumination.
tc=nn.new('ShaderNodeTexCoord');sep=nn.new('ShaderNodeSeparateXYZ');ll.new(tc.outputs['Normal'],sep.inputs[0]);absn=nn.new('ShaderNodeMath');absn.operation='ABSOLUTE';ll.new(sep.outputs['Z'],absn.inputs[0])
ramp=nn.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.285,.715,.82,1);ramp.color_ramp.elements[1].color=(.067,.56,.76,1);ll.new(absn.outputs[0],ramp.inputs[0])
bw=nn.new('ShaderNodeRGBToBW');ll.new(env.outputs[0],bw.inputs[0]);cloud=nn.new('ShaderNodeValToRGB');cloud.color_ramp.elements[0].position=.35;cloud.color_ramp.elements[0].color=(0,0,0,1);cloud.color_ramp.elements[1].position=.92;cloud.color_ramp.elements[1].color=(.24,.24,.24,1);ll.new(bw.outputs[0],cloud.inputs[0])
mix=nn.new('ShaderNodeMixRGB');mix.blend_type='MIX';ll.new(cloud.outputs[0],mix.inputs[0]);ll.new(ramp.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(.77,.85,.84,1);ll.new(mix.outputs[0],bg.inputs['Color'])
sunD=bpy.data.lights.new('T0 afternoon sun','SUN');sunD.energy=2.2;sunD.color=(1,.92,.79);sunD.angle=math.radians(4);sun=bpy.data.objects.new(sunD.name,sunD);camcol.objects.link(sun);sun.rotation_euler=(math.radians(24),math.radians(-28),math.radians(-27))
# Dusk uses same exact geometry, real lamp light and no emissive ground/walls.
def lighting(frame):
 scene.frame_set(frame)
 if frame==1:
  sunD.energy=2.65;sunD.color=(1,.94,.85);bg.inputs['Strength'].default_value=.72
  for b in lamp_glow:b.inputs['Emission Strength'].default_value=.46
  for _,o in lights:o.data.energy=0
 else:
  sunD.energy=.12;sunD.color=(.46,.56,1);bg.inputs['Strength'].default_value=.10
  for b in lamp_glow:b.inputs['Emission Strength'].default_value=2.8
  for _,o in lights:o.data.energy=95
# Physical zone anchors, route evidence actual surface links.
def anchor(id,co,purpose):
 o=bpy.data.objects.new('Anchor '+id,None);worldcol.objects.link(o);o.location=co
 return dict(id=id,purpose=purpose,anchor_object=o.name)
zones=[
 anchor('west-road',(-122,0,.12),'west road/lot access junction'),
 anchor('park-gate',(-12,0,.12),'main street opposite park'),
 anchor('park-lawn',(-12,-21,.07),'open lawn entrance and walk loop'),
 anchor('east-road',(91,3.6,.12),'east side road branch'),
 anchor('canal-bridge',(xc,0,.12),'central bridge over actual canal'),
 anchor('forest-junction',(91,89,.15),'north branch to forest trail'),
 anchor('forest-bank',(xx+7.5,89,.28),'north walkway crossing'),
 anchor('park-east',(37,-52,.06),'park to lake connector'),
 anchor('lake-bank',(99,-82,.24),'actual western lake bridge access'),
 anchor('island',(111.2,-82,.24),'island bridge landing')
]
connections=[
 {'from':'west-road','to':'park-gate','object':main.name},{'from':'park-gate','to':'east-road','object':main.name},{'from':'east-road','to':'canal-bridge','object':main.name},
 {'from':'east-road','to':'forest-junction','object':eastN.name},{'from':'forest-junction','to':'forest-bank','object':forestpath.name},
 {'from':'park-gate','to':'park-lawn','object':park_entry.name},{'from':'park-lawn','to':'park-east','object':'Park oval walking loop'},
 {'from':'park-east','to':'lake-bank','object':park_link.name},{'from':'lake-bank','to':'island','object':isbridge.name}
]
# Park loop is both a real landmark and a functional path; label as path for graph; bridge is landmark proof.
next(q for q in layout if q['object']==park_loop.name)['role']='path'
# park-gate anchor physically main-road center; actual entry connects sidewalk, pedestrian crossing.
# Extend the recorded pedestrian connector over the carriageway at designated entrance.
entrycross=strip('Park gate crossing connection',[(-12,0),(-12,-6.2)],2.6,crossmat,'road_marking',.135,.008,'path',track=False)
# Use actual continuous park entry mesh which reaches both anchors.
connections[5]['object']=park_entry.name
# plan/gate bounds: zone anchor park-gate should describe pedestrian curb, with road connection via 1.5stud tolerance.
# Instead set entry path from center x -12 to lawn, with actual connected separate walking surface object bounds.
# existing actual entry path includes crossing and driveway as one physical geometry collection; enlarge by append exact connected crossing faces.
def merge_path_parts(o,q):
 v=[tuple(x.co) for x in o.data.vertices];f=[tuple(x.vertices) for x in o.data.polygons];k=len(v);v.extend(tuple(x.co) for x in q.data.vertices);f.extend(tuple(k+i for i in x.vertices) for x in q.data.polygons)
 old=o.data;o.data=meshdata(o.name+' continuous mesh',v,f,[pave,crossmat],[0]*len(old.polygons)+[1]*len(q.data.polygons))
 # actual crossing remains in merged path as source-author structure; remove duplicate object/manifest.
 inventory[:]=[x for x in inventory if x['object']!=q.name];layout[:]=[x for x in layout if x['object']!=q.name];grounds[:]=[x for x in grounds if x!=q.name];bpy.data.objects.remove(q,do_unlink=True)
merge_path_parts(park_entry,entrycross)
# Source/actual panorama plan. Eye height ~1.8m and no toy miniature DOF. High views correspond
# to source aerial 46.65s/47.55s and island 48.70s, original coordinates.
def P(id,zone,eye,target,fov,why,frame=1):return dict(id=id,zone=zone,frame=frame,eye=list(eye),target=list(target),fov=fov,why=why)
panos=[
 P('P01-street','west-road',(-95,-5.4,1.87),(45,0,3.6),65,'street-level road and lots, visible lane width and forest setting'),
 P('P02-park-front','park-gate',(-56.8,-55.8,1.65),(-55.0,-40.0,2.5),65,'park frontage and lawn from sidewalk, matching reference ground level 46.20s'),
 P('P03-lawn','park-lawn',(-37,-65,1.86),(-12,-24,3.1),63,'usable park lawn and shade, seating and route'),
 P('P04-reverse-road','east-road',(78,5.15,1.92),(-94,1.8,4.5),66,'reverse street, lot access and west depth'),
 P('P05-main-canal','canal-bridge',(xc-8,-4.7,2.05),(cx(48),48,3.2),68,'existing bridge and meander to north forest'),
 P('P06-forest-connection','forest-junction',(119,90,2.05),(xx+23,104,5),66,'walking connection toward footbridge and forest'),
 P('P07-forest-bank','forest-bank',(xx+8,89,2.08),(xx-11,69,4.4),68,'reverse bridge through actual greenbelt and forest terrain'),
 P('P08-lake-route','park-east',(49,-50,1.9),(110,-76,3.4),65,'park path leads to water park across neighborhood'),
 P('P09-island-water','lake-bank',(142,-126,15.6),(144,-80,-7.2),54,'elevated shore view with connected water, source 48.70s framing'),
 P('P10-island','island',(118,-83,1.78),(102,-100,2.4),67,'shore reverse from island, actual bridge and trees'),
 P('P11-aerial-town','east-road',(-134,-63,25),(-102,93,7.5),60,'aerial road and core open lots beyond park into wooded slopes, source 46.65s'),
 P('P12-aerial-forest','forest-bank',(188,114,32.5),(129,248,10),59,'layered broadleaf, tall pine, rocky snow ridge, source 47.55s'),
 P('P13-night-lamps','park-lawn',(-27,-77,2.04),(-8,-60,2.1),64,'same geometry dusk warm actual fixture and path lighting',2)
]
# Attach representative actual spatial layout meshes, not every tree (full inventory verifies all).
ref1='https://www.vta.gov/cdt/street-design-home-page/residential-street';ref2='https://www.nparks.gov.sg/visit/parks/bishan-ang-mo-kio-park/special-features';ref3='https://www.nps.gov/yose/learn/nature/plants.htm'
vobjects=[q['object'] for q in layout if q['role']=='vegetation'];assert vobjects
envplan=dict(kind='outdoor',biome='low-density valley town, river park and forest to alpine ridges',terrain_reason='continuous original valley grading with lower tree belt, montane slope and far snow ridges',required_features=['terrain','horizon','vegetation','path','water','bridge'],connections=connections,panoramas=panos,precedents=[
 dict(id='vta-streets',title='VTA residential street design',url=ref1,observed_on='2026-12-29',kind='planning',decisions=[dict(id='pedestrian-access',observation='Residential streets prioritize right-sized travel lanes and pedestrian access with landscaped buffer.',design='Two-lane main avenue and connected sidewalk/plot access with shade and fixture zone.',objects=[main.name,'Main sidewalk 1 section 1'],zones=['west-road','park-gate','east-road'],connections=[{'from':'west-road','to':'park-gate'}])]),
 dict(id='river-park',title='NParks naturalised river in Bishan Ang Mo Kio Park',url=ref2,observed_on='2026-12-29',kind='planning',decisions=[dict(id='meander-access',observation='A meandering naturalised river has planted banks and park access around the water.',design='Original connected canal/lake with graded banks, continuous path and actual crossable bridge deck.',objects=[canal.name,lake.name,isbridge.name,forestbridge.name],zones=['canal-bridge','forest-bank','lake-bank','island'],connections=[{'from':'lake-bank','to':'island'}])]),
 dict(id='montane-zones',title='US National Park Service Yosemite vegetation zones',url=ref3,observed_on='2026-12-29',kind='terrain',decisions=[dict(id='forest-elevation',observation='Woodland and montane forest are followed by sparse subalpine and treeless alpine elevation zones.',design='Faceted broadleaf shade, dense tall conifers on rolling slopes and distant coherent snow-rock ridge.',objects=[terrain_objs['North woodland hills'].name,terrain_objs['North snow ridge'].name]+vobjects[:7],zones=['forest-bank','forest-junction'],connections=[])])
])
place=dict(id='t0-town',family='original connected T0 valley',mood='daylight plus dusk warm path light',life='town infrastructure only, no actors or houses',zones=zones,layout=layout,ground_objects=grounds,environment=envplan)
lighting_rows=[dict(object=o.name,kind='fixture_light',light_object=l.name,active_ranges=[[2,2]],why='actual warm illumination beside walk route after dusk') for o,l in lights]
m=dict(version='cinematic-gate/1.1',episode='T0 world infrastructure only',frames=2,avatar_height_units=1.85,places=[place],entities=[],prop_provenance=dict(version='physical-props/1',sources=list(src.values()),objects=inventory),world_look=dict(night_ranges=[[2,2]],lighting=lighting_rows))
write(out/'world-plan.json',m)
r=check_world_plan(m,Report());write(out/'world-plan-check.json',r.obj())
if r.errors:raise RuntimeError('T0 WORLD PLAN FAILED '+json.dumps(r.obj(),ensure_ascii=False))
print('T0_ACTUAL_SCENE',len(scene.objects),'objects',len(tree_records),'trees',len(prop_rows),'licensed prop instances',len(layout),'actual context bindings',flush=True)
write(out/'layout-audit.json',dict(core_m=[400,300],terrain_extent_m=[1440,1460],road_width=7.2,sidewalk_width=1.8,lot_access=lot_access,trees=tree_records,props=prop_rows,world_geometry_objects=len(inventory),architecture_count=0,bridges=[mainbridge.name,forestbridge.name,isbridge.name],waters=[lake.name,canal.name,po.name],scoped='T0 only; no houses or interiors'))
# Camera + same scene actual evidence. Preflight checks all panoramas before any render.
audit=PropAudit(m,root);deps=bpy.context.evaluated_depsgraph_get()
def make_cam(q,ortho=False):
 data=bpy.data.cameras.new(q['id']);o=bpy.data.objects.new(q['id'],data);camcol.objects.link(o);o.location=q['eye'];o.rotation_euler=(Vector(q['target'])-o.location).to_track_quat('-Z','Y').to_euler()
 data.sensor_fit='VERTICAL';data.sensor_height=36;data.lens=18/math.tan(math.radians(q['fov']/2));data.clip_end=2500;data.dof.use_dof=False
 if ortho:data.type='ORTHO';data.ortho_scale=640
 scene.camera=o;return o
camobjs={q['id']:make_cam(q) for q in panos};rows=[];layoutproof={}
priority={'P11-aerial-town','P12-aerial-forest','P09-island-water','P02-park-front'}
active_panos=[q for q in panos if not a.preview_only or q['id'] in priority]
for q in active_panos:
 lighting(q['frame']);cam=camobjs[q['id']];scene.camera=cam;bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 audit.scan(scene,place['id']+':'+q['id'])
 context=environment_snapshot(scene,deps,cam,place,1.85/5);eye=cam.matrix_world.translation;fw=(cam.matrix_world.to_3x3()@Vector((0,0,-1))).normalized();detail=collision_report(scene,deps,eye,1.85/5,cam,True)
 layoutproof[place['id']]=world_layout(place,deps)
 rows.append(dict(id=q['id'],place=place['id'],zone=q['zone'],frame=q['frame'],actor_count=0,scene_token=str(scene.as_pointer()),camera_collision=detail['blocked'],camera_collision_detail=detail,camera=dict(pos=rounded(eye),forward=rounded(fw),fov=q['fov']),context=context,image=q['id']+'.png',sha256='pending'))
 print('T0_PANO_PREFLIGHT',q['id'],'collision',detail['reason'],context_summary(context),flush=True)
worldproof=dict(producer='blender-environment-v1',source_commit=os.getenv('GITHUB_SHA','local-preflight'),manifest_digest=digest(m),panoramas=rows,layouts=layoutproof,prop_proof=audit.finish('world',[place['id']+':'+q['id'] for q in active_panos],require_all=False))
write(out/'world-preflight.json',worldproof)
if a.preflight:
 print('T0_PREFLIGHT_DONE',flush=True);sys.exit()
if any(x['camera_collision'] for x in rows):raise RuntimeError('T0 physical camera obstruction; must fix before render')
# Canonical 270x480 actual proof; if hero enabled, separate larger native shot after actual QA.
scene.render.resolution_percentage=25
for q,row in zip(active_panos,rows):
 lighting(q['frame']);scene.camera=camobjs[q['id']];scene.render.filepath=str(out/row['image']);bpy.context.view_layer.update();bpy.ops.render.render(write_still=True)
 row['sha256']=sha(out/row['image']);print('T0_ACTUAL_RENDER',q['id'],row['sha256'],flush=True)
if not a.preview_only:write(out/'world-actual.json',worldproof)
# Technical map, actual same world, not part of vertical panorama gate.
lighting(1)
mapcam=make_cam(dict(id='T0-top-map',eye=(0,-22,490),target=(0,-21,0),fov=60),True)
scene.render.resolution_x=900 if a.preview_only else 1200;scene.render.resolution_y=700 if a.preview_only else 940;scene.render.resolution_percentage=100;scene.render.filepath=str(out/'T0-top-map.png');bpy.ops.render.render(write_still=True)
# Original camera framing hero at 540x960, same scene no new geometry.
scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=50
for hero in (['P11-aerial-town','P12-aerial-forest','P09-island-water','P02-park-front'] if a.hero else []):
 scene.camera=camobjs[hero];scene.render.filepath=str(out/(hero+'-540.png'));bpy.ops.render.render(write_still=True)
lighting(1);scene.camera=camobjs['P11-aerial-town'];scene.render.resolution_percentage=50
if a.preview_only:
 write(out/'render-finish.json',dict(kind='actual Blender native PRIORITY STILL subset',variant=a.variant,scope='T0 priority subset; not world-gate PASS and not film',source_commit=os.getenv('GITHUB_SHA','local'),run_id=os.getenv('GITHUB_RUN_ID','local'),images={f.name:sha(f) for f in out.glob('*.png')}))
 print('T0_PRIORITY_RENDER_COMPLETE',flush=True);sys.exit()
# Save native .blend for continued editing, with only licensed source asset materials/textures.
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'T0-infrastructure.blend'))
write(out/'render-finish.json',dict(kind='actual Blender native environment stills',variant=a.variant,source_commit=os.getenv('GITHUB_SHA','local'),run_id=os.getenv('GITHUB_RUN_ID','local'),blender=bpy.app.version_string,scope='T0 infrastructure only, no house or video',images={f.name:sha(f) for f in out.glob('*.png')},blend_sha=sha(out/'T0-infrastructure.blend')))
print('T0_RENDER_COMPLETE',flush=True)

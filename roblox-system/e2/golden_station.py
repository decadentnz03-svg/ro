"""EP02 environment-only golden: through the existing shared, licensed place builder; never a stand-alone substitute.
All pixel output must be produced on GitHub Actions. The local --mode check only surveys built geometry.
"""
import sys,json,math,hashlib,base64,argparse,os
from pathlib import Path
from collections import Counter
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E));from human_scale import *
from places import HOUSE
from common import lm
def wood_material(scratch):
 cfg=json.loads((E/'golden-wood.json').read_text());dest=scratch/'wood';dest.mkdir(exist_ok=True,parents=True)
 # Reconstruct only three reviewed CC0 images, never deserialize outside executable code or use private filenames.
 for key in ('diff','normal','rough'):
  info=cfg['maps'][key];b=base64.b64decode(info['b64'],validate=True);assert hashlib.sha256(b).hexdigest()==info['sha256'];(dest/(key+'.jpg')).write_bytes(b)
 m=mat('Oiled oak • real single board from Dimitrios Savva (CC0)','#a3805f',.65);nt=m.node_tree;n=nt.nodes;l=nt.links;pr=n.get('Principled BSDF');uv=n.new('ShaderNodeTexCoord');pr.inputs['Specular IOR Level'].default_value=.33
 for key in ('diff','normal','rough'):
  tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(dest/(key+'.jpg')),check_existing=True);tex.image.colorspace_settings.name='sRGB' if key=='diff' else 'Non-Color';l.new(uv.outputs['UV'],tex.inputs['Vector'])
  if key=='normal':
   no=n.new('ShaderNodeNormalMap');no.inputs['Strength'].default_value=.28;l.new(tex.outputs['Color'],no.inputs['Color']);l.new(no.outputs[0],pr.inputs['Normal'])
  elif key=='rough':
   mix=n.new('ShaderNodeMapRange');mix.inputs['To Min'].default_value=.39;mix.inputs['To Max'].default_value=.77;l.new(tex.outputs['Color'],mix.inputs['Value']);l.new(mix.outputs[0],pr.inputs['Roughness'])
  else:
   # Mild, local oil-finish contrast, not a global lift or saturation pass.
   hue=n.new('ShaderNodeHueSaturation');hue.inputs['Saturation'].default_value=.98;hue.inputs['Value'].default_value=1.20;l.new(tex.outputs['Color'],hue.inputs['Color']);l.new(hue.outputs['Color'],pr.inputs['Base Color'])
 return m
def wood_uv(o,num):
 uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for p in o.data.polygons:
  for i in p.loop_indices:
   v=o.data.vertices[o.data.loops[i].vertex_index].co
   second=v.y if abs(p.normal.z)>.7 else v.z
   u=v.x/1.74+.5+num*.143;v2=second/.18+.5+num*.195
   if abs(p.normal.x)>.7:u=v.y*.37+.23;v2=v.z*2.5+.45
   uv.data[i].uv=(u,v2)
def tube(name,points,rad,m):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=12;cu.bevel_resolution=2;cu.bevel_depth=rad;cu.use_fill_caps=True
 sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for pt,xyz in zip(sp.points,points):pt.co=(*xyz,1)
 ob=bpy.data.objects.new(name,cu);collection('EP02 • Original railway hardware').objects.link(ob);cu.materials.append(m);return ob
def boards(face_y,center_x,center_z,width,height):
 # Original 2-D screen-print and a folded enamel sheet with a slim, non-glowing brass seam.
 teal=mat('Bottle-green enamel','#255454',.46,.18);iv=mat('Station name winter wheat','#f2e7ce',.70);red=mat('Tariff signal oxide','#a14733',.52,.12)
 block('Functional station board',(width,.055,height),(center_x,face_y+.03,center_z),teal,bev=.021)
 for dx in (-width*.5+.047,width*.5-.047):block('Printed cream border',(.009,.002,height-.105),(center_x+dx,face_y-.003,center_z),iv)
 for dz in (-height*.5+.046,height*.5-.046):block('Printed cream border',(width-.096,.002,.009),(center_x,face_y-.003,center_z+dz),iv)
 for dx in (-width*.5+.084,width*.5-.084):
  for dz in (-height*.5+.082,height*.5-.082):cyl('Enamel sign screw',.012,.010,(center_x+dx,face_y-.006,center_z+dz),red,(RAD(90),0,0))
def building_layers():
 # Valley houses aren't a flat grid. Each follows the trackside service lane; prune original display floor, if present.
 coords=[(18.5,10.80,4.8,-75),(28.3,9.6,5.9,-67),(40,16.9,5.25,-88)]
 for i,(x,y,h,r) in enumerate(coords):
  house=gltf(HOUSE,'EP02 • Real trackside cottage '+str(i+1));lo,hi=bbox(house);dz=hi.z-lo.z
  selected=[ob for ob in house if not (bbox([ob])[1].z < lo.z+.09*dz and max(ob.dimensions.x,ob.dimensions.y)>.65*max((hi-lo).x,(hi-lo).y))]
  if not selected:selected=house
  for ob in house:
   if ob not in selected:bpy.data.objects.remove(ob,do_unlink=True)
  rotate(selected,r);move_to(selected,(x,y,-.13),h)
 # Shift only the near trees that were blocking sky & the cottage silhouettes in previous studies.
 tree=next(o for o in bpy.data.objects if o.name.startswith('Cây phố'));pts=tree.data
 pos=[(-10,14,0),(11.8,16,0),(21.4,18.7,0),(-15,18,0),(-20,14,0),(-13,24,0),(-10,20,0),(26.6,25,0),(34,21,0),(23,10.3,0),(41,7.5,0),(-25,-2,0),(13,21,0)]
 for vert,pt in zip(pts.vertices,pos):vert.co=pt
 pts.update()
 # A staggered grove beyond the station; separate near/far size, don't shift grade globally.
 far=common_world.tree_scatter([(35+i*5,26+(i%3)*3,-.14) for i in range(7)]+[(42,7,-.14),(43,13,-.14),(51,5,-.14),(37,-4,-.14),(33,20,-.14)])
 ng=far.modifiers[0].node_group;inst=next(n for n in ng.nodes if n.type=='INSTANCE_ON_POINTS');rn=ng.nodes.new('FunctionNodeRandomValue');rn.data_type='FLOAT';rn.inputs[2].default_value=1.60;rn.inputs[3].default_value=2.68;ng.links.new(rn.outputs[1],inst.inputs['Scale'])
 # A low timber fence gives a spatial threshold, not a theatrical backdrop.
 bark=mat('Weathered fence','#796148',.82);groups=[]
 for i in range(15):
  x=13.4+i*1.78;y=6.5+.09*(x-14)+.004*max(0,x-22)**2;groups+=[((x,y,.38),(.095,.09,1.06))]
  if i<14:groups.extend([((x+.89,y+.09,z),(1.80,.057,.085)) for z in (.28,.56)])
 chain_mesh('Stationmaster lane • receding timber fence',groups,bark)
def details(scratch):
 wood=wood_material(scratch);iron=mat('Matte rubbed cast iron','#343f41',.52,.42);brass=mat('Aged little hardware','#8b775d',.40,.59);gray=mat('Concrete fastening blocks','#a49a86',.91);ink=mat('Original seal-screen ink','#244846');oxide=mat('Roof cord oxidized green','#52716b',.53,.36)
 # Two separated stations benches in actual human dimensions. Replace slab/box legs with load-bearing narrow curved ironwork.
 for ob in list(bpy.data.objects):
  n=ob.name
  if n.startswith('Bench iron leg'):bpy.data.objects.remove(ob,do_unlink=True)
  elif n.startswith(('Bench slat','Bench back slat')):
   ob.location.z-=.15;ob.data.materials[0]=wood;wood_uv(ob,sum(map(ord,n))%13)
  elif n.startswith('Station iron column'):ob.data.materials[0]=oxide
  elif n.startswith('Clay safety edging'):
   ob.data.materials[0]=mat('Faded platform safety stroke','#d3b363',.91)
 for bx in (-3.4,4.2):
  for side in (-.60,.60):
   x=bx+side
   for yy in (5.84,6.22):
    block('Bench anchor flange',(.17,.12,.022),(x,yy,.361),iron,bev=.008)
    for dx in (-.055,.055):cyl('Anchor hex bolt',.014,.022,(x+dx,yy,.379),brass)
   tube('Curved iron front foot',[(x,5.84,.365),(x,5.875,.48),(x,5.925,.69),(x,5.94,.746),(x,6.17,.746),(x,6.20,.63),(x,6.22,.365)],.031,iron)
   tube('Back rest bracket',[(x,6.16,.72),(x,6.29,.86),(x,6.292,1.253)],.023,iron)
   for y in (5.83,5.95,6.07,6.19):cyl('Flush bench slat rivet',.011,.005,(x,y,.8125),brass)
 # One screen-printed plate for the dramatic clue, not floating or extruded lettering.
 sx=1.4;sy=5.88;boards(sy-.084,sx,2.02,3.068,.669)
 for ob in list(bpy.data.objects):
  if ob.type=='FONT' and abs(ob.location.y-(sy-.082))<.004:ob.location.y-=.0125
 # Cap the column feet and expose bearing plates; drain grille deliberately follows the platform rather than floating on the image.
 for x in (-8.,-4.64,-.98,2.70,6.38,8.3):
  block('Bearing plate bolted to plinth',(.225,.220,.022),(x,6.79,.521),iron,bev=.007)
  for dx in (-.081,.081):
   for dy in (-.073,.073):cyl('Canopy nut',.012,.019,(x+dx,6.79+dy,.542),brass)
 # One actual drainage channel perpendicular to platform edge; exclude false visual floor-grid repetition.
 for x in (-3.05,7.6):
  block('Cast drain recess',(.53,.17,.009),(x,5.07,.354),iron,bev=.005)
  chain_mesh('Cast grille webs',[((x-.237+i*.031,5.07,.3635),(.012,.146,.010)) for i in range(16)],brass)
 # Gauge strip & platform number, useful even at thumbnail scale. True print, not luminous boxes.
 postx=-.98
 block('Platform number mount',(.49,.054,.55),(postx,6.704,3.08),mat('Ivory porcelain','#e8d7ad',.58),bev=.024)
 flat('1',(postx,6.67,3.075),.48,ink)
 # Late-afternoon queue: real station footprint with window timetable joined to masonry.
 cream=mat('Timetable parchment','#e6d6ac');nav=mat('Rail lettering','#243f46')
 block('Wall-mounted cargo timetable outer',(1.99,.063,.91),(-2.25,9.356,2.11),nav,bev=.016)
 block('Printed timetable face',(1.91,.012,.82),(-2.25,9.311,2.11),cream)
 flat('GIỜ TÀU',(-2.25,9.30,2.355),.204,nav)
 for i,st in enumerate(['06:15   LÀNG BÊN','08:40   ĐỒI THÔNG','12:20   THUNG LŨNG']):flat(st,(-2.25,9.30,2.16-.145*i),.121,nav)
 # Original painted fascia receives true metal with folded drip edge; underside can stay largely matte per reference.
 for yy in (6.76,):block('Folded drip edge',(17.69,.08,.033),(.1,yy,3.747),oxide,bev=.007)
 for x in [-7.97,-4.63,-.98,2.70,6.38]:
  for dd in (-.049,.049):cyl('Cast knee rosette',.027,.014,(x+dd,6.716,3.255),brass,(RAD(90),0,0))
 # Narrow standing seat and mounted notice: source model/windows are not painted over; their daylight emission is always zero.
 for m in bpy.data.materials:
  if m.use_nodes:
   for node in m.node_tree.nodes:
    if node.type=='BSDF_PRINCIPLED' and node.inputs.get('Emission Strength'):
     for link in list(node.inputs['Emission Strength'].links):m.node_tree.links.remove(link)
     node.inputs['Emission Strength'].default_value=0
 # More naturally sized paving: same CC0 texture; shift UV by area, reduce repetition without arbitrary dirt.
 for ob in bpy.data.objects:
  if ob.name.startswith('Platform pavers'):
   uv=ob.data.uv_layers.active
   for d in uv.data:
    u,v=d.uv;d.uv=(u*1.52+.363,v*1.52+.131)
 building_layers();bpy.context.view_layer.update();return wood
def correction(wood):
 """Review 01: keep lens/rail layout/wood/sky; address palette competition, unreadable sign, black doorway, clay bug."""
 from places import grain
 # The source cottage is a CC BY palette-mapped game asset. Replace *only* its identified orange wall and black roof;
 # never apply a saturation clamp to the frame, sky, paving, original station scan, trees, or bench.
 for ob in list(bpy.data.objects):
  if 'Real trackside cottage' not in ob.name:continue
  part=ob.name.split(' • ')[-1];ix=next((i for i in range(1,4) if ('cottage '+str(i)+' • ') in ob.name),1)-1
  if part=='Plane.007':
   plaster=grain('Mineral stucco cottage '+str(ix),['#b9afa0','#adb7ac','#b5a693'][ix],['#ada497','#a3ada6','#aa9e8d'][ix],3.7);ob.data.materials[0]=plaster
  elif part=='Plane':ob.data.materials[0]=mat('Weathered slate roof '+str(ix),['#52616a','#596463','#62686a'][ix],.86)
  elif part in ('Cube.040','Cube.042'):ob.data.materials[0]=mat('Dark zinc return','#606b6a',.65,.20)
  elif part in ('Plane.008','Plane.009','Plane.010','Plane.015'):
   ob.data.materials[0]=mat('Valley window in cool daylight','#687b82',.38,.18)
 # Rotate the mounted station sign about both posts on the ground, not screen-space. The abutment and overhead remain unchanged.
 sx=1.4;sy=5.88;center=Vector((sx,sy,0));xf=Matrix.Translation((sx,sy+.30,0))@Matrix.Rotation(RAD(-50),4,'Z')@Matrix.Translation(-center)
 for ob in list(bpy.data.objects):
  bas=ob.name
  isletter=ob.type=='FONT' and abs(ob.location.y-(sy-.0945))<.02
  if isletter:
   if '840' in ob.data.body:ob.data.size=.237;ob.location.z=1.866
   else:ob.data.size=.339;ob.location.z=2.135
  if isletter:bpy.context.view_layer.update()
  if isletter or any(bas.startswith(t) for t in ('Enamel sign posts','Station enamel board','Functional station board','Printed cream border','Enamel sign screw')):ob.matrix_world=xf@ob.matrix_world
 # Face of the stopped clock now addresses the same walk route as the station sign. Original 4:20 hands/indices retained.
 cx=-2.05;cy=5.6;cz=2.90;iv=mat('Clock antique ivory','#e9ddbd',.46);ink=mat('Clock charcoal print','#294044',.74);brass=mat('Clock rim spun brass','#a68e65',.32,.57)
 for ob in bpy.data.objects:
  if ob.name.startswith('Clock cream face'):ob.data.materials[0]=iv
 def torus(name,y,rad,wire,m):
  bpy.ops.mesh.primitive_torus_add(major_segments=80,minor_segments=10,location=(cx,y,cz),rotation=(RAD(90),0,0),major_radius=rad,minor_radius=wire);o=bpy.context.object;o.name=name;o.data.materials.append(m)
  for poly in o.data.polygons:poly.use_smooth=True
  relocate(o,collection('EP02 • Clock detailing'));return o
 torus('Clock bead hammered brass',cy-.113,.447,.0125,brass);torus('Clock fine rehaut',cy-.116,.408,.0035,ink)
 for k in range(60):
  if k%5==0:continue
  ang=k*math.pi/30;ob=block('Clock minute tick',(.005,.007,.018),(cx+.375*math.sin(ang),cy-.119,cz+.375*math.cos(ang)),ink);ob.rotation_euler.y=ang
 for tx,tz,ts in [(0,.274,'12'),(.268,0,'3'),(-.263,0,'9'),(0,-.263,'6')]:
  ob=flat(ts,(cx+tx,cy-.125,cz+tz),.108,ink);ob.name='Clock dial numeral '+ts
 bpy.context.view_layer.update()
 cf=Matrix.Translation((cx,cy,0))@Matrix.Rotation(RAD(-43),4,'Z')@Matrix.Translation((-cx,-cy,0))
 for ob in list(bpy.data.objects):
  n=ob.name.lower()
  if any(k in n for k in ('clock post','clock housing','clock cream face','hour mark','stopped at 4:20','clock arbor','clock bead','clock fine rehaut','clock minute tick','clock dial numeral')):ob.matrix_world=cf@ob.matrix_world
 cyl('Clock pedestal on platform',.144,.076,(cx,cy,.388),ink);cyl('Clock pedestal neck',.098,.152,(cx,cy,.484),ink)
 for dx in (-.072,.072):
  for dy in (-.072,.072):cyl('Clock foot bolt',.014,.014,(cx+dx,cy+dy,.428),brass)
 # True recess surveyed by source ray at y=9.663, x=-.85…+.35, below transom 3.09m, sill z=.896.
 # Reinstated one timber door in the original opening, set back 19cm from brickwork. Real thickness and little wear, no luminous (fake) glass.
 frame=mat('Station restored timber frame','#7d8981',.71);panel=mat('Quiet sage door paint','#687c75',.70);bead=mat('Door bead worn sage','#87958a',.64);glass=mat('Non-emissive cool transom glass','#687e88',.32,.16);iron=mat('Door pull oxide','#817968',.42,.51)
 x=-.252;wall=9.605
 block('Original vestibule door',(1.178,.047,2.145),(x,wall,1.974),panel,bev=.009)
 for dx in (-.587,.587):block('Recess timber jamb',(.051,.08,2.884),(x+dx,wall-.013,2.342),frame,bev=.008)
 for zz in (.932,3.051,3.745):block('Transom and sill frame',(1.208,.082,.058),(x,wall-.013,zz),bead,bev=.006)
 for dx in (-.225,.225):
  for zz in (1.428,2.385):
   block('Recessed door panel field',(.396,.021,.743),(x+dx,wall-.026,zz),panel,bev=.014)
   for ox in (-.199,.199):block('Door moulding upright',(.026,.016,.742),(x+dx+ox,wall-.047,zz),bead,bev=.006)
   for oz in (-.361,.361):block('Door moulding crossbar',(.393,.016,.024),(x+dx,wall-.047,zz+oz),bead,bev=.006)
 block('Transom glazing',(1.125,.019,.616),(x,wall,3.396),glass)
 for dx in (-.195,.195):block('Glazing bar',(.033,.024,.626),(x+dx,wall-.024,3.398),frame)
 block('Handle backplate',(.066,.023,.18),(x+.39,wall-.051,1.939),iron,bev=.009);tube('Return door pull',[(x+.41,wall-.06,1.965),(x+.41,wall-.10,1.965),(x+.30,wall-.10,1.965)],.013,iron)
 # The sky remains unchanged. This large low-energy sky bounce is local to the original recess, not a grade or emission hack.
 lamp('Local sky return in entrance',(-.45,7.74,3.05),(-.25,9.62,2.02),68,(.80,.88,1),2.6)
 # Quiet repeated pavers using existing photographed CC0 albedo; preserve real seams + granular roughness in the near field.
 for ob in bpy.data.objects:
  if ob.name.startswith('Platform pavers'):
   for d in ob.data.uv_layers.active.data:
    u,v=d.uv;d.uv=((u-.363)/1.52*1.17+.363,(v-.131)/1.52*1.17+.131)
 m=next((m for m in bpy.data.materials if m.name.startswith('CC0 platform stone')),None)
 if m:
  nt=m.node_tree;pr=nt.nodes['Principled BSDF'];src=pr.inputs['Base Color'].links[0].from_socket;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.22;mix.inputs[2].default_value=lm('#a7a49b');nt.links.new(src,mix.inputs[1]);nt.links.new(mix.outputs[0],pr.inputs['Base Color'])
  for no in nt.nodes:
   if no.type=='NORMAL_MAP':no.inputs['Strength'].default_value=.17
 bpy.context.view_layer.update()
def diagnostic_clay():
 # EEVEE 4.3.2 silently ignored view-layer.material_override in V1. Replace actual surface shader inputs,
 # retaining leaf-card alpha, world/light/camera and all silhouette geometry. Restore all links and values exactly.
 changes=[]
 for m in bpy.data.materials:
  if not m.use_nodes:continue
  nt=m.node_tree
  for node in nt.nodes:
   if node.type!='BSDF_PRINCIPLED':continue
   for k,val in [('Base Color',lm('#afada2')),('Roughness',.84),('Metallic',0.),('Coat Weight',0.),('Emission Strength',0.),('Transmission Weight',0.),('Normal',None)]:
    ip=node.inputs.get(k)
    if not ip:continue
    old_src=ip.links[0].from_socket if ip.is_linked else None;old_val=getattr(ip,'default_value',None)
    if hasattr(old_val,'__len__'):old_val=tuple(old_val)
    changes.append((nt,ip,old_src,old_val))
    for link in list(ip.links):nt.links.remove(link)
    if val is not None:ip.default_value=val
 def restore():
  for nt,ip,src,val in changes:
   if val is not None:ip.default_value=val
   if src is not None:nt.links.new(src,ip)
 return restore
def verify_clay_pixels(out):
 import numpy as np
 def rgb(name):
  im=bpy.data.images.load(str((out/name).resolve()),check_existing=False);a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);a=a.reshape((-1,4))[::19,:3].copy();bpy.data.images.remove(im);return a
 d=float(np.mean(np.abs(rgb('B-check-clay-mid.png')-rgb('B-golden-034.png'))));assert d>.018,('EEVEE clay not distinct from beauty',d);return d

def illum(s,sta,sky):
 look('bright');nt=s.world.node_tree;en=next(n for n in nt.nodes if n.type=='TEX_ENVIRONMENT');en.image=bpy.data.images.load(str(sky),check_existing=True);next(n for n in nt.nodes if n.type=='MAPPING').inputs['Rotation'].default_value[2]=RAD(-106)
 sun=next(x for x in bpy.data.objects if x.type=='LIGHT' and x.data.type=='SUN');sun.rotation_euler=Vector((10,20,-28)).to_track_quat('-Z','Y').to_euler();sun.data.energy=4.3;sun.data.color=(1,.86,.73);s.view_settings.exposure=.25
 for ob in sta:
  for mt in ob.data.materials:
   if mt and mt.use_nodes and (gr:=mt.node_tree.nodes.get('Guide Look Saturation')):gr.inputs['Value'].default_value=1.20;gr.inputs['Saturation'].default_value=1.15
def classify(n):
 groups=[('facade',['Nieborowice']),('bench',['Bench','bench slat','Curved iron','Back rest bracket']),('houses',['Real trackside cottage']),('paving',['Platform pavers']),('clock',['Clock','clock','Hour mark','Stopped at']),('sign',['Station enamel','station board','GA ĐÈO','ĐỘ CAO','cream border']),('station canopy',['Canopy','Station iron','Eaves','Structural','Awning','Standing seam']),('ridge',['Icosphere','Decor Tree','Cây phố']),('open track',['Rail','Sleeper'])]
 return next((cat for cat,keys in groups if any(k in n for k in keys)),n.split('.')[0] if n=='Sky' else 'other')
def evidence(s,c,n,f):
 s.frame_set(f);s.camera=c;bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();fr=c.data.view_frame(scene=s);lo=[min(v[i] for v in fr) for i in (0,1)];hi=[max(v[i] for v in fr) for i in (0,1)];cnt=Counter()
 for yy in range(34):
  for xx in range(20):
   uv=[lo[i]+(hi[i]-lo[i])*((xx+.5)/20,(yy+.5)/34)[i] for i in (0,1)];dr=(c.matrix_world.to_3x3()@Vector((*uv,fr[0].z))).normalized();hit=s.ray_cast(dep,c.location,dr,distance=180);cnt[classify(hit[4].name if hit[0] else 'Sky')]+=1
 refs={'clock':(-2.05,5.41,2.90),'name/height':(1.4,5.78,2.02),'closest_oak_seat':(-3.4,5.95,.81),'column_foot':(-.98,6.79,.35),'village':(18.5,10.8,2.5)}
 if bpy.data.objects.get('Clock pedestal on platform'):refs['name/height']=(1.325,6.114,2.02)
 proj={k:[round(q,4) for q in world_to_camera_view(s,c,Vector(v))] for k,v in refs.items()}
 return {'frame':f,'eye_above_platform_m':round(c.location.z-ground(c.location.x,c.location.y,z_start=.91,collection_name=G),4),'pitch_deg':round(math.degrees(math.asin((c.matrix_world.to_quaternion()@Vector((0,0,-1))).z)),3),'projected_uv_bottom_up_and_depth_m':proj,'geometry_visibility_pct':{k:round(v*100/(20*34),1) for k,v in cnt.items()},'ground_contacts_m':{k:round(z-ground(x,y,z_start=.70,collection_name=G),5) for k,x,y,z in [('column plinth',-.98,6.79,.35),('bench bolted flange',-4,5.84,.35),('drain lower face',-3.05,5.07,.3495)]}}
def main():
 pa=argparse.ArgumentParser();pa.add_argument('--mode',choices=['check','stills','motion'],required=True);pa.add_argument('--out',type=Path,required=True);pa.add_argument('--sky',type=Path,required=True);pa.add_argument('--public-asset-root',type=Path);a=pa.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(exist_ok=True,parents=True)
 if a.mode!='check':assert os.getenv('GITHUB_ACTIONS')=='true','All image generation is reserved for GitHub Actions.'
 assert hashlib.sha256(a.sky.read_bytes()).hexdigest()=='fd94c84997b8a3c353b62c2125a9b44e19509956986a126e472684432a02d798'
 if a.public_asset_root:
  import common,reference_world,lighting
  for mod in (common,reference_world,lighting):mod.AS=a.public_asset_root.resolve()
 bpy.ops.wm.read_factory_settings(use_empty=True);M.clear();s=bpy.context.scene;render_settings(s,True);s.render.use_overwrite=True;s.render.use_placeholder=False;s.render.use_file_extension=True;s.render.resolution_percentage=50 if a.mode!='motion' else 25
 sta=scaled_station();illum(s,sta,a.sky);cue=json.loads((E/'cue/scale-cue.json').read_text());n=cue['frames'];mid=(n+1)//2
 # The sole shot moves naturally along the platform, 32cm in 2.8s. Same framing, sky, lights, contrast and FOV in A and B.
 z=ground(-5.96,3.64,z_start=1,collection_name=G);eye=(-5.96,3.64,z+1.54);tar=(5.67,9.57,2.20);end=(-5.64,3.65,z+1.54);t2=(5.98,9.58,2.20);c=camera('GA-DEO-MAY — same camera A/B',eye,tar,26);c.data.dof.use_dof=False;camera_path(c,[(1,eye,tar),(n,end,t2)])
 mark_shots(s,{'fps':24,'frames':n,'shots':[{'shot':'EMPTY_EP02_STATION_CLUE','frame_in':1,'camera':c.name}]});s.camera=c
 def still(name,f):
  s.frame_set(f);s.camera=c;s.render.filepath=str(a.out/(name+'.png'));bpy.ops.render.render(write_still=True)
 p={'entry':'e2/golden_station.py -> human_scale.scaled_station -> station.station -> common.gltf, scene helpers + shared build_full.render_settings, lighting.look, animation.camera_path/mark_shots; align_words/resolve_plan verified by CI.','commit':os.getenv('GITHUB_SHA'),'run':os.getenv('GITHUB_RUN_ID'),'blender':bpy.app.version_string,'fps':24,'wordcue':cue,'no_people':True,'sun_energy':4.3,'exposure':.25,'lens':26,'dof':False,'static_environment_moving_camera':True}
 p['A_middle']=evidence(s,c,n,mid)
 if a.mode=='stills':still('A-control-same-camera',mid)
 wood=details(a.out/'assets');correction(wood);assert not any(o.type=='ARMATURE' for o in bpy.context.scene.objects)
 p['B_samples']=[evidence(s,c,n,f) for f in (1,mid,n)]
 for q in p['B_samples']:
  assert abs(q['eye_above_platform_m']-1.54)<.015 and abs(q['pitch_deg'])<5 and all(abs(v)<.006 for v in q['ground_contacts_m'].values()),q
 p['scale_anchors_m']={'seat_top_to_walk_surface':.46,'canopy_plinth_lintel':3.51,'clock_face_diameter':.854,'rail_axis_spacing':1.46}
 (a.out/'geometry.json').write_text(json.dumps(p,indent=2,ensure_ascii=False));print('GOLDEN_GEOMETRY',json.dumps(p['B_samples'][1],ensure_ascii=False),flush=True)
 if a.mode=='stills':
  # Inspect structure independently from surface color. Suppress texture only, not light placement or geometry.
  restore=diagnostic_clay();still('B-check-clay-mid',mid);restore()
  # Geometry and lighting fixed. Isolate real texture channels: color-only wood → color+roughness+normal.
  pr=wood.node_tree.nodes['Principled BSDF'];was={i:pr.inputs[i].links[0].from_socket for i in ('Normal','Roughness')};nt=wood.node_tree
  for key in was:nt.links.remove(pr.inputs[key].links[0])
  still('B-check-oak-albedo-mid',mid)
  for key,src in was.items():nt.links.new(src,pr.inputs[key])
  for f in (1,mid,n):still('B-golden-%03d'%f,f)
  p['actual_clay_to_beauty_linear_rgb_mean_abs']=verify_clay_pixels(a.out);(a.out/'geometry.json').write_text(json.dumps(p,indent=2,ensure_ascii=False))
 if a.mode=='motion':
  s.render.filepath=str(a.out/'f_');bpy.ops.render.render(animation=True)
if __name__=='__main__':main()

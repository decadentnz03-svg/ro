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
 wood=details(a.out/'assets');assert not any(o.type=='ARMATURE' for o in bpy.context.scene.objects)
 p['B_samples']=[evidence(s,c,n,f) for f in (1,mid,n)]
 for q in p['B_samples']:
  assert abs(q['eye_above_platform_m']-1.54)<.015 and abs(q['pitch_deg'])<5 and all(abs(v)<.006 for v in q['ground_contacts_m'].values()),q
 p['scale_anchors_m']={'seat_top_to_walk_surface':.46,'canopy_plinth_lintel':3.51,'clock_face_diameter':.854,'track_gauge':1.46}
 (a.out/'geometry.json').write_text(json.dumps(p,indent=2,ensure_ascii=False));print('GOLDEN_GEOMETRY',json.dumps(p['B_samples'][1],ensure_ascii=False),flush=True)
 if a.mode=='stills':
  # Inspect structure independently from surface color. Suppress texture only, not light placement or geometry.
  clay=mat('Diagnostic warm gray clay','#afada2',.87);bpy.context.view_layer.material_override=clay;still('B-check-clay-mid',mid);bpy.context.view_layer.material_override=None
  # Geometry and lighting fixed. Isolate real texture channels: color-only wood → color+roughness+normal.
  pr=wood.node_tree.nodes['Principled BSDF'];was={i:pr.inputs[i].links[0].from_socket for i in ('Normal','Roughness')};nt=wood.node_tree
  for key in was:nt.links.remove(pr.inputs[key].links[0])
  still('B-check-oak-albedo-mid',mid)
  for key,src in was.items():nt.links.new(src,pr.inputs[key])
  for f in (1,mid,n):still('B-golden-%03d'%f,f)
 if a.mode=='motion':
  s.render.filepath=str(a.out/'f_');bpy.ops.render.render(animation=True)
if __name__=='__main__':main()

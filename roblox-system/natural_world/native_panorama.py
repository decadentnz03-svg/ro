"""Native Pine Forest proof. Append the author's whole main_scene and retain its geography.
Only trusted adapter Python, native Blender nodes and licensed source PBR; no new town/terrain/tree primitives.
The standalone shared gate accepts actual geometry evidence, including GN instance groups and mesh attribute regions.
"""
from pathlib import Path
import sys,os,json,math,hashlib,statistics,random
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
from mathutils.geometry import interpolate_bezier
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'06_qa'/'cinematic'))
import gate
from capture import render_visible
from collision import collision_report
src,out,req=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
request=json.loads(req.read_text());pin=json.loads(Path(__file__).with_name('source-pin.json').read_text())
assert gate.sha(src)==pin['scene_sha256']
def dump(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=2))
def vv(v):return [round(float(x),6) for x in v]
def bounds(pts):
 assert pts,'actual geometry bounds missing'
 return [min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]
def bbox_corners(lo,hi):return [Vector((x,y,z)) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]
def marker(s,*x):print(s,*x,flush=True)
source_url='https://polyhaven.com/collections/pine_forest/'
studio='Rob Tuytel and Poly Haven contributors'
marker('APPEND_AUTHORED_MAIN_SCENE',src.name)
# Native imported scene only; inactive factory context avoids evaluating all scatter before setting author resource controls.
with bpy.data.libraries.load(str(src),link=False) as (fr,to):
 assert 'main_scene' in fr.scenes
 to.scenes=['main_scene']
s=to.scenes[0];assert s is not None
assert s.camera and s.camera.name=='Camera1' and s.render.engine=='CYCLES'
terrain=s.objects['terrain_main'];path=s.objects['path'];river=s.objects['river_water'];cam=s.camera
assert len(s.objects)>=140 and len(terrain.data.vertices)==16641 and s.unit_settings.scale_length==1.0
marker('NATIVE_SOURCE_APPENDED',s.name,len(s.objects),s.render.engine)
changes={'density':[],'viewport_render_branch':[],'twig_lod':[],'texture_repair':[],'static_lod_anchor':[],'native_tree_lod':[]}
# Linux path repair; source Windows backslash paths are not valid on the Linux runner.
lod_root=Path('/tmp/pine-lod-textures')
for image in bpy.data.images:
 if image.source!='FILE' or image.packed_file or image.packed_files:continue
 p=image.filepath.replace('\\','/');basename=Path(p).name
 original=src.parent/'textures'/basename
 derived=lod_root/basename
 assert original.is_file() and derived.is_file(),'Missing exact archive map: '+image.name+' '+p
 old=image.filepath;image.filepath=str(derived)
 changes['texture_repair'].append({'image':image.name,'source_path':old,'original':str(original.relative_to(src.parent)),'derived':basename})
# Artist's source density sockets; low-res resources are a documented adaptation, not invented scattering.
m=terrain.modifiers['terrain'];group=m.node_group
controls={q.name:q.identifier for q in group.interface.items_tree if q.item_type=='SOCKET' and q.in_out=='INPUT'}
# Ground-cover tiny pieces greatly reduced; keep several species and lower branch/sapling count rather than proxy shapes.
new_values={'cover':.28,'rocks':.14,'branches':.12,'moss':.32,'fern':.28,'fir':.006,
 'fir_tree_M':.008,'fir_tree_S':.008,'pine':.009,'pine_trees_M':.014,'pine_tree_S':.014,
 'tree_trunk':.12,'dead_tree':.04,'grass':.24,'river_rocks_s':.48,'river_rocks_b':.24,'tree_roots':.28}
for base,val in new_values.items():
 for suffix in ('_render','_VP'):
  key=controls[base+suffix];old=m[key];m[key]=float(val)
  changes['density'].append({'artist_socket':base+suffix,'key':key,'source':old,'adapted':val})
# Pin author "Is Viewport" switches to the render output so evaluated QA sees actual textured meshes, not source editor proxies.
for ng in bpy.data.node_groups:
 if ng.bl_idname!='GeometryNodeTree':continue
 for n in list(ng.nodes):
  if n.bl_idname!='GeometryNodeIsViewport':continue
  for socket in n.outputs:
   for lk in list(socket.links):
    dst=lk.to_socket
    if not hasattr(dst,'default_value'):raise RuntimeError('Cannot bind authored render branch '+ng.name+' '+lk.to_node.name)
    dest_name=lk.to_node.name+':'+dst.name
    ng.links.remove(lk);dst.default_value=False if dst.type=='BOOLEAN' else 0.0
    changes['viewport_render_branch'].append({'group':ng.name,'node':dest_name,'source':'Is Viewport','pinned_render_branch':False})
# Use source's original baked pine twig mesh variants instead of nested procedural needles for scene density.
# No replacement tree geometry created. Both large and medium pine trees still use the author's native trunk and branch generator.
native_twigs=bpy.data.collections.get('pine_twigs')
if native_twigs:
 baked=[o for o in native_twigs.objects if o.type=='MESH' and len(o.data.polygons)>100]
 if len(baked)>=4:
  lod=bpy.data.collections.new('NATIVE_PINE_TWIG_MESH_LOD')
  for o in baked:lod.objects.link(o)
  for ng in bpy.data.node_groups:
   if ng.bl_idname!='GeometryNodeTree':continue
   for n in ng.nodes:
    if n.bl_idname=='GeometryNodeCollectionInfo':
     sock=n.inputs.get('Collection');old=sock.default_value if sock else None
     if old and old.name in ('pine_twigs','pine_twigs.001'):
      changes['twig_lod'].append({'group':ng.name,'node':n.name,'source_collection':old.name,'real_baked_source_meshes':[o.name for o in baked]})
      sock.default_value=lod
# Further native source mesh LOD to stay below the standard runner RAM after A reached 10,284 MiB
# before any rendering. Preserve the original twig mesh mapping/materials, source tree trunks/branch
# generator and real variations; no cone/card/viewport proxy tree is introduced.
twig_names=set()
for cname in ('NATIVE_PINE_TWIG_MESH_LOD','fir_twigs_main','fir_twigs_tip'):
 col=bpy.data.collections.get(cname)
 if not col:continue
 for o in col.objects:
  if o.type!='MESH' or o.name in twig_names or len(o.data.polygons)<900:continue
  twig_names.add(o.name);md=o.modifiers.new('Native mesh sampling LOD','DECIMATE');md.ratio=.28
  changes['native_tree_lod'].append({'native_twig':o.name,'source_faces':len(o.data.polygons),'decimate_ratio':.28,'source_materials':[m.name for m in o.data.materials if m]})
for o in bpy.data.objects:
 if o.type!='CURVE':continue
 for md in o.modifiers:
  if md.type!='NODES' or md.node_group is None:continue
  group_name=md.node_group.name
  if not group_name.startswith(('scots_pine_','silver_fir','pine_sapling_medium','fir_sapling_medium')):continue
  iface={q.name:q.identifier for q in md.node_group.interface.items_tree if q.item_type=='SOCKET' and q.in_out=='INPUT'}
  for name,factor,minimum in [('branch_density',.72,.02),('branch_res',.70,4),('trunk_circle_res',.84,8)]:
   if name not in iface or iface[name] not in md:continue
   key=iface[name];before=md[key];after=max(minimum,before*factor);after=int(round(after)) if isinstance(before,int) else float(after);md[key]=after
   changes['native_tree_lod'].append({'native_tree':o.name,'source_group':group_name,'artist_socket':name,'before':before,'after':after})
# Freeze the artist's camera-dependent density/LOD field in the middle of the two connected source
# zones. This invisible empty is not landscape geometry and has no renderable surface.
anchor=bpy.data.objects.new('SOURCE_STATIC_LOD_ANCHOR',None);s.collection.objects.link(anchor)
anchor.location=(-13.0,-31.0,2.2);anchor.empty_display_size=.3;anchor.hide_render=True
for ng in bpy.data.node_groups:
 if ng.bl_idname!='GeometryNodeTree':continue
 for n in ng.nodes:
  if n.bl_idname!='GeometryNodeObjectInfo':continue
  sock=n.inputs.get('Object')
  if sock and sock.default_value==cam:
   sock.default_value=anchor
   changes['static_lod_anchor'].append({'group':ng.name,'node':n.name,'source_reference':cam.name,'frozen_anchor':anchor.name,'anchor_xyz':vv(anchor.location)})
assert len(changes['static_lod_anchor'])>=10,'Expected real source camera distance bindings not found'
# Keep exact terrain path/river native node geometry, source materials, HDRI, authored camera object and placed ruins.
terrain.modifiers['Subdivision'].levels=1;terrain.modifiers['Subdivision'].render_levels=1
s.render.use_simplify=True;s.render.simplify_subdivision=1;s.render.simplify_subdivision_render=1
s.cycles.device='CPU';s.cycles.samples=int(request.get('samples',16));s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.12
s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=4;s.cycles.volume_bounces=0
if hasattr(s.cycles,'texture_limit_render'):s.cycles.texture_limit_render='2048'
s.render.use_persistent_data=False;s.render.threads_mode='FIXED';s.render.threads=4
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
cam.animation_data_clear();cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(68)/2));cam.data.dof.use_dof=False;cam.data.clip_start=.08;cam.data.clip_end=300
if hasattr(cam.data,'shift_x'):cam.data.shift_x=0;cam.data.shift_y=0
# Artist world look retained except optional separately recorded B art setting, if ever authorized.
if request.get('look_adjustments'):raise RuntimeError('Unknown look edit; require explicit separately audited source adapter')
# Preposition source camera near same authored path before activation because the source scatter uses its camera position.
cam.location=(2.37,-24.17,2.0);cam.rotation_euler=Vector((1,0,-.06)).to_track_quat('-Z','Y').to_euler()
dump('source-adapter-receipt.json',{'source':pin,'source_scene':s.name,'original_scene_object_count':len(s.objects),'engine':s.render.engine,'version':bpy.app.version_string,'source_native_geometry':['terrain_main','path','river_bed','river_water','montaigle_ruins_01','montaigle_ruins_02','montaigle_ruins_03'],'source_collections':[c.name for c in s.collection.children],'derived_node_edits':changes,'render':{'size':[270,480],'samples':s.cycles.samples,'native_camera':'Camera1','texture_max_dimension':1536,'source_surface_subdiv':1,'original_lighting':s.world.name,'view_transform':s.view_settings.view_transform,'source_look':s.view_settings.look},'scope':'environment-only; native source scene; no characters/audio'})
marker('ACTIVATE_NATIVE_SCENE',s.name,'density controls',len(changes['density']),'render pins',len(changes['viewport_render_branch']))
bpy.context.window.scene=s
s.frame_set(1)
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
marker('NATIVE_EVALUATION_READY',s.name)
# Real path spline 2 from bank into the author-placed Montaigle ruins. No invented path or station mesh.
spline=path.data.splines[2];assert spline.type=='BEZIER'
raw=[p for p in spline.bezier_points]
# The authoring curve is an input-only object and may not have an evaluated matrix_world in this
# view layer. A raycast missed; an input-only curve may have an unevaluated world matrix. Explicitly use authored basis.
# Native inventory confirmed path is unparented; matrix_basis is the true authored local/world transform.
assert path.parent is None
path_xform=path.matrix_basis.copy()
marker('NATIVE_PATH_TRANSFORM',vv(path.location),'basis',vv(path_xform.translation),'evaluated_matrix_world',vv(path.matrix_world.translation))
assert abs(path_xform.translation.x-110.93542)<.01 and abs(path_xform.translation.y+18.83106)<.01
path_points=[]
for a,b in zip(raw,raw[1:]):
 path_points.extend(path_xform@q for q in interpolate_bezier(a.co,a.handle_right,b.handle_left,b.co,16))
kdt=KDTree(len(path_points))
for i,v in enumerate(path_points):kdt.insert(Vector((v.x,v.y,0)),i)
kdt.balance()
def evaluated_ground_mesh():
 e=terrain.evaluated_get(deps);me=e.to_mesh()
 try:
  assert me and len(me.vertices)>1000 and len(me.polygons)>1000,'No actual mesh generated by native terrain graph'
  points=[e.matrix_world@v.co for v in me.vertices];faces=[tuple(f.vertices) for f in me.polygons]
  lo,hi=bounds(points)
  marker('ACTUAL_TERRAIN_MESH',len(points),len(faces),vv(lo),vv(hi),'native xform',vv(e.matrix_world.translation))
  return BVHTree.FromPolygons(points,faces,all_triangles=False),lo,hi,len(points),len(faces)
 finally:e.to_mesh_clear()
ground_bvh,ground_lo,ground_hi,ground_nv,ground_nf=evaluated_ground_mesh()
def ground_at(x,y):
 assert ground_lo[0]-.01<=x<=ground_hi[0]+.01 and ground_lo[1]-.01<=y<=ground_hi[1]+.01,'Authored spline outside actual native mesh bounds: '+str((x,y))
 loc,normal,_,dist=ground_bvh.ray_cast(Vector((x,y,ground_hi[2]+20)),Vector((0,0,-1)),ground_hi[2]-ground_lo[2]+40)
 assert loc is not None,'Evaluated native terrain world BVH missed actual path station '+str((x,y))
 assert normal.z>.08,'Actual source path surface has invalid support normal'
 marker('ACTUAL_SOURCE_GROUND',vv(loc),vv(normal))
 return loc
poses=[]
for i,(idx,yaw,why,zone) in enumerate([(1,8,'look over the original winding river from the trail bank','bank'),(2,276,'look along downstream river and layered conifer forest','bank'),(3,160,'climbing the same trail toward the native scanned stone ruins','ruin'),(4,83,'return view over the sloping woodland from the original ruin approach','ruin')],1):
 p=path_xform@raw[idx].co;g=ground_at(p.x,p.y)
 # Actual measured player-level eye, no aerial miniature view; slightly down to retain the foreground path.
 eye=g+Vector((0,0,1.78));ang=math.radians(yaw);v=Vector((math.cos(ang),math.sin(ang),-.12)).normalized()
 poses.append({'id':f'P{i:02}','frame':1,'zone':zone,'eye':vv(eye),'target':vv(eye+v*25),'fov':68,'why':why,'ground':vv(g),'source_spline':2,'source_control_index':idx})
marker('ACTUAL_AUTHORED_PATH_STATIONS',[(p['id'],p['eye'],p['zone']) for p in poses])
# Actual evaluated source geometry: path region on terrain_main uses native path attribute/curve, not a separate fabricated board.
# Tree and far layer roles bind to real GN instances / actual terrain region, never to non-rendering proxy bbox.
T='terrain_main';P='terrain_main::path-region';H='terrain_main::far-terrain';V='terrain_main::native-vegetation';W='river_water'
lands=[o.name for o in s.objects if o.name.startswith('montaigle_ruins_')]
defs=[(T,'terrain'),(P,'path'),(H,'horizon'),(V,'vegetation'),(W,'water')]+[(q,'landmark') for q in lands]
layout=[{'object':n,'role':role,'asset_key':pin['scene_sha256']+':'+n,'source_url':source_url,'license':'CC0-1.0','author':studio} for n,role in defs]
zones=[{'id':'bank','purpose':'original near-river path approach','anchor_object':'path:spline2:control1'},{'id':'ruin','purpose':'continuing genuine path into the elevated Montaigle ruins','anchor_object':'path:spline2:control4'}]
env={'kind':'outdoor','biome':'temperate pine/fir woodland with authored natural river and scanned ruins','terrain_reason':'native uneven 200 metre terrain distorted by source path and river modifiers; no relief or water rebuilt','required_features':['terrain','horizon','vegetation','path','water'],'connections':[{'from':'bank','to':'ruin','object':P}],'panoramas':[{k:v for k,v in q.items() if k not in ('ground','source_spline','source_control_index')} for q in poses],'precedents':[{'id':'USFS-contour','title':'US Forest Service Trail Maintenance and Construction Notebook, contour trail','url':'https://www.fs.usda.gov/sites/default/files/fs_media/fs_document/trail-maintenance-notebook.pdf#page=65','observed_on':'2026-12-29','kind':'terrain','decisions':[{'id':'contour-path','observation':'A contour trail follows the natural hillside shape rather than an arbitrary straight ribbon.','design':'Use source spline 2 and its terrain path deformation, following bank to elevated ruin approach.','objects':[P,T],'zones':['bank','ruin'],'connections':[{'from':'bank','to':'ruin'}]}]},{'id':'Hoh-rainforest','title':'NPS Hoh Rain Forest Area brochure, natural river and layered forests','url':'https://www.nps.gov/olym/planyourvisit/hoh-rain-forest-area-brochure.htm','observed_on':'2026-12-29','kind':'observational','decisions':[{'id':'river-forest-layer','observation':'A natural river meanders, cutting forest banks and leaving gravel bars; logs, existing capes and tree layers supply depth.','design':'Preserve the source river flow, existing uneven terrain and native artist tree/ground scatter on both sides.','objects':[W,V,H],'zones':['bank','ruin'],'connections':[]}]}]}
manifest={'avatar_height_units':1.85,'fps':24,'frames':1,'places':[{'id':'pine','family':'natural_source_forest','layout':layout,'zones':zones,'ground_objects':[T],'environment':env}]}
dump('world-plan.json',manifest);dump('source-path-anchors.json',{'source_curve':'path','spline_index':2,'author_curve_world_matrix':[vv(row) for row in path_xform],'actual_ground_mesh':{'vertices':ground_nv,'faces':ground_nf,'lo':vv(ground_lo),'hi':vv(ground_hi)},'ground_raycast':poses,'meters_per_unit':1.0,'avatar_calibration_m':1.85})
# Evaluate actual foreground foliage and terrain, with collision checks on solid geometry only.
# Source fog is a pure participating volume, not a physical wall. Verify shader topology before excluding its box.
def pure_volume(o):
 if o.type!='MESH' or not o.data.materials:return False
 used=[mat for mat in o.data.materials if mat]
 if not used:return False
 for mat in used:
  if not mat.use_nodes:return False
  outs=[n for n in mat.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
  if not outs or any(n.inputs['Surface'].is_linked or not n.inputs['Volume'].is_linked for n in outs):return False
 return True
volume_exclusions={o.name for o in s.objects if pure_volume(o)}
def physical_visible(o):
 return render_visible(o) and o.name not in volume_exclusions
def is_plant(name):
 n=name.lower()
 return any(k in n for k in ('pine','fir_','silver_fir','fern','grass','moss','tree_trunk','dead_tree','roots')) and 'proxy' not in n
def real_original(o):return getattr(o,'original',o)
def sample_even(seq,maximum):
 if len(seq)<=maximum:return seq
 return [seq[round(i*(len(seq)-1)/(maximum-1))] for i in range(maximum)]
def original_points(o):
 e=o.evaluated_get(deps);me=e.to_mesh()
 try:
  if me and len(me.vertices)>0:
   stride=max(1,len(me.vertices)//2500)
   return [e.matrix_world@me.vertices[i].co for i in range(0,len(me.vertices),stride)]
  return [e.matrix_world@Vector(v) for v in e.bound_box]
 finally:e.to_mesh_clear()
def terrain_regions():
 eo=terrain.evaluated_get(deps);me=eo.to_mesh();mf=eo.matrix_world
 assert me and len(me.vertices)>1000
 try:
  pts=[mf@v.co for v in me.vertices]
  attr=me.attributes.get('path')
  path_pts=[]
  # Actual mesh corridor around the authored path spline, and actual channel value if available.
  native_attr={'present':attr is not None,'domain':attr.domain if attr else None,'data_type':attr.data_type if attr else None,'near_samples':[]}
  for i,p in enumerate(pts):
   _,j,d=kdt.find(Vector((p.x,p.y,0)))
   # Only vertices near same source spline, not all the surrounding terrain.
   if d<=2.6:
    path_pts.append(p)
    if attr and attr.domain=='POINT' and len(attr.data)==len(pts) and len(native_attr['near_samples'])<24:
     q=attr.data[i];val=getattr(q,'color',getattr(q,'value',None))
     try:val=vv(val)
     except (TypeError,ValueError):val=float(val) if val is not None else None
     native_attr['near_samples'].append({'position':vv(p),'channel':val,'distance_to_source_spline':round(d,4)})
  far_pts=[p for p in pts if min(math.hypot(p.x-q['ground'][0],p.y-q['ground'][1]) for q in poses)>=36]
  assert len(path_pts)>20 and len(far_pts)>100
  return {T:pts,P:path_pts,H:far_pts},native_attr
 finally:eo.to_mesh_clear()
def collect_vegetation():
 # Aggregate actual evaluated authored-render GN instances by real vegetation source names.
 # Never use hidden library proxy objects as evidence.
 rng=random.Random(8209);count=0;pts=[];examples=[];sig_xor=0;sig_sum=0;lo=[float('inf')]*3;hi=[-float('inf')]*3
 for inst in deps.object_instances:
  e=inst.object;name=real_original(e).name
  if not inst.is_instance or e.type not in ('MESH','CURVE') or not is_plant(name):continue
  parent=real_original(inst.parent) if inst.parent is not None else real_original(e)
  if not physical_visible(parent):continue
  # Avoid retaining thousands of sub-leaf bboxes; only substantial vegetation geometry.
  bb=[inst.matrix_world@Vector(v) for v in e.bound_box]
  blo,bhi=bounds(bb);dim=[bhi[i]-blo[i] for i in range(3)]
  if max(dim)<.55:continue
  count+=1
  entry_hash=int.from_bytes(hashlib.sha256(json.dumps([name,list(inst.persistent_id),[vv(row) for row in inst.matrix_world]],separators=(',',':')).encode()).digest(),'big')
  sig_xor^=entry_hash;sig_sum=(sig_sum+entry_hash)%(2**256)
  for i in range(3):lo[i]=min(lo[i],blo[i]);hi[i]=max(hi[i],bhi[i])
  c=sum(bb,Vector())/len(bb)
  # Deterministic reservoir of actual source geometry world points.
  if len(pts)<2800:pts.extend([c,bb[0],bb[6]])
  else:
   h=rng.randrange(count)
   if h<933:pts[h*3:h*3+3]=[c,bb[0],bb[6]]
  if len(examples)<20:examples.append({'native_object':name,'persistent_id':list(inst.persistent_id),'parent':parent.name,'bounds':[vv(blo),vv(bhi)]})
 assert count>10,'No actual authored-render vegetation instances captured'
 return pts,[lo,hi],count,examples,f'{count}:{sig_xor:064x}:{sig_sum:064x}'
def ray_visible(eye,p,allowed):
 d=p-eye;length=d.length
 if length<.006:return True
 unit=d.normalized();start=eye.copy()
 for _ in range(24):
  rem=(p-start).dot(unit)
  if rem<=.015:return True
  hit,loc,normal,ix,obj,matrix=s.ray_cast(deps,start,unit,distance=rem+.06)
  if not hit:return True
  origin=real_original(obj)
  if (p-loc).length<.12:return True
  if origin.name in allowed or (V in allowed and is_plant(origin.name)):return True
  if not physical_visible(origin):start=loc+unit*.04;continue
  return False
 return False
def evidence_for(role,name,vertices):
 # Sample actual evaluated source vertices/instance points; coordinate projection based on active camera.
 eye=cam.matrix_world.translation.copy();onscreen=[]
 for p in sample_even(vertices,1600):
  uv=world_to_camera_view(s,cam,p)
  if uv.z>0 and -.02<=uv.x<=1.02 and -.02<=uv.y<=1.02:
   onscreen.append((p,uv))
 if not onscreen:return {'object':name,'role':role,'visible':False,'bbox':None,'depth_studs':0.0,'screen_points':0}
 allowed={name}
 if name in (P,H,T):allowed={T}
 actual=[]
 # Visually significant sample points, not a declared planned bounding rectangle alone.
 for p,uv in sample_even(onscreen,80):
  if ray_visible(eye,p,allowed):actual.append((p,uv))
 if not actual:return {'object':name,'role':role,'visible':False,'bbox':None,'depth_studs':0.0,'screen_points':len(onscreen),'visible_points':0}
 # Geometric conservative visibility proxy: bounds of actual visible projected points.
 bb=[max(0,min(v.x for p,v in actual)),max(0,1-max(v.y for p,v in actual)),min(1,max(v.x for p,v in actual)),min(1,1-min(v.y for p,v in actual))]
 # Small exact visible region may project as line; retain real bbox only.
 return {'object':name,'role':role,'visible':True,'bbox':vv(bb),'depth_studs':round(statistics.median([(p-eye).length/(1.85/5) for p,uv in actual]),4),'screen_points':len(onscreen),'visible_points':len(actual)}
actual={'producer':'blender-environment-v1','source_commit':os.environ.get('GITHUB_SHA'),'blender_version':bpy.app.version_string,'manifest_digest':gate.digest(manifest),'layouts':{},'panoramas':[]}
layout_bounds={};first_vegetation_sig=None;geom_evidence={'source_scene':s.name,'volume_not_physical':sorted(volume_exclusions),'bindings':{'terrain':T,'path':{'mesh':T,'curve':'path','spline':2,'region':'actual evaluated mesh vertices within 2.6m of native source spline; native path attribute sampled if retained'},'horizon':{'mesh':T,'region':'actual far terrain vertices >=36m from all selected path station grounds'},'vegetation':{'emitter':T,'binding':'actual depsgraph rendered mesh/curve instance group (no proxy), source names and matrices'},'water':W,'landmarks':lands},'panoramas':[]}
for pose in poses:
 eye=Vector(pose['eye']);target=Vector(pose['target'])
 cam.location=eye;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 s.render.filepath=str(out/(pose['id']+'.png'))
 marker('ACTUAL_NATIVE_RENDER_BEGIN',pose['id'],vv(cam.location))
 bpy.ops.render.render(write_still=True)
 img=out/(pose['id']+'.png');assert img.is_file() and img.stat().st_size>2000
 marker('ACTUAL_NATIVE_RENDER_END',pose['id'],img.stat().st_size)
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 groups,path_attr=terrain_regions()
 vpts,vbounds,nplants,vexamples,vegetation_sig=collect_vegetation();groups[V]=vpts
 if first_vegetation_sig is None:first_vegetation_sig=vegetation_sig
 assert vegetation_sig==first_vegetation_sig,'Actual native vegetation object-instance transforms changed among camera views; no persistent-world pass'
 for n in [W,*lands]:groups[n]=original_points(s.objects[n])
 for n,vs in groups.items():
  bb=vbounds if n==V else bounds(vs)
  if n not in layout_bounds:layout_bounds[n]=[list(bb[0]),list(bb[1])]
  else:
   layout_bounds[n][0]=[min(a,b) for a,b in zip(layout_bounds[n][0],bb[0])]
   layout_bounds[n][1]=[max(a,b) for a,b in zip(layout_bounds[n][1],bb[1])]
 ctx=[evidence_for(role,n,groups[n]) for n,role in defs]
 check=collision_report(s,deps,cam.matrix_world.translation,1.85/5,cam,True,physical_visible)
 forward=(cam.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()
 cf=cam.data.view_frame(scene=s);fov=math.degrees(2*math.atan(max(abs(v.y/v.z) for v in cf)))
 actual['panoramas'].append({'id':pose['id'],'place':'pine','zone':pose['zone'],'frame':1,'actor_count':sum(o.type=='ARMATURE' and not o.hide_render for o in s.objects),'scene_token':str(s.as_pointer()),'camera_collision':check['blocked'],'camera_collision_detail':check,'camera':{'pos':vv(cam.matrix_world.translation),'forward':vv(forward),'fov':round(fov,5)},'context':ctx,'image':img.name,'sha256':gate.sha(img)})
 geom_evidence['panoramas'].append({'id':pose['id'],'actual_instance_count':nplants,'native_instance_geometry_signature':vegetation_sig,'native_instance_examples':vexamples,'native_path_attribute':path_attr,'terrain_points':len(groups[T]),'path_region_points':len(groups[P]),'far_terrain_points':len(groups[H]),'camera_height_m':1.78,'role_context':ctx})
 actual['layouts']={'pine':{'objects':[{'object':n,'lo':vv(layout_bounds[n][0]),'hi':vv(layout_bounds[n][1])} for n,role in defs],'zone_positions':{'bank':poses[0]['ground'],'ruin':poses[3]['ground']}}}
 dump('world-actual.json',actual);dump('native-geometry-evidence.json',geom_evidence)
 marker('ACTUAL_NATIVE_GATE_ROW',pose['id'],'camera collision',check,'native plant instances',nplants,'roles',[q['role'] for q in ctx if q['visible']])
assert len(actual['panoramas'])==4
marker('NATIVE_WORLD_PROOF_COMPLETE',len(actual['panoramas']))

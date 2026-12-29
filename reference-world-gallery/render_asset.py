import bpy, sys, os, json, math, hashlib, pathlib
from mathutils import Vector
asset, model, out = sys.argv[sys.argv.index('--')+1:]
spec=json.loads(pathlib.Path("reference-world-gallery/manifest.json").read_text())[asset]
out=pathlib.Path(out).resolve(); out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(model))
s=bpy.context.scene; s.unit_settings.system='METRIC'
bpy.context.view_layer.update()
objs=[o for o in s.objects if o.type=='MESH']
if not objs: raise RuntimeError('No imported mesh')
bb=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
lo=Vector(tuple(min(v[i] for v in bb) for i in range(3))); hi=Vector(tuple(max(v[i] for v in bb) for i in range(3))); center=(hi+lo)*.5; extent=hi-lo
s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=3; s.cycles.glossy_bounces=3; s.cycles.transmission_bounces=3
s.render.threads_mode='FIXED'; s.render.threads=4
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'; s.render.resolution_percentage=100; s.render.film_transparent=False
try: s.view_settings.view_transform='Khronos PBR Neutral'
except: s.view_settings.view_transform='Standard'
s.view_settings.look='None'; s.view_settings.exposure=-.1; s.view_settings.gamma=1.0
s.world=bpy.data.worlds.new('Common daylight / original imported assets')
s.world.use_nodes=True; wn=s.world.node_tree.nodes; wl=s.world.node_tree.links; wn.clear()
output=wn.new('ShaderNodeOutputWorld'); bg=wn.new('ShaderNodeBackground'); sky=wn.new('ShaderNodeTexSky'); sky.sky_type='NISHITA'; sky.sun_disc=False; sky.sun_elevation=math.radians(45); sky.sun_rotation=math.radians(230); sky.altitude=.1; bg.inputs['Strength'].default_value=.32
wl.new(sky.outputs['Color'],bg.inputs['Color']); wl.new(bg.outputs['Background'],output.inputs['Surface'])
sun=bpy.data.lights.new('Neutral midday review','SUN'); sun.energy=2.8; sun.angle=math.radians(2.0)
so=bpy.data.objects.new('Neutral midday review',sun); s.collection.objects.link(so); so.rotation_euler=(math.radians(24),math.radians(-32),math.radians(26))
camd=bpy.data.cameras.new('Native asset review'); camera=bpy.data.objects.new('Native asset review',camd); s.collection.objects.link(camera); s.camera=camera; camd.clip_start=.08; camd.clip_end=max(1500,extent.length*5); camd.dof.use_dof=False; camd.type='PERSP'
def pose(location,target,lens,sensor_fit='HORIZONTAL'):
 camera.location=Vector(location); camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler(); camd.lens=lens; camd.sensor_fit=sensor_fit; camd.sensor_width=36; camd.sensor_height=36
def save(name,w,h):
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(out/(name+'.png'))
 camera_pose={'location':[float(v) for v in camera.location],'rotation':[float(v) for v in camera.rotation_euler],'lens':camd.lens,'width':w,'height':h}
 bpy.ops.render.render(write_still=True)
 camera_pose['sha256']=hashlib.sha256((out/(name+'.png')).read_bytes()).hexdigest()
 return camera_pose
# Shoot true eye height above source terrain, preserved original map.
dep=bpy.context.evaluated_depsgraph_get()
x,y=spec['eye_xy']; ground_top=float(lo.z)
grounds=[o for o in objs if o.name.startswith(spec['ground_name'])]
ray=Vector((x,y,hi.z+50)); ray_dir=Vector((0,0,-1))
hits=[]
for o in grounds:
 inv=o.matrix_world.inverted(); hit,p,n,i=o.evaluated_get(dep).ray_cast(inv@ray,(inv.to_3x3()@ray_dir).normalized())
 if hit: hits.append((o.matrix_world@p).z)
if hits: ground_top=max(hits)
else:
 hit,p,n,i,o,mat=s.ray_cast(dep,ray,ray_dir); ground_top=p.z if hit else max(lo.z,0)
eye=Vector((x,y,ground_top+1.65)); target=Vector(spec['look'])
if asset=='alpine': target.z=max(target.z,eye.z+12)
if asset=='lake': target.z=max(target.z,eye.z+3)
pose(eye,target,24.0,'VERTICAL')
qa={'asset':asset,'title':spec['title'],'source':spec['source'],'license':'CC BY 4.0','author':'vinish.dev','license_url':'https://creativecommons.org/licenses/by/4.0/','model_sha256':spec['sha256'],'mesh_objects':len(objs),'images':len(bpy.data.images),'materials':len(bpy.data.materials),'bbox':[list(lo),list(hi)],'source_geometry_unchanged':True,'render_engine':s.render.engine,'blender':bpy.app.version_string,'samples':s.cycles.samples,'eye_height_m':1.65,'ground_cast_z':ground_top,'run_id':os.environ.get('GITHUB_RUN_ID'),'source_commit':os.environ.get('GITHUB_SHA'),'scope':'Asset inspection only; not a stylistic pass or final production environment','cameras':{}}
qa['cameras']['ground']=save('ground',540,960)
(out/'qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
# Aerial establishing view: keep whole original world bounded; this is diagnostic, not final cinematic scale.
v=Vector((.72,-1.0,.95)).normalized()
dist=max(extent.x,extent.y,extent.z)*1.85
if asset=='alpine': v=Vector((.45,-1,.7)).normalized()
pose(center+v*dist,center,48.0)
# Ensure all actual corners project within frame via perspective fit.
from bpy_extras.object_utils import world_to_camera_view
s.render.resolution_x=960;s.render.resolution_y=540
for _ in range(15):
 bpy.context.view_layer.update()
 xy=[world_to_camera_view(s,camera,c) for c in bb]
 if min(q.x for q in xy)>=.045 and max(q.x for q in xy)<=.955 and min(q.y for q in xy)>=.045 and max(q.y for q in xy)<=.955: break
 dist*=1.14; pose(center+v*dist,center,48.0)
qa['cameras']['overview']=save('overview',960,540)
(out/'qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))

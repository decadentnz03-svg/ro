"""Render only EP01's golden environment via the same build_full/ep01_world pipeline."""
import argparse,bpy,hashlib,json,math,sys,time
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ep01_world as W
from ep01_golden_style import apply,P,TARGET,EYE
from build_full import render_settings
from common import material,bbox,ground
p=argparse.ArgumentParser()
p.add_argument('--out',type=Path,required=True);p.add_argument('--pass',dest='mode',choices=['clay','albedo','diffuse','beauty','preflight','motion'],required=True)
p.add_argument('--resolution',type=int,default=60);p.add_argument('--samples',type=int,default=8);p.add_argument('--slide',type=float,default=0)
p.add_argument('--start',type=int,default=1);p.add_argument('--end',type=int,default=72)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
s,cam=W.build(include_cast=False);meta=apply(s,cam,a.slide);render_settings(s,True)
s.render.resolution_percentage=a.resolution;s.eevee.taa_render_samples=a.samples;s.eevee.use_raytracing=False;s.render.use_motion_blur=False;s.render.film_transparent=False
assert len(W.ACTORS)==0
windowfactor=bpy.data.materials["storefront_1"].node_tree.nodes["Window mood factor"].inputs[1].default_value
if abs(windowfactor)>1e-7:raise RuntimeError("DAY golden cannot emit amber light from windows")
s.render.image_settings.file_format='PNG'
s.render.fps=24
meta.update(engine=s.render.engine,blender=bpy.app.version_string,mode=a.mode,render=[s.render.resolution_x,s.render.resolution_y,a.resolution],samples=a.samples,raytracing=s.eevee.use_raytracing,motion_blur=s.render.use_motion_blur,DOF=cam.data.dof.use_dof,view_transform=s.view_settings.view_transform,exposure=s.view_settings.exposure,fps=s.render.fps,actors=0,day_window_emission_factor=windowfactor,source_commit='Provided by GitHub Actions metadata')
col=bpy.data.collections['03 • Dad electrical shop'];lo,hi=bbox(list(col.objects));meta['hero_bbox_m']=[list(lo),list(hi)]
pts=[world_to_camera_view(s,cam,Vector((x,y,z))) for x in [lo.x,hi.x] for y in [hi.y] for z in [lo.z,hi.z]];meta['projected_face_01']={'x':[min(x.x for x in pts),max(x.x for x in pts)],'y_top':[1-max(x.y for x in pts),1-min(x.y for x in pts)]}
try:meta['camera_ground_m']=ground(cam.location.x,cam.location.y,3,W.GROUND)
except ValueError:meta['camera_ground_m']=None
if a.mode=='clay':
 # Eevee NEXT does not honor all view-layer material overrides. Assign actual neutral
 # material slots to all scene geometry, including the instanced tree source, in diagnostic only.
 clay=material('A · Neutral clay','#b6b6b6',.83);seen=set()
 for ob in bpy.data.objects:
  if ob.type not in ('MESH','FONT','CURVE','SURFACE','META') or ob.data in seen:continue
  seen.add(ob.data);ob.data.materials.clear();ob.data.materials.append(clay)
  if ob.type=='MESH':
   for poly in ob.data.polygons:poly.material_index=0
 meta['actual_clay_geometry_data_count']=len(seen)
 assert meta['actual_clay_geometry_data_count']>30
elif a.mode=='albedo':
 # Preserve material's base colour texture path while disabling shading, only in diagnostic.
 for m in list(bpy.data.materials):
  if not m.use_nodes:continue
  n=m.node_tree.nodes;l=m.node_tree.links
  pr=next((x for x in n if x.type=='BSDF_PRINCIPLED'),None)
  out=next((x for x in n if x.type=='OUTPUT_MATERIAL'),None)
  if pr is None or out is None:continue
  em=n.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1
  if pr.inputs['Base Color'].is_linked:l.new(pr.inputs['Base Color'].links[0].from_socket,em.inputs['Color'])
  else:em.inputs['Color'].default_value=pr.inputs['Base Color'].default_value
  l.new(em.outputs[0],out.inputs['Surface'])
elif a.mode=='diffuse':
 # Isolate shadow/light response, no normal or specular changes across other tests.
 for m in list(bpy.data.materials):
  if not m.use_nodes:continue
  for pr in (x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'):
   for sock in ['Normal','Specular IOR Level','Metallic']:
    for link in list(pr.inputs[sock].links):m.node_tree.links.remove(link)
   pr.inputs['Specular IOR Level'].default_value=0;pr.inputs['Metallic'].default_value=0
a.out.mkdir(parents=True,exist_ok=False);meta['objects']=len(bpy.data.objects)
if a.mode=='motion':
 # Environment-only 3s moving look proof, not full episode. Each shard uses same
 # absolute 1..72 camera trajectory and frozen camera/lens/world, no audio.
 assert 1<=a.start<=a.end<=72
 s.frame_start=a.start;s.frame_end=a.end
 cam.animation_data_clear()
 for fr,dx in [(1,-.42),(36,0),(72,.42)]:
  cam.location=EYE+Vector((dx,0,0));cam.rotation_euler=(TARGET-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.keyframe_insert(data_path='location',frame=fr);cam.keyframe_insert(data_path='rotation_euler',frame=fr)
 for fc in cam.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 s.render.filepath=str(a.out/'f_######');s.render.use_placeholder=False;s.frame_set(a.start)
 t=time.monotonic();bpy.ops.render.render(animation=True);meta['render_seconds']=time.monotonic()-t
 expected=[a.out/('f_%06d.png'%f) for f in range(a.start,a.end+1)]
 missing=[str(p) for p in expected if not p.is_file() or p.stat().st_size<32]
 if missing:raise RuntimeError('Missing frames: '+str(missing))
 meta['motion']={'start':a.start,'end':a.end,'fps':24,'path':'linear horizontal 0.84m slide looking at door','frames_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in expected}}
elif a.mode!='preflight':
 path=a.out/(a.mode+'.png');s.render.filepath=str(path);t=time.monotonic();bpy.ops.render.render(write_still=True);meta['render_seconds']=time.monotonic()-t;meta['png_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
(a.out/'qa.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2));print('GOLDEN_QA',json.dumps(meta,ensure_ascii=False),flush=True)

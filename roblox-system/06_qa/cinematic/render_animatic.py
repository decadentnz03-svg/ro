"""Mandatory real Blender low-res animatic entry point.
Adapter built once; each frame pose evaluated, captured and rendered, one actual video.
Run inside Blender: see README.vi.md. No tool/user token or private source upload.
"""
import argparse,importlib.util,pathlib,sys,json,subprocess,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from gate import *
from captions import emit
from capture import Collector,environment_snapshot,world_layout,collision_report,rounded,ob
from prop_capture import PropAudit
from mathutils import Vector
import math
import bpy
p=argparse.ArgumentParser()
p.add_argument('--manifest',required=True,type=Path);p.add_argument('--words',required=True,type=Path)
p.add_argument('--voice',required=True,type=Path);p.add_argument('--source-root',required=True,type=Path)
p.add_argument('--out',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
m=load(a.manifest);w=load(a.words);r=validate_plan(m,w)
if r.errors:raise RuntimeError(json.dumps(r.obj(),ensure_ascii=False))
root=a.source_root.resolve()
commit=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
adapter=(root/m['adapter']).resolve()
if root not in adapter.parents:raise RuntimeError('adapter outside source checkout')
sp=importlib.util.spec_from_file_location('cinematic_episode_adapter',adapter);module=importlib.util.module_from_spec(sp);sys.path.insert(0,str(adapter.parent));sp.loader.exec_module(module)
scene=module.build(m)
if not isinstance(scene,bpy.types.Scene) or scene!=bpy.context.scene:raise RuntimeError('build(manifest) must return the active actual place-owning scene, built once')
n=m['frames'];out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);raw=out/'frames';raw.mkdir()
scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=25;scene.render.fps=24
scene.eevee.taa_render_samples=2;scene.eevee.use_raytracing=False;scene.render.use_motion_blur=False;scene.render.image_settings.file_format='PNG';scene.render.use_overwrite=False;scene.render.use_placeholder=False
props=PropAudit(m,root)
c=Collector(m,commit)
for f in range(1,n+1):
 scene.frame_set(f);module.pose(scene,f,at(m['beats'],f),at(m['shots'],f));bpy.context.view_layer.update()
 props.scan(scene,f)
 c.capture(scene,f);scene.render.filepath=str(raw/('f_%06d.png'%f));bpy.ops.render.render(write_still=True)
 if not (raw/('f_%06d.png'%f)).is_file():raise RuntimeError('missing actual rendered frame')
c.finish(out/'telemetry.json')
tel=load(out/'telemetry.json');tel['prop_proof']=props.finish('animatic',range(1,n+1));write(out/'telemetry.json',tel)
# World-level actual environment-only panoramas from same physical map and pose adapter.
panodir=out/'panoramas';panodir.mkdir();panos=[];layouts={}
world_props=PropAudit(m,root,catalog=props.catalog)
for pdef in m['places']:
 for q in pdef['environment']['panoramas']:
  f=q['frame'];scene.frame_set(f);module.pose(scene,f,at(m['beats'],f),at(m['shots'],f));bpy.context.view_layer.update()
  if bpy.context.scene!=scene or scene.get('cinematic_place')!=pdef['id']:raise RuntimeError('panorama did not activate actual persistent place')
  original_camera=scene.camera;hidden={}
  for e in m['entities']:
   if e['kind']!='actor':continue
   for key in ('root_object','projection_object','head_object','pose_object','face_object'):
    x=ob(e[key])
    for child in [x,*x.children_recursive]:
     if child.name not in hidden:hidden[child.name]=child.hide_render
     child.hide_render=True
  data=bpy.data.cameras.new('World-pano-'+q['id']);cam=bpy.data.objects.new(data.name,data);scene.collection.objects.link(cam)
  cam.location=q['eye'];cam.rotation_euler=(Vector(q['target'])-cam.location).to_track_quat('-Z','Y').to_euler();data.sensor_fit='VERTICAL';data.sensor_height=36;data.lens=18/math.tan(math.radians(q['fov']/2));data.dof.use_dof=False;scene.camera=cam
  bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();eye=cam.matrix_world.translation;fw=(cam.matrix_world.to_3x3()@Vector((0,0,-1))).normalized();stud=m['avatar_height_units']/5
  world_props.scan(scene,pdef['id']+':'+q['id'])
  context=environment_snapshot(scene,deps,cam,pdef,stud);layouts[pdef['id']]=world_layout(pdef,deps)
  file=panodir/(pdef['id']+'-'+q['id']+'.png');scene.render.filepath=str(file);bpy.ops.render.render(write_still=True)
  check=collision_report(scene,deps,eye,stud,cam,True)
  panos.append(dict(id=q['id'],place=pdef['id'],zone=q['zone'],frame=f,actor_count=sum(not bpy.data.objects[x].hide_render for x in hidden),scene_token=str(scene.as_pointer()),camera_collision=check['blocked'],camera_collision_detail=check,camera=dict(pos=rounded(eye),forward=rounded(fw),fov=q['fov']),context=context,image=str(file.relative_to(out)),sha256=sha(file)))
  scene.camera=original_camera;bpy.data.objects.remove(cam,do_unlink=True)
  for name,value in hidden.items():bpy.data.objects[name].hide_render=value
write(out/'world.json',{'producer':'blender-environment-v1','source_commit':commit,'manifest_digest':digest(m),'panoramas':panos,'layouts':layouts,'prop_proof':world_props.finish('world',[p['id']+':'+q['id'] for p in m['places'] for q in p['environment']['panoramas']],require_all=False)})
# Same voice clock, every frame; no generated/added music.
emit(w,out/'captions.srt')
# Word captions occupy lower third; motion metrics crop upper 73%.
cap=str(out/'captions.srt').replace('\\','/').replace(':','\\:').replace("'","\\'")
style="FontName=DejaVu Sans,FontSize=18,Bold=1,Outline=2,Shadow=1,Alignment=2,MarginV=62"
subprocess.run(['ffmpeg','-v','error','-framerate','24','-start_number','1','-i',str(raw/'f_%06d.png'),'-i',str(a.voice.resolve()),'-map','0:v:0','-map','1:a:0','-frames:v',str(n),'-vf',"subtitles='"+cap+"':force_style='"+style+"'",'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-af','apad','-t',f'{n/24:.6f}',str(out/'animatic.mp4')],check=True)
write(out/'execution.json',{'kind':'actual-blender-animatic','source_commit':commit,'github_run_id':os.environ.get('GITHUB_RUN_ID'),'renderer':scene.render.engine,'blender':bpy.app.version_string,'frames':n,'fps':24,'size':[270,480],'voice_sha256':sha(a.voice),'manifest_sha256':sha(a.manifest),'words_sha256':sha(a.words),'telemetry_sha256':sha(out/'telemetry.json'),'world_sha256':sha(out/'world.json'),'captions_sha256':sha(out/'captions.srt'),'preview_sha256':sha(out/'animatic.mp4')})
print('ACTUAL_FULL_ANIMATIC',out/'animatic.mp4',flush=True)

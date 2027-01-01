"""Actual GH only: internal same exact source n244 one sample, Eevee TAA16/540; restore native64/100/no save."""
import bpy as b,sys,os,json,hashlib,math,time
from pathlib import Path
from mathutils import Vector as V
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();rd=lambda p:json.loads(Path(p).read_text())
root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);plan=rd(root/'scene-diagnostic-plan.json');ad=rd(out/'scene-diagnostic-admission.json');rt=rd(out/'actual-runtime.json');env=os.environ
assert env.get('GITHUB_ACTIONS')=='true' and env.get('RUNNER_ENVIRONMENT')=='github-hosted' and env.get('GITHUB_REPOSITORY')==plan['repository'] and env.get('GITHUB_REF')==plan['branch'] and rt['run_id']==int(env['GITHUB_RUN_ID']) and rt['commit']==env['GITHUB_SHA'] and rt['runner']==env['RUNNER_NAME']
assert ad['status']=='INTERNAL_SPEED_BENCHMARK_ONLY' and H(b.data.filepath)==ad['native_sha256']==plan['native_sha256'] and ad['plan_sha256']==H(root/'scene-diagnostic-plan.json') and ad['runtime_sha256']==H(out/'actual-runtime.json')and ad['actual_snapshot_sha256']==H(out/'actual-one-frame-stock.json')
S=b.context.scene;R=S.render;S.frame_set(105);b.context.view_layer.update();assert R.resolution_percentage==100 and [R.resolution_x,R.resolution_y]==[1080,1920]and S.eevee.taa_render_samples==64 and R.engine=='BLENDER_EEVEE_NEXT' and R.fps==30 and R.fps_base==1
def source_state(scene):
 assert scene==S and scene.frame_current==105 and scene.camera.name=='S02 03 · Mama schmilzt'
 deps=b.context.evaluated_depsgraph_get();c=scene.camera.evaluated_get(deps);q=c.matrix_world.to_quaternion();nt=b.data.objects['Mom | Head'].active_material.node_tree;vals=[float(nt.nodes[f'S02 reversible Mama selector MISC{x:04d}'].inputs[0].default_value)for x in [47,126]];im=nt.nodes['S02 actual MISC0126 PNG source'].image
 assert vals==[0.0,1.0] and hashlib.sha256(im.packed_file.data).hexdigest()=='0b39a2bb7f58f8d8700b4a664bb55612095a7231960dcbdd83ed2a1195be19a8'
 assert not b.data.objects['Mom | Head'].evaluated_get(deps).hide_render and all(o.evaluated_get(deps).hide_render for x in ['CAT03','SISTER03 · jüngere Schwester']for o in b.data.objects[x].children_recursive)
 fx=sorted(o.name for o in scene.objects if o.name.startswith(('S02 DE-CH Caption ','S02 source affection heart ','S02 source melt seat lobe ','S02 source mint front drip '))and not o.evaluated_get(deps).hide_render)
 assert set(x for x in fx if x.startswith('S02 DE-CH Caption '))=={'S02 DE-CH Caption 239 INS outline','S02 DE-CH Caption 239 INS white'}and sum(x.startswith('S02 source affection heart ')for x in fx)==8
 v={'camera':c.name,'position':list(c.matrix_world.translation),'forward':list(q@V((0,0,-1))),'up':list(q@V((0,1,0))),'lens':c.data.lens,'actual_source_Misc126':vals,'actual_source_fx':fx,'object_count':len(scene.objects)}
 ref=ad['native_camera'];assert math.dist(v['position'],ref['position'])<1e-5 and math.dist(v['forward'],ref['forward'])<1e-5 and math.dist(v['up'],ref['up'])<1e-5 and abs(v['lens']-ref['lens'])<1e-5
 return v
source=source_state(S);base={'percentage':R.resolution_percentage,'render_samples':S.eevee.taa_render_samples,'viewport_samples':S.eevee.taa_samples,'format':R.image_settings.file_format,'mode':R.image_settings.color_mode,'depth':R.image_settings.color_depth,'filepath':R.filepath}
R.resolution_percentage=50;S.eevee.taa_render_samples=16;R.image_settings.file_format='PNG';R.image_settings.color_mode='RGB';R.image_settings.color_depth='8';R.use_file_extension=True
def state(scene):
 assert R.resolution_percentage==50 and S.eevee.taa_render_samples==16 and S.eevee.taa_samples==base['viewport_samples']and [R.resolution_x,R.resolution_y]==[1080,1920] and R.engine=='BLENDER_EEVEE_NEXT'
 return {'source':source_state(scene),'effective_resolution':[540,960],'temporary_eevee_render_samples':16}
before=state(S);assert before['source']==source;events=[]
def pre(scene,*_):events.append(['render_pre',state(scene)])
def post(scene,*_):events.append(['render_post',state(scene)])
b.app.handlers.render_pre.append(pre);b.app.handlers.render_post.append(post)
p=out/'n244-taa16.png';assert not p.exists();R.filepath=str(p.resolve());t=time.perf_counter();b.ops.render.render(write_still=True,scene=S.name);elapsed=time.perf_counter()-t
after=state(S);assert before==after and events==[['render_pre',before],['render_post',before]]and p.is_file()and p.stat().st_size>0
b.app.handlers.render_pre.remove(pre);b.app.handlers.render_post.remove(post)
R.resolution_percentage=base['percentage'];S.eevee.taa_render_samples=base['render_samples'];R.image_settings.file_format=base['format'];R.image_settings.color_mode=base['mode'];R.image_settings.color_depth=base['depth'];R.filepath=base['filepath']
assert S.eevee.taa_render_samples==64 and R.resolution_percentage==100 and source_state(S)==source and H(b.data.filepath)==plan['native_sha256']
r={'schema':1,'scope':'INTERNAL REVIEW-ONLY SPEED BENCHMARK; not stock/raw/visual production approval','native_sha256':plan['native_sha256'],'source_sha256':plan['source_sha256'],'output_ordinal':244,'source_ordinal':488,'source_pts':124928,'blender_frame':105,'time_base':'1/15360','run_id':rt['run_id'],'job_id':rt['job_id'],'rendered_frames':1,'actual_png_sha256':H(p),'actual_png_bytes':p.stat().st_size,'file':p.name,'temporary_resolution_percentage':50,'temporary_eevee_render_samples':16,'native_eevee_render_samples_restored':S.eevee.taa_render_samples,'native_resolution_percentage_restored':R.resolution_percentage,'render_elapsed_seconds':elapsed,'source_camera_and_scene_same_before_after':True,'render_lifecycle':events,'actual_approved_R6_image_sha256':plan['actual_approved_R6_image_sha256']}
(out/'actual-scene-diagnostic-receipt.json').write_text(json.dumps(r,indent=2)+'\n');print('Actual one benchmark render seconds',elapsed,flush=True)

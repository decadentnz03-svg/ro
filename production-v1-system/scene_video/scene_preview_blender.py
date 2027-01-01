"""Actual 540p original-camera review lane. Full stock job locked first; no stock raw, no native save."""
import bpy as b,sys,os,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
rd=lambda p:json.loads(Path(p).read_text())
root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);s=b.context.scene;r=s.render;env=os.environ
p=rd(out/'preview-worker-plan.json');rt=rd(out/'actual-runtime.json');bind=rd(out/'runner-binding.json');job=rd(root/'job.json');spec=job['spec'];clock=rd(root/'source-clock.json');stock=rd(root/'native-actual.json')
assert p['purpose']=='actual_full_scene_540p_review_only_not_v11_lock' and p['resolution']==[540,960]
assert env.get('GITHUB_ACTIONS')=='true' and env.get('RUNNER_ENVIRONMENT')=='github-hosted' and env.get('GITHUB_REPOSITORY')==rt['repository'] and env.get('GITHUB_REF')==rt['branch'] and env.get('GITHUB_SHA')==rt['workflow_commit'] and env.get('GITHUB_RUN_ID')==str(rt['run_id']) and env.get('GITHUB_RUN_ATTEMPT')==str(rt['run_attempt']) and env.get('RUNNER_NAME')==rt['runner_name'] and env.get('GITHUB_JOB')==rt['job_key']
assert H(Path(b.data.filepath))==p['native_sha256'] and H(root/'job.json')==p['stock_job_sha256']==bind['job_sha256'] and H(root/'source-clock.json')==p['source_clock_sha256'] and H(root/'native-actual.json')==p['stock_snapshot_sha256'] and H(out/'actual-runtime.json')==p['runtime_sha256'] and H(out/'runner-binding.json')==p['binding_sha256']
assert all(H(root/k)==v for k,v in job['files'].items()) and spec['resolution']==[1080,1920] and spec['output_ordinals']==[0,169] and spec['stage']=='V1.1' and spec['episode']=='JFCH02' and spec['scene']=='sky01' and spec['engine']=='CYCLES' and spec['blender_first_frame']==1
worker=Path(__file__).resolve().parent.parent/'blender_worker.py';assert H(worker)==job['tools']['worker']
ns={};exec(worker.read_text().split('args=sys.argv[sys.argv.index("--")+1:]')[0],ns)
ns['native_dependency_paths'](b,{(root/k).resolve()for k in job['files']})
assert r.engine=='CYCLES' and [r.resolution_x,r.resolution_y]==[1080,1920] and r.resolution_percentage==100 and r.fps==30 and r.fps_base==1 and not r.use_border and not r.use_multiview and not(r.use_sequencer and s.sequence_editor is not None and len(s.sequence_editor.sequences_all)>0)
def camera(scene):
 assert scene==s and scene.camera is not None
 cam=scene.camera;qu=cam.matrix_world.to_quaternion()
 return {'scene':s.name,'frame':s.frame_current,'camera':cam.name,'type':cam.data.type,'position':list(cam.matrix_world.translation),'forward':list(qu@V((0,0,-1))),'up':list(qu@V((0,1,0))),'lens':cam.data.lens,'engine':r.engine,'resolution':[r.resolution_x,r.resolution_y],'resolution_percentage':r.resolution_percentage,'scene_object_count':len(s.objects)}
r.resolution_percentage=50;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=60;r.use_file_extension=True
frames={};events=[];q=out/'preview-frames';q.mkdir(exist_ok=False)
def pre(scene,*_):events.append(('render_pre',camera(scene)))
def post(scene,*_):events.append(('render_post',camera(scene)))
b.app.handlers.render_pre.append(pre);b.app.handlers.render_post.append(post)
try:
 for n in p['allowed_ordinals']:
  assert type(n) is int and 0<=n<=169 and n+1>=s.frame_start and n+1<=s.frame_end and str(n)not in frames
  s.frame_set(n+1);b.context.view_layer.update();before=camera(s);ref=stock['cinematic'][str(n)]['camera'];source=clock['output_to_source_ordinal'][n]
  assert before['camera']==ref['active'] and before['type']==ref['type'] and before['frame']==n+1 and before['resolution_percentage']==50 and math.dist(before['position'],ref['position'])<1e-5 and math.dist(before['forward'],ref['forward'])<1e-5 and math.dist(before['up'],ref['up'])<1e-5 and abs(before['lens']-ref['lens'])<1e-5
  path=q/f'preview_{n:08d}.png';assert not path.exists();r.filepath=str(path.resolve());events.clear()
  b.ops.render.render(write_still=True,scene=s.name)
  after=camera(s);assert before==after and events==[('render_pre',before),('render_post',before)] and path.is_file()and path.stat().st_size>0
  frames[str(n)]={'ordinal':n,'blender_frame':n+1,'source_ordinal':source,'source_pts':clock['source_pts'][source],'time_base':clock['time_base'],'camera_before':before,'camera_after':after,'render_pre':events[0][1],'render_post':events[1][1],'filename':path.name,'file_sha256':H(path),'bytes':path.stat().st_size}
  print('ACTUAL_GHA_540_REVIEW_ONLY_FRAME',n,n+1,source,path.stat().st_size,flush=True)
finally:
 b.app.handlers.render_pre.remove(pre);b.app.handlers.render_post.remove(post);r.resolution_percentage=100
assert H(Path(b.data.filepath))==p['native_sha256'] and H(root/'job.json')==p['stock_job_sha256'] and set(map(int,frames))==set(p['allowed_ordinals'])
receipt={**{k:p[k]for k in ('schema','purpose','native_sha256','stock_snapshot_sha256','stock_job_sha256','runtime_sha256','binding_sha256')},'frames':frames,'preview_resolution':[540,960],'native_resolution_restored_in_memory':True,'native_saved':False,'stock_production_raw_created':False}
(out/'actual-preview-lifecycle.json').write_text(json.dumps(receipt,indent=2)+'\n')

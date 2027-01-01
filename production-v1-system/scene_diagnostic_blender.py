"""Render exactly one actual original scene camera on authorized GitHub hosted diagnostic lane."""
import bpy as b,sys,os,json,hashlib,math
from pathlib import Path
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);plan=json.loads((root/'scene-diagnostic-plan.json').read_text());ad=json.loads((out/'scene-diagnostic-admission.json').read_text());rt=json.loads((out/'actual-runtime.json').read_text());env=os.environ
assert env.get('GITHUB_ACTIONS')=='true' and env.get('RUNNER_ENVIRONMENT')=='github-hosted' and env.get('GITHUB_REPOSITORY')==plan['repository'] and env.get('GITHUB_REF')==plan['branch']
assert rt['commit']==env['GITHUB_SHA'] and rt['run_id']==int(env['GITHUB_RUN_ID']) and rt['attempt']==int(env['GITHUB_RUN_ATTEMPT']) and rt['runner']==env['RUNNER_NAME'] and ad['job_id']==rt['job_id']
assert ad['status']=='REVIEW_ONLY_ADMITTED_NO_V11_LOCK' and ad['plan_sha256']==H(root/'scene-diagnostic-plan.json') and ad['actual_snapshot_sha256']==H(out/'actual-one-frame-stock.json') and ad['actual_runtime_sha256']==H(out/'actual-runtime.json')
assert H(Path(b.data.filepath))==plan['native_sha256']==ad['native_sha256']=='e66d52b0017126462df1c40bb2dce82c02850805e23afd773350784fc8a9a6fb'
assert plan['output_ordinal']==244 and plan['blender_frame']==105 and plan['source_ordinal']==488 and plan['render_only_one_png'] is True
s=b.context.scene;s.frame_set(105);b.context.view_layer.update()
def state(scene):
 assert scene==s and scene.frame_current==105 and scene.camera.name=='S02 03 · Mama schmilzt'
 q=scene.camera.matrix_world.to_quaternion()
 from mathutils import Vector as V
 dep=b.context.evaluated_depsgraph_get()
 nt=b.data.objects['Mom | Head'].active_material.node_tree
 vals=[float(nt.nodes[f'S02 reversible Mama selector MISC{x:04d}'].inputs[0].default_value)for x in [47,126]]
 im=nt.nodes['S02 actual MISC0126 PNG source'].image
 assert vals==[0.0,1.0] and hashlib.sha256(im.packed_file.data).hexdigest()=='0b39a2bb7f58f8d8700b4a664bb55612095a7231960dcbdd83ed2a1195be19a8'
 assert not b.data.objects['Mom | Head'].evaluated_get(dep).hide_render
 for r in ['SISTER03 · jüngere Schwester','CAT03']:
  assert all(o.evaluated_get(dep).hide_render for o in b.data.objects[r].children_recursive)
 visible=[o.name for o in scene.objects if not o.evaluated_get(dep).hide_render and o.name.startswith(('S02 source affection heart ','S02 source melt seat lobe ','S02 source mint front drip ','S02 DE-CH Caption '))]
 assert any(x.startswith('S02 source mint front drip ')for x in visible) and any(x.startswith('S02 source affection heart ')for x in visible) and set(x for x in visible if x.startswith('S02 DE-CH Caption '))=={'S02 DE-CH Caption 239 INS outline','S02 DE-CH Caption 239 INS white'}
 return {'actual_genuine_Mom_Misc_states':vals,'actual_Misc126_packed_member_sha256':hashlib.sha256(im.packed_file.data).hexdigest(),'actual_source_effect_and_caption_visible':sorted(visible),'scene':scene.name,'frame':scene.frame_current,'camera':scene.camera.name,'position':list(scene.camera.matrix_world.translation),'forward':list(q@V((0,0,-1))),'up':list(q@V((0,1,0))),'lens':scene.camera.data.lens,'camera_type':scene.camera.data.type,'engine':scene.render.engine,'resolution':[scene.render.resolution_x,scene.render.resolution_y],'resolution_percentage':scene.render.resolution_percentage,'scene_object_count':len(scene.objects)}
before=state(s);ref=ad['native_camera'];assert before['camera_type']==ref['type']=='PERSP' and before['engine']=='BLENDER_EEVEE_NEXT' and before['resolution']==[1080,1920] and before['resolution_percentage']==100
assert math.dist(before['position'],ref['position'])<1e-5 and math.dist(before['forward'],ref['forward'])<1e-5 and math.dist(before['up'],ref['up'])<1e-5 and abs(before['lens']-ref['lens'])<1e-5
events=[]
def pre(scene,*_):events.append({'event':'render_pre','state':state(scene)})
def post(scene,*_):events.append({'event':'render_post','state':state(scene)})
b.app.handlers.render_pre.append(pre);b.app.handlers.render_post.append(post)
p=out/'n244.png';assert not p.exists()
s.render.image_settings.file_format='PNG';s.render.filepath=str(p.resolve())
b.ops.render.render(write_still=True,scene=s.name)
after=state(s)
assert before==after and [r['event']for r in events]==['render_pre','render_post'] and all(r['state']==before for r in events) and p.is_file()and p.stat().st_size>0
assert H(Path(b.data.filepath))==plan['native_sha256']
r={'schema':1,'scope':'ACTUAL ORIGINAL CAMERA SCENE DIAGNOSTIC ONLY; no V1.1 lock or full stock approval','native_sha256':plan['native_sha256'],'source_sha256':plan['source_sha256'],'output_ordinal':244,'blender_frame':105,'source_ordinal':488,'source_pts':124928,'time_base':'1/15360','run_id':rt['run_id'],'job_id':rt['job_id'],'admission_sha256':H(out/'scene-diagnostic-admission.json'),'camera_state':before,'render_lifecycle':events,'camera_and_scene_same_before_after':True,'rendered_frames':1,'actual_png_sha256':H(p),'actual_png_bytes':p.stat().st_size,'file':'n244.png'}
(out/'actual-scene-diagnostic-receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print('Verified one real original-camera still S02 R6 output ordinal 244; no V1.1 lock')

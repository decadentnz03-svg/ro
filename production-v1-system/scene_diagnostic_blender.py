"""Render exactly one actual original scene camera on authorized GitHub hosted diagnostic lane."""
import bpy as b,sys,os,json,hashlib,math
from pathlib import Path
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);plan=json.loads((root/'scene-diagnostic-plan.json').read_text());ad=json.loads((out/'scene-diagnostic-admission.json').read_text());rt=json.loads((out/'actual-runtime.json').read_text());env=os.environ
assert env.get('GITHUB_ACTIONS')=='true' and env.get('RUNNER_ENVIRONMENT')=='github-hosted' and env.get('GITHUB_REPOSITORY')==plan['repository'] and env.get('GITHUB_REF')==plan['branch']
assert rt['commit']==env['GITHUB_SHA'] and rt['run_id']==int(env['GITHUB_RUN_ID']) and rt['attempt']==int(env['GITHUB_RUN_ATTEMPT']) and rt['runner']==env['RUNNER_NAME'] and ad['job_id']==rt['job_id']
assert ad['status']=='REVIEW_ONLY_ADMITTED_NO_V11_LOCK' and ad['plan_sha256']==H(root/'scene-diagnostic-plan.json') and ad['actual_snapshot_sha256']==H(out/'actual-one-frame-stock.json') and ad['actual_runtime_sha256']==H(out/'actual-runtime.json')
assert H(Path(b.data.filepath))==plan['native_sha256']==ad['native_sha256']=='d9db9a61c59d06550360d990e14ef47bb0d6662462ee5a47a27ce1568abe6262'
assert plan['output_ordinal']==398 and plan['blender_frame']==229 and plan['source_ordinal']==796 and plan['render_only_one_png'] is True
s=b.context.scene;s.frame_set(229);b.context.view_layer.update()
grade=json.loads((root/'actual-C06-actor-only-source-color-proof.json').read_text());assert H(root/'actual-C06-actor-only-source-color-proof.json')==ad['grade_proof_sha256'] and grade['native_sha256']==plan['native_sha256']
def native_color_state(scene):
 nt=scene.node_tree;assert scene.use_nodes and scene.render.use_compositing and all(v.use_pass_object_index for v in scene.view_layers)
 declared={int(k):set(v['owner_mesh_names']) for k,v in grade['masks'].items()};actual={k:{o.name for o in scene.objects if o.pass_index==k}for k in declared};assert actual==declared and all(o.pass_index in {0,*declared}for o in scene.objects)
 links=[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name)for l in nt.links];assert links==[tuple(x)for x in grade['actual_compositor_links']]
 rows={}
 for k,v in grade['masks'].items():
  m,c,x=[nt.nodes[n]for n in v['native_nodes']];assert m.type=='ID_MASK' and m.index==int(k) and m.use_antialiasing and c.type=='CURVE_RGB' and x.type=='MIX_RGB' and x.blend_type=='MIX'
  points=[[list(p.location)for p in curve.points]for curve in c.mapping.curves[:3]]
  assert all(len(z)==len(w) and all(math.dist(a,b)<1e-6 for a,b in zip(z,w))for z,w in zip(points,v['curves']))
  rows[k]={'actual_mask_meshes':len(actual[int(k)]),'antialias':True,'curve_points':points}
 assert not any(n.type=='IMAGE'for n in nt.nodes) and len(nt.nodes)==12 and scene.view_settings.view_transform==grade['current_color_management']['view_transform'] and scene.view_settings.exposure==grade['current_color_management']['exposure'] and scene.view_settings.gamma==grade['current_color_management']['gamma']
 return {'grade_scope':'native antialiased actor only; no source pixels or global grade','masks':rows,'graph_sha256':hashlib.sha256(json.dumps(links,separators=(',',':')).encode()).hexdigest()}
def state(scene):
 assert scene==s and scene.frame_current==229 and scene.camera.name=='S02 actual source camera 398'
 q=scene.camera.matrix_world.to_quaternion()
 from mathutils import Vector as V
 return {'scene':scene.name,'frame':scene.frame_current,'camera':scene.camera.name,'position':list(scene.camera.matrix_world.translation),'forward':list(q@V((0,0,-1))),'up':list(q@V((0,1,0))),'lens':scene.camera.data.lens,'engine':scene.render.engine,'resolution':[scene.render.resolution_x,scene.render.resolution_y],'resolution_percentage':scene.render.resolution_percentage,'scene_object_count':len(scene.objects),'color_grade':native_color_state(scene)}
before=state(s);ref=ad['native_camera'];assert before['engine']=='CYCLES' and before['resolution']==[1080,1920] and before['resolution_percentage']==100
assert math.dist(before['position'],ref['position'])<1e-5 and math.dist(before['forward'],ref['forward'])<1e-5 and math.dist(before['up'],ref['up'])<1e-5 and abs(before['lens']-ref['lens'])<1e-5
events=[]
def pre(scene,*_):events.append({'event':'render_pre','state':state(scene)})
def post(scene,*_):events.append({'event':'render_post','state':state(scene)})
b.app.handlers.render_pre.append(pre);b.app.handlers.render_post.append(post)
p=out/'n398.png';assert not p.exists()
s.render.image_settings.file_format='PNG';s.render.filepath=str(p.resolve())
b.ops.render.render(write_still=True,scene=s.name)
after=state(s)
assert before==after and [r['event']for r in events]==['render_pre','render_post'] and all(r['state']==before for r in events) and p.is_file()and p.stat().st_size>0
assert H(Path(b.data.filepath))==plan['native_sha256']
r={'schema':1,'scope':'ACTUAL ORIGINAL CAMERA SCENE DIAGNOSTIC ONLY; no V1.1 lock or full stock approval','native_sha256':plan['native_sha256'],'source_sha256':plan['source_sha256'],'output_ordinal':398,'blender_frame':229,'source_ordinal':796,'source_pts':203776,'time_base':'1/15360','run_id':rt['run_id'],'job_id':rt['job_id'],'admission_sha256':H(out/'scene-diagnostic-admission.json'),'camera_state':before,'render_lifecycle':events,'camera_and_scene_same_before_after':True,'rendered_frames':1,'actual_png_sha256':H(p),'actual_png_bytes':p.stat().st_size,'file':'n398.png'}
(out/'actual-scene-diagnostic-receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print('Verified one real original-camera still S02-C06 output ordinal 398; no V1.1 lock')

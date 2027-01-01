"""Actual GitHub-hosted review render only. Exact immutable full-stock-validated scene, temporary 50% config."""
import bpy as b,sys,os,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();rd=lambda p:json.loads(Path(p).read_text());need=lambda x,m:None if x else (_ for _ in ()).throw(ValueError(m))
root,out,shard=map(str,sys.argv[sys.argv.index('--')+1:]);root=Path(root).resolve();out=Path(out).resolve();plan=rd(root/'review-plan.json');rt=rd(out/'runtime.json');ad=rd(out/'review-admission.json');e=os.environ
need(e.get('GITHUB_ACTIONS')=='true' and e.get('RUNNER_ENVIRONMENT')=='github-hosted' and e.get('GITHUB_REPOSITORY')=='decadentnz03-svg/ro' and e.get('GITHUB_REF')=='refs/heads/jax-family/de-ch-20270101/ep01-r20-production-s01','actual GH hosted lane only')
need(rt['run_id']==int(e['GITHUB_RUN_ID']) and rt['run_attempt']==int(e['GITHUB_RUN_ATTEMPT']) and rt['commit']==e['GITHUB_SHA'] and rt['job_key']==e['GITHUB_JOB'] and rt['runner_name']==e['RUNNER_NAME'] and rt['shard']==shard,'actual observed current job identity')
need(ad['native_sha256']==plan['native_sha256']==H(b.data.filepath) and ad['plan_sha256']==H(root/'review-plan.json') and ad['job_id']==rt['job_id'] and ad['current_full_stock_style_validate_pass'] is True,'actual source/current full numerical admission required')
need(plan['purpose']=='source_clock_540p_scene_review_only_no_v11_stage_lock' and H(root/'native.json')==plan['current_full_stock_snapshot_sha256'],'current exact full stock')
S=b.context.scene;R=S.render;spec=rd(root/'spec.json');clock=rd(root/'source-clock.json');full=rd(root/'native.json');ledger=rd(root/'R15H-actual-source-role-expression-continuity.json');c=rd(root/'contract.json');inv=rd(root/'inventory.json');face=rd(root/'R14-scene-genuine-misc-expression-proof.json')['roles']
need([R.resolution_x,R.resolution_y]==spec['resolution']==[1080,1920] and R.resolution_percentage==100 and R.fps==30 and R.fps_base==1 and R.engine==spec['engine']=='BLENDER_EEVEE_NEXT' and not R.use_border and not R.use_multiview and S.camera is not None,'immutable full-size native source config')
if R.use_sequencer and S.sequence_editor:
  tracks=getattr(S.sequence_editor,'strips_all',None)
  if tracks is None:tracks=getattr(S.sequence_editor,'sequences_all',None)
  need(tracks is not None and len(tracks)==0,'unsupported active sequencer')
base={'resolution':[R.resolution_x,R.resolution_y],'percentage':R.resolution_percentage,'fps':R.fps,'fps_base':R.fps_base,'engine':R.engine,'format':R.image_settings.file_format,'color_mode':R.image_settings.color_mode,'color_depth':R.image_settings.color_depth,'filepath':R.filepath}
R.resolution_percentage=50;R.image_settings.file_format='PNG';R.image_settings.color_mode='RGB';R.image_settings.color_depth='8';R.use_file_extension=True
O=b.data.objects;role_parts={r:[p['object'] for p in v['parts'] if O[p['object']].type=='MESH'] for r,v in inv['actors'].items()};face['TCH-PRINCIPAL']={'head':'Principal | Head','material':'TCH-PRINCIPAL / e6d0b4.001','base_member':44,'states':{str(i):{'selector':f'Principal reversible source MISC{i} selector'} for i in (16,17,24)}}
a,z=plan['shards'][shard];need(0<=a<=z<=270 and z-a+1 in (45,46) and plan['common_anchor_ordinal']==38,'exact review slice');required=sorted(set(range(a,z+1))|{38})
def state(n,scene):
 need(scene==S and S.frame_current==n+1,'actual frame/scene mismatch')
 deps=b.context.evaluated_depsgraph_get();cam=S.camera.evaluated_get(deps);q=cam.matrix_world.to_quaternion();pos=list(cam.matrix_world.translation);forward=list(q@V((0,0,-1)));up=list(q@V((0,1,0)));lens=cam.data.lens;ref=full['cinematic'][str(n)]['camera']
 need(S.camera.name==ref['active'] and math.dist(pos,ref['position'])<1e-5 and math.dist(forward,ref['forward'])<1e-5 and math.dist(up,ref['up'])<1e-5 and abs(lens-ref['lens'])<1e-5,'actual source camera mismatch')
 F=clock['output_to_source_ordinal'][n];pts=clock['source_pts'][F];need(F==2*n and pts==512*n,'exact source clock mismatch')
 beat=next(x for x in c['beats']if x['source_ordinals'][0]<=F<=x['source_ordinals'][1]);want={c['mapping'][r]['actor']for r in beat['roles']}
 visible={actor for actor,parts in role_parts.items() if any(not O[q].evaluated_get(deps).hide_render and not any(c.hide_render for c in O[q].users_collection) for q in parts)};need(visible==want,'actual source role visibility mismatch')
 planned=ledger['rows'][n];need(planned['output']==n and planned['source_frame']==F and planned['source_pts']==pts and want=={c['mapping'][r]['actor'] for r in planned['expected_roles']},'source role/clock proof mismatch')
 expr={};factors={}
 for actor,role in face.items():
  mat=b.data.materials[role['material']];need(mat in list(O[role['head']].data.materials),'wrong face material')
  nt=mat.node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');node=p.inputs['Base Color'].links[0].from_node
  for mid,info in role['states'].items():
   current=nt.nodes[info['selector']];v=current.inputs[0].default_value;need(abs(v)<1e-6 or abs(v-1)<1e-6,'unintended fractional Misc state');factors[actor]=factors.get(actor,{})|{mid:float(v)}
  while node.type=='MIX_RGB':
   v=node.inputs[0].default_value;need(abs(v)<1e-6 or abs(v-1)<1e-6,'actual linked blend factor');node=node.inputs[2 if v>.5 else 1].links[0].from_node
  need(node.type=='TEX_IMAGE' and node.image is not None and node.image.packed_file is not None,'selected face not packed image');import re
  match=re.search(r'MISC[ _]*0*(\d+)',node.image.name,re.I);need(match is not None,'selected image source state naming');expr[actor]=int(match.group(1));need(expr[actor]==planned['genuine_face_state'][actor],'actual source Misc state drift')
 dadparts=sorted(q for q in role_parts['DAD | R6'] if q.startswith('Showoff') and not O[q].evaluated_get(deps).hide_render)
 need((bool(dadparts)==('DAD | R6' in visible)) or not ('DAD | R6' in visible),'Dad source contextual preset state');g=O[inv['prop_anchors']['gift']].evaluated_get(deps); gift=[list(v) for v in g.matrix_world];
 need(R.resolution_percentage==50 and [R.resolution_x,R.resolution_y]==[1080,1920] and R.engine==spec['engine'] and R.fps==30 and R.fps_base==1,'temporary review config changed')
 return {'n':n,'source_F':F,'source_pts':pts,'time_base':'1/15360','blender_frame':S.frame_current,'camera':S.camera.name,'position':pos,'forward':forward,'up':up,'lens':lens,'visible_roles':sorted(visible),'actual_visible_Misc':{actor:expr[actor]for actor in sorted(visible)if actor in expr},'gift_anchor':gift,'actual_face_selector_factors':factors,'dad_visible_face_parts':dadparts,'render_resolution':[540,960],'fps':'30/1'}
current=None;events=[]
def pre(scene,*_):events.append(('render_pre',state(current,scene)))
def post(scene,*_):events.append(('render_post',state(current,scene)))
b.app.handlers.render_pre.append(pre);b.app.handlers.render_post.append(post)
rows=[]
for n in required:
 current=n;events.clear();S.frame_set(n+1);b.context.view_layer.update();before=state(n,S)
 p=out/f'preview_{n:08d}.png';need(not p.exists(),'duplicate preview frame');R.filepath=str(p)
 b.ops.render.render(write_still=True,scene=S.name);after=state(n,S)
 need(before==after and events==[('render_pre',before),('render_post',before)],'render lifecycle changed actual source state')
 need(p.is_file()and p.stat().st_size>0,'actual PNG missing')
 rows.append({**before,'before_pre_post_after_same':True,'lifecycle':['render_pre','render_post'],'file':p.name,'bytes':p.stat().st_size,'png_sha256':H(p)})
 print('Actual EP01 preview n',n,'F',before['source_F'],flush=True)
b.app.handlers.render_pre.remove(pre);b.app.handlers.render_post.remove(post)
R.resolution_percentage=base['percentage'];R.image_settings.file_format=base['format'];R.image_settings.color_mode=base['color_mode'];R.image_settings.color_depth=base['color_depth'];R.filepath=base['filepath']
need(H(b.data.filepath)==plan['native_sha256'] and R.resolution_percentage==100 and len(rows)==len(required),'saved native mutated or incomplete')
(out/'actual-render-lifecycle.json').write_text(json.dumps({'schema':1,'scope':'540p review only, no raw stage lock','native_sha256':plan['native_sha256'],'plan_sha256':H(root/'review-plan.json'),'shard':shard,'source_range':[a,z],'common_anchor_ordinal':38,'rendered_ordinals':required,'run_id':rt['run_id'],'job_id':rt['job_id'],'base_native_config':base,'temporary_resolution_percentage':50,'native_unchanged':True,'rows':rows},ensure_ascii=False,indent=2)+'\n')

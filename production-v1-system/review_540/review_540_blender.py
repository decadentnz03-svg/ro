"""Actual GitHub-hosted review render only. Exact immutable full-stock-validated scene, temporary 50% config."""
import bpy as b,sys,os,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();rd=lambda p:json.loads(Path(p).read_text());need=lambda x,m:None if x else (_ for _ in ()).throw(ValueError(m))
root,out,shard=map(str,sys.argv[sys.argv.index('--')+1:]);root=Path(root).resolve();out=Path(out).resolve();plan=rd(root/'review-plan.json');rt=rd(out/'runtime.json');ad=rd(out/'review-admission.json');e=os.environ
need(e.get('GITHUB_ACTIONS')=='true' and e.get('RUNNER_ENVIRONMENT')=='github-hosted' and e.get('GITHUB_REPOSITORY')=='decadentnz03-svg/ro' and e.get('GITHUB_REF')=='refs/heads/jax-family/de-ch-20270101/ep04-r15-production-s01','actual GH hosted lane only')
need(rt['run_id']==int(e['GITHUB_RUN_ID']) and rt['run_attempt']==int(e['GITHUB_RUN_ATTEMPT']) and rt['commit']==e['GITHUB_SHA'] and rt['job_key']==e['GITHUB_JOB'] and rt['runner_name']==e['RUNNER_NAME'] and rt['shard']==shard,'actual observed current job identity')
need(ad['native_sha256']==plan['native_sha256']==H(b.data.filepath) and ad['plan_sha256']==H(root/'review-plan.json') and ad['job_id']==rt['job_id'] and ad['current_full_stock_style_validate_pass'] is True,'actual source/current full numerical admission required')
need(plan['purpose']=='source_clock_540p_scene_review_only_no_v11_stage_lock' and H(root/'native.json')==plan['current_full_stock_snapshot_sha256'],'current exact full stock')
S=b.context.scene;R=S.render;spec=rd(root/'spec.json');clock=rd(root/'source-clock.json');full=rd(root/'native.json');ledger=rd(root/'R12-source-expression-timeline.json');face=rd(root/'R11-neutral-donor-expression-proof.json');dad_face=rd(root/'R14-Dad20-panel-proof.json');c=rd(root/'contract.json')
need([R.resolution_x,R.resolution_y]==spec['resolution']==[1080,1920] and R.resolution_percentage==100 and R.fps==30 and R.fps_base==1 and R.engine==spec['engine']=='BLENDER_EEVEE_NEXT' and not R.use_border and not R.use_multiview and S.camera is not None,'immutable full-size native source config')
if R.use_sequencer and S.sequence_editor:
  tracks=getattr(S.sequence_editor,'strips_all',None)
  if tracks is None:tracks=getattr(S.sequence_editor,'sequences_all',None)
  need(tracks is not None and len(tracks)==0,'unsupported active sequencer')
base={'resolution':[R.resolution_x,R.resolution_y],'percentage':R.resolution_percentage,'fps':R.fps,'fps_base':R.fps_base,'engine':R.engine,'format':R.image_settings.file_format,'color_mode':R.image_settings.color_mode,'color_depth':R.image_settings.color_depth,'filepath':R.filepath}
R.resolution_percentage=50;R.image_settings.file_format='PNG';R.image_settings.color_mode='RGB';R.image_settings.color_depth='8';R.use_file_extension=True
O=b.data.objects;role_roots={'Redhead':'Redhead','Brother':'Brother','DAD | R6':'DAD | R6'}
a,z=plan['shards'][shard];need(0<=a<=z<=148 and [a,z]=={'00':[0,37],'01':[38,74],'02':[75,111],'03':[112,148]}[shard] and plan['common_anchor_ordinal']==148,'exact review slice');required=sorted(set(range(a,z+1))|{148})
def state(n,scene):
 need(scene==S and S.frame_current==n+1,'actual frame/scene mismatch')
 deps=b.context.evaluated_depsgraph_get();cam=S.camera.evaluated_get(deps);q=cam.matrix_world.to_quaternion();pos=list(cam.matrix_world.translation);forward=list(q@V((0,0,-1)));up=list(q@V((0,1,0)));lens=cam.data.lens;ref=full['cinematic'][str(n)]['camera']
 need(S.camera.name==ref['active'] and math.dist(pos,ref['position'])<1e-5 and math.dist(forward,ref['forward'])<1e-5 and math.dist(up,ref['up'])<1e-5 and abs(lens-ref['lens'])<1e-5,'actual source camera mismatch')
 F=clock['output_to_source_ordinal'][n];pts=clock['source_pts'][F];need(F==2*n and pts==512*n,'exact source clock mismatch')
 beat=next(x for x in c['beats']if x['source_ordinals'][0]<=F<=x['source_ordinals'][1]);want={c['mapping'][r]['actor']for r in beat['roles']}
 visible={actor for actor,name in role_roots.items()if any(o.type=='MESH'and not o.evaluated_get(deps).hide_render for o in O[name].children_recursive)};need(visible==want,'actual source role visibility mismatch')
 J=O['Redhead | Head'];jm=J.active_material.node_tree;selector=jm.nodes['Redhead reversible source MISC0135 selector'].inputs[0].default_value
 base_img=jm.nodes['Image Texture'].image;state_img=jm.nodes['Redhead genuine MISC0135 source reaction'].image
 need(hashlib.sha256(base_img.packed_file.data).hexdigest()==face['base_sha256'] and hashlib.sha256(state_img.packed_file.data).hexdigest()==face['packed_sha256'] and state_img['owner_exact_png_sha256']==face['raw_sha256'],'genuine exact owner Misc source face asset changed')
 need(abs(selector-(1 if n>=130 else 0))<1e-6,'actual Redhead source expression selector mismatch')
 brother_image=O['Brother | Head'].active_material.node_tree.nodes['Image Texture'].image;need(brother_image.name=='Brother Misc 88' and brother_image.packed_file is not None,'actual unchanged approved Brother expression mismatch')
 panel=O['Dad · genuine Misc20 source face surface'];de=panel.evaluated_get(deps);visible_panel=not de.hide_render
 need(visible_panel==(84<=n<=117),'actual source Dad genuine20 panel visibility differs')
 dm=panel.active_material.node_tree
 for name in ('Exact genuine MISC 20 A','Exact genuine MISC 20 B'):
  di=dm.nodes[name].image;need(hashlib.sha256(di.packed_file.data).hexdigest()==dad_face['packed_sha256']==dad_face['raw_sha256'] and di['owner_exact_png_sha256']==dad_face['raw_sha256'],'actual genuine Dad Misc20 packed owner asset changed')
 need(max(abs(de.matrix_world[i][j]-O['R6 | Head'].evaluated_get(deps).matrix_world[i][j])for i in range(4)for j in range(4))<1e-6,'genuine Dad overlay detached')
 dad_groups=['Nope','Brain freeze','System crash','Showoff','Fine','Who me'];actual_groups=[group for group in dad_groups if any(o.type=='MESH' and (o.name==group or o.name.startswith(group+'.')) and not o.evaluated_get(deps).hide_render for o in O['DAD | R6'].children_recursive)]
 need(not actual_groups,'old non-Misc Dad sculpt group unexpectedly visible')
 expr={'Redhead':135 if selector>.5 else 18,'Brother':88,'DAD | R6':20 if visible_panel else None}
 for actor in sorted(visible):
  row=next(x for x in ledger['rows']if x['actor_id']==actor and x['output_ordinals'][0]<=n<=x['output_ordinals'][1]);need(row['source_even_frames'][0]<=F<=row['source_even_frames'][1],'actual expression ledger source clock mismatch')
  if actor in ('Redhead','DAD | R6')and row['genuine_misc_id']is not None:need(expr[actor]==row['genuine_misc_id'],'actual genuine Misc source mismatch')
 caps=sorted(o.name for o in S.objects if o.name.startswith('DE-CH Caption')and not o.evaluated_get(deps).hide_render);hearts=sorted(o.name for o in S.objects if o.name.startswith('Affection heart source-track')and not o.evaluated_get(deps).hide_render)
 need(not caps and not hearts,'unexpected effects before source motion review; FX last')
 need(R.resolution_percentage==50 and [R.resolution_x,R.resolution_y]==[1080,1920] and R.engine==spec['engine'] and R.fps==30 and R.fps_base==1,'temporary review config changed')
 return {'n':n,'source_F':F,'source_pts':pts,'time_base':'1/15360','blender_frame':S.frame_current,'camera':S.camera.name,'position':pos,'forward':forward,'up':up,'lens':lens,'visible_roles':sorted(visible),'actual_visible_Misc':{actor:expr[actor]for actor in sorted(visible)if actor in expr},'actual_dad_sculpt_face':actual_groups,'caption_meshes':caps,'heart_meshes':hearts,'render_resolution':[540,960],'fps':'30/1'}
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
 print('Actual EP04 preview n',n,'F',before['source_F'],flush=True)
b.app.handlers.render_pre.remove(pre);b.app.handlers.render_post.remove(post)
R.resolution_percentage=base['percentage'];R.image_settings.file_format=base['format'];R.image_settings.color_mode=base['color_mode'];R.image_settings.color_depth=base['color_depth'];R.filepath=base['filepath']
need(H(b.data.filepath)==plan['native_sha256'] and R.resolution_percentage==100 and len(rows)==len(required),'saved native mutated or incomplete')
(out/'actual-render-lifecycle.json').write_text(json.dumps({'schema':1,'scope':'540p review only, no raw stage lock','native_sha256':plan['native_sha256'],'plan_sha256':H(root/'review-plan.json'),'shard':shard,'source_range':[a,z],'common_anchor_ordinal':148,'rendered_ordinals':required,'run_id':rt['run_id'],'job_id':rt['job_id'],'base_native_config':base,'temporary_resolution_percentage':50,'native_unchanged':True,'rows':rows},ensure_ascii=False,indent=2)+'\n')

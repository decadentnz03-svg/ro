"""One exact saved EP04 S02 source representative; not V1.1 init, approval or full-scene lock."""
import hashlib,json,math,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
N='4f1fbc7166e9208e178407e49d32b3d147436b3ca85dfdba7bf19d779ec97fc6'
BR='refs/heads/jax-family/de-ch-20270101/ep04-s02-r1-diagnostic';REPO='decadentnz03-svg/ro';ORD=371
def rd(p):return json.loads(Path(p).read_text())
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/s['source_clock']);c=rd(root/s['style_contract']);inv=rd(root/s['inventory']);donor=rd(root/s['donor_snapshot']);deps=set(s['dependencies'])
 assert plan['schema']==1 and plan['purpose']=='scene_representative_diagnostic_only_no_v11_lock' and plan['repository']==REPO and plan['branch']==BR
 assert plan['native_sha256']==H(root/s['native_blend'])==N==actual['native_sha256'] and H(root/s['inventory'])==actual['inventory_sha256']==plan['inventory_sha256']
 assert plan['spec_sha256']==H(root/'spec.json') and plan['source_clock_sha256']==H(root/s['source_clock']) and plan['source_sha256']==clock['source_sha256']=='a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2'
 assert plan['output_ordinal']==ORD==371 and plan['blender_frame']==223 and plan['source_ordinal']==clock['output_to_source_ordinal'][ORD]==742 and plan['source_pts']==clock['source_pts'][742]==189952 and plan['time_base']==clock['time_base']=='1/15360'
 assert plan['render_only_one_png']is True and plan['review_live_external_dependencies']==[] and plan['diagnostic_scope_only']is True
 assert set(plan['tool_sha256'])=={'scene_diagnostic_admission.py','scene_diagnostic_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'} and all(H(HERE/k)==v for k,v in plan['tool_sha256'].items())
 assert v1.profile(s,clock)==(149,430) and s['blender_first_frame']==1 and s['scene']=='S02'
 assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1 and actual['frame_range']==[ORD,ORD] and actual['blender_first_frame']==223 and actual['fps']=='30/1' and actual['resolution']==[1080,1920] and actual['engine']==s['engine']=='BLENDER_EEVEE_NEXT'
 assert all(set(actual[k])=={str(ORD)}for k in ('frames','diagnostics','cinematic'))
 # V11 exact scoped one-image review; strict production native_cast_required/donor_coverage stay unchanged and are NOT replaced for stock/init.
 assert H(HERE/'style_guard.py')=='0a5094aa14b9be1c5922823bd4ee56357d803c170de75866ccac688b962abe4a'
 story=rd(root/s['story_lock']);assert H(root/s['story_lock'])==plan['source_story_scope_sha256']==c['story_sha256']=='82c7fb05b146da7a6be0691ea5cbafb01daef979c184992407e05a6a60bb262c'
 assert story['scene_scope']['scene']=='S02' and story['scene_scope']['output_ordinals']==[149,430] and story['source_sha256']==clock['source_sha256']
 active={'Brother','DAD | R6','Redhead','SISTER03','JFCH04.ParkRed','JFCH04.ParkBlue'}
 assert set(story['scene_scope']['actual_active_target_actors'])==set(inv['actors'])==set(actual['actor_identities'])==active
 assert H(root/s['donor_snapshot'])==plan['donor_snapshot_sha256']==c['donor_snapshot_sha256']=='fc6669becc462403f06f83bc9487a052fb942244d327f75b3409167191f1795b' and len(donor['actor_identities'])==9 and set(c['targets'])==set(donor['actor_identities'])
 assert all(actual['actor_identities'][actor]==donor['actor_identities'][actor] for actor in active) and all(set(v)=={'rig','skin','hair','face','wardrobe_design','wardrobe_appearance'}for v in donor['actor_identities'].values())
 reg={r:[a['source_actor_id'],a['family_role'],a['story_lead'],c['mapping'][r]['actor'],c['targets'][c['mapping'][r]['actor']]['canonical_actor_id'],c['targets'][c['mapping'][r]['actor']]['family_role'],c['targets'][c['mapping'][r]['actor']]['donor_source_actor_id']]for r,a in c['source_roles'].items()}
 assert style.hashval(reg)==style._JFCH04_REGISTRY and len(c['mapping'])==9
 language=family.language(root,c,s,deps);family.family_roles(root,c,s,deps);style.asset_checks(root,inv,rd(root/s['asset_ledger']))
 assert H(root/'contract.json')==plan['contract_sha256'] and H(root/'S02-local-n371-stock.json')==plan['exact_local_n371_stock_sha256'];prior=rd(root/'S02-local-n371-stock.json')
 assert prior['native_sha256']==N and prior['frame_range']==[371,371] and prior['actor_identities']==actual['actor_identities']
 fr=actual['frames'][str(ORD)];sf=prior['frames'][str(ORD)]
 assert set(fr['fixed']['cast'])==active and set(fr['art'])==set(inv['art']) and set(fr['fixed']['prop_motion'])==set(inv['prop_anchors'])
 assert fr['fixed']==sf['fixed'] and fr['art']==sf['art'],'actual n371 source pose/art differs from scoped current preflight'
 cam=actual['cinematic'][str(ORD)];old=prior['cinematic'][str(ORD)]
 assert fr['fixed']['active_camera']==cam['camera']['active']==old['camera']['active']=='Brother catches eats source' and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry']
 assert math.dist(cam['camera']['position'],old['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],old['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],old['camera']['up'])<1e-5 and abs(cam['camera']['lens']-old['camera']['lens'])<1e-5
 assert H(root/'S02-n371-scoped-geometry.json')==plan['producer_scoped_n371_geometry_sha256'];scope=rd(root/'S02-n371-scoped-geometry.json')
 assert scope['native_sha256']==N and scope['ordinal']==371 and not scope['actor_cross'] and not any(set(x[:2])=={'Brother | Left Arm','Brother | Right Arm'}for x in scope['Brother_own_part_candidates'])
 assert scope['Brother_ball_contacts']['Brother | Head']['actual_overlap']==0 and all(v['actual_nearest']<.02 for v in scope['Brother_ball_contacts'].values())
 for actor,part,art,tri in scope['actual_all_art_visible_candidates']:
  assert (actor=='DAD | R6' and art.startswith('Park shrub ')) or (actor=='Brother' and part in ('Brother | Left Arm','Brother | Right Arm')and art=='Soccer ball actual black pentagons white hexagons') or ('Leg' in part or 'leg' in part)and art in ('Park grassy field','Main pale sidewalk','Playground orange ground'),'unreviewed visible source representative actor-art candidate'
 assert H(root/'S02-n371-contact-depth-proof.json')==plan['exact_n371_contact_depth_sha256'];depth=rd(root/'S02-n371-contact-depth-proof.json')
 assert depth['native_sha256']==N and depth['ordinal']==371 and all(max(q['inside_ball_vertex_depth'][0],q['inside_actor_vertex_depth'][0])<=.012 for q in depth['actual_ball_contacts'])
 assert H(root/'S02-source-grip-normal-proof.json')==plan['exact_grip_normal_proof_sha256'];grip=rd(root/'S02-source-grip-normal-proof.json')
 assert [q['n']for q in grip['rows']]==list(range(371,384)) and all(not q['actual_arm_cross'] and max(q['actual_ball_L_depths']+q['actual_ball_R_depths'])<=.012 and max(q['actual_distal_torso_depths'])<=.012 for q in grip['rows'])
 beat=next(b for b in c['beats']if b['source_ordinals'][0]<=742<=b['source_ordinals'][1]);assert set(c['mapping'][r]['actor']for r in beat['roles'])=={'Brother','DAD | R6','SISTER03'}
 assert H(root/'S02-exact-preloaded-face-proof.json')==plan['source_expression_proof_sha256']
 return {'actual_active6':sorted(active),'actual_full9':sorted(donor['actor_identities']),'native_camera':cam['camera'],'source_beat':beat['event'],'language':language,'actual_source_ordinal':742,'exact_role_props_art_same_local_scoped_preflight_n371':True,'scope':'SCENE DIAGNOSTIC ONLY current source n371: exact six active/full9 genuine native identity and actual one-frame geometry; not V1.1, full-current source motion/stock/code QA before video. Strict production guard unchanged.'}
def main():
 root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();plan=rd(root/'scene-diagnostic-plan.json');actual=rd(out/'actual-one-frame-stock.json');receipt=rd(out/'actual-one-frame-stock-receipt.json');rt=rd(out/'actual-runtime.json');env=os.environ
 assert env.get('GITHUB_ACTIONS')=='true' and env.get('RUNNER_ENVIRONMENT')=='github-hosted' and env.get('GITHUB_REPOSITORY')==REPO and env.get('GITHUB_REF')==BR
 assert rt['repository']==REPO and rt['branch']==BR and rt['commit']==env['GITHUB_SHA'] and rt['run_id']==int(env['GITHUB_RUN_ID']) and rt['attempt']==int(env['GITHUB_RUN_ATTEMPT']) and rt['job_key']==env['GITHUB_JOB'] and rt['runner']==env['RUNNER_NAME'] and rt['job_id']>0 and rt['blender_binary_sha256']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
 repo=rd(out/'provider-repository-readback.json');jobs=rd(out/'provider-current-job-readback.json')['jobs']
 assert repo['full_name']==REPO and repo['private'] is False and repo['visibility']=='public'
 j=[q for q in jobs if q['name']==env['GITHUB_JOB'] and q['head_sha']==env['GITHUB_SHA'] and q['runner_name']==env['RUNNER_NAME'] and q['run_id']==int(env['GITHUB_RUN_ID']) and q['run_attempt']==int(env['GITHUB_RUN_ATTEMPT'])]
 assert len(j)==1 and j[0]['id']==rt['job_id'] and j[0]['status']=='in_progress' and 'ubuntu-22.04'in j[0]['labels']
 assert rt['manifest_sha256']==H(root/'SCENE_DIAGNOSTIC_SHA256SUMS')
 assert receipt['native_sha256']==N and receipt['snapshot_sha256']==H(out/'actual-one-frame-stock.json') and receipt['frames']==1
 result=data_gate(root,actual,plan)
 result.update({'status':'REVIEW_ONLY_ADMITTED_NO_V11_LOCK','schema':1,'plan_sha256':H(root/'scene-diagnostic-plan.json'),'native_sha256':N,'actual_snapshot_sha256':H(out/'actual-one-frame-stock.json'),'actual_runtime_sha256':H(out/'actual-runtime.json'),'actual_collector_receipt_sha256':H(out/'actual-one-frame-stock-receipt.json'),'run_id':rt['run_id'],'job_id':rt['job_id'],'one_png_only':True})
 (out/'scene-diagnostic-admission.json').write_text(json.dumps(result,indent=2)+'\n')
 print('Actual one-frame original-camera source review admission; not V1.1')
if __name__=='__main__':main()

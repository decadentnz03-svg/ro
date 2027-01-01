"""One exact saved EP04 R11 source representative; not V1.1 init, approval or full-scene lock."""
import hashlib,json,math,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
N='e39ca3183a477181b1404e72c09b359c06a4a7af7caf074f1070b992bff09d09'
BR='refs/heads/jax-family/de-ch-20270101/ep04-r12-diagnostic';REPO='decadentnz03-svg/ro';ORD=148
def rd(p):return json.loads(Path(p).read_text())
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/s['source_clock']);c=rd(root/s['style_contract']);inv=rd(root/s['inventory']);donor=rd(root/s['donor_snapshot']);deps=set(s['dependencies'])
 assert plan['schema']==1 and plan['purpose']=='scene_representative_diagnostic_only_no_v11_lock' and plan['repository']==REPO and plan['branch']==BR
 assert plan['native_sha256']==H(root/s['native_blend'])==N==actual['native_sha256'] and H(root/s['inventory'])==actual['inventory_sha256']==plan['inventory_sha256']
 assert plan['spec_sha256']==H(root/'spec.json') and plan['source_clock_sha256']==H(root/s['source_clock']) and plan['source_sha256']==clock['source_sha256'] and plan['donor_snapshot_sha256']==H(root/s['donor_snapshot']) and plan['contract_sha256']==H(root/s['style_contract'])
 assert plan['output_ordinal']==ORD and plan['blender_frame']==149 and plan['source_ordinal']==clock['output_to_source_ordinal'][ORD]==296 and plan['source_pts']==clock['source_pts'][296]==75776 and plan['time_base']==clock['time_base']=='1/15360'
 assert plan['render_only_one_png'] is True and plan['review_live_external_dependencies']==[]
 assert set(plan['tool_sha256'])=={'scene_diagnostic_admission.py','scene_diagnostic_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'}
 assert all(H(HERE/k)==v for k,v in plan['tool_sha256'].items())
 assert v1.profile(s,clock)==(0,148) and s['blender_first_frame']==1
 assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1 and actual['frame_range']==[ORD,ORD] and actual['blender_first_frame']==149 and actual['fps']=='30/1' and actual['resolution']==[1080,1920] and actual['engine']==s['engine']=='BLENDER_EEVEE_NEXT'
 assert all(set(actual[k])=={str(ORD)}for k in ('frames','diagnostics','cinematic'))
 active=style.native_cast_required(root,s,c,clock,deps,inv,actual,donor);style.donor_coverage(root,s,c,deps,donor,set(c['targets']));language=family.language(root,c,s,deps);family.family_roles(root,c,s,deps);style.asset_checks(root,inv,rd(root/s['asset_ledger']))
 assert set(active)=={'Brother','DAD | R6','Redhead'} and len(donor['actor_identities'])==9
 assert all(actual['actor_identities'][actor]==donor['actor_identities'][actor] for actor in active)
 assert not c['targets']['Redhead']['identity_overrides'] and actual['actor_identities']['Redhead']['face']==plan['exact_Redhead_source_face_sha256']=='1da023eb1f6d0b058ff391179cf89fe6177d56ae6f229ae50046d09686b5af79'
 assert H(root/'R11-owner-face-acting-scope.json')==plan['owner_face_scope_sha256'] and rd(root/'R11-owner-face-acting-scope.json')['raw_sha256']=='d1cdc19369db65d7d6303b54f40b95542259d3c83fe20ee280e50b8e4615a1a7'
 assert H(root/'R11-neutral-donor-expression-proof.json')==plan['neutral_expression_proof_sha256'] and rd(root/'R11-neutral-donor-expression-proof.json')['selector_default']==0.0
 assert H(root/'R12-local-n148-stock.json')==plan['exact_local_n148_stock_sha256'];prior=rd(root/'R12-local-n148-stock.json')
 assert prior['native_sha256']==N and prior['frame_range']==[148,148] and prior['actor_identities']==actual['actor_identities']
 fr=actual['frames'][str(ORD)];sf=prior['frames'][str(ORD)]
 assert set(fr['fixed']['cast'])==active and set(fr['art'])==set(inv['art']) and set(fr['fixed']['prop_motion'])==set(inv['prop_anchors'])
 assert fr['fixed']==sf['fixed'] and fr['art']==sf['art'],'actual current n148 fixed state or art differs from scoped preflight'
 cam=actual['cinematic'][str(ORD)];old=prior['cinematic'][str(ORD)]
 assert fr['fixed']['active_camera']==cam['camera']['active']==old['camera']['active']=='Jax / empty fridge' and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry']
 assert math.dist(cam['camera']['position'],old['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],old['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],old['camera']['up'])<1e-5 and abs(cam['camera']['lens']-old['camera']['lens'])<1e-5
 assert H(root/'R12-n148-scoped.json')==plan['producer_scoped_n148_geometry_sha256'];scope=rd(root/'R12-n148-scoped.json')
 assert scope['native_sha256']==N and scope['ordinal']==148 and scope['actual_face_selector']==1.0
 assert not scope['actor_cross'] and not scope['banana_vs_Redhead'] and not scope['actor_fridge_collision_candidates']
 assert scope['raised_arm_head_BVH']==scope['raised_arm_hair_BVH']==0 and all(abs(v)<1e-6 for v in scope['visible_sole_minimum_z'].values())
 assert sum(r['hit']=='Refrigerator / cabinet back'for r in scope['cavity_rays'])>=6 and all(r['hit']=='House 01 • kitchen / floor'for r in scope['floor_rays'])
 assert scope['Brother_arm_bbox'][0]<1<scope['Brother_arm_bbox'][2] and scope['banana_bbox'][0]<1
 assert not scope['new_context_actor_cross']
 context=scope['context_visible_props'];assert context['Kitchen wall clock / porcelain dial']['center_hit']=='Kitchen wall clock / dark center pin' and all(context[n]['center_hit']==n for n in ('Kitchen upper cupboard / blue door L','Kitchen upper cupboard / blue door R'))
 beat=next(b for b in c['beats'] if b['source_ordinals'][0]<=296<=b['source_ordinals'][1]);assert set(c['mapping'][r]['actor'] for r in beat['roles'])=={'Redhead','Brother'}
 return {'actual_active3':sorted(active),'actual_full9':sorted(donor['actor_identities']),'native_camera':cam['camera'],'source_beat':beat['event'],'language':language,'actual_source_ordinal':296,'exact_role_props_art_same_R12_scoped_preflight_n148':True,'scope':'SCENE DIAGNOSTIC ONLY: exact current one-frame actual identity/geometry admission; scoped R12 local preflight only, no V1.1 lock or final visual/physical/code QA approval'}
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

"""One exact saved EP04 R10 source representative; not V1.1 init, approval or full-scene lock."""
import hashlib,json,math,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
N='7dce3a97dc5e73fbd0b63e744b3e53cc9d1a34887c7017b84b6794a068e689dc'
BR='refs/heads/jax-family/de-ch-20270101/ep04-r10-diagnostic';REPO='decadentnz03-svg/ro';ORD=148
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
 assert all(actual['actor_identities'][r]==donor['actor_identities'][r] for r in active)
 assert H(root/'R10-provider-n148.json')==plan['exact_provider_n148_sha256'];prior=rd(root/'R10-provider-n148.json')
 assert prior['native_sha256']==N and prior['frame_range']==[148,148] and prior['actor_identities']==actual['actor_identities']
 assert H(root/'R10-provider-readback.json')==plan['prior_provider_readback_sha256'];pr=rd(root/'R10-provider-readback.json')
 assert pr['run_id']==53148502748 and pr['conclusion']=='success' and pr['head_sha']=='83607c5e508386e6fb1bd37fdc75f0c0110ad00e' and pr['return_commit']=='a81ac48450580f7f8cfc9b53beac593828cfa090' and pr['decoded_native_evidence_sha256']==plan['prior_provider_full_snapshot_sha256']=='fdc89f86d53692d520a17a99dae421b21e13773b6968eea93d7bd4a96ee2624d' and pr['actual_ordinals']==149 and pr['sha256sum_verified']
 assert len(pr['jobs'])==1 and pr['jobs'][0]['id']==164582139312 and pr['jobs'][0]['conclusion']=='success'
 fr=actual['frames'][str(ORD)];sf=prior['frames'][str(ORD)]
 assert set(fr['fixed']['cast'])==active and set(fr['art'])==set(inv['art']) and set(fr['fixed']['prop_motion'])==set(inv['prop_anchors'])
 assert fr['fixed']==sf['fixed'] and fr['art']==sf['art'],'current actual source frame fixed state or art differs from full provider n148'
 cam=actual['cinematic'][str(ORD)];old=prior['cinematic'][str(ORD)]
 assert fr['fixed']['active_camera']==cam['camera']['active']==old['camera']['active']=='Jax / empty fridge' and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry']
 assert math.dist(cam['camera']['position'],old['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],old['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],old['camera']['up'])<1e-5 and abs(cam['camera']['lens']-old['camera']['lens'])<1e-5
 assert H(root/'R10-cameo-visibility.json')==plan['producer_cameo_scope_sha256']
 vis=rd(root/'R10-cameo-visibility.json');assert [v['n']for v in vis]==list(range(118,149)) and all(not v['Brother_vs_Redhead_BVH_pairs'] and not v['banana_vs_Redhead_BVH_pairs'] for v in vis)
 assert vis[-1]['banana_hide_render'] is False and vis[-1]['Brother_arm_screen'][0]<1<vis[-1]['Brother_arm_screen'][2]
 assert H(root/'R10-targeted-evaluated.json')==plan['producer_targeted_actor_art_sha256']
 q=rd(root/'R10-targeted-evaluated.json');assert q['actual']['House 02 • bathroom / window surround vs Bathroom mirror']==0 and q['actual']['House 02 • bathroom / window glass vs Bathroom mirror']==0
 beat=next(b for b in c['beats'] if b['source_ordinals'][0]<=296<=b['source_ordinals'][1]);assert set(c['mapping'][r]['actor'] for r in beat['roles'])=={'Redhead','Brother'}
 return {'actual_active3':sorted(active),'actual_full9':sorted(donor['actor_identities']),'native_camera':cam['camera'],'source_beat':beat['event'],'language':language,'actual_source_ordinal':296,'exact_role_props_art_same_R10_full_provider_n148':True,'prior_provider_run_id':53148502748,'scope':'SCENE DIAGNOSTIC ONLY: exact current one-frame actual identity/geometry admission; authenticated full R10 stock state reference, no V1.1 lock or final visual/physical/code QA approval'}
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

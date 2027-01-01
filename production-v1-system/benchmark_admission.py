"""One separate internal speed benchmark actual source scene R7 n244; no production/approval marker."""
import json,hashlib,math,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();rd=lambda p:json.loads(Path(p).read_text())
N='9fbe1e8e87158b67df2e857f83342373b30b9d3f3f9dad554313826b8954e0f1';REPO='decadentnz03-svg/ro';BR='refs/heads/jax-family/de-ch-20270101/ep03-s02-r7-540-speed-benchmark';BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/'source-clock.json');c=rd(root/'contract.json');inv=rd(root/'inventory.json');donor=rd(root/'donor.json');deps=set(s['dependencies'])
 assert plan['purpose']=='internal_review_only_speed_benchmark_no_stock_or_approval' and plan['schema']==1 and plan['repository']==REPO and plan['branch']==BR and plan['native_sha256']==H(root/'native.blend')==actual['native_sha256']==N
 assert plan['spec_sha256']==H(root/'spec.json') and plan['inventory_sha256']==H(root/'inventory.json')==actual['inventory_sha256'] and plan['donor_snapshot_sha256']==H(root/'donor.json') and plan['contract_sha256']==H(root/'contract.json') and plan['source_clock_sha256']==H(root/'source-clock.json')
 assert v1.profile(s,clock)==(140,255) and clock['source_sha256']==plan['source_sha256'] and plan['source_ordinal']==clock['output_to_source_ordinal'][244]==488 and plan['source_pts']==clock['source_pts'][488]==124928 and plan['time_base']=='1/15360' and plan['output_ordinal']==244 and plan['blender_frame']==105
 assert plan['native_resolution']==[1080,1920] and plan['native_eevee_render_samples']==64 and plan['review_resolution']==[540,960] and plan['review_eevee_render_samples']==16 and plan['render_only_one_png']is True and plan['review_live_external_dependencies']==[]
 assert set(plan['tool_sha256'])=={'benchmark_admission.py','benchmark_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'} and all(H(HERE/k)==v for k,v in plan['tool_sha256'].items())
 active=style.native_cast_required(root,s,c,clock,deps,inv,actual,donor);style.donor_coverage(root,s,c,deps,donor,set(c['targets']));family.family_roles(root,c,s,deps);family.language(root,c,s,deps);style.asset_checks(root,inv,rd(root/'assets.json'))
 assert active=={'MOM_REAL','CAT03','SISTER03'} and len(donor['actor_identities'])==7 and all(actual['actor_identities'][a]==donor['actor_identities'][a]for a in active)
 local=rd(root/'S02-current-local-n244-stock.json');delta=rd(root/'S02-r7-current-exact-scope.json');prior=rd(root/'authenticated-53167796058-actual-scene-diagnostic-receipt.json')
 assert H(root/'S02-current-local-n244-stock.json')==plan['same_native_local_oneframe_sha256'] and H(root/'S02-r7-current-exact-scope.json')==plan['exact_current_tail_delta_sha256'] and H(root/'authenticated-53167796058-actual-scene-diagnostic-receipt.json')==plan['actual_approved_R6_receipt_sha256']
 assert delta['current_native_sha256']==N and delta['source_n244_same_visible_Mom_and_camera_art_prop']is True and delta['hidden_only_changed_current_n244_actor_cache']==['CAT03']
 assert prior['run_id']==53167796058 and prior['job_id']==164642707476 and prior['actual_png_sha256']==plan['actual_approved_R6_image_sha256']=='a612e5ba247767553c3ca4bb3189f848bb75ff97b23aca99cfe2c3fd7e95346a' and prior['source_ordinal']==488
 assert local['native_sha256']==N and local['frame_range']==actual['frame_range']==[244,244] and actual['blender_first_frame']==105 and actual['resolution']==[1080,1920] and all(set(actual[k])=={'244'}for k in ('frames','diagnostics','cinematic'))
 assert actual['actor_identities']==local['actor_identities'] and actual['frames']['244']==local['frames']['244']
 cam=actual['cinematic']['244'];ref=local['cinematic']['244'];assert cam['camera']==ref['camera'] and cam['camera']['active']=='S02 03 · Mama schmilzt' and not cam['camera_inside_closed_solid']and not cam['near_clip_geometry']
 return {'native_camera':cam['camera'],'actual_current_approved_visible_state':True,'scope':'INTERNAL BENCHMARK ONLY, current one-frame identity/source/visible state, no full stock or new user appearance approval.'}
def main():
 root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();plan=rd(root/'scene-diagnostic-plan.json');actual=rd(out/'actual-one-frame-stock.json');receipt=rd(out/'actual-one-frame-stock-receipt.json');rt=rd(out/'actual-runtime.json');env=os.environ
 assert env.get('GITHUB_ACTIONS')=='true' and env.get('RUNNER_ENVIRONMENT')=='github-hosted' and env.get('GITHUB_REPOSITORY')==REPO and env.get('GITHUB_REF')==BR
 assert rt['repository']==REPO and rt['branch']==BR and rt['commit']==env['GITHUB_SHA'] and rt['run_id']==int(env['GITHUB_RUN_ID']) and rt['attempt']==int(env['GITHUB_RUN_ATTEMPT']) and rt['runner']==env['RUNNER_NAME'] and rt['job_id']>0 and rt['blender_binary_sha256']==BINARY
 jobs=rd(out/'provider-current-job-readback.json')['jobs'];repo=rd(out/'provider-repository-readback.json')
 j=[x for x in jobs if x['name']==env['GITHUB_JOB']and x['head_sha']==env['GITHUB_SHA']and x['runner_name']==env['RUNNER_NAME']and x['run_id']==int(env['GITHUB_RUN_ID'])and x['run_attempt']==int(env['GITHUB_RUN_ATTEMPT'])]
 assert repo['full_name']==REPO and repo['visibility']=='public'and not repo['private'] and len(j)==1 and j[0]['id']==rt['job_id']and j[0]['status']=='in_progress'and 'ubuntu-22.04'in j[0]['labels']
 assert rt['manifest_sha256']==H(root/'SCENE_DIAGNOSTIC_SHA256SUMS')and receipt['native_sha256']==N and receipt['snapshot_sha256']==H(out/'actual-one-frame-stock.json')and receipt['frames']==1
 x=data_gate(root,actual,plan);x.update({'status':'INTERNAL_SPEED_BENCHMARK_ONLY','plan_sha256':H(root/'scene-diagnostic-plan.json'),'actual_snapshot_sha256':H(out/'actual-one-frame-stock.json'),'runtime_sha256':H(out/'actual-runtime.json'),'run_id':rt['run_id'],'job_id':rt['job_id'],'native_sha256':N})
 (out/'scene-diagnostic-admission.json').write_text(json.dumps(x,indent=2)+'\n')
if __name__=='__main__':main()

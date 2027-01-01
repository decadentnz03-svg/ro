"""Saved-scene representative ONLY. No V1.1 init, full stock collection or approval."""
import hashlib,json,math,os,sys,subprocess,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
N='f6dd9c59bd75f0d2499ca4df685ccaac8436909ef072d3edce54727450248f40'
C04='f4603827b4dd053c692eea1bbb44945dd8c3891cdff4e4e64524faa776305517';C05='ce0bcbd871b0b69aebf851acaab08577ee1883adcfff96ff305f6ca239c7ec26'
BR='refs/heads/jax-family/de-ch-20270101/ep02-s01-c14-color-diagnostic';REPO='decadentnz03-svg/ro';ORD=20
def rd(p):return json.loads(Path(p).read_text())
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/s['source_clock']);c=rd(root/s['style_contract']);inv=rd(root/s['inventory']);donor=rd(root/s['donor_snapshot']);deps=set(s['dependencies']);oldnative='1d7a9f7e27979b960b299a7184adffe44deb3d876203658c9654e4f023f89ec2'
 assert plan['schema']==1 and plan['purpose']=='scene_representative_diagnostic_only_no_v11_lock' and plan['repository']==REPO and plan['branch']==BR and s['episode']=='JFCH02' and s['scene']=='sky01'
 assert plan['native_sha256']==H(root/s['native_blend'])==N==actual['native_sha256'] and H(root/s['inventory'])==actual['inventory_sha256']==plan['inventory_sha256']
 assert plan['spec_sha256']==H(root/'spec.json') and plan['source_clock_sha256']==H(root/s['source_clock']) and plan['source_sha256']==clock['source_sha256']=='cc43465b7f9fdeee3fe5f7f25caa502353054f9c885918f79c5367fb6b3ba7e6'
 assert plan['donor_snapshot_sha256']==H(root/s['donor_snapshot'])==c['donor_snapshot_sha256']=='aefa42878db44b93ceac586ef6a32707d47c5667d010a4aaba4cfe12cc5400c9' and c['story_sha256']==H(root/s['story_lock'])=='471acc712f458fcec6721c058f0aecb822aa442be6db8737be642bae81cfbacc' and plan['contract_sha256']==H(root/s['style_contract'])
 assert plan['output_ordinal']==ORD and plan['blender_frame']==21 and plan['source_ordinal']==clock['output_to_source_ordinal'][ORD]==40 and plan['source_pts']==clock['source_pts'][40]==10240 and plan['time_base']==clock['time_base']=='1/15360'
 assert plan['render_only_one_png'] is True and plan['review_live_external_dependencies']==[] and plan['source_timeline_direction']=='forward_exact_chronological_pts_no_reverse_or_mirror' and all(clock['output_to_source_ordinal'][n]==2*n and clock['source_pts'][2*n]==512*n for n in range(170))
 assert set(plan['tool_sha256'])=={'scene_diagnostic_admission.py','scene_diagnostic_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'} and all(H(HERE/k)==v for k,v in plan['tool_sha256'].items()) and all(H(root/k)==v for k,v in plan['current_preflight_sha256'].items())
 assert v1.profile(s,clock)==(0,169) and s['blender_first_frame']==1 and actual['method']=='actual-loaded-blender-style-v1' and actual['frame_range']==[ORD,ORD] and actual['blender_first_frame']==21 and actual['fps']=='30/1' and actual['resolution']==[1080,1920] and actual['engine']==s['engine']=='CYCLES'
 assert all(set(actual[k])=={str(ORD)}for k in ('frames','diagnostics','cinematic'))
 active=style.native_cast_required(root,s,c,clock,deps,inv,actual,donor);style.donor_coverage(root,s,c,deps,donor,set(c['targets']));language=family.language(root,c,s,deps);family.family_roles(root,c,s,deps);style.asset_checks(root,inv,rd(root/s['asset_ledger']))
 assert len(active)==12 and set(donor['actor_identities'])-active=={'MOM_REAL'}
 for r in active:
  a=actual['actor_identities'][r];z=donor['actor_identities'][r];t=c['targets'][r];assert not t['identity_overrides'] and all(a[k]==z[k]for k in ('rig','skin','hair','face'))
  assert [a[k]==z[k]for k in ('wardrobe_design','wardrobe_appearance')]==([True,True]if t['wardrobe']=='preserve'else[False,False])
 local=rd(root/'actual-current-n20-stock.json');base=rd(root/'actual-C13-local-n20-stock.json');assert base['native_sha256']==oldnative and local['native_sha256']==N and {k:v for k,v in local.items()if k!='native_sha256'}=={k:v for k,v in base.items()if k!='native_sha256'}
 fr=actual['frames'][str(ORD)];sf=local['frames'][str(ORD)];assert actual['actor_identities']==local['actor_identities'] and fr['fixed']==sf['fixed'] and fr['art']==sf['art'] and set(fr['fixed']['cast'])==active and set(fr['art'])==set(inv['art']) and set(fr['fixed']['prop_motion'])==set(inv['prop_anchors'])
 cam=actual['cinematic'][str(ORD)];oc=local['cinematic'][str(ORD)];assert fr['fixed']['active_camera']==cam['camera']['active']==oc['camera']['active']=='CAM01_narrator' and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry'] and math.dist(cam['camera']['position'],oc['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],oc['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],oc['camera']['up'])<1e-5 and abs(cam['camera']['lens']-oc['camera']['lens'])<1e-5
 par=rd(root/'actual-C14-exact-all170-grade-parity.json');assert par['prior']['native_sha256']==oldnative and par['current']['native_sha256']==N and par['all170_native_states_exact'] and par['prior']['frames']==par['current']['frames'] and [q['n']for q in par['current']['frames']]==list(range(170))
 grade=rd(root/'actual-C14-actor-only-source-color-proof.json');assert grade['prior_native_sha256']==oldnative and grade['native_sha256']==N and par['current']['actual_grade_members']=={k:v['owner_mesh_names']for k,v in grade['masks'].items()} and grade['zero_pass_index_other_scene_meshes'] and grade['source_sha256']==clock['source_sha256']
 assert grade['source_original_S02_F796_and_C04_actual_samples_sha256']==H(root/'actual-source-S02-color-measurement.json') and grade['source_S01_F40_C13_samples_sha256']==H(root/'actual-source-S01-color-measurement.json') and all(v['mask_use_antialiasing'] for v in grade['masks'].values()) and not set(sum(par['current']['actual_grade_members'].values(),[]))&set(inv['art'])
 prev=rd(root/'stock-full-preflight-verified.json');receipt=rd(root/'prior-C13-preview-receipt.json');rgb=rd(root/'prior-C13-original-strict-RGB-gate-FAIL.json');assert prev['actual_native_sha256']==receipt['native_sha256']==oldnative and prev['actual_provider_snapshot_sha256']==receipt['actual_full_stock_sha256']=='d007aaacadc3d714a97d6a41d7be89ef138cf5f2678bdb0be65c439dc201b375' and receipt['frames']==170 and receipt['strict_stock_RGB_gate']=='FAIL_UNCHANGED' and receipt['diagnostic_only'] and rgb['production_admission'] is False
 assert receipt['actual_recovery_run']==53164601783 and receipt['actual_recovery_job']==164632657652 and receipt['preview_sha256']=='2a667a7303a21e10f00cb41d6f5871ca2a3dc53a2fa3e2ace588c7670b1056a8'
 assert rd(root/'actual-C06-S02-source-color-review.json')['producer_manually_viewed_exact_board'] is True and rd(root/s['native_evidence'])['status']=='PENDING_FULL_ACTUAL_GITHUB_STOCK' and rd(root/s['physical_review'])['status']=='PENDING_FULL_ACTUAL_GITHUB_STOCK_AND_INDEPENDENT_QA'
 return {'actual_active12':sorted(active),'actual_full13':sorted(donor['actor_identities']),'native_camera':cam['camera'],'language':language,'actual_source_ordinal':40,'same_roles_props_art_camera_as_fresh_local_oneframe':True,'grade_proof_sha256':H(root/'actual-C14-actor-only-source-color-proof.json'),'scope':'S01 OWNER REQUESTED COLOR SCALE REPRESENTATIVE n20 ONLY. Prior C13 actual review video remains unchanged and strict production RGB failure preserved. C14 exact source grade and all170 native parity; no new full stock/V1.1 lock or video.'}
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

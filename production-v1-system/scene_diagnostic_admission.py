"""Saved-scene n38 representative ONLY. Actual current prior full stock + fresh oneframe; no V1.1 lock or full physical PASS."""
import hashlib,json,math,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
N='4afdb3bd6ca8757d3cab89884d2cf65cf3aedd322b645811d20725118e641393'
FULL='54b7dc8d82728d978b8ae6366d3f061044919e87497527a07e5681ececdcc0d1'
BR='refs/heads/jax-family/de-ch-20270101/ep01-r17c-diagnostic';REPO='decadentnz03-svg/ro';ORD=38;SOURCE=76;FRAME=39;PTS=19456
CAM='S01 / Das erste Päckli';RUN=53150403399;AGG=164591150029
PREP_COMMIT='086e6a26e45c8ddf281d29f0bcbf651c66f95638';RETURN_COMMIT='eeca682dab90ec44ad4597ac82e73c4fdfe612d9'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
PREFIX='authenticated-gh-53150403399-'
PROOFS={'derived-n38-stock.json','prepare-result.json','runtime.json','shard-jobs.json','terminal-readback.json','n38-extraction-proof.json'}
def rd(p):return json.loads(Path(p).read_text())
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/s['source_clock']);c=rd(root/s['style_contract']);inv=rd(root/s['inventory']);donor=rd(root/s['donor_snapshot']);deps=set(s['dependencies'])
 assert plan['schema']==1 and plan['purpose']=='scene_representative_diagnostic_only_no_v11_lock' and plan['repository']==REPO and plan['branch']==BR
 assert plan['native_sha256']==H(root/s['native_blend'])==N==actual['native_sha256'] and H(root/s['inventory'])==actual['inventory_sha256']==plan['inventory_sha256']
 assert plan['spec_sha256']==H(root/'spec.json') and plan['source_clock_sha256']==H(root/s['source_clock']) and plan['source_sha256']==clock['source_sha256'] and plan['donor_snapshot_sha256']==H(root/s['donor_snapshot']) and plan['contract_sha256']==H(root/s['style_contract'])
 assert plan['output_ordinal']==ORD and plan['blender_frame']==FRAME and plan['source_ordinal']==clock['output_to_source_ordinal'][ORD]==SOURCE and plan['source_pts']==clock['source_pts'][SOURCE]==PTS and plan['time_base']==clock['time_base']=='1/15360'
 assert plan['render_only_one_png'] is True and plan['review_live_external_dependencies']==[] and plan['expected_original_camera']==CAM
 assert set(plan['tool_sha256'])=={'scene_diagnostic_admission.py','scene_diagnostic_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'}
 assert all(H(HERE/k)==v for k,v in plan['tool_sha256'].items())
 assert v1.profile(s,clock)==(0,270) and s['blender_first_frame']==1
 assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1 and actual['frame_range']==[ORD,ORD] and actual['blender_first_frame']==FRAME and actual['fps']=='30/1' and actual['resolution']==[1080,1920] and actual['engine']==s['engine']=='BLENDER_EEVEE_NEXT'
 assert all(set(actual[k])=={str(ORD)} for k in ('frames','diagnostics','cinematic'))
 # Authenticate complete prior provider stock and exactly the selected n38 data subset.
 assert set(plan['prior_actual_provider_evidence_sha256'])=={PREFIX+n for n in PROOFS}
 assert all(H(root/k)==v for k,v in plan['prior_actual_provider_evidence_sha256'].items())
 assert plan['prior_full_stock_native_evidence_sha256']==FULL
 prev=rd(root/(PREFIX+'derived-n38-stock.json'));extract=rd(root/(PREFIX+'n38-extraction-proof.json'));report=rd(root/(PREFIX+'prepare-result.json'));terminal=rd(root/(PREFIX+'terminal-readback.json'));rt=rd(root/(PREFIX+'runtime.json'));priorjobs=rd(root/(PREFIX+'shard-jobs.json'))['jobs']
 assert extract['source_full_native_evidence_sha256']==FULL and extract['actual_provider_run']==RUN and extract['actual_completed_aggregate_job']==AGG and extract['actual_return_commit']==RETURN_COMMIT and extract['output_ordinal']==ORD and extract['source_ordinal']==SOURCE and extract['source_pts']==PTS and extract['native_frame']==FRAME and extract['exact_selected_snapshot_sha256']==H(root/(PREFIX+'derived-n38-stock.json'))
 assert terminal['run_id']==RUN and terminal['status']=='completed' and terminal['conclusion']=='success' and terminal['head_sha']==PREP_COMMIT and terminal['return_commit']==RETURN_COMMIT and terminal['decoded_native_evidence_sha256']==FULL and terminal['actual_ordinals']==271 and terminal['sha256sum_verified'] is True
 assert len(terminal['jobs'])==7 and all(j['status']=='completed' and j['conclusion']=='success' and j['run_id']==RUN for j in terminal['jobs'])
 agg=[j for j in terminal['jobs'] if j['name']=='stock-aggregate'];assert len(agg)==1 and agg[0]['id']==AGG
 assert rt['repository']==REPO and rt['ref']=='refs/heads/jax-family/de-ch-20270101/ep01' and rt['commit']==PREP_COMMIT and int(rt['run'])==RUN and rt['runner_environment']=='github-hosted' and rt['blender_binary_sha256']==BINARY and len(rt['shards'])==6
 assert report['native_sha256']==N and report['native_evidence_sha256']==FULL and report['frames']==271 and report['rendered_frames']==0 and report['global_numerical_gate_ok'] is True and len(report['shards'])==6
 ranges=[[0,44],[45,89],[90,134],[135,179],[180,224],[225,270]]
 for i,row in enumerate(report['shards']):
  name='stock-shard-'+str(i).zfill(2)
  assert row['range']==ranges[i] and row['native_sha256']==N and row['terminal_conclusion']=='success' and row['rendered_frames']==0
  q=[j for j in priorjobs if j['name']==name];z=[j for j in terminal['jobs'] if j['name']==name]
  assert len(q)==len(z)==1 and q[0]['id']==z[0]['id']==row['job_id'] and q[0]['status']=='completed' and q[0]['conclusion']=='success' and 'ubuntu-22.04'in q[0]['labels']
 assert prev['native_sha256']==N and prev['frame_range']==[ORD,ORD] and prev['blender_first_frame']==FRAME and prev['inventory_sha256']==actual['inventory_sha256'] and all(set(prev[k])=={str(ORD)}for k in ('frames','diagnostics','cinematic'))
 active=style.native_cast_required(root,s,c,clock,deps,inv,actual,donor);style.donor_coverage(root,s,c,deps,donor,set(c['targets']));language=family.language(root,c,s,deps);family.family_roles(root,c,s,deps);style.asset_checks(root,inv,rd(root/s['asset_ledger']))
 assert active=={'Redhead','Brother','Mom','FR01.Grandma','FR01.Uncle','DAD | R6','TCH-PRINCIPAL'} and len(donor['actor_identities'])==10
 assert all(actual['actor_identities'][r]==donor['actor_identities'][r] for r in active) and actual['actor_identities']==prev['actor_identities']
 assert actual['roles']==prev['roles']=={a:x['parts'] for a,x in inv['actors'].items()} and actual['cameras']==prev['cameras']==inv['cameras'] and actual['prop_anchors']==prev['prop_anchors']==inv['prop_anchors'] and actual['camera_render_mapping']==prev['camera_render_mapping']
 fr=actual['frames'][str(ORD)];sf=prev['frames'][str(ORD)]
 assert set(fr['fixed']['cast'])==active and set(fr['art'])==set(inv['art']) and set(fr['fixed']['prop_motion'])==set(inv['prop_anchors'])
 assert fr['fixed']['cast']==sf['fixed']['cast'] and fr['fixed']['prop_motion']==sf['fixed']['prop_motion'] and fr['art']==sf['art'],'actual same-source protected role/prop/art state differs from authenticated prior full provider n38'
 cam=actual['cinematic'][str(ORD)];old=prev['cinematic'][str(ORD)]
 assert fr['fixed']['active_camera']==cam['camera']['active']==old['camera']['active']==CAM and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry']
 assert cam['camera']['type']==old['camera']['type']=='PERSP' and math.dist(cam['camera']['position'],old['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],old['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],old['camera']['up'])<1e-5 and abs(cam['camera']['lens']-old['camera']['lens'])<1e-5
 beat=next(x for x in c['beats'] if x['source_ordinals'][0]<=SOURCE<=x['source_ordinals'][1]);assert set([c['mapping'][r]['actor']for r in beat['roles']])<=active
 return {'actual_active7':sorted(active),'actual_full10':sorted(donor['actor_identities']),'native_camera':cam['camera'],'source_beat':beat['event'],'language':language,'actual_source_ordinal':SOURCE,'actual_prior_full_native_evidence_sha256':FULL,'exact_role_props_art_same_authenticated_provider_n38':True,'scope':'SCENE DIAGNOSTIC ONLY; fresh actual one-frame identity/geometric admission compared to authenticated prior full stock n38. Prior full271 numerical scope PASS, independent physical candidate adjudication pending, no stock V1.1 init/lock or production PASS.'}
def main():
 root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();plan=rd(root/'scene-diagnostic-plan.json');actual=rd(out/'actual-one-frame-stock.json');receipt=rd(out/'actual-one-frame-stock-receipt.json');rt=rd(out/'actual-runtime.json');env=os.environ
 assert env.get('GITHUB_ACTIONS')=='true' and env.get('RUNNER_ENVIRONMENT')=='github-hosted' and env.get('GITHUB_REPOSITORY')==REPO and env.get('GITHUB_REF')==BR
 assert rt['repository']==REPO and rt['branch']==BR and rt['commit']==env['GITHUB_SHA'] and rt['run_id']==int(env['GITHUB_RUN_ID']) and rt['attempt']==int(env['GITHUB_RUN_ATTEMPT']) and rt['job_key']==env['GITHUB_JOB'] and rt['runner']==env['RUNNER_NAME'] and rt['job_id']>0 and rt['blender_binary_sha256']==BINARY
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

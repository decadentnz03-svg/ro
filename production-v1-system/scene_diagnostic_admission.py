"""Saved-scene n38 representative ONLY. Actual current prior full stock + fresh oneframe; no V1.1 lock or full physical PASS."""
import hashlib,json,math,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
PREV='4afdb3bd6ca8757d3cab89884d2cf65cf3aedd322b645811d20725118e641393'
BASE='d07cef262b7e5ff31a810a113ab268496fcefbb96e2337af18e9370c92ac4c88'
R19BASE='a3235fe1fd30ac6504c42450ed2f62a1f0daa4cb8f805babdeb62ad65b67e852'
N='ff268065dd00a6262cc4900ccc30e94b67172ba2c3e476036c20740b872c3c6e'
FULL='54b7dc8d82728d978b8ae6366d3f061044919e87497527a07e5681ececdcc0d1'
BR='refs/heads/jax-family/de-ch-20270101/ep01-r20-diagnostic';REPO='decadentnz03-svg/ro';ORD=38;SOURCE=76;FRAME=39;PTS=19456
CAM='S01 / Das erste Päckli';RUN=53150403399;AGG=164591150029
PREP_COMMIT='086e6a26e45c8ddf281d29f0bcbf651c66f95638';RETURN_COMMIT='eeca682dab90ec44ad4597ac82e73c4fdfe612d9'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
PREFIX='authenticated-gh-53150403399-'
TREE={'glass bauble.012', 'seasonal tree.001', 'glass bauble.002', 'glass bauble.008', 'glass bauble.004', 'R5 seasonal tree grounded base', 'seasonal tree.002', 'glass bauble.003', 'glass bauble.013', 'seasonal tree', 'glass bauble.006', 'glass bauble', 'glass bauble.011', 'glass bauble.005', 'R5 seasonal tree actual trunk', 'glass bauble.014', 'glass bauble.007', 'glass bauble.010', 'glass bauble.001', 'glass bauble.009'}
LIGHTS={'window key','cool fill','ceiling bounce','R17 real reverse room soft fill'}
R18_PREFIX='authenticated-r18b-gh-53158563695-'
R18_PROOFS={'actual-one-frame-stock-receipt.json','actual-scene-diagnostic-receipt.json','actual-runtime.json','root-actual-jobs.json','SHA256SUMS'}
R19_PREFIX='authenticated-r19-gh-53160772402-'
R19_PROOFS={'actual-one-frame-stock-receipt.json','actual-scene-diagnostic-receipt.json','actual-runtime.json','root-actual-jobs.json','SHA256SUMS'}
PROOFS={'derived-n38-stock.json','prepare-result.json','runtime.json','shard-jobs.json','terminal-readback.json','n38-extraction-proof.json'}
def rd(p):return json.loads(Path(p).read_text())
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/s['source_clock']);c=rd(root/s['style_contract']);inv=rd(root/s['inventory']);donor=rd(root/s['donor_snapshot']);deps=set(s['dependencies'])
 assert plan['schema']==1 and plan['purpose']=='scene_representative_diagnostic_only_no_v11_lock' and plan['repository']==REPO and plan['branch']==BR
 assert plan['native_sha256']==H(root/s['native_blend'])==N==actual['native_sha256'] and H(root/s['inventory'])==actual['inventory_sha256']==plan['inventory_sha256']
 assert plan['spec_sha256']==H(root/'spec.json') and plan['source_clock_sha256']==H(root/s['source_clock']) and plan['source_sha256']==clock['source_sha256'] and plan['donor_snapshot_sha256']==H(root/s['donor_snapshot']) and plan['contract_sha256']==H(root/s['style_contract'])
 assert plan['output_ordinal']==ORD and plan['blender_frame']==FRAME and plan['source_ordinal']==clock['output_to_source_ordinal'][ORD]==SOURCE and plan['source_pts']==clock['source_pts'][SOURCE]==PTS and plan['time_base']==clock['time_base']=='1/15360'
 assert plan['render_only_one_png'] is True and plan['review_live_external_dependencies']==[] and plan['expected_original_camera']==CAM
 assert plan['source_timeline_direction']=='forward_exact_chronological_pts_no_reverse_or_mirror' and all(clock['output_to_source_ordinal'][n]==2*n for n in range(271))
 assert set(plan['tool_sha256'])=={'scene_diagnostic_admission.py','scene_diagnostic_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'}
 assert all(H(HERE/k)==v for k,v in plan['tool_sha256'].items())
 assert v1.profile(s,clock)==(0,270) and s['blender_first_frame']==1
 assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1 and actual['frame_range']==[ORD,ORD] and actual['blender_first_frame']==FRAME and actual['fps']=='30/1' and actual['resolution']==[1080,1920] and actual['engine']==s['engine']=='BLENDER_EEVEE_NEXT'
 assert all(set(actual[k])=={str(ORD)} for k in ('frames','diagnostics','cinematic'))
 # Authenticate complete prior provider stock and exactly the selected n38 data subset.
 assert set(plan['prior_actual_provider_evidence_sha256'])=={PREFIX+n for n in PROOFS}
 assert all(H(root/k)==v for k,v in plan['prior_actual_provider_evidence_sha256'].items())
 assert plan['prior_full_stock_native_evidence_sha256']==FULL
 assert plan['prior_native_sha256']==PREV
 prev=rd(root/(PREFIX+'derived-n38-stock.json'));extract=rd(root/(PREFIX+'n38-extraction-proof.json'));report=rd(root/(PREFIX+'prepare-result.json'));terminal=rd(root/(PREFIX+'terminal-readback.json'));rt=rd(root/(PREFIX+'runtime.json'));priorjobs=rd(root/(PREFIX+'shard-jobs.json'))['jobs']
 assert extract['source_full_native_evidence_sha256']==FULL and extract['actual_provider_run']==RUN and extract['actual_completed_aggregate_job']==AGG and extract['actual_return_commit']==RETURN_COMMIT and extract['output_ordinal']==ORD and extract['source_ordinal']==SOURCE and extract['source_pts']==PTS and extract['native_frame']==FRAME and extract['exact_selected_snapshot_sha256']==H(root/(PREFIX+'derived-n38-stock.json'))
 assert terminal['run_id']==RUN and terminal['status']=='completed' and terminal['conclusion']=='success' and terminal['head_sha']==PREP_COMMIT and terminal['return_commit']==RETURN_COMMIT and terminal['decoded_native_evidence_sha256']==FULL and terminal['actual_ordinals']==271 and terminal['sha256sum_verified'] is True
 assert len(terminal['jobs'])==7 and all(j['status']=='completed' and j['conclusion']=='success' and j['run_id']==RUN for j in terminal['jobs'])
 agg=[j for j in terminal['jobs'] if j['name']=='stock-aggregate'];assert len(agg)==1 and agg[0]['id']==AGG
 assert rt['repository']==REPO and rt['ref']=='refs/heads/jax-family/de-ch-20270101/ep01' and rt['commit']==PREP_COMMIT and int(rt['run'])==RUN and rt['runner_environment']=='github-hosted' and rt['blender_binary_sha256']==BINARY and len(rt['shards'])==6
 assert report['native_sha256']==PREV and report['native_evidence_sha256']==FULL and report['frames']==271 and report['rendered_frames']==0 and report['global_numerical_gate_ok'] is True and len(report['shards'])==6
 ranges=[[0,44],[45,89],[90,134],[135,179],[180,224],[225,270]]
 for i,row in enumerate(report['shards']):
  name='stock-shard-'+str(i).zfill(2)
  assert row['range']==ranges[i] and row['native_sha256']==PREV and row['terminal_conclusion']=='success' and row['rendered_frames']==0
  q=[j for j in priorjobs if j['name']==name];z=[j for j in terminal['jobs'] if j['name']==name]
  assert len(q)==len(z)==1 and q[0]['id']==z[0]['id']==row['job_id'] and q[0]['status']=='completed' and q[0]['conclusion']=='success' and 'ubuntu-22.04'in q[0]['labels']
 assert prev['native_sha256']==PREV and prev['frame_range']==[ORD,ORD] and prev['blender_first_frame']==FRAME and prev['inventory_sha256']==actual['inventory_sha256'] and all(set(prev[k])=={str(ORD)}for k in ('frames','diagnostics','cinematic'))
 active=style.native_cast_required(root,s,c,clock,deps,inv,actual,donor);style.donor_coverage(root,s,c,deps,donor,set(c['targets']));language=family.language(root,c,s,deps);family.family_roles(root,c,s,deps);style.asset_checks(root,inv,rd(root/s['asset_ledger']))
 assert active=={'Redhead','Brother','Mom','FR01.Grandma','FR01.Uncle','DAD | R6','TCH-PRINCIPAL'} and len(donor['actor_identities'])==10
 assert all(actual['actor_identities'][r]==donor['actor_identities'][r] for r in active) and actual['actor_identities']==prev['actor_identities']
 assert actual['roles']==prev['roles']=={a:x['parts'] for a,x in inv['actors'].items()} and actual['cameras']==prev['cameras']==inv['cameras'] and actual['prop_anchors']==prev['prop_anchors']==inv['prop_anchors'] and actual['camera_render_mapping']==prev['camera_render_mapping']
 # Current native exact same role/prop state as authenticated prior full provider n38,
 # but real targeted camera/light correction intentionally differs. Bind actual current local oneframe.
 assert set(plan['current_preflight_sha256'])=={'R18B-current-local-n38-stock.json','R18B-local-n38-receipt.json','R18B-current-transfer-camera-proof.json','R18B-source-composition-fit.json'}
 assert all(H(root/k)==v for k,v in plan['current_preflight_sha256'].items())
 local=rd(root/'R18B-current-local-n38-stock.json');lr=rd(root/'R18B-local-n38-receipt.json');delta=rd(root/'R18B-current-transfer-camera-proof.json')
 assert local['native_sha256']==BASE and local['inventory_sha256']==actual['inventory_sha256'] and local['frame_range']==[ORD,ORD] and local['blender_first_frame']==FRAME and local['actor_identities']==actual['actor_identities']
 assert lr['native_sha256']==BASE and lr['snapshot_sha256']==H(root/'R18B-current-local-n38-stock.json') and lr['frames']==1
 fit=rd(root/'R18B-source-composition-fit.json')
 assert fit['current_native_sha256']==BASE and fit['source_ordinal']==SOURCE and fit['source_pts']==PTS and fit['source_sha256']==plan['source_sha256'] and set(fit['source_tree_cutaway_exact_names'])==TREE
 assert delta['prior_native_sha256']==PREV and delta['native_sha256']==BASE and delta['old']['actor_prop_non_target_camera_world_visibility_sha256']==delta['new']['actor_prop_non_target_camera_world_visibility_sha256'] and delta['old']['rows_count']==delta['new']['rows_count'] and delta['new']['reverse_fill_w']==180 and delta['old']['reverse_fill_w']==860
 assert len(delta['new']['reverse_rows'])==52 and all(not r['raw_near']for r in delta['new']['reverse_rows']) and len(delta['new']['whole_scene_midpoint_depth'])==10 and all(r['actual_distinct_art_hits']>=r['minimum']for r in delta['new']['whole_scene_midpoint_depth'])
 assert set(plan['source_tree_cutaway_exact_names'])==TREE and len(delta['new']['tree_cutaway_states'])==271 and all(set(r['states'])==TREE and all(v==[r['n'] in (set(range(25,51))|set(range(188,214))),r['n'] in (set(range(25,51))|set(range(188,214)))] for v in r['states'].values())for r in delta['new']['tree_cutaway_states'])
 before=next(r for r in delta['old']['reverse_rows']if r['n']==ORD);after=next(r for r in delta['new']['reverse_rows']if r['n']==ORD)
 assert after['subjects']['Redhead | Right Arm']['own']>=8>before['subjects']['Redhead | Right Arm']['own'] and after['subjects']['Grandma | Left Arm']['own']>=6>before['subjects']['Grandma | Left Arm']['own'] and after['subjects']['Früchtekuchen / Karton']['own']>=6
 # R18B current exact actual provider picture (source camera/roles preserved, owner's lighting rejected).
 assert plan['lighting_prior_native_sha256']==BASE
 assert set(plan['actual_r18b_prior_receipts_sha256'])=={R18_PREFIX+n for n in R18_PROOFS}
 assert all(H(root/k)==v for k,v in plan['actual_r18b_prior_receipts_sha256'].items())
 priorreceipt=rd(root/(R18_PREFIX+'actual-one-frame-stock-receipt.json'));priorpic=rd(root/(R18_PREFIX+'actual-scene-diagnostic-receipt.json'));priorruntime=rd(root/(R18_PREFIX+'actual-runtime.json'));priorjobs18=rd(root/(R18_PREFIX+'root-actual-jobs.json'))
 assert priorreceipt['native_sha256']==BASE and priorreceipt['snapshot_sha256']==H(root/'R18B-current-local-n38-stock.json')=='f897fc68868464b1e6769b0a91daa126527990138140e10680c868a3cb59cafe' and priorreceipt['frames']==1
 assert priorpic['native_sha256']==BASE and priorpic['output_ordinal']==ORD and priorpic['source_ordinal']==SOURCE and priorpic['source_pts']==PTS and priorpic['blender_frame']==FRAME and priorpic['run_id']==53158563695 and priorpic['job_id']==164613647895 and priorpic['actual_png_sha256']=='2dff1063141d19c24f07afd10f87fdd15f3428ae75169fba83c983ec7e0c023c' and priorpic['camera_and_scene_same_before_after'] is True and priorpic['rendered_frames']==1
 assert priorruntime['repository']==REPO and priorruntime['branch']=='refs/heads/jax-family/de-ch-20270101/ep01-r18b-diagnostic' and priorruntime['commit']=='ecef9096d13f2bee9e56af1510eb23e509e13109' and priorruntime['run_id']==53158563695 and priorruntime['job_id']==164613647895 and priorruntime['runner_environment']=='github-hosted' and priorruntime['blender_binary_sha256']==BINARY
 assert len(priorjobs18)==1 and priorjobs18[0]['id']==164613647895 and priorjobs18[0]['run_id']==53158563695 and priorjobs18[0]['status']=='completed' and priorjobs18[0]['conclusion']=='success' and len(priorjobs18[0]['steps'])==8 and all(j['conclusion']=='success' for j in priorjobs18[0]['steps'])
 prior_manifest={}
 for line in (root/(R18_PREFIX+'SHA256SUMS')).read_text().splitlines():
  h,n=line.split(None,1);n=n.removeprefix('./');assert n not in prior_manifest;prior_manifest[n]=h
 assert prior_manifest['n38.png']==priorpic['actual_png_sha256'] and prior_manifest['actual-one-frame-stock.json']==priorreceipt['snapshot_sha256'] and all(prior_manifest[k]==H(root/(R18_PREFIX+k))for k in ('actual-runtime.json','actual-one-frame-stock-receipt.json','actual-scene-diagnostic-receipt.json'))
 # Actual R19 exact light-only native delta. The same all-source camera/roles and prop state remain.
 assert set(plan['current_light_preflight_sha256'])=={'R19-current-local-n38-stock.json','R19-local-n38-receipt.json','R19-actual-light-only-proof.json','R19-source-light-sample-observations.json'}
 assert all(H(root/k)==v for k,v in plan['current_light_preflight_sha256'].items())
 current=rd(root/'R19-current-local-n38-stock.json');cr=rd(root/'R19-local-n38-receipt.json');light=rd(root/'R19-actual-light-only-proof.json');obs=rd(root/'R19-source-light-sample-observations.json')
 assert current['native_sha256']==R19BASE and current['inventory_sha256']==actual['inventory_sha256'] and current['frame_range']==[ORD,ORD] and current['blender_first_frame']==FRAME and current['actor_identities']==actual['actor_identities']==local['actor_identities']
 assert cr['native_sha256']==R19BASE and cr['snapshot_sha256']==H(root/'R19-current-local-n38-stock.json') and cr['frames']==1
 assert light['prior_native_sha256']==BASE and light['native_sha256']==R19BASE and set(light['changed_lights_exact'])==LIGHTS and light['old']['same_non_target_states_sha256']==light['new']['same_non_target_states_sha256'] and light['old']['state_count']==light['new']['state_count'] and len(light['new']['target_light_rows'])==271 and len(light['old']['target_light_rows'])==271
 for x,y in zip(light['old']['target_light_rows'],light['new']['target_light_rows']):
  assert x['n']==y['n'] and set(x['lights'])==set(y['lights'])==LIGHTS and all(x['lights'][k]['hide_render']==y['lights'][k]['hide_render'] and x['lights'][k]['hide_viewport']==y['lights'][k]['hide_viewport']for k in LIGHTS)
  assert y['lights']['window key']['energy']==640 and y['lights']['window key']['shadow'] and all(not y['lights'][k]['shadow']for k in LIGHTS-{'window key'})
 assert obs['source_sha256']==clock['source_sha256'] and obs['source_ordinal']==SOURCE and obs['prior_actual_png_sha256']==priorpic['actual_png_sha256']
 # Actual prior R19 single frame reached user and lighting rejected; bind exact baseline without claiming approval.
 assert plan['r20_lighting_prior_native_sha256']==R19BASE and set(plan['actual_r19_prior_receipts_sha256'])=={R19_PREFIX+n for n in R19_PROOFS}
 assert all(H(root/k)==v for k,v in plan['actual_r19_prior_receipts_sha256'].items())
 pr19=rd(root/(R19_PREFIX+'actual-one-frame-stock-receipt.json'));pic19=rd(root/(R19_PREFIX+'actual-scene-diagnostic-receipt.json'));rt19=rd(root/(R19_PREFIX+'actual-runtime.json'));jobs19=rd(root/(R19_PREFIX+'root-actual-jobs.json'))
 assert pr19['native_sha256']==R19BASE and pr19['snapshot_sha256']==H(root/'R19-current-local-n38-stock.json')=='b9d182dc8954e3d9d641df042a359e456cbf63e72cfda9c18f33a43306f07198' and pr19['frames']==1
 assert pic19['native_sha256']==R19BASE and pic19['output_ordinal']==ORD and pic19['source_ordinal']==SOURCE and pic19['source_pts']==PTS and pic19['blender_frame']==FRAME and pic19['run_id']==53160772402 and pic19['job_id']==164620603301 and pic19['actual_png_sha256']=='3a0a17a4a055dd882f8ff536d537d0a5b8c733fc8048639fc04b90b624b5c6cb' and pic19['camera_and_scene_same_before_after'] is True and pic19['rendered_frames']==1
 assert rt19['repository']==REPO and rt19['branch']=='refs/heads/jax-family/de-ch-20270101/ep01-r19-diagnostic' and rt19['commit']=='5ef981e574df3e2a8823229607edb54a3e52f8f5' and rt19['run_id']==53160772402 and rt19['job_id']==164620603301 and rt19['runner_environment']=='github-hosted' and rt19['blender_binary_sha256']==BINARY
 assert len(jobs19)==1 and jobs19[0]['id']==164620603301 and jobs19[0]['run_id']==53160772402 and jobs19[0]['status']=='completed' and jobs19[0]['conclusion']=='success' and len(jobs19[0]['steps'])==8 and all(j['conclusion']=='success'for j in jobs19[0]['steps'])
 manifest19={}
 for line in (root/(R19_PREFIX+'SHA256SUMS')).read_text().splitlines():
  h,n=line.split(None,1);n=n.removeprefix('./');assert n not in manifest19;manifest19[n]=h
 assert manifest19['n38.png']==pic19['actual_png_sha256'] and manifest19['actual-one-frame-stock.json']==pr19['snapshot_sha256'] and all(manifest19[k]==H(root/(R19_PREFIX+k))for k in ('actual-runtime.json','actual-one-frame-stock-receipt.json','actual-scene-diagnostic-receipt.json'))
 assert set(plan['current_r20_light_preflight_sha256'])=={'R20-current-local-n38-stock.json','R20-local-n38-receipt.json','R20-actual-light-only-proof.json','R20-source-R19-light-observations.json'}
 assert all(H(root/k)==v for k,v in plan['current_r20_light_preflight_sha256'].items())
 new=rd(root/'R20-current-local-n38-stock.json');nr=rd(root/'R20-local-n38-receipt.json');ld=rd(root/'R20-actual-light-only-proof.json');ob=rd(root/'R20-source-R19-light-observations.json')
 assert new['native_sha256']==N and new['inventory_sha256']==actual['inventory_sha256'] and new['frame_range']==[ORD,ORD] and new['blender_first_frame']==FRAME and new['actor_identities']==actual['actor_identities']==current['actor_identities']==local['actor_identities']
 assert nr['native_sha256']==N and nr['snapshot_sha256']==H(root/'R20-current-local-n38-stock.json') and nr['frames']==1
 assert ld['prior_native_sha256']==R19BASE and ld['native_sha256']==N and set(ld['changed_lights_exact'])==LIGHTS and ld['old']['same_non_target_states_sha256']==ld['new']['same_non_target_states_sha256'] and ld['old']['state_count']==ld['new']['state_count'] and ld['old']['actual_albedo']==ld['new']['actual_albedo'] and len(ld['new']['target_light_rows'])==271 and len(ld['old']['target_light_rows'])==271
 for x,y in zip(ld['old']['target_light_rows'],ld['new']['target_light_rows']):
  assert x['n']==y['n'] and set(x['lights'])==set(y['lights'])==LIGHTS and all(x['lights'][k]['hide_render']==y['lights'][k]['hide_render']and x['lights'][k]['hide_viewport']==y['lights'][k]['hide_viewport']for k in LIGHTS)
  assert all(y['lights'][k]['energy']==e for k,e in {'window key':400,'cool fill':300,'R17 real reverse room soft fill':70,'ceiling bounce':520}.items()) and all(x['lights'][k]['transform']==y['lights'][k]['transform']for k in LIGHTS-{'ceiling bounce'})
  assert y['lights']['ceiling bounce']['shape']=='RECTANGLE' and y['lights']['ceiling bounce']['size']==12 and y['lights']['ceiling bounce']['size_y']==6 and not y['lights']['ceiling bounce']['shadow'] and y['lights']['ceiling bounce']['specular']==0
 assert ob['source_sha256']==clock['source_sha256'] and ob['source_ordinal']==SOURCE and ob['prior_actual_png_sha256']==pic19['actual_png_sha256']
 fr=actual['frames'][str(ORD)];sf=prev['frames'][str(ORD)];lf=local['frames'][str(ORD)];cf=current['frames'][str(ORD)];nf=new['frames'][str(ORD)]
 assert set(fr['fixed']['cast'])==active and set(fr['art'])==set(inv['art']) and set(fr['fixed']['prop_motion'])==set(inv['prop_anchors'])
 assert fr['fixed']==nf['fixed']==cf['fixed']==lf['fixed'] and fr['fixed']['cast']==sf['fixed']['cast'] and fr['fixed']['prop_motion']==sf['fixed']['prop_motion'] and fr['art']==nf['art'],'actual current R20 fixed state/props/camera+current art differs'
 assert {k for k in fr['art']if fr['art'][k]!=cf['art'][k]}==LIGHTS,'more than intended four indoor lights differ from actual R19'
 assert {k for k in fr['art']if fr['art'][k]!=sf['art'][k]}==TREE|LIGHTS,'more than exact source cutaway and indoor light art differ from prior full native'
 cam=actual['cinematic'][str(ORD)];refs=[a['cinematic'][str(ORD)]for a in (local,current,new)]
 assert fr['fixed']['active_camera']==cam['camera']['active']==CAM and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry']
 for ref in refs:
  assert cam['camera']['active']==ref['camera']['active']==CAM and cam['camera']['type']==ref['camera']['type']=='PERSP' and math.dist(cam['camera']['position'],ref['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],ref['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],ref['camera']['up'])<1e-5 and abs(cam['camera']['lens']-ref['camera']['lens'])<1e-5
 beat=next(x for x in c['beats'] if x['source_ordinals'][0]<=SOURCE<=x['source_ordinals'][1]);assert set([c['mapping'][r]['actor']for r in beat['roles']])<=active
 return {'actual_active7':sorted(active),'actual_full10':sorted(donor['actor_identities']),'native_camera':cam['camera'],'source_beat':beat['event'],'language':language,'actual_source_ordinal':SOURCE,'actual_prior_full_native_evidence_sha256':FULL,'same_roles_props_authenticated_prior_full_n38_and_fresh_current_local_art_camera':True,'scope':'SCENE DIAGNOSTIC ONLY; fresh actual one-frame identity/geometric admission compared to authenticated prior full stock n38. Prior R17C full271 numerical evidence; current R20 lighting-only delta from prior actual R19 original camera/pose at same n38, source forward clock. Current full scene stock/physical review pending, no V1.1 init/lock or production PASS.'}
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

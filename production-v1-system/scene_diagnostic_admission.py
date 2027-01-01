"""Exact current S02 source original camera single representative ONLY; no V1.1 lock or full stock PASS."""
import hashlib,json,math,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
N='e66d52b0017126462df1c40bb2dce82c02850805e23afd773350784fc8a9a6fb'
BR='refs/heads/jax-family/de-ch-20270101/ep03-s02-diagnostic';REPO='decadentnz03-svg/ro';ORD=244;SOURCE=488;FRAME=105;PTS=124928;CAM='S02 03 · Mama schmilzt'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
DONOR='3f0ff472986495df633a65656420a28f27025d9e6e6631b2d7fa8dfc350084fb'
STORY='f3c5d62ffabcd35ca0fec36692fefc5f9ad8044957f3c907528d0f944e0119b3'
def rd(p):return json.loads(Path(p).read_text())
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/s['source_clock']);c=rd(root/s['style_contract']);inv=rd(root/s['inventory']);donor=rd(root/s['donor_snapshot']);deps=set(s['dependencies'])
 assert plan['schema']==1 and plan['purpose']=='scene_representative_diagnostic_only_no_v11_lock' and plan['repository']==REPO and plan['branch']==BR
 assert s['episode']=='JFCH03' and s['scene']=='S02' and plan['native_sha256']==H(root/s['native_blend'])==N==actual['native_sha256'] and H(root/s['inventory'])==actual['inventory_sha256']==plan['inventory_sha256']
 assert plan['spec_sha256']==H(root/'spec.json') and plan['source_clock_sha256']==H(root/s['source_clock']) and plan['source_sha256']==clock['source_sha256'] and plan['donor_snapshot_sha256']==H(root/s['donor_snapshot'])==DONOR and plan['contract_sha256']==H(root/s['style_contract']) and c['story_sha256']==H(root/s['story_lock'])==STORY
 assert plan['output_ordinal']==ORD and plan['blender_frame']==FRAME and plan['source_ordinal']==clock['output_to_source_ordinal'][ORD]==SOURCE and plan['source_pts']==clock['source_pts'][SOURCE]==PTS and plan['time_base']==clock['time_base']=='1/15360'
 assert plan['render_only_one_png'] is True and plan['review_live_external_dependencies']==[] and plan['expected_original_camera']==CAM
 assert plan['source_timeline_direction']=='forward_exact_chronological_pts_no_reverse_or_mirror' and all(clock['output_to_source_ordinal'][n]==2*n and clock['source_pts'][2*n]==512*n for n in range(140,256))
 assert set(plan['tool_sha256'])=={'scene_diagnostic_admission.py','scene_diagnostic_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'}
 assert all(H(HERE/k)==v for k,v in plan['tool_sha256'].items())
 assert v1.profile(s,clock)==(140,255) and s['blender_first_frame']==1
 assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1 and actual['frame_range']==[ORD,ORD] and actual['blender_first_frame']==FRAME and actual['fps']=='30/1' and actual['resolution']==[1080,1920] and actual['engine']==s['engine']=='BLENDER_EEVEE_NEXT'
 assert all(set(actual[k])=={str(ORD)}for k in ('frames','diagnostics','cinematic'))
 active=style.native_cast_required(root,s,c,clock,deps,inv,actual,donor);style.donor_coverage(root,s,c,deps,donor,set(c['targets']));language=family.language(root,c,s,deps);family.family_roles(root,c,s,deps);style.asset_checks(root,inv,rd(root/s['asset_ledger']))
 assert active=={'MOM_REAL','SISTER03','CAT03'} and len(donor['actor_identities'])==7
 assert all(actual['actor_identities'][actor]==donor['actor_identities'][actor]for actor in active)
 assert all(not t['identity_overrides'] for t in c['targets'].values())
 assert actual['roles']=={a:x['parts']for a,x in inv['actors'].items()} and actual['cameras']==inv['cameras'] and actual['prop_anchors']==inv['prop_anchors']
 assert set(plan['current_preflight_sha256'])=={'S02-current-local-n244-stock.json','S02-r6-actual-preflight.json','S02-r6-actual-floor-caption-proof.json','S02-r6-reopened-seat-contact-proof.json','S02-source-timeline.json','S02-Mom-expression-neutral-donor-proof.json','S02-expression-plan.json'}
 assert all(H(root/k)==v for k,v in plan['current_preflight_sha256'].items())
 local=rd(root/'S02-current-local-n244-stock.json');prod=rd(root/'S02-r6-actual-preflight.json');floor=rd(root/'S02-r6-actual-floor-caption-proof.json');seat=rd(root/'S02-r6-reopened-seat-contact-proof.json');timeline=rd(root/'S02-source-timeline.json');exp=rd(root/'S02-Mom-expression-neutral-donor-proof.json')
 assert local['native_sha256']==N and local['inventory_sha256']==actual['inventory_sha256'] and local['frame_range']==[ORD,ORD] and local['blender_first_frame']==FRAME and local['actor_identities']==actual['actor_identities']
 assert prod['native_sha256']==floor['native_sha256']==seat['native_sha256']==N and not prod['source_difference_failures'] and not floor['failures'] and len(prod['frames'])==116 and len(prod['own_contact_rows'])==3308 and not any(r['tri'] for r in prod['own_contact_rows'])
 assert len(floor['support'])==438 and all(r['valid']>=3 for r in floor['support']) and len(floor['actual_captions'])==116 and len(seat['actual_reopened_seat_contact'])==43 and max(abs(v)for r in seat['actual_reopened_seat_contact']for v in r['exact_max_seat_surface_z_minus_actual_leg_surface_z_BU'])<2e-6
 assert exp['native_sha256']==donor['native_sha256'] and all(x['neutral_selector']==0.0 and x['exact_member_sha256']==x['packed_png_sha256'] for x in exp['selected_new_genuine_source_states'].values())
 assert exp['selected_new_genuine_source_states']['126']['packed_png_sha256']=='0b39a2bb7f58f8d8700b4a664bb55612095a7231960dcbdd83ed2a1195be19a8'
 row=next(r for r in prod['frames']if r['n']==ORD);src=next(r for r in timeline['frames']if r['global_output_n']==ORD)
 assert row['F']==src['source_F']==SOURCE and row['source_pts']==src['source_pts']==PTS and src['source_visible_roles']==row['role_visibility']==['MOM_REAL'] and src['source_visual_genuine_Misc_candidates']['MOM_REAL']['genuine_Misc_ID']==row['mom_state']==126 and src['source_mint_melt_phase']=='larger_drips' and row['hearts']>0
 fr=actual['frames'][str(ORD)];old=local['frames'][str(ORD)]
 assert set(fr['fixed']['cast'])==active and set(fr['art'])==set(inv['art']) and set(fr['fixed']['prop_motion'])==set(inv['prop_anchors'])
 assert fr['fixed']==old['fixed'] and fr['art']==old['art'],'actual fresh current oneframe differs from prior same native data-only evidence'
 cam=actual['cinematic'][str(ORD)];prior=local['cinematic'][str(ORD)]
 assert fr['fixed']['active_camera']==cam['camera']['active']==prior['camera']['active']==row['camera']==CAM and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry']
 assert cam['camera']['type']==prior['camera']['type']=='PERSP' and math.dist(cam['camera']['position'],prior['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],prior['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],prior['camera']['up'])<1e-5 and abs(cam['camera']['lens']-prior['camera']['lens'])<1e-5
 beat=next(x for x in c['beats']if x['source_ordinals'][0]<=SOURCE<=x['source_ordinals'][1]);assert set(c['mapping'][r]['actor']for r in beat['roles'])==active
 assert rd(root/s['native_evidence'])['status']=='PENDING_FULL_ACTUAL_GITHUB_STOCK' and rd(root/s['physical_review'])['status']=='PENDING_FULL_ACTUAL_GITHUB_STOCK_AND_INDEPENDENT_QA'
 return {'actual_active3':sorted(active),'actual_full7':sorted(donor['actor_identities']),'native_camera':cam['camera'],'source_beat':beat['event'],'language':language,'actual_source_ordinal':SOURCE,'same_roles_props_art_camera_as_fresh_local_oneframe':True,'scope':'SCENE DIAGNOSTIC ONLY: exact current one-frame original source camera/identity/geometry; 116 producer local numerical preflight, new full actual provider stock and independent full-scene physical/style.validate still pending. No V1.1 lock or full visual approval.'}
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
 print('Actual S02 one original-camera n244 review admission; not V1.1')
if __name__=='__main__':main()

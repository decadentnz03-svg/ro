"""Saved-scene representative ONLY. No V1.1 init, full stock collection or approval."""
import hashlib,json,math,os,sys,subprocess,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
N='d5daf555c1050da25895ace3b36b8fc381fa4de2bff511f8b5264a5737050427'
BR='refs/heads/jax-family/de-ch-20270101/ep02-c11-diagnostic';REPO='decadentnz03-svg/ro';ORD=119
def rd(p):return json.loads(Path(p).read_text())
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/s['source_clock']);c=rd(root/s['style_contract']);inv=rd(root/s['inventory']);donor=rd(root/s['donor_snapshot']);deps=set(s['dependencies'])
 assert plan['schema']==1 and plan['purpose']=='scene_representative_diagnostic_only_no_v11_lock' and plan['repository']==REPO and plan['branch']==BR
 assert plan['native_sha256']==H(root/s['native_blend'])==N==actual['native_sha256'] and H(root/s['inventory'])==actual['inventory_sha256']==plan['inventory_sha256']
 assert plan['spec_sha256']==H(root/'spec.json') and plan['source_clock_sha256']==H(root/s['source_clock']) and plan['source_sha256']==clock['source_sha256'] and plan['donor_snapshot_sha256']==H(root/s['donor_snapshot']) and plan['contract_sha256']==H(root/s['style_contract'])
 assert plan['output_ordinal']==ORD and plan['blender_frame']==120 and plan['source_ordinal']==clock['output_to_source_ordinal'][ORD]==238 and plan['source_pts']==clock['source_pts'][238]==60928 and plan['time_base']==clock['time_base']=='1/15360'
 assert plan['render_only_one_png'] is True and plan['review_live_external_dependencies']==[]
 assert set(plan['tool_sha256'])=={'scene_diagnostic_admission.py','scene_diagnostic_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'}
 assert all(H(HERE/k)==v for k,v in plan['tool_sha256'].items())
 assert v1.profile(s,clock)==(0,169) and s['blender_first_frame']==1
 assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1 and actual['frame_range']==[ORD,ORD] and actual['blender_first_frame']==120 and actual['fps']=='30/1' and actual['resolution']==[1080,1920] and actual['engine']==s['engine']=='CYCLES'
 assert all(set(actual[k])=={str(ORD)}for k in ('frames','diagnostics','cinematic'))
 active=style.native_cast_required(root,s,c,clock,deps,inv,actual,donor);style.donor_coverage(root,s,c,deps,donor,set(c['targets']));language=family.language(root,c,s,deps);family.family_roles(root,c,s,deps);style.asset_checks(root,inv,rd(root/s['asset_ledger']))
 assert len(active)==12 and set(donor['actor_identities'])-active=={'MOM_REAL'}
 neutral={'Redhead','DAD_TANK','fam.grandmother','purple.short-dark','purple.long-brown','purple.blond-leader'}
 for r in active:
  a=actual['actor_identities'][r];z=donor['actor_identities'][r]
  if r in neutral:assert a==z
  else:assert all(a[k]==z[k]for k in ('rig','skin','hair','face'))and all(a[k]!=z[k]for k in ('wardrobe_appearance','wardrobe_design'))
 assert H(root/'C10-targeted-oneframe-stock.json')==plan['prior_local_identity_sha256'] and actual['actor_identities']==rd(root/'C10-targeted-oneframe-stock.json')['actor_identities']
 assert H(root/'C11-targeted-n119-local.json')==plan['exact_local_n119_stock_sha256']
 local=rd(root/'C11-targeted-n119-local.json');fr=actual['frames'][str(ORD)];sf=local['frames'][str(ORD)]
 assert set(fr['fixed']['cast'])==active and set(fr['art'])==set(inv['art']) and set(fr['fixed']['prop_motion'])==set(inv['prop_anchors'])
 assert fr['fixed']['cast']==sf['fixed']['cast'] and fr['fixed']['prop_motion']==sf['fixed']['prop_motion'] and fr['art']==sf['art'],'actual source frame protected role/prop/art state differs from preflight'
 cam=actual['cinematic'][str(ORD)];old=local['cinematic'][str(ORD)]
 assert fr['fixed']['active_camera']==cam['camera']['active']==old['camera']['active']=='CAM04_rule-example' and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry']
 assert math.dist(cam['camera']['position'],old['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],old['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],old['camera']['up'])<1e-5 and abs(cam['camera']['lens']-old['camera']['lens'])<1e-5
 assert H(root/'physical-native-C11.json')==plan['producer_actual_full170_nonrender_physical_sha256'];phys=rd(root/'physical-native-C11.json')
 assert phys['native_sha256']==N and phys['counts']['actual_sole_vertex_rays']==37028 and not phys['cross_actor_or_prop_triangle_candidates'] and not phys['nonadjacent_self_or_long_hair_body_candidates'] and not phys['ground_failures']
 assert H(root/'C11-source-visibility-projection.json')==plan['producer_projection_sha256']
 pr=next(x for x in rd(root/'C11-source-visibility-projection.json')['rows']if x['ordinal']==ORD)
 assert pr['actors']['red.blond-long']['projected_world_visible_mesh_bbox'][2]<.08 and pr['actors']['red.rust-hair']['actual_first_visible_owner_rays']>0 and pr['actors']['blue.blond']['actual_first_visible_owner_rays']>0
 assert H(root/'C11-damage-actual-physical-projection.json')==plan['actual_bed_damage_proof_sha256']
 dam=rd(root/'C11-damage-actual-physical-projection.json');assert dam['native_sha256']==N and not dam['failures'] and not dam['detached_piece_triangle_intersections']
 assert len(dam['detached_actual_supports'])==27
 prior=rd(root/'C10-targeted-n119-local.json');assert H(root/'C10-targeted-n119-local.json')==plan['prior_C10_exact_n119_sha256']
 assert actual['frames'][str(ORD)]['fixed']==prior['frames'][str(ORD)]['fixed'] and actual['actor_identities']==prior['actor_identities']
 p=prior['frames'][str(ORD)]['art'];q=actual['frames'][str(ORD)]['art']
 assert {k for k in p if q.get(k)!=p[k]}=={'bed.red.blanket','bed.red.mattress','bed.red.headboard'}
 new=set(q)-set(p);assert len(new)==9 and all(x.startswith('bed.red.break.') for x in new)
 pre=next(r for r in dam['actual_sampled_visibility'] if r['n']==107);after=next(r for r in dam['actual_sampled_visibility'] if r['n']==108);now=next(r for r in dam['actual_sampled_visibility'] if r['n']==119)
 assert all(not pre['actual_visible'][r] and after['actual_visible'][r] and now[r]['visible_actual_surface_rays']>0 for r in new)
 assert all(pre['actual_visible'][r] and not after['actual_visible'][r] for r in ('bed.red.blanket','bed.red.mattress','bed.red.headboard'))
 beat=next(x for x in c['beats']if x['source_ordinals'][0]<=238<=x['source_ordinals'][1]);assert set([c['mapping'][r]['actor']for r in beat['roles']])<=active
 return {'actual_active12':sorted(active),'actual_full13':sorted(donor['actor_identities']),'native_camera':cam['camera'],'source_beat':beat['event'],'language':language,'actual_source_ordinal':238,'exact_role_props_art_same_current_local_n119':True,'scope':'SCENE DIAGNOSTIC ONLY; actual one-frame identity/geometric admission, producer prior all170 local geometry, no full actual stock or production PASS, no V1.1 lock'}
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

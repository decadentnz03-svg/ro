"""Saved-scene representative ONLY. No V1.1 init, full stock collection or approval."""
import hashlib,json,math,os,sys,subprocess,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
N='f4603827b4dd053c692eea1bbb44945dd8c3891cdff4e4e64524faa776305517'
BR='refs/heads/jax-family/de-ch-20270101/ep02-s02-diagnostic';REPO='decadentnz03-svg/ro';ORD=398
def rd(p):return json.loads(Path(p).read_text())
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/s['source_clock']);c=rd(root/s['style_contract']);inv=rd(root/s['inventory']);donor=rd(root/s['donor_snapshot']);deps=set(s['dependencies'])
 assert plan['schema']==1 and plan['purpose']=='scene_representative_diagnostic_only_no_v11_lock' and plan['repository']==REPO and plan['branch']==BR and s['episode']=='JFCH02' and s['scene']=='sky02'
 assert plan['native_sha256']==H(root/s['native_blend'])==N==actual['native_sha256'] and H(root/s['inventory'])==actual['inventory_sha256']==plan['inventory_sha256']
 assert plan['spec_sha256']==H(root/'spec.json') and plan['source_clock_sha256']==H(root/s['source_clock']) and plan['source_sha256']==clock['source_sha256']=='cc43465b7f9fdeee3fe5f7f25caa502353054f9c885918f79c5367fb6b3ba7e6'
 assert plan['donor_snapshot_sha256']==H(root/s['donor_snapshot'])==c['donor_snapshot_sha256']=='c5b6cd840e1d757bc97d2abe87ca5d9cb6073de9dd46eba6acbd5e9d85da42a7' and c['story_sha256']==H(root/s['story_lock'])=='c167347457aaee2399a05f134f00725be6d33c7d810f8cdd0e1e548dfefe8b56' and plan['contract_sha256']==H(root/s['style_contract'])
 assert plan['output_ordinal']==ORD and plan['blender_frame']==229 and plan['source_ordinal']==clock['output_to_source_ordinal'][ORD]==796 and plan['source_pts']==clock['source_pts'][796]==203776 and plan['time_base']==clock['time_base']=='1/15360'
 assert plan['render_only_one_png'] is True and plan['review_live_external_dependencies']==[] and plan['source_timeline_direction']=='forward_exact_chronological_pts_no_reverse_or_mirror'
 assert all(clock['output_to_source_ordinal'][n]==2*n and clock['source_pts'][2*n]==512*n for n in range(170,484))
 assert set(plan['tool_sha256'])=={'scene_diagnostic_admission.py','scene_diagnostic_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'}
 assert all(H(HERE/k)==v for k,v in plan['tool_sha256'].items())
 assert v1.profile(s,clock)==(170,483) and s['blender_first_frame']==1
 assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1 and actual['frame_range']==[ORD,ORD] and actual['blender_first_frame']==229 and actual['fps']=='30/1' and actual['resolution']==[1080,1920] and actual['engine']==s['engine']=='CYCLES'
 assert all(set(actual[k])=={str(ORD)}for k in ('frames','diagnostics','cinematic'))
 active=style.native_cast_required(root,s,c,clock,deps,inv,actual,donor);style.donor_coverage(root,s,c,deps,donor,set(c['targets']));language=family.language(root,c,s,deps);family.family_roles(root,c,s,deps);style.asset_checks(root,inv,rd(root/s['asset_ledger']))
 assert active=={'Redhead','DAD_TANK','fam.grandmother','blue.blond','blue.long-dark','yellow.dark-short','yellow.rust-hair','purple.short-dark','purple.long-brown','purple.blond-leader'} and set(donor['actor_identities'])-active=={'MOM_REAL','red.blond-long','red.rust-hair'}
 neutral={'Redhead','DAD_TANK','fam.grandmother','purple.short-dark','purple.long-brown','purple.blond-leader'}
 for r in active:
  a=actual['actor_identities'][r];z=donor['actor_identities'][r]
  if r in neutral:assert a==z
  else:assert all(a[k]==z[k]for k in ('rig','skin','hair','face'))and all(a[k]!=z[k]for k in ('wardrobe_appearance','wardrobe_design'))
 assert all(not t['identity_overrides'] for t in c['targets'].values())
 assert actual['roles']=={a:x['parts']for a,x in inv['actors'].items()} and actual['cameras']==inv['cameras'] and actual['prop_anchors']==inv['prop_anchors']
 assert all(H(root/k)==v for k,v in plan['current_preflight_sha256'].items())
 local=rd(root/'actual-current-n398-stock.json');fr=actual['frames'][str(ORD)];sf=local['frames'][str(ORD)]
 assert actual['actor_identities']==local['actor_identities'] and set(fr['fixed']['cast'])==active and set(fr['art'])==set(inv['art']) and set(fr['fixed']['prop_motion'])==set(inv['prop_anchors'])
 assert fr['fixed']==sf['fixed'] and fr['art']==sf['art'],'actual current frame/actor geometry/art differs from independent current preflight'
 cam=actual['cinematic'][str(ORD)];old=local['cinematic'][str(ORD)]
 assert fr['fixed']['active_camera']==cam['camera']['active']==old['camera']['active']=='S02 actual source camera 398' and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry']
 assert math.dist(cam['camera']['position'],old['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],old['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],old['camera']['up'])<1e-5 and abs(cam['camera']['lens']-old['camera']['lens'])<1e-5
 phys=rd(root/'actual-C03-physical-all314.json');par=rd(root/'actual-C04-exact-frame-parity.json');seat=rd(root/'actual-C03-seat-nearest.json');sr=rd(root/'source-role-action-ledger.json');ray=rd(root/'actual-C04-n398-visible-rays.json')
 assert phys['native_sha256']==seat['native_sha256']=='fa6ab821e0529e08c7154491aac5b5c12d61ff8fba01cc555cffabbe62ca991c' and phys['frames']==314 and phys['actual_collision_rows']==[]
 assert len(phys['support_failures'])==1 and phys['support_failures'][0]['n']==239 and phys['support_failures'][0]['r']=='fam.grandmother' and .13<phys['support_failures'][0]['lowest']<.14 and not phys['support_failures'][0]['floor_misses']
 assert par['native_sha256']==ray['native_sha256']==N and par['exact_C03_unchanged_motion_geometry'] and len(par['frames'])==len(par['exact_source_expression_states'])==len(sr['rows'])==314
 assert [r['n']for r in par['frames']]==[r['n']for r in sr['rows']]==list(range(170,484))
 assert par['actual_Grandma_seat_downward_clearance_probe'][0]['actual_triangle_intersection_pairs']==0 and par['actual_Grandma_seat_downward_clearance_probe'][2]['actual_triangle_intersection_pairs']>0
 assert len(par['image_sha256s'])==7
 oldrestore=rd(root/'old-independent-C09-exact-restored-stock.json');comparison=rd(root/'old-independent-C09-restored-comparison.json');assert oldrestore['actor_identities']==comparison['actual_identity'] and all(not v for v in comparison['differences'].values())
 assert {r for r,z in donor['actor_identities'].items()if z!=oldrestore['actor_identities'][r]}=={'DAD_TANK','Redhead','fam.grandmother','blue.blond','blue.long-dark','yellow.dark-short','yellow.rust-hair'}
 assert all(all(v==oldrestore['actor_identities'][r][k] for k,v in z.items()if k!='face') for r,z in donor['actor_identities'].items())
 assert rd(root/'actual-independent-neutral-expression-source-proof.json')['native_sha256']==donor['native_sha256'] and rd(root/'actual-C04-expression-source-proof.json')['native_sha256']==N
 assert ray['n']==ORD and ray['source_f']==796 and ray['camera']==cam['camera']['active']
 rmap={r['name']:r for r in ray['rows']};assert rmap['Dad · S02 existing genuine Misc5-1 face surface']['first_hit_owner_counts']['DAD_TANK']>0 and rmap['Sky02 blue.blond BlondWhite | Head']['first_hit_owner_counts']['blue.blond']>0 and rmap['Sky02 blue.long-dark Brunette | Head']['first_hit_owner_counts']['blue.long-dark']>0
 broken=[q for k,q in rmap.items()if k.startswith('bed.blue.break.')];assert len(broken)==9 and sum(q['first_hit_owner_counts'].get(q['name'],0)>0 for q in broken)==8
 beat=next(x for x in c['beats']if x['source_ordinals'][0]<=796<=x['source_ordinals'][1]);assert {c['mapping'][r]['actor']for r in beat['roles']}<=active
 assert rd(root/s['native_evidence'])['status']=='PENDING_FULL_ACTUAL_GITHUB_STOCK'and rd(root/s['physical_review'])['status']=='PENDING_FULL_ACTUAL_GITHUB_STOCK_AND_INDEPENDENT_QA'
 return {'actual_active10':sorted(active),'actual_full13':sorted(donor['actor_identities']),'native_camera':cam['camera'],'source_beat':beat['event'],'language':language,'actual_source_ordinal':796,'same_roles_props_art_camera_as_fresh_local_oneframe':True,'scope':'SCENE REPRESENTATIVE DIAGNOSTIC ONLY, 314 producer data parity/geometry and local exact oneframe, real provider full stock still pending. No V1.1 lock, no full visual approval, no video.'}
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

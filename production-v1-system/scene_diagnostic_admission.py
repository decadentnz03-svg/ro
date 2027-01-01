"""Saved-scene representative ONLY. No V1.1 init, full stock collection or approval."""
import hashlib,json,math,os,sys,subprocess,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
N='aa2bb883eb162e444dd37716412693d23977722504dfa5e5f5997abd537cf4e0'
BR='refs/heads/jax-family/de-ch-20270101/ep03-r9-diagnostic';REPO='decadentnz03-svg/ro';ORD=100
def rd(p):return json.loads(Path(p).read_text())
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/s['source_clock']);c=rd(root/s['style_contract']);inv=rd(root/s['inventory']);donor=rd(root/s['donor_snapshot']);deps=set(s['dependencies'])
 assert plan['schema']==1 and plan['purpose']=='scene_representative_diagnostic_only_no_v11_lock' and plan['repository']==REPO and plan['branch']==BR
 assert plan['native_sha256']==H(root/s['native_blend'])==N==actual['native_sha256'] and H(root/s['inventory'])==actual['inventory_sha256']==plan['inventory_sha256']
 assert plan['spec_sha256']==H(root/'spec.json') and plan['source_clock_sha256']==H(root/s['source_clock']) and plan['source_sha256']==clock['source_sha256'] and plan['donor_snapshot_sha256']==H(root/s['donor_snapshot']) and plan['contract_sha256']==H(root/s['style_contract'])
 assert plan['output_ordinal']==ORD and plan['blender_frame']==101 and plan['source_ordinal']==clock['output_to_source_ordinal'][ORD]==200 and plan['source_pts']==clock['source_pts'][200]==51200 and plan['time_base']==clock['time_base']=='1/15360'
 assert plan['render_only_one_png'] is True and plan['review_live_external_dependencies']==[]
 assert set(plan['tool_sha256'])=={'scene_diagnostic_admission.py','scene_diagnostic_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'}
 assert all(H(HERE/k)==v for k,v in plan['tool_sha256'].items())
 assert v1.profile(s,clock)==(0,139) and s['blender_first_frame']==1
 assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1 and actual['frame_range']==[ORD,ORD] and actual['blender_first_frame']==101 and actual['fps']=='30/1' and actual['resolution']==[1080,1920] and actual['engine']==s['engine']=='BLENDER_EEVEE_NEXT'
 assert all(set(actual[k])=={str(ORD)}for k in ('frames','diagnostics','cinematic'))
 active=style.native_cast_required(root,s,c,clock,deps,inv,actual,donor);style.donor_coverage(root,s,c,deps,donor,set(c['targets']));language=family.language(root,c,s,deps);family.family_roles(root,c,s,deps);style.asset_checks(root,inv,rd(root/s['asset_ledger']))
 assert len(active)==5 and set(donor['actor_identities'])-active=={'CAT03','GRANDPA03'}
 assert all(actual['actor_identities'][r]==donor['actor_identities'][r]for r in active)
 assert H(root/'R9-current-n100-local-stock.json')==plan['exact_local_n100_stock_sha256']
 local=rd(root/'R9-current-n100-local-stock.json');fr=actual['frames'][str(ORD)];sf=local['frames'][str(ORD)]
 assert actual['actor_identities']==local['actor_identities'] and set(fr['fixed']['cast'])==active and set(fr['art'])==set(inv['art']) and set(fr['fixed']['prop_motion'])==set(inv['prop_anchors'])
 assert fr['fixed']['cast']==sf['fixed']['cast'] and fr['fixed']['prop_motion']==sf['fixed']['prop_motion'] and fr['art']==sf['art'],'actual source frame protected role/prop/art state differs from preflight'
 cam=actual['cinematic'][str(ORD)];old=local['cinematic'][str(ORD)]
 assert fr['fixed']['active_camera']==cam['camera']['active']==old['camera']['active']=='04 · So süss' and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry']
 assert math.dist(cam['camera']['position'],old['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],old['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],old['camera']['up'])<1e-5 and abs(cam['camera']['lens']-old['camera']['lens'])<1e-5
 assert H(root/'r9-exact-n100-contact-proof.json')==plan['current_source_contact_sha256'];phys=rd(root/'r9-exact-n100-contact-proof.json')
 assert phys['native_sha256']==N and phys['output_ordinal']==100 and phys['actual_scene_role_visible']==['SISTER03','MOM_REAL'] and not phys['actual_Sister_Mom_cross_geometry']
 assert all(r['valid']>=3 for r in phys['actual_two_leg_floor_support'])
 for r in phys['actual_arms_torso_head_hair_pairs']:
  if any('head' in n.lower()or'hair' in n.lower()for n in r['objects'][1:]):assert r['triangle_pairs']==0
 assert H(root/'scene-r8-standard-proof.json')==plan['current_scene_standard_R6_sha256'];rig=rd(root/'scene-r8-standard-proof.json')
 assert H(root/'r8-hair-safe-action-proof.json')==plan['current_hair_safe_pose_sha256'];hair=rd(root/'r8-hair-safe-action-proof.json');assert rig['new_native_sha256']==hair['previous_native_sha256'] and hair['native_sha256']=='46a31c10918dcc29438e1d39835065f54baa16dbb8ab487d6baa98b2e47bc14a'
 assert H(root/'r9-scene-color-proof.json')==plan['current_color_scene_sha256'] and H(root/'r9-donor-color-proof.json')==plan['current_color_donor_sha256'] and H(root/'r9-owner-scope-and-data.json')==plan['owner_scope_sha256']
 col=rd(root/'r9-scene-color-proof.json');cd=rd(root/'r9-donor-color-proof.json');scope=rd(root/'r9-owner-scope-and-data.json');assert col['previous_native_sha256']==hair['native_sha256'] and col['new_native_sha256']==N and scope['current_full7_donor_snapshot_sha256']==H(root/s['donor_snapshot']) and scope['current_native_sha256']==N
 for x in [col,cd]:
  assert x['packed_images_bytes_unchanged'] and x['only_four_material_datablocks_changed'] and x['other_material_graphs_all_unchanged'] and x['original_geometry_transform_visibility_material_slots_all_objects_sha256']==x['current_geometry_transform_visibility_material_slots_all_objects_sha256'] and len(x['exact_changed_materials'])==4
 assert col['exact_changed_materials']==cd['exact_changed_materials'] and sorted(scope['actual_identity_region_changes_vs_R8']['SISTER03'])==['hair','wardrobe_appearance'] and all(not v for r,v in scope['actual_identity_region_changes_vs_R8'].items()if r!='SISTER03')
 assert len(rig['normal_full_size_standard_R6_core_local_dimensions'])==6 and all(abs(v-.52)<1e-6 for v in rig['root_whole_child_uniform_scale']) and abs(rig['actual_standard_head_to_torso_width_ratio']-.59892)<1e-5 and rig['other_family_pets_actual_raw_object_states_unchanged']
 beat=next(x for x in c['beats']if x['source_ordinals'][0]<=200<=x['source_ordinals'][1]);assert set([c['mapping'][r]['actor']for r in beat['roles']])=={'SISTER03','MOM_REAL'}
 return {'actual_active5':sorted(active),'actual_full7':sorted(donor['actor_identities']),'actual_visible_roles':['SISTER03','MOM_REAL'],'native_camera':cam['camera'],'source_beat':beat['event'],'language':language,'actual_source_ordinal':200,'exact_role_props_art_same_current_local_n100':True,'scope':'SCENE DIAGNOSTIC ONLY; actual one-frame R6 identity and geometry admission, no full actual stock or production PASS, no V1.1 lock'}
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

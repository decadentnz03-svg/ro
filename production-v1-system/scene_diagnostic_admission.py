"""Exact current approved-role S03 one source representative diagnostic, no V1.1/full scene stock PASS."""
import hashlib,json,math,os,sys,gzip,copy
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import v1,style_guard as style,family_policy as family
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
N='4d56643021f583099d5e16d00dc02c8ce990d0362a6e9923b36608a34f479b8f';BASE='a66ba07497ee8d4a5b2515f1c48f4b3f3eb5f930d718a3a56e4b755f660982bb'
BR='refs/heads/jax-family/de-ch-20270101/ep03-s03-diagnostic';REPO='decadentnz03-svg/ro';ORD=346;SOURCE=692;FRAME=91;PTS=177152;CAM='S03 03 · echter Hund schläft auf Jax'
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';DONOR='bf5f96f952e298baa0e9679cfb71f1e9e024a3feb89a8881ec3610d75298b8dc';STORY='e443cebf78ca422789eb8e4cf3e57fdba3a5e1525e34ef945b1b54eee94c4ecd'
def rd(p):return json.loads(Path(p).read_text())
def data_gate(root,actual,plan):
 root=Path(root);s=rd(root/'spec.json');clock=rd(root/s['source_clock']);c=rd(root/s['style_contract']);inv=rd(root/s['inventory']);donor=rd(root/s['donor_snapshot']);deps=set(s['dependencies'])
 assert plan['schema']==1 and plan['purpose']=='scene_representative_diagnostic_only_no_v11_lock' and plan['repository']==REPO and plan['branch']==BR
 assert s['episode']=='JFCH03' and s['scene']=='S03' and plan['native_sha256']==H(root/s['native_blend'])==N==actual['native_sha256'] and H(root/s['inventory'])==actual['inventory_sha256']==plan['inventory_sha256']
 assert plan['spec_sha256']==H(root/'spec.json') and plan['source_clock_sha256']==H(root/s['source_clock']) and plan['source_sha256']==clock['source_sha256'] and plan['donor_snapshot_sha256']==H(root/s['donor_snapshot'])==DONOR and plan['contract_sha256']==H(root/s['style_contract']) and c['story_sha256']==H(root/s['story_lock'])==STORY
 assert plan['output_ordinal']==ORD and plan['blender_frame']==FRAME and plan['source_ordinal']==clock['output_to_source_ordinal'][ORD]==SOURCE and plan['source_pts']==clock['source_pts'][SOURCE]==PTS and plan['time_base']==clock['time_base']=='1/15360'
 assert plan['render_only_one_png'] is True and plan['review_live_external_dependencies']==[] and plan['expected_original_camera']==CAM and plan['source_timeline_direction']=='forward_exact_chronological_pts_no_reverse_or_mirror'
 assert all(clock['output_to_source_ordinal'][n]==2*n and clock['source_pts'][2*n]==512*n for n in range(256,365))
 assert set(plan['tool_sha256'])=={'scene_diagnostic_admission.py','scene_diagnostic_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'} and all(H(HERE/k)==v for k,v in plan['tool_sha256'].items())
 assert v1.profile(s,clock)==(256,364) and s['blender_first_frame']==1
 assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1 and actual['frame_range']==[ORD,ORD] and actual['blender_first_frame']==FRAME and actual['fps']=='30/1' and actual['resolution']==[1080,1920] and actual['engine']==s['engine']=='BLENDER_EEVEE_NEXT'
 assert all(set(actual[k])=={str(ORD)}for k in ('frames','diagnostics','cinematic'))
 active=style.native_cast_required(root,s,c,clock,deps,inv,actual,donor);style.donor_coverage(root,s,c,deps,donor,set(c['targets']));language=family.language(root,c,s,deps);family.family_roles(root,c,s,deps);style.asset_checks(root,inv,rd(root/s['asset_ledger']))
 assert active=={'Redhead','CAT03','DOG03'} and len(donor['actor_identities'])==7 and all(actual['actor_identities'][a]==donor['actor_identities'][a]for a in active)
 assert all(not t['identity_overrides'] for t in c['targets'].values()) and actual['roles']=={a:x['parts']for a,x in inv['actors'].items()} and actual['cameras']==inv['cameras'] and actual['prop_anchors']==inv['prop_anchors']
 files={'S03-current-local-n346-stock.json','S03-r2-all109-blocking-contact.json','S03-r2-actual-support-and-chest-proof.json','S03-r3-delta-a66ba074.json','S03-r3-delta-4d566430.json','S03-source-timeline.json','S03-genuine-Redhead-neutral-proof.json','S03-r3-final-source-fx-proof.json'}
 files|={'S03-n346-exact-local-DOG03-decomposition.json.gz', 'S03-n346-root-verified-actual-provider-stock.json', 'S03-n346-root-verified-actual-provider-collector-receipt.json', 'S03-n346-actual-DOG03-state-differences.json', 'S03-n346-root-verified-actual-DOG03-decomposition.json.gz', 'S03-n346-root-verified-actual-provider-runtime.json', 'S03-n346-exact-observed-provider-pin-authorization.json'}
 assert set(plan['current_preflight_sha256'])==files and all(H(root/k)==v for k,v in plan['current_preflight_sha256'].items())
 local=rd(root/'S03-current-local-n346-stock.json');physical=rd(root/'S03-r2-all109-blocking-contact.json');support=rd(root/'S03-r2-actual-support-and-chest-proof.json');old=rd(root/'S03-r3-delta-a66ba074.json');new=rd(root/'S03-r3-delta-4d566430.json');timeline=rd(root/'S03-source-timeline.json');exp=rd(root/'S03-genuine-Redhead-neutral-proof.json');fx=rd(root/'S03-r3-final-source-fx-proof.json')
 assert local['native_sha256']==N and local['inventory_sha256']==actual['inventory_sha256'] and local['frame_range']==[ORD,ORD] and local['blender_first_frame']==FRAME and local['actor_identities']==actual['actor_identities']
 assert physical['native_sha256']==support['native_sha256']==old['native_sha256']==BASE and new['native_sha256']==fx['native_sha256']==N and fx['previous_native_sha256']==BASE and fx['new_nonphysical_fx_count']==42
 assert len(physical['sample_rows'])==109 and len(support['actual_support_rows'])==771 and all(x['valid']==5 for x in support['actual_support_rows']) and not support['failure_rows'] and len(support['actual_dog_chest_contacts'])==37 and all(abs(x['actual_lower_Dog_vs_upper_Jax_max_contact_depth_BU'])<2e-6 and x['actual_Jax_support']=='Redhead | Torso' and x['actual_Dog_supported_mesh']=='Dog · connected shoulder flesh' for x in support['actual_dog_chest_contacts'])
 assert all(not r['own_contact_candidates']and all(x[0]=='Redhead | Torso'and x[1]=='Dog · connected shoulder flesh'and abs(x[3])<2e-6 for x in r['cross_actor_candidates'])and all(x[1]=='Sofa Sitzbank'and abs(x[3])<2e-6 for x in r['actor_furniture_or_prop'])for r in physical['sample_rows'])
 assert old['base_raw_mesh_uv_material_parent_scale_sha256']==new['base_raw_mesh_uv_material_parent_scale_sha256'] and len(old['rows'])==len(new['rows'])==109
 for a,z in zip(old['rows'],new['rows']):assert {k:v for k,v in a.items()if k!='visible_fx'}=={k:v for k,v in z.items()if k!='visible_fx'}
 assert exp['new_neutral_donor_native_sha256']==donor['native_sha256'] and exp['neutral_head_color']==[0,0,0,1] and exp['new_states']['22']['exact_raw_and_packed_sha256']=='2e3eb354a99fdb779442990e3e1deab27ebbc15593051616807501c87f12d7bc'
 src=next(r for r in timeline['frames']if r['global_output_n']==ORD);view=next(r for r in new['rows']if r['n']==ORD)
 assert src['source_F']==SOURCE and src['source_pts']==PTS and set(src['source_visible_roles'])==set(view['role_vis'])=={'Redhead','DOG03'} and src['source_visual_genuine_Misc_candidates']['Redhead']['genuine_Misc_ID']==22 and view['actual_Redhead_source_color']==[0,0,0,0] and src['source_sleep_fx']=='dog blue Z visible'
 assert sum(x['object'].startswith('S03 source DOG03 sleep Z ')for x in view['visible_fx'])==3
 fr=actual['frames'][str(ORD)];prior=local['frames'][str(ORD)]
 assert set(fr['fixed']['cast'])==active, 'actual complete fixed cast registry differs'
 assert set(fr['art'])==set(inv['art']), 'actual full art registry differs'
 assert set(fr['fixed']['prop_motion'])==set(inv['prop_anchors']), 'actual physical prop registry differs'
 # Root narrow exact observed provider pin. NO numeric tolerance, generic cast bypass, or change to stock collector.
 pin=rd(root/'S03-n346-exact-observed-provider-pin-authorization.json')
 names={'S03-n346-root-verified-actual-provider-stock.json','S03-n346-root-verified-actual-DOG03-decomposition.json.gz','S03-n346-actual-DOG03-state-differences.json','S03-n346-exact-local-DOG03-decomposition.json.gz','S03-n346-root-verified-actual-provider-runtime.json','S03-n346-root-verified-actual-provider-collector-receipt.json'}
 assert set(pin['files'])==names and all(H(root/k)==v for k,v in pin['files'].items())
 assert pin['native_sha256']==N and (pin['n'],pin['F'],pin['PTS'])==(ORD,SOURCE,PTS) and pin['source_provider_failed_run']==53174440773 and pin['repeat_actual_data_run']==53175647324 and pin['repeat_actual_data_job']==164667514825
 actual_ref=root/'S03-n346-root-verified-actual-provider-stock.json';hist=rd(actual_ref)
 assert H(actual_ref)==pin['observed_exact_provider_snapshot_sha256']=='c92e2d6a148dbc89b08a40aaf04bc5c852f09304f7601c35a94269809f0eb8ca'
 assert actual==hist, 'current actual GH oneframe snapshot must EXACTLY equal repeated observed provider stock; no tolerance'
 assert H(root/'S03-current-local-n346-stock.json')==pin['local_exact_candidate_snapshot_sha256']
 assert prior['fixed']['cast']['DOG03']==pin['local_DOG03_digest']=='b319a9546674b86c680ec9aef29a5f473033a2bea8dbd08a8c5c69cf35ace79a'
 assert fr['fixed']['cast']['DOG03']==pin['observed_exact_provider_DOG03_digest']=='1ee6786bf73a4225689be70685631db0de63a89dacc212bf2ab8b0023b393392'
 assert prior['fixed']['cast']['DOG03']!=fr['fixed']['cast']['DOG03'], 'historical exact local mismatch retained'
 expected=copy.deepcopy(prior['fixed']);expected['cast']['DOG03']=pin['observed_exact_provider_DOG03_digest']
 assert fr['fixed']==expected, 'all other source fixed data must EXACTLY match local original'
 assert fr['art']==prior['art'], 'all source art must EXACTLY match local original'
 measured=rd(root/'S03-n346-actual-DOG03-state-differences.json')
 assert measured['native_sha256']==N and measured['previous_actual_stock_sha256']==measured['current_actual_stock_sha256']==H(actual_ref) and not measured['other_actual_stock_fields_changed'] and measured['changed_part_count']==6
 assert set(x['object']for x in measured['changed_parts'])==set(pin['changed_exact_parts'])=={'Dog foot','Dog foot.001','Dog foot.002','Dog foot.003','Dog red collar','Dog tail'}
 assert all(x['world_matrix_raw']['changed_components']==0 and x['mesh']['topology_exact'] and x['mesh']['uv']['changed_components']==0 and [d['field']for d in x['stock_field_differences']]==[['evaluated_geometry','all']] for x in measured['changed_parts'])
 assert sum(x['mesh']['verts']['changed_components']for x in measured['changed_parts'])==pin['changed_vertex_coordinates']==491 and max(x['mesh']['verts']['max_abs_delta']for x in measured['changed_parts'])==pin['max_raw_vertex_delta_BU']==1.1920928955078125e-7
 L=json.loads(gzip.decompress((root/'S03-n346-exact-local-DOG03-decomposition.json.gz').read_bytes()));G=json.loads(gzip.decompress((root/'S03-n346-root-verified-actual-DOG03-decomposition.json.gz').read_bytes()))
 assert L['stock_DOG03_digest']==pin['local_DOG03_digest'] and G['stock_DOG03_digest']==pin['observed_exact_provider_DOG03_digest'] and G['stock_sha256']==H(actual_ref) and L['native_sha256']==G['native_sha256']==N and set(L['parts'])==set(G['parts']) and len(G['parts'])==93
 assert {x for x in G['parts']if G['parts'][x]['state_digest']!=L['parts'][x]['state_digest']}=={x['part_id']for x in measured['changed_parts']}
 for k in G['parts']:
  a,z=L['parts'][k],G['parts'][k];assert a['actual_unrounded_world']==z['actual_unrounded_world']
  if 'eval_mesh'in a:assert a['eval_mesh']['polygons']==z['eval_mesh']['polygons'] and a['eval_mesh']['UV']==z['eval_mesh']['UV']

 cam=actual['cinematic'][str(ORD)];ref=local['cinematic'][str(ORD)]
 assert fr['fixed']['active_camera']==cam['camera']['active']==ref['camera']['active']==view['camera']['name']==CAM and not cam['camera_inside_closed_solid'] and not cam['near_clip_geometry']
 assert cam['camera']['type']==ref['camera']['type']=='PERSP' and math.dist(cam['camera']['position'],ref['camera']['position'])<1e-5 and math.dist(cam['camera']['forward'],ref['camera']['forward'])<1e-5 and math.dist(cam['camera']['up'],ref['camera']['up'])<1e-5 and abs(cam['camera']['lens']-ref['camera']['lens'])<1e-5
 beat=next(x for x in c['beats']if x['source_ordinals'][0]<=SOURCE<=x['source_ordinals'][1]);assert set(c['mapping'][r]['actor']for r in beat['roles'])==active
 assert rd(root/s['native_evidence'])['status']=='PENDING_FULL_ACTUAL_GITHUB_STOCK' and rd(root/s['physical_review'])['status']=='PENDING_FULL_ACTUAL_GITHUB_STOCK_AND_INDEPENDENT_QA'
 return {'actual_active3':sorted(active),'actual_full7':sorted(donor['actor_identities']),'native_camera':cam['camera'],'source_beat':beat['event'],'language':language,'actual_source_ordinal':SOURCE,'actual_true_dog_chest_contact_local_109_proof':True,'same_roles_props_art_camera_as_fresh_current_local_oneframe':True,'historical_local_DOG03_cast_digest_mismatch_retained':True,'exact_repeated_provider_DOG03_pin_only_n346':pin['observed_exact_provider_DOG03_digest'],'exact_repeated_provider_snapshot_sha256':H(actual_ref),'generic_numeric_tolerance_used':False,'scope':'SCENE DIAGNOSTIC ONLY; source current original camera and active3/full7 identities with genuine source tear face; actual base Dog-chest/seat numerical proof, exact base unchanged after source caption/Z. Full current actual provider stock/physical/visual approval pending.'}
def main():
 root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();plan=rd(root/'scene-diagnostic-plan.json');actual=rd(out/'actual-one-frame-stock.json');receipt=rd(out/'actual-one-frame-stock-receipt.json');rt=rd(out/'actual-runtime.json');env=os.environ
 assert env.get('GITHUB_ACTIONS')=='true' and env.get('RUNNER_ENVIRONMENT')=='github-hosted' and env.get('GITHUB_REPOSITORY')==REPO and env.get('GITHUB_REF')==BR
 assert rt['repository']==REPO and rt['branch']==BR and rt['commit']==env['GITHUB_SHA'] and rt['run_id']==int(env['GITHUB_RUN_ID']) and rt['attempt']==int(env['GITHUB_RUN_ATTEMPT']) and rt['job_key']==env['GITHUB_JOB'] and rt['runner']==env['RUNNER_NAME'] and rt['job_id']>0 and rt['blender_binary_sha256']==BINARY
 repo=rd(out/'provider-repository-readback.json');jobs=rd(out/'provider-current-job-readback.json')['jobs']
 assert repo['full_name']==REPO and repo['private'] is False and repo['visibility']=='public'
 j=[q for q in jobs if q['name']==env['GITHUB_JOB'] and q['head_sha']==env['GITHUB_SHA'] and q['runner_name']==env['RUNNER_NAME'] and q['run_id']==int(env['GITHUB_RUN_ID']) and q['run_attempt']==int(env['GITHUB_RUN_ATTEMPT'])]
 assert len(j)==1 and j[0]['id']==rt['job_id'] and j[0]['status']=='in_progress' and 'ubuntu-22.04'in j[0]['labels'] and rt['manifest_sha256']==H(root/'SCENE_DIAGNOSTIC_SHA256SUMS')
 assert receipt['native_sha256']==N and receipt['snapshot_sha256']==H(out/'actual-one-frame-stock.json') and receipt['frames']==1
 try:
  result=data_gate(root,actual,plan)
 except Exception as exc:
  import traceback
  local=rd(root/'S03-current-local-n346-stock.json')
  fr=actual.get('frames',{}).get(str(ORD),{});prior=local.get('frames',{}).get(str(ORD),{})
  differences=[]
  def diff(a,z,px):
   if a==z:return
   if isinstance(a,dict) and isinstance(z,dict):
    for k in sorted(a.keys()|z.keys()):diff(a.get(k),z.get(k),px+[k])
   elif isinstance(a,list) and isinstance(z,list) and len(a)==len(z):
    for i,(v,w) in enumerate(zip(a,z)):diff(v,w,px+[i])
   else:differences.append({'field':px,'expected_local':a,'actual_provider':z,'numeric_abs_delta':abs(float(a)-float(z)) if type(a)in (int,float) and type(z)in (int,float) else None})
  diff(prior.get('fixed'),fr.get('fixed'),['frames',str(ORD),'fixed']);diff(prior.get('art'),fr.get('art'),['frames',str(ORD),'art'])
  fail={'schema':1,'status':'FAILED_EXACT_ADMISSION_NO_RENDER','native_sha256':N,'actual_snapshot_sha256':H(out/'actual-one-frame-stock.json'),'local_snapshot_sha256':H(root/'S03-current-local-n346-stock.json'),'actual_runtime_sha256':H(out/'actual-runtime.json'),'actual_collector_receipt_sha256':H(out/'actual-one-frame-stock-receipt.json'),'plan_sha256':H(root/'scene-diagnostic-plan.json'),'run_id':rt['run_id'],'job_id':rt['job_id'],'failure':repr(exc),'traceback':traceback.format_exc().splitlines(),'fixed_art_difference_count':len(differences),'actual_exact_fixed_art_differences':differences,'rendered_frames':0}
  (out/'admission-failure.json').write_text(json.dumps(fail,indent=2)+'\n');print('EXACT ADMISSION FAILED:',repr(exc),'fixed/art differing leaves:',len(differences),flush=True)
  for q in differences[:12]:print(q,flush=True)
  raise
 result.update({'status':'REVIEW_ONLY_ADMITTED_NO_V11_LOCK','schema':1,'plan_sha256':H(root/'scene-diagnostic-plan.json'),'native_sha256':N,'actual_snapshot_sha256':H(out/'actual-one-frame-stock.json'),'actual_runtime_sha256':H(out/'actual-runtime.json'),'actual_collector_receipt_sha256':H(out/'actual-one-frame-stock-receipt.json'),'run_id':rt['run_id'],'job_id':rt['job_id'],'one_png_only':True});(out/'scene-diagnostic-admission.json').write_text(json.dumps(result,indent=2)+'\n');print('Actual source S03 one n346 original-camera review only; no V1.1')
if __name__=='__main__':main()

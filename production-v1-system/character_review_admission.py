"""Review-only identity gate; never a production scene style.validate/init or stage approval."""
import json,sys,hashlib,pathlib,os,re,math
import v1,family_policy as family,style_guard as style
P=pathlib.Path(sys.argv[1]);snap=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3]);plan=json.loads((P/'character-review-plan.json').read_text())
def read(n):return json.loads((P/n).read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
s=read('spec.json');c=read(s['style_contract']);clock=read(s['source_clock']);inv=read(s['inventory']);donor=read(s['donor_snapshot']);actual=json.loads(snap.read_text());deps=set(s['dependencies'])
assert plan['schema']==1 and plan['purpose']=='character_review_only_no_scene_lock'
assert plan['review_live_external_dependencies']==sorted(set(plan['review_live_external_dependencies']))
assert all(n in deps and (P/n).is_file() for n in plan['review_live_external_dependencies'])
tool_root=pathlib.Path(__file__).resolve().parent
required_tools={'character_review_admission.py','character_review_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'}
assert set(plan['tool_sha256'])==required_tools
assert all(sha(tool_root/n)==h for n,h in plan['tool_sha256'].items())
assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1
assert actual['inventory_sha256']==sha(P/s['inventory'])
first=s['output_ordinals'][0]
assert actual['frame_range']==[first,first] and set(actual['frames'])==set(actual['diagnostics'])==set(actual['cinematic'])=={str(first)}
assert actual['blender_first_frame']==s['blender_first_frame'] and actual['fps']==clock['output_fps']=='30/1' and actual['engine']==s['engine'] and actual['resolution']==s['resolution']
run=out.parent
receipt=json.loads((run/'actual-one-frame-stock-receipt.json').read_text());runtime=json.loads((run/'actual-runtime.json').read_text())
assert receipt['native_sha256']==actual['native_sha256'] and receipt['snapshot_sha256']==sha(snap) and receipt['frames']==1
assert os.environ.get('GITHUB_ACTIONS')=='true' and runtime['runner_environment']==os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted'
assert runtime['repository']==plan['repository']==os.environ['GITHUB_REPOSITORY'] and runtime['branch']==plan['branch']==os.environ['GITHUB_REF']
assert runtime['commit']==os.environ['GITHUB_SHA'] and runtime['run_id']==int(os.environ['GITHUB_RUN_ID']) and runtime['attempt']==int(os.environ['GITHUB_RUN_ATTEMPT'])
assert runtime['job_id']>0 and runtime['job_key']==os.environ['GITHUB_JOB'] and runtime['runner']==os.environ['RUNNER_NAME']
assert sha(P/'CHARACTER_REVIEW_SHA256SUMS')==runtime['character_manifest_sha256']
assert plan['native_sha256']==actual['native_sha256']==sha(P/s['native_blend'])
assert plan['source_sha256']==clock['source_sha256'] and plan['source_clock_sha256']==sha(P/s['source_clock']) and plan['donor_snapshot_sha256']==sha(P/s['donor_snapshot'])
assert v1.profile(s,clock)==tuple(s['output_ordinals'])
language=family.language(P,c,s,deps);family.family_roles(P,c,s,deps);style.asset_checks(P,inv,read(s['asset_ledger']))
active=style.native_cast_required(P,s,c,clock,deps,inv,actual,donor)
style.donor_coverage(P,s,c,deps,donor,set(c['targets']))
assert set(actual['actor_identities'])==active
for a in active:
 target=c['targets'][a];old=donor['actor_identities'][a];new=actual['actor_identities'][a]
 assert not target.get('identity_overrides'),f'character review lane does not admit protected identity overrides: {a}'
 assert all(new[k]==old[k] for k in ('rig','skin','hair','face')),f'protected actual role region changed: {a}'
 if target['wardrobe']=='preserve':
  assert all(new[k]==old[k] for k in ('wardrobe_design','wardrobe_appearance')),f'preserved actual wardrobe changed: {a}'
 elif target['wardrobe']=='new_design':
  assert all(new[k]!=old[k] for k in ('wardrobe_design','wardrobe_appearance')),f'new wardrobe design and appearance must both actually differ: {a}'
 else:raise ValueError('invalid stock wardrobe policy')
# Owner-directed exception: current six hair-only repaired; exactly two per independent
# branch, three complementary views per actual source-role pose. No new supporting roles.
authored={'blue.blond','blue.long-dark','yellow.dark-short','yellow.rust-hair','red.blond-long','red.rust-hair'}
shards={'blue':{'blue.blond','blue.long-dark'},'yellow':{'yellow.dark-short','yellow.rust-hair'},'red':{'red.blond-long','red.rust-hair'}}
assert s['episode']=='JFCH02' and s['scene']=='sky01' and plan['selection_scope']=='owner_20270101_1213_current_six_hair_only_angles'
assert plan['angle_shard'] in shards and plan['branch']=='refs/heads/jax-family/de-ch-20270101/ep02-hair-'+plan['angle_shard']
selected=shards[plan['angle_shard']];assert not plan['positions'] and active==authored|{'Redhead'} and {x['actor'] for x in plan['portraits']}==selected
assert len(plan['portraits'])==6 and len({x['id'] for x in plan['portraits']})==6
assert set(plan['exact_authored_role_face_states'])==selected
proof=read('C07M2-genuine-Misc-donor-evidence.json');hair=read('C08H2-final-scope-evidence.json')
assert proof['new_donor_native_sha256']==hair['previous_c07m2_independent_donor_native_sha256'] and proof['authorized_archive_sha256']=='4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f'
assert sum(1 for x in proof['roles'] if x in active)==7
assert hair['new_full13_donor_native_sha256']==donor['native_sha256'] and hair['new_full13_donor_stock_sha256']==sha(P/s['donor_snapshot'])
assert hair['new_scene_native_sha256']==plan['native_sha256'] and set(hair['hair_changed_active_roles'])==authored
assert hair['selected_a1_grandma_existing_actor_only_sha256']=='d76a9be738d2055670f476fa845cbfdca27eb563e9e863bdc3d2353a73683da0'
assert c['targets']['fam.grandmother']['canonical_actor_id']=='FR01.Grandma' and c['targets']['fam.grandmother']['wardrobe']=='preserve' and 'fam.grandmother' not in active
assert donor['actor_identities']['fam.grandmother']==hair['a1_grandma_source_stock_identity']
assert hair['other_future_purple_donors_provisional_not_scene_admitted']==['purple.blond-leader','purple.long-brown','purple.short-dark']
pose={'blue.blond':34,'blue.long-dark':34,'yellow.dark-short':151,'yellow.rust-hair':58,'red.blond-long':95,'red.rust-hair':105}
faces={'blue.blond':1,'blue.long-dark':1,'yellow.dark-short':17,'yellow.rust-hair':47,'red.blond-long':47,'red.rust-hair':29}
for actor in selected:
    q=proof['roles'][actor]
    assert len(q['states'])>=1 and q['head_object'] in {v['object'] for v in inv['actors'][actor]['parts']}
    declared=plan['exact_authored_role_face_states'][actor]
    assert declared['head_object']==q['head_object'] and declared['states']==q['states']
    assert declared['selectors']==q['selectors']
    assert all(re.fullmatch(r'[0-9a-f]{64}',z['source_png_sha256']) and re.fullmatch(r'[0-9a-f]{64}',z['packed_bytes_sha256']) and z['archive_member']=='RbxFacePanelRig_v0.1_MrXen0/RbxFacePanelRig_v0.1_MrXen0/textures/Misc/texture.%04d.png'%z['misc_index'] for z in q['states'])
    rows=[v for v in plan['portraits'] if v['actor']==actor]
    assert len(rows)==3 and {v['view_angle']:v['yaw_deg'] for v in rows}=={'front':0,'back':180,'side':-90 if actor=='red.blond-long' else 90}
    for row in rows:
      assert row['output_ordinal']==pose[actor] and row['expected_misc_index']==faces[actor]
      matches=[z for z in q['states'] if z['misc_index']==row['expected_misc_index']]
      assert len(matches)==1 and matches[0]['packed_bytes_sha256']==row['expected_misc_packed_sha256']
      ref=row['angle_source_reference_ordinal'];refn=row['angle_source_reference_output_ordinal']
      assert type(refn) is int and 0<=refn<len(clock['output_to_source_ordinal']) and clock['output_to_source_ordinal'][refn]==ref
      assert row['angle_source_reference_pts']==clock['source_pts'][ref] and row['angle_source_reference_time_base']==clock['time_base'] and row['angle_source_reference_visibility'].strip()
      refbeat=next(x for x in c['beats'] if x['source_ordinals'][0]<=ref<=x['source_ordinals'][1]);assert row['role'] in refbeat['roles']
      assert row['source_angle_pose_notice']=='REFERENCE ANGLE ONLY; actual native pose unchanged from earlier admitted original pose, not source reverse pose.'
for row in plan['portraits']+plan['positions']:
 n=row['output_ordinal'];i=clock['output_to_source_ordinal'][n]
 assert s['output_ordinals'][0]<=n<=s['output_ordinals'][1] and row['source_ordinal']==i and row['source_pts']==clock['source_pts'][i] and row['time_base']==clock['time_base']
 assert isinstance(row['id'],str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,60}',row['id'])
 beat=next(x for x in c['beats'] if x['source_ordinals'][0]<=i<=x['source_ordinals'][1])
 if row.get('actor'):
  role=row['role'];assert row['actor'] in active and role in beat['roles']
  assert c['mapping'][role]['actor']==row['actor'] and row['source_role_id']==c['source_roles'][role]['source_actor_id']
  assert type(row['yaw_deg']) in (int,float) and math.isfinite(row['yaw_deg']) and -180<=row['yaw_deg']<=180
 else:
  assert sorted(set(row['roles']))==sorted(set(beat['roles'])) and len(row['roles'])==len(set(row['roles']))
out.write_text(json.dumps({'schema':1,'scope':'Actual one-frame stock collector authentic identity/locale/whole donor and source mapping only. CHARACTER REVIEW ONLY; physical/cinematic full provider collect, stock V1.1 init and witness lock remain required.','plan_sha256':sha(P/'character-review-plan.json'),'native_sha256':plan['native_sha256'],'source_sha256':plan['source_sha256'],'donor_snapshot_sha256':plan['donor_snapshot_sha256'],'active_all_roles':sorted(active),'actual_protected_identity_and_exact_stock_wardrobe_policy_verified':True,'actual_snapshot_sha256':sha(snap),'provider_actual_runtime_sha256':sha(run/'actual-runtime.json'),'actual_collector_receipt_sha256':sha(run/'actual-one-frame-stock-receipt.json'),'closure':'Clean temp stock collection with only exact native, source clock, inventory and listed current live external dependencies; closure guard passed without bypass.','language':language,'status':'REVIEW_ONLY_ADMITTED_NO_PRODUCTION_LOCK'},indent=2)+'\n')
print(out)

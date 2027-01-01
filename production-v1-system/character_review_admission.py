"""Review-only identity gate; never a production scene style.validate/init or stage approval."""
import json,sys,hashlib,pathlib,os,re,math
import v1,family_policy as family,style_guard as style
P=pathlib.Path(sys.argv[1]);snap=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3]);plan=json.loads((P/'character-review-plan.json').read_text())
def read(n):return json.loads((P/n).read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
s=read('spec.json');assert s['episode']=='JFCH03' and s['scene']=='S01','specific EP03 root-part compatibility only';c=read(s['style_contract']);clock=read(s['source_clock']);inv=read(s['inventory']);donor=read(s['donor_snapshot']);actual=json.loads(snap.read_text());deps=set(s['dependencies'])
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
# Kay explicitly requests only A3 self-built actor looks first; production active role and full7 donor checks above are unchanged. Exact two selected current source rows, no position/scene render.
assert plan['review_scope']=='ep03_self_built_active_SISTER03_DOG03_four_angles' and plan['positions']==[]
expected_angles={'front':0,'left':-90,'back':180,'right':90};assert {(x['actor'],x['output_ordinal'],x['angle'],x['yaw_deg'])for x in plan['portraits']}=={(actor,n,k,v)for actor,n in [('SISTER03',100),('DOG03',52)]for k,v in expected_angles.items()} and len(plan['portraits'])==8 and len(set(x['id']for x in plan['portraits']))==8
ref_expected={('SISTER03','front'):100,('SISTER03','left'):973,('SISTER03','back'):958,('SISTER03','right'):660,('DOG03','front'):52,('DOG03','left'):340,('DOG03','back'):310,('DOG03','right'):322}
for row in plan['portraits']:
 assert row['id']==row['actor']+'-R5-'+row['angle'] and row['comparison_ref_n']==ref_expected[(row['actor'],row['angle'])]
 ri=clock['output_to_source_ordinal'][row['comparison_ref_n']];assert row['comparison_ref_F']==ri and row['comparison_ref_pts']==clock['source_pts'][ri] and row['comparison_ref_time_base']==clock['time_base']
 rb=next(x for x in c['beats'] if x['source_ordinals'][0]<=ri<=x['source_ordinals'][1]);assert row['role'] in rb['roles']
 assert row['comparison_scope']==('same_source_ordinal_character_focus' if row['angle']=='front' else 'later_original_design_reference_not_same_pose') and (row['angle']!='back' or row['source_rear_status']==('visible_later_source' if row['actor']=='SISTER03' else 'oblique_partial_only_no_direct_source_rear'))
lineage=read('self-built-role-provenance.json');assert 'self-built-role-provenance.json' in deps and plan['self_built_role_provenance_sha256']==sha(P/'self-built-role-provenance.json')
assert {(x['actor'],x['source_role'],x['actual_source_n'])for x in lineage['self_built_active']}=={('SISTER03','sister',100),('DOG03','dog',52)} and len(lineage['self_built_active'])==2
for row in plan['portraits']+plan['positions']:
 n=row['output_ordinal'];i=clock['output_to_source_ordinal'][n]
 assert s['output_ordinals'][0]<=n<=s['output_ordinals'][1] and row['source_ordinal']==i and row['source_pts']==clock['source_pts'][i] and row['time_base']==clock['time_base']
 assert isinstance(row['id'],str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,60}',row['id'])
 beat=next(x for x in c['beats'] if x['source_ordinals'][0]<=i<=x['source_ordinals'][1])
 if row.get('actor'):
  role=row['role'];assert row['actor'] in active and role in beat['roles']
  assert c['mapping'][role]['actor']==row['actor'] and row['source_role_id']==c['source_roles'][role]['source_actor_id']
  # Narrow exact original EP03 authenticated role root IDs; no changes to inventory/stock actor part IDs.
  expected_actor_root={'Redhead':'Redhead','SISTER03':'SISTER03 · jüngere Schwester','DAD | R6':'DAD | R6','MOM_REAL':'Mom','DOG03':'DOG03 · Hund'}[row['actor']]
  assert row['actor_root_part_id']==expected_actor_root
  match=[z for z in inv['actors'][row['actor']]['parts'] if z['part_id']==row['actor_root_part_id']]
  assert len(match)==1 and match[0]['object']==expected_actor_root and match[0] in actual['roles'][row['actor']]
  assert type(row['yaw_deg']) in (int,float) and math.isfinite(row['yaw_deg']) and -180<=row['yaw_deg']<=180
 else:
  assert sorted(set(row['roles']))==sorted(set(beat['roles'])) and len(row['roles'])==len(set(row['roles']))
out.write_text(json.dumps({'schema':1,'scope':'Actual one-frame stock collector authentic identity/locale/whole donor and source mapping only. CHARACTER REVIEW ONLY; physical/cinematic full provider collect, stock V1.1 init and witness lock remain required.','plan_sha256':sha(P/'character-review-plan.json'),'native_sha256':plan['native_sha256'],'source_sha256':plan['source_sha256'],'donor_snapshot_sha256':plan['donor_snapshot_sha256'],'active_all_roles':sorted(active),'actual_protected_identity_and_exact_stock_wardrobe_policy_verified':True,'actual_snapshot_sha256':sha(snap),'provider_actual_runtime_sha256':sha(run/'actual-runtime.json'),'actual_collector_receipt_sha256':sha(run/'actual-one-frame-stock-receipt.json'),'closure':'Clean temp stock collection with only exact native, source clock, inventory and listed current live external dependencies; closure guard passed without bypass.','language':language,'status':'REVIEW_ONLY_ADMITTED_NO_PRODUCTION_LOCK'},indent=2)+'\n')
print(out)

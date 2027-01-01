"""Same immutable actor look: reuse already successful real stock identity, new actual angle-only provider review. No recollect, scene lock or new scene."""
import json,sys,hashlib,pathlib,os,re,math
import v1,family_policy as family,style_guard as style
P=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);plan=json.loads((P/'character-review-plan.json').read_text());R=P/'prior-identity'
def read(n):return json.loads((P/n).read_text())
def prior(n):return json.loads((R/n).read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
# Independent exact previous provider readback and stock evidence pins, not plan-only self declarations.
PINS={'active': {'run': 53132340084, 'job': 164531474368, 'commit': 'fb2dc88c31f4e6b1e13bb25ae7881c21532fa5ab', 'files': {'actual-one-frame-stock.json': 'a2b18afbf740ed2b61afef1e641f5b22e2cd6512e739da683138f11cb6b369cd', 'actual-one-frame-stock-receipt.json': '1889c210025675ab6b1c260a7d3e758d009ebea71d3801739d059c34214c2575', 'actual-runtime.json': '1edab74a0e5e46f003262790487fd86e03ad4bdaf4508efadc7603ce65c34afd', 'character-review-admission.json': '5e8d085d24ca5626f55b61f2bae924f141821a62b1dab748379f45ecd873b323', 'actual-character-review-render-receipt.json': '8eb9463e4e4d86bd004f5a41698eb722fc67d769f46a49aabd52dd9ddaa76d5f', 'SHA256SUMS': '82d0db9c7fd24721054e1c7cc5b9226f0c7f2f547af2d25372fe651b86a8b6cd', 'provider-current-job-readback.json': '5b2b1db322ca3c2b1484e0e0ea8d50a8d56ed4da7072af5995f926dd57715cc0', 'provider-repository-readback.json': 'f69112234f5b0a6fbb7f07452b89f6eccc8768be0296a16c504e4861838c222a', 'completed-provider-readback.json': '7873fbca4ae6b7e04a69b218befd4d9ffecf111bdda443019daa5c6cfbb51a99', 'prior-character-review-plan.json': '7d41eb91defa3e2aa478ab8f1d87e051d9ed4ea7a7089c86d88b3bf4c9944286', 'prior-CHARACTER_REVIEW_SHA256SUMS': '225bf5a4a57fa590c2e1e37185aac51663ed7608a2a88e37efa9e40b43584fd1', 'prior-spec.json': '4a14a00a01be11927271662fd6bc4c744f8b93e2807edf408eae52911d6af185'}, 'basis': {'native.blend': '5f4b34b14843e018b995c53fc1d82e695731afb883611746d1eb9e21a1a81b90', 'inventory.json': '9fac95bed6244e2901ca2a736a243852c08fe30968e4b4db6107039caf152fdd', 'source-clock.json': 'f7fdb46f5ffb9aacb0bf16475ef962707649006d38fb3faab87919ceac415032', 'episode-contract.json': '782fc5201f55d6d083b7fc4dabac06d5a7c3cc0533997c5b4c6cecf81c62d30f', 'upstream-13-donors.json': '5535c96ec000810b020238ecc0dc0adeec93d796ac11b791009f1e00efb72835', 'spec.json': '4a14a00a01be11927271662fd6bc4c744f8b93e2807edf408eae52911d6af185'}, 'prior_source_selection_scope': 'producer_authored_individual_roles_owner_20270101_1117'}, 'neutral': {'run': 53132682837, 'job': 164532540071, 'commit': '6768f258576b20a5dd900d9ea8bf4d830da87817', 'files': {'actual-one-frame-stock.json': 'f2c535e9c68809135c06dea4fd7018574a450642ff6de778b31c9c753b09be1c', 'actual-one-frame-stock-receipt.json': 'ae5ad8e25509b65759861dd0a664ad9837756c39e0d7a645a38ce065647cfc05', 'actual-runtime.json': '2a79522027a09ad1faed6b7bee3cb5cac4ec62348bdcd1ab9066e4fd5fc7b492', 'character-review-admission.json': '8586143dad77de3cf3c54cb2b7b951c5876f6bbb1ef0f7f7ac15b57dfd044580', 'actual-character-review-render-receipt.json': 'ae5e19e07892874729467d026ce46b0d04f6c482db686503066c04e1643a0378', 'SHA256SUMS': '9b5ab57be465fab24e62e31d9cacb3fa622860ba3da159b6585213ed88141971', 'provider-current-job-readback.json': 'f166c9ece78853410a7b1dd3da546d99d0990534faf49474146cd3e980c4ff70', 'provider-repository-readback.json': '791d2c1db83efcaa3de741f9a8a0d17d45f1dca5c064a4a1ffce197df6ce6690', 'completed-provider-readback.json': '0cba8a4310485b5214c1bec924380f70e8d455ecee3774984b64752a06852c2c', 'prior-character-review-plan.json': '851f9188d18130d7dc2f89cba078b1a48b92b49a554c09c72581b090d7f6d1b1', 'prior-CHARACTER_REVIEW_SHA256SUMS': '81ea28099439489e3a9c5e0228ea461df6b22e22d63444f487efa5ef847491b5', 'prior-spec.json': '93d9cc733c16b3b1cedd29bfd60c5c3e5de028a78313c14b1a9f9f493a7d2bae'}, 'basis': {'native.blend': 'f9c59654b13eb342f8663b0954be8051eca6aa17b283089eb6ab7e16ba22279e', 'inventory.json': '21f05785ad429980f549eab7a8127781e1142b782bd8f2968e3e541b7566e549', 'source-clock.json': 'f7fdb46f5ffb9aacb0bf16475ef962707649006d38fb3faab87919ceac415032', 'episode-contract.json': '782fc5201f55d6d083b7fc4dabac06d5a7c3cc0533997c5b4c6cecf81c62d30f', 'upstream-13-donors.json': '5535c96ec000810b020238ecc0dc0adeec93d796ac11b791009f1e00efb72835', 'spec.json': '93d9cc733c16b3b1cedd29bfd60c5c3e5de028a78313c14b1a9f9f493a7d2bae'}, 'prior_source_selection_scope': 'producer_authored_existing_four_NEUTRAL_DONORS_only'}}
shards={
 'blue':('active',{'blue.blond','blue.long-dark'}),
 'yellow':('active',{'yellow.dark-short','yellow.rust-hair'}),
 'red':('active',{'red.blond-long','red.rust-hair'}),
 'purple':('neutral',{'purple.blond-leader','purple.short-dark'}),
 'family':('neutral',{'fam.grandmother','purple.long-brown'})
}
s=read('spec.json');c=read(s['style_contract']);clock=read(s['source_clock']);inv=read(s['inventory']);donor=read(s['donor_snapshot']);deps=set(s['dependencies'])
shard=plan['angle_shard'];lane,roles=shards[shard];pin=PINS[lane];assert plan['prior_identity_lane']==lane and plan['prior_exact_basis']==pin
assert plan['schema']==1 and plan['purpose']=='character_review_only_no_scene_lock' and plan['selection_scope']=='producer_authored_current_native_supplemental_angles_only'
assert plan['identity_proof_mode']=='REUSED_PRIOR_ACTUAL_ONE_FRAME_IDENTITY_SAME_IMMUTABLE_BASIS' and plan['review_live_external_dependencies']==[]
assert plan['branch']=='refs/heads/jax-family/de-ch-20270101/ep02-angles-'+shard
assert {p.name for p in R.iterdir() if p.is_file()}==set(pin['files']) and all(sha(R/n)==h for n,h in pin['files'].items())
assert all(sha(P/n)==h for n,h in pin['basis'].items())
tool_root=pathlib.Path(__file__).resolve().parent
required_tools={'character_review_admission.py','character_review_blender.py','v1.py','style_collect.py','style_guard.py','family_policy.py','cinematic_guard.py','runner_policy.py','blender_worker.py'}
assert set(plan['tool_sha256'])==required_tools and all(sha(tool_root/n)==h for n,h in plan['tool_sha256'].items())
# The previous generated-only manifest independently commits the readbacks and actual result basis.
lines={line.split(maxsplit=1)[1].removeprefix('*').removeprefix('./'):line.split(maxsplit=1)[0] for line in (R/'SHA256SUMS').read_text().splitlines()}
for n in ('actual-one-frame-stock.json','actual-one-frame-stock-receipt.json','actual-runtime.json','character-review-admission.json','actual-character-review-render-receipt.json','provider-current-job-readback.json','provider-repository-readback.json'):
 assert lines[n]==sha(R/n)
old=prior('prior-character-review-plan.json');actual=prior('actual-one-frame-stock.json');rec=prior('actual-one-frame-stock-receipt.json');oldrt=prior('actual-runtime.json');oldadm=prior('character-review-admission.json');oldrender=prior('actual-character-review-render-receipt.json');completed=prior('completed-provider-readback.json');oldinputs=R/'prior-CHARACTER_REVIEW_SHA256SUMS'
# Previous exact input manifest commits immutable native, inventory, source clock, role contract and donor.
input_lines={line.split(maxsplit=1)[1].removeprefix('*'):line.split(maxsplit=1)[0] for line in oldinputs.read_text().splitlines()}
for n,h in pin['basis'].items():assert input_lines[n]==h
assert oldrt['character_manifest_sha256']==sha(oldinputs) and oldrt['run_id']==pin['run'] and oldrt['job_id']==pin['job'] and oldrt['commit']==pin['commit']
# Completed provider connector readback is intentionally a reduced job schema (id/run/status/steps);
# link it to the exact prior full in-progress provider API job record for commit/runner labels.
prior_jobs=[j for j in completed['jobs'] if j['id']==pin['job'] and j['run_id']==pin['run']]
assert len(prior_jobs)==1 and prior_jobs[0]['status']=='completed' and prior_jobs[0]['conclusion']=='success' and prior_jobs[0]['name']==oldrt['job_key']
assert all(z['status']=='completed' and z['conclusion']=='success' for z in prior_jobs[0]['steps'])
prior_full_jobs=[j for j in prior('provider-current-job-readback.json')['jobs'] if j['id']==pin['job'] and j['run_id']==pin['run'] and j['head_sha']==pin['commit']]
assert len(prior_full_jobs)==1 and prior_full_jobs[0]['status']=='in_progress' and prior_full_jobs[0]['name']==oldrt['job_key'] and prior_full_jobs[0]['runner_name']==oldrt['runner'] and 'ubuntu-22.04' in prior_full_jobs[0]['labels'] and prior_full_jobs[0]['run_attempt']==oldrt['attempt']
assert oldrt['runner_environment']=='github-hosted' and oldrt['repository']=='decadentnz03-svg/ro'
assert old['purpose']=='character_review_only_no_scene_lock' and old['selection_scope']==pin['prior_source_selection_scope'] and not old['positions']
assert oldadm['status']=='REVIEW_ONLY_ADMITTED_NO_PRODUCTION_LOCK' and oldadm['plan_sha256']==sha(R/'prior-character-review-plan.json') and oldadm['actual_snapshot_sha256']==sha(R/'actual-one-frame-stock.json') and oldadm['provider_actual_runtime_sha256']==sha(R/'actual-runtime.json') and oldadm['actual_collector_receipt_sha256']==sha(R/'actual-one-frame-stock-receipt.json')
assert rec['native_sha256']==actual['native_sha256'] and rec['snapshot_sha256']==sha(R/'actual-one-frame-stock.json') and rec['frames']==1
assert actual['method']=='actual-loaded-blender-style-v1' and actual['schema']==1 and actual['inventory_sha256']==sha(P/s['inventory'])
first=s['output_ordinals'][0];assert actual['frame_range']==[first,first] and set(actual['frames'])==set(actual['diagnostics'])==set(actual['cinematic'])=={str(first)}
assert actual['blender_first_frame']==s['blender_first_frame'] and actual['fps']==clock['output_fps']=='30/1' and actual['engine']==s['engine'] and actual['resolution']==s['resolution']
assert plan['native_sha256']==old['native_sha256']==oldadm['native_sha256']==oldrender['native_sha256']==actual['native_sha256']==sha(P/s['native_blend'])
assert oldrender['run_id']==pin['run'] and oldrender['commit']==pin['commit'] and oldrender['plan_sha256']==sha(R/'prior-character-review-plan.json') and oldrender['runner_name']==oldrt['runner']
assert plan['source_sha256']==old['source_sha256']==clock['source_sha256'] and plan['source_clock_sha256']==old['source_clock_sha256']==sha(P/s['source_clock']) and plan['donor_snapshot_sha256']==old['donor_snapshot_sha256']==sha(P/s['donor_snapshot'])
assert v1.profile(s,clock)==tuple(s['output_ordinals'])
if lane=='active':
 assert s['episode']=='JFCH02' and s['scene']=='sky01'
 language=family.language(P,c,s,deps);family.family_roles(P,c,s,deps);style.asset_checks(P,inv,read(s['asset_ledger']))
 active=style.native_cast_required(P,s,c,clock,deps,inv,actual,donor);style.donor_coverage(P,s,c,deps,donor,set(c['targets']))
 assert active=={'Redhead','blue.blond','blue.long-dark','yellow.dark-short','yellow.rust-hair','red.blond-long','red.rust-hair'}
 for a in active:
  target=c['targets'][a];oldid=donor['actor_identities'][a];new=actual['actor_identities'][a]
  assert not target.get('identity_overrides') and all(new[k]==oldid[k] for k in ('rig','skin','hair','face'))
  assert all((new[k]==oldid[k])==(target['wardrobe']=='preserve')for k in ('wardrobe_design','wardrobe_appearance'))
else:
 assert s['episode']=='JFCH02' and s['scene']=='neutral_donor_gallery_not_scene' and s['output_ordinals']==[0,0] and plan['source_comparison_pose']=='NEUTRAL_DONOR_NOT_SOURCE_SCENE_POSE'
 source_spec=read('source-sky01-spec.json');source_actual=read('source-sky01-active-stock.json');source_inv=read('source-sky01-inventory.json');refdeps=set(source_spec['dependencies'])
 language=family.language(P,c,source_spec,refdeps);family.family_roles(P,c,source_spec,refdeps);style.donor_coverage(P,source_spec,c,refdeps,donor,set(c['targets']))
 assert source_actual['native_sha256']=='5f4b34b14843e018b995c53fc1d82e695731afb883611746d1eb9e21a1a81b90' and sha(P/'source-sky01-active-stock.json')=='a2b18afbf740ed2b61afef1e641f5b22e2cd6512e739da683138f11cb6b369cd'
 assert source_actual['inventory_sha256']==sha(P/'source-sky01-inventory.json')
 assert style.native_cast_required(P,source_spec,c,clock,refdeps,source_inv,source_actual,donor)==set(source_actual['actor_identities'])
 active={'fam.grandmother','purple.blond-leader','purple.short-dark','purple.long-brown'};assert not inv['art'] and not inv['prop_anchors'] and set(inv['actors'])==set(actual['actor_identities'])==active
 assert all(actual['actor_identities'][a]==donor['actor_identities'][a] for a in active)
 extract=read('extract-proof.json');assert extract['native_sha256']==plan['native_sha256'] and extract['authentic_full13_native_sha256']==donor['native_sha256'] and set(extract['roles'])==active
# Exact two roles/three distinct additional directions; front diagnostics from prior real render retained.
angle_sets={'red.blond-long':{'front':0,'back':180,'three-quarter':45},'purple.short-dark':{'front':0,'back':180,'side':90},'purple.long-brown':{'front':0,'back':180,'side':90}}
default={'back':180,'side':90,'three-quarter':45}
assert len(roles)==2 and roles<=active and not plan['positions'] and len(plan['portraits'])==6 and {r['actor'] for r in plan['portraits']}==roles and len({r['id']for r in plan['portraits']})==6
assert set(plan['exact_authored_role_face_states'])==roles and all(plan['exact_authored_role_face_states'][r]==old['exact_authored_role_face_states'][r]for r in roles)
oldmap={r['actor']:r for r in old['portraits']};oldrows={q['row']['actor']:q for q in oldrender['rows']};assert roles<=set(oldmap)==set(oldrows)
for role in roles:
 chosen=[r for r in plan['portraits']if r['actor']==role];assert {r['view_angle']:r['yaw_deg'] for r in chosen}==angle_sets.get(role,default)
 priorrow=oldmap[role];assert oldrows[role]['row']==priorrow and oldrows[role]['kind']=='focused-role'
 priorface=oldrows[role]['camera_evidence']['actual_evaluated_source_focus_restored_Misc_face']
 assert priorface['selected_misc_index']==priorrow['expected_misc_index'] and priorface['selected_packed_sha256']==priorrow['expected_misc_packed_sha256']
 for r in chosen:
  assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,60}',r['id']) and all(r[k]==v for k,v in priorrow.items() if k not in {'id','yaw_deg'})
  i=r['angle_source_reference_ordinal'];n=r['angle_source_reference_output_ordinal'];assert clock['output_to_source_ordinal'][n]==i and clock['source_pts'][i]==r['angle_source_reference_pts'] and r['angle_source_reference_time_base']==clock['time_base']
  beat=next(x for x in c['beats'] if x['source_ordinals'][0]<=i<=x['source_ordinals'][1]);assert r['role']in beat['roles'] and c['mapping'][r['role']]['actor']==r['actor']
  assert r['angle_source_reference_visibility'] and r['source_angle_pose_notice']=='ANGLE REFERENCE ONLY; actual donor/actor pose is identical to previous admitted portrait, not source reverse pose.'
# Real NEW GH standard job provenance still required; never fake new collector receipt.
run=out.parent;rt=json.loads((run/'actual-runtime.json').read_text())
assert os.environ.get('GITHUB_ACTIONS')=='true' and rt['runner_environment']==os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted'
assert rt['repository']==plan['repository']==os.environ['GITHUB_REPOSITORY'] and rt['branch']==plan['branch']==os.environ['GITHUB_REF']
assert rt['commit']==os.environ['GITHUB_SHA'] and rt['run_id']==int(os.environ['GITHUB_RUN_ID']) and rt['attempt']==int(os.environ['GITHUB_RUN_ATTEMPT'])
assert rt['job_id']>0 and rt['job_id']!=pin['job'] and rt['run_id']!=pin['run'] and rt['job_key']==os.environ['GITHUB_JOB'] and rt['runner']==os.environ['RUNNER_NAME'] and rt['character_manifest_sha256']==sha(P/'CHARACTER_REVIEW_SHA256SUMS')
proof={'mode':'REUSED_PRIOR_ACTUAL_ONE_FRAME_IDENTITY_SAME_IMMUTABLE_BASIS','new_current_runtime_sha256':sha(run/'actual-runtime.json'),'source_previous_run':pin['run'],'source_previous_job':pin['job'],'source_previous_commit':pin['commit'],'source_previous_completed_proof_sha256':sha(R/'completed-provider-readback.json'),'source_previous_actual_snapshot_sha256':sha(R/'actual-one-frame-stock.json'),'source_previous_actual_receipt_sha256':sha(R/'actual-one-frame-stock-receipt.json'),'source_previous_original_manifest_sha256':sha(oldinputs),'unchanged_native_identity_basis':pin['basis'],'current_native_sha256':plan['native_sha256'],'current_manifest_sha256':rt['character_manifest_sha256'],'scope':'Prior exact successful actual stock identity is reused; this provider run executes fresh actual angle PNGs only. No new style collector claim, no stage lock and no appearance approval.'}
(run/'prior-identity-reuse-receipt.json').write_text(json.dumps(proof,indent=2)+'\n')
out.write_text(json.dumps({'schema':1,'scope':'Supplemental 360 exact same immutable actor look, role pose and genuine Misc, prior actual identity reused; actual new GH render review only. No production scene lock.','plan_sha256':sha(P/'character-review-plan.json'),'native_sha256':plan['native_sha256'],'source_sha256':plan['source_sha256'],'donor_snapshot_sha256':plan['donor_snapshot_sha256'],'supplemental_roles':sorted(roles),'actual_previous_snapshot_sha256':sha(R/'actual-one-frame-stock.json'),'new_provider_actual_runtime_sha256':sha(run/'actual-runtime.json'),'identity_reuse_receipt_sha256':sha(run/'prior-identity-reuse-receipt.json'),'language':language,'status':'REVIEW_ONLY_ADMITTED_NO_PRODUCTION_LOCK'},indent=2)+'\n')
print(out)

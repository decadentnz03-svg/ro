"""Independent derived-only full hosted F7 native/clock/RGB verifier, not source-aware formal approval."""
import argparse,pathlib,json,hashlib,math,os,subprocess,sys
from datetime import datetime
import numpy as np
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
p=argparse.ArgumentParser();p.add_argument('--docs',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--workflow',type=pathlib.Path,required=True);p.add_argument('--auth',type=pathlib.Path,required=True);a=p.parse_args();d=a.output;nd=a.docs/'numeric-reconstruction'
expected={'Agent4-WHOLEHOUSE-F7-hosted-lossless-RGB-master.mp4','Agent4-WHOLEHOUSE-F7-hosted-whole-scene-review.mp4','actual-f7-fresh-native-build-proof.json','actual-f7-uniform-369-frame-receipt.json','actual-f7-uniform-derived-media-receipt.json'}
assert {q.name for q in d.iterdir()}==expected and all(q.is_file() and not q.is_symlink() for q in d.iterdir())
b=load(d/'actual-f7-fresh-native-build-proof.json');f=load(d/'actual-f7-uniform-369-frame-receipt.json');m=load(d/'actual-f7-uniform-derived-media-receipt.json');auth=load(a.auth)
h=b['actual_new_transient_native_sha256'];assert h not in ('de2f2fad82ecc08d1bfe479f34b72e6f9fe6ddffa82f4c42ad2a546f4f328f2a','4cbbcfb97fb6a092e509c316ac988223656cce470665369faa02c5dbfd863439') and h==b['actual_clean_reopened_native_sha256']==f['actual_native_sha256']==m['actual_native_sha256']
assert b['actual_github']==m['actual_github'] and b['actual_github']['GITHUB_RUN_ID']==os.environ['GITHUB_RUN_ID'] and b['actual_github']['GITHUB_SHA']==os.environ['GITHUB_SHA'] and b['actual_github']['GITHUB_RUN_ATTEMPT']==os.environ['GITHUB_RUN_ATTEMPT']
assert b['actual_original_T1_object_count']==5751 and b['actual_original_T1_fingerprint']=='eb7c24370ce515cdbc007c2974a479071d19be7bac2f712e6b82f9f0234e1ee9' and b['actual_original_source_rig_Misc_fingerprints_match'] and b['actual_global_shadows'] and b['actual_clean_native_reopen_before_render']
assert b['numeric_sha256']=='2d62633b3c955588b2df5bf1a607df68489671de5040b0922a899ab07e3ff888' and b['telemetry_sha256']=='76b9b562b7fbb715594f4f91e5fc856950f74be853123b8d6b3f787088b2199e'
assert b['public_input_identity']['original_T1']=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19' and b['public_input_identity']['original_facepanel']=='4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f'
assert len(b['public_input_identity'])==9 and b['whole_scene_technical_only'] and not b['formal_scene_pass'] and not b['same_native_binary_claim'] and b['no_native_or_source_artifact']
for field in ('actual_native_semantic_anchor_checks','actual_clean_reopened_world_anchor_checks'):
 assert [q['ordinal'] for q in b[field]]==[0,46,65,90,144,166,205,253,310,350,368] and all(q['actual_native_matrices_verified']==44 and 0<=q['actual_world_anchor_max_abs_error']<.005 for q in b[field])
e=load(nd/'original-Misc-decoded-pixel-hashes.json')['actual_required_original_Misc']
assert set(e)==set(b['actual_clean_reopened_Misc'])==set(f['actual_original_required_Misc']) and len(e)==7
for k,v in e.items():
 z=b['actual_clean_reopened_Misc'][k];q=f['actual_original_required_Misc'][k]
 assert z['actual_decoded_float32_RGBA_sha256']==q['decoded_float32_RGBA_sha256']==v['actual_approved_original_decoded_float32_RGBA_sha256'] and z['fake_user'] and q['fake_user'] and z['packed_size']==q['packed_size']==1779024
assert f['same_native_all369'] and f['no_probe_cloud_or_other_provider_pixels'] and not f['formal_source_scene_pass'] and m['actual_no_audio'] and m['actual_source_scene_review_pending'] and m['actual_lossless_all_decoded_RGB_equal']
assert sha(d/'actual-f7-fresh-native-build-proof.json')==m['actual_build_proof_sha256'] and sha(d/'actual-f7-uniform-369-frame-receipt.json')==m['actual_frame_receipt_sha256']
assert len(f['actual_bounded_batches'])==31
last_end=None
for j,q in enumerate(f['actual_bounded_batches']):
 assert q['first']==j*12 and q['last']==min(j*12+11,368) and q['actual_exit_code']==0 and len(q['sha256'])==64
 start,end=(datetime.fromisoformat(q[k]) for k in ('actual_observed_command_start_utc','actual_observed_command_exit_utc'))
 assert start<end and (last_end is None or last_end<=start);last_end=end
rt=f['actual_runtime'];assert rt['actual_blender_version'].startswith('4.3.2') and rt['engine']=='BLENDER_EEVEE_NEXT' and rt['samples']==4 and rt['threads']==2 and rt['resolution']==[270,480] and all(rt[k] for k in ('gpu_vendor','gpu_renderer','gpu_version','gpu_backend'))
tm=load(nd/'telemetry-manifest.json');blob=b''.join((nd/q['name']).read_bytes() for q in tm['text_shards']);assert hashlib.sha256(blob).hexdigest()==b['telemetry_sha256'];t=json.loads(blob)['actual_rows']
rows=f['actual_frames'];assert [q['ordinal'] for q in rows]==list(range(369))
roles={'Dad':'W-DAD','Jax':'W-JAX','Brother':'W-BROTHER','Mom':'W-MOM','EdgeMover':'W-EDGE_MOVER'}
for n,q in enumerate(rows):
 assert q['actual_native_sha256']==h and q['source_pts']==256*n and q['source_time_base']=='1/15360' and q['actual_output_pts']==1000*n and q['output_time_base']=='1/60000' and q['actual_scene_shadows'] and q['actual_bytes']>0 and q['actual_render_seconds']>=0
 assert q['actual_native_motion_readback'].keys()=={roles[k] for k,v in t[n]['source_visibility'].items() if v}
 batch=f['actual_bounded_batches'][n//12];assert datetime.fromisoformat(batch['actual_observed_command_start_utc'])<=datetime.fromisoformat(q['actual_frame_start_utc'])<=datetime.fromisoformat(q['actual_frame_end_utc'])<=datetime.fromisoformat(batch['actual_observed_command_exit_utc'])
 if n<=65:
  j=q['actual_native_motion_readback']['W-JAX'];side=j['actual_render_readback_true_source_DISTAL_SIDE_contact'];held=t[n]['held_jax']
  assert side['actual_scope_specific_contact_proof_sha256']==held['actual_source_lower_arm_intentional_limited_overlap_proof_sha256']
  for hand in ('Left','Right'):
   arows=side['actual_native_side_model_contact_regions'][hand];erows=held['actual_native_both_distal_model_side_region_contacts'][hand];assert len(arows)==len(erows)==4
   for x,y in zip(arows,erows):
    assert -.0043<=x['actual_side_contact_gap_m']<=-.0034 and abs(x['actual_side_contact_gap_m']-y['actual_side_contact_gap_m'])<=.0001 and x['actual_native_hand_mesh_surface_nearest_distance_m']<=.00001 and x['actual_opposed_carton_surface_normal_dot_direction']<-.95 and x['actual_source_lower_arm_distal_axis_fraction']>=.6
    assert math.dist(x['actual_distal_native_surface_point_world'],y['actual_distal_native_mesh_contact_world'])<.00004 and math.dist(x['actual_model_side_contact_surface_world'],y['actual_real_carton_side_surface_contact_world'])<=.00015
  lg,rg=(j[k]['actual_lowest_sampled_true_gap'] for k in ('left_foot','right_foot'));assert math.isfinite(lg) and math.isfinite(rg) and min(lg,rg)>=-.0001
  if 25<=n<=65:
   assert abs(j['actual_named_primary_contact_ray_gap_m'])<.00003 and j['actual_named_primary_source_stance_contact_drift_m']<.00003 and j['actual_named_primary_contact_ray_object']=='WH actual child white ground support path' and j['actual_true_named_primary_contact_vertex_ID']==t[n]['native_physical']['Jax']['left']['actual_named_primary_true_contact_vertex_ID']
  if 25<=n<=54:assert rg>.0034
  if 33<=n<=48:assert rg>=.012
  if 55<=n<=65:assert max(abs(lg),abs(rg))<.00003
for field in ('actual_lossless_master','actual_compact_preview'):
 v=m[field];p0=d/v['name'];assert sha(p0)==v['sha256'];vprobe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_frames','-show_streams','-show_entries','stream=codec_type,width,height,time_base,r_frame_rate:frame=best_effort_timestamp','-of','json',str(p0)]))
 assert len(vprobe['streams'])==1 and vprobe['streams'][0]=={'codec_type':'video','width':270,'height':480,'r_frame_rate':'60/1','time_base':'1/60000'} and [q['best_effort_timestamp'] for q in vprobe['frames']]==[i*1000 for i in range(369)]
def decode(p):return subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(p),'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
u,v=decode(d/m['actual_lossless_master']['name']),decode(d/m['actual_compact_preview']['name']);mae=[]
try:
 for q in rows:
  n=270*480*3;x=u.stdout.read(n);y=v.stdout.read(n);assert len(x)==len(y)==n and hashlib.sha256(x).hexdigest()==q['actual_raw_decoded_RGB_sha256']==q['actual_lossless_master_RGB_sha256']
  er=float(np.abs(np.frombuffer(x,np.uint8).astype(np.int16)-np.frombuffer(y,np.uint8).astype(np.int16)).mean());assert abs(er-q['actual_preview_to_master_RGB_MAE'])<1e-9;mae.append(er)
 assert not u.stdout.read(1) and not v.stdout.read(1) and u.wait()==v.wait()==0
finally:
 for p0 in (u,v):
  if p0.poll() is None:p0.kill()
assert len(mae)==369 and max(mae)<8 and abs(max(mae)-m['actual_preview_to_master_max_per_frame_RGB_MAE'])<1e-9
identity={'actual_run_id':os.environ['GITHUB_RUN_ID'],'actual_run_attempt':os.environ['GITHUB_RUN_ATTEMPT'],'actual_head':os.environ['GITHUB_SHA'],'actual_workflow_sha256':sha(a.workflow),'actual_public_auth_pin_sha256':sha(a.auth),'actual_inventory_sha256':sha(a.docs/'inventory.json'),'actual_native_sha256':h,'actual_output_sha256':{x:sha(d/x) for x in sorted(expected)},'actual_full369_decoded_RGB_and_PTS_verified':True,'source_scene_QA_pending':True,'no_native_or_raw_source_artifact':True}
assert auth['workflow_sha256']==identity['actual_workflow_sha256'] and auth['inventory_sha256']==identity['actual_inventory_sha256']
(d/'actual-runner-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
print('ACTUAL GITHUB F7 UNIFORM FULL369 DERIVED-ONLY TECHNICAL VERIFICATION COMPLETE',h,flush=True)

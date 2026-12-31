"""SANITIZED DOCS RECOVERY RECIPE ONLY. Requires separately authorized private local source/native inputs. This script cannot approve its own result."""
"""Finalize current R5d candidate only after actual same-runtime witnesses and all fresh cash frames.
No source or prior raw overwritten, no GH mixing, no approval claim.
"""
from pathlib import Path
from PIL import Image
import json,hashlib,numpy as np,shutil,math
E=Path(__file__).resolve().parents[1];N=E/'scene001';D=N/'renders-R5d-cloud';P=N/'renders-R5c-cloud';Y=N/'current-R5d-cloud-world-exact';Q=N/'qa-R5d-cloud';Q.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
state=N/'R5d-cloud-actual-full102-current-native-world-no-retention.json';t=json.loads(state.read_text());native=N/'SCENE001-recovery-V1-native-R5d-cloud.blend';assert sha(native)==t['current_native_sha256'] and len(t['rows'])==102 and t['all_f0_84_current_evaluated_world_same'] and t['all_non_cash_world_same']
prior=N/'qa-R5c-cloud/actual-cloud-raw-frame-lineage.json';old=json.loads(prior.read_text());assert old['current_native_sha256']==t['prior_native_sha256']
fresh={59,77,*range(85,102)}
def ev(p):return {'path':str(p.relative_to(E)),'sha256':sha(p)}
witness=[]
for f in [59,77]:
 a=P/f'raw-f{f:04d}.png';b=D/f'raw-f{f:04d}.png';assert sha(a)==old['rows'][f]['actual_raw_png_sha256']
 x=np.asarray(Image.open(a).convert('RGB'),np.int16);y=np.asarray(Image.open(b).convert('RGB'),np.int16);diff=np.abs(x-y);mx=int(diff.max())
 assert mx<=1,('SAME_CURRENT_PROVIDER_UNEXPECTED_UNAFFECTED_FRAME_DIFFERENCE',f,mx)
 witness.append({'ordinal':f,'prior_current_cloud_R5c_raw':ev(a),'new_current_cloud_R5d_actual_raw':ev(b),'decoded_RGB_equal':mx==0,'max_abs_RGB_channel_delta':mx,'mean_abs_RGB_channel_delta':float(diff.mean()),'equal_RGB_pixel_fraction':float((diff.max(axis=2)==0).mean())})
proof={'status':'ACTUAL_SAME_PROVIDER_HIDDEN_CASH_ONLY_UNCHANGED_FRAME_TECHNICAL_WITNESSES_NOT_FINAL','prior_current_cloud_native_sha256':old['current_native_sha256'],'current_cloud_native_sha256':sha(native),'all102_actual_world_reopen':ev(state),'actual_cash_native_save':ev(N/'actual-R5d-cash-only-native-save-proof.json'),'prior_current_cloud_actual_raw_lineage':ev(prior),'prior_bounded_R5b_to_R5c_actual_reuse_witness':ev(N/'actual-cloud-R5c-bounded-variance-witness.json'),'actual_runtime_raw_witnesses':witness,'all_changed_cash_visible_ordinals_fresh':list(range(85,102)),'current_cloud_provider_only':True,'no_GH_pixels':True,'formal_QA_pass':False}
W=N/'actual-R5d-cloud-cash-only-retention-witness.json';W.write_text(json.dumps(proof,indent=2))
archive=D/'actual-world-before-caption-exact';archive.mkdir(exist_ok=True)
rows=[]
for f in range(102):
 r=t['rows'][f];o=old['rows'][f]
 assert r['ordinal']==o['ordinal']==f and r['prior_actual_raw_sha256']==o['actual_raw_png_sha256']
 raw=D/f'raw-f{f:04d}.png';wp=D/f'world-f{f:04d}.json';ep=E/r['current_world_path'];assert sha(ep)==r['current_world_sha256'];curr=json.loads(ep.read_text());assert curr['scene_native_sha256']==sha(native)
 oldraw=P/raw.name;assert sha(oldraw)==r['prior_actual_raw_sha256']
 if f in fresh:
  assert raw.exists() and wp.exists(),f;world=json.loads(wp.read_text());assert world['native_raw_frame_sha256']==sha(raw)
  # Caption fields excluded, actual fresh and independently clean-evaluated native world otherwise identical.
  actual={k:v for k,v in world.items() if k not in ('native_raw_frame_sha256','caption','captioned_actual_render_sha256')}
  assert actual==curr,('actual_fresh_and_current_readback_world_disagree',f)
  prov={'origin':'ACTUAL_FRESH_CURRENT_CLOUD_R5d_NATIVE_RENDER','current_render_native_sha256':sha(native),'no_GH_pixels':True}
 else:
  assert f<85 and r['all_eligible_unchanged_world_equal'] and r['all_noncash_world_equal'] and not raw.exists() and not wp.exists(),f
  shutil.copyfile(oldraw,raw);assert sha(raw)==r['prior_actual_raw_sha256']
  prov={'origin':'ACTUAL_PRIOR_SAME_PROVIDER_RAW_PRESERVED_HIDDEN_CASH_UNCHANGED_DEPENDENCY_WITH_CURRENT_R5d_WORLD_REEVALUATION','prior_current_R5c_native_sha256':old['current_native_sha256'],'actual_original_pixel_provenance_chain':o['raw_pixel_lineage'],'prior_current_R5c_raw_png_sha256':sha(oldraw),'prior_actual_current_R5c_world_sha256':r['previous_actual_world_sha256'],'current_R5d_native_sha256':sha(native),'actual_current_R5d_world_before_raw_link_sha256':sha(ep),'actual_same_runtime_cash_only_witness_sha256':sha(W),'actual_world_unchanged':True,'not_a_new_rerender':True,'no_GH_pixels':True}
  world=dict(curr,native_raw_frame_sha256=sha(raw),raw_pixel_reuse_provenance=prov);wp.write_text(json.dumps(world,indent=2))
 # If anchors were captioned for internal inspection, preserve exact native world bytes without appended caption metadata.
 base={k:v for k,v in world.items() if k not in ('caption','captioned_actual_render_sha256')}
 origin=archive/wp.name;origin.write_text(json.dumps(base,indent=2))
 rows.append({'ordinal':f,'source_pts':f*512,'actual_raw_png':ev(raw),'actual_world_before_caption':ev(origin),'current_native_world_readback':ev(ep),'raw_pixel_lineage':prov})
out=N/'R5d-cloud-actual-retention-completed-draft.json';out.write_text(json.dumps({'status':'ACTUAL_CURRENT_CLOUD_FRESH19_AND_RETAINED83_SAME_PROVIDER_DRAFT_NOT_QA_APPROVAL','prior_current_cloud_native_sha256':old['current_native_sha256'],'current_native_sha256':sha(native),'witness':ev(W),'actual_current_all102_world':ev(state),'fresh_current_count':len(fresh),'retained_prior_raw_count':102-len(fresh),'all_source_changed_scope_fresh':True,'rows':rows,'no_GH_pixels':True},indent=2))
print('ACTUAL R5d cloud draft 102 raw, fresh19 retained83',sha(out),witness,flush=True)

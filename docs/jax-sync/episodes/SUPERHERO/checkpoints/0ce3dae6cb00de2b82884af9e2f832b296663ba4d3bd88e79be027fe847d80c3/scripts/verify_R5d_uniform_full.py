"""Independently verify this fresh one-native derived full102 candidate locally before upload.
No source media was present on runner; no automatic source QA or production approval.
"""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
from fractions import Fraction
import numpy as np
from check_remote_native import digest,sha,probe,pixel_hashes,need
from scene_matrix_recipe import expected_world,r5d_downloaded_native,R5D_OFFICIAL,R5D_ANCHOR_SHA
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--docs',type=Path,required=True);ap.add_argument('--workflow-file',type=Path,required=True);ap.add_argument('--auth-hash',required=True);a=ap.parse_args()
    d=a.output;p=a.docs
    names={"Agent2-SUPERHERO-SCENE001-GITHUB-R5d-UNIFORM-lossless.mp4","Agent2-SUPERHERO-SCENE001-GITHUB-R5d-UNIFORM-CANDIDATE.mp4","actual-native-world-track.json","actual-normalized-native-world-track.json","actual-framehash-manifest.json","actual-github-full-scene-candidate.json"}
    need({v.name for v in d.iterdir()}==names and all(v.is_file() and not v.is_symlink() for v in d.iterdir()),"generated uniform full102 allowlist mismatch")
    r=json.loads((d/'actual-github-full-scene-candidate.json').read_text());m=json.loads((d/'actual-framehash-manifest.json').read_text());n=json.loads((d/'actual-normalized-native-world-track.json').read_text());raw=json.loads((d/'actual-native-world-track.json').read_text());pol=json.loads((p/'SH-R5d-uniform-policy.json').read_text())
    need(r['status']=='ACTUAL_GITHUB_SINGLE_UNIFORM_R5D_FULL102_CANDIDATE_SOURCE_QA_PENDING' and r['actual_github']['GITHUB_RUN_ID']==os.environ['GITHUB_RUN_ID'] and r['actual_github']['GITHUB_SHA']==os.environ['GITHUB_SHA'] and r['actual_github']['GITHUB_RUN_ATTEMPT']==os.environ['GITHUB_RUN_ATTEMPT'] and os.environ['GITHUB_ACTIONS']=='true','actual current hosted run identity differs')
    need(r['actual_authorization_basis_sha256']==a.auth_hash and r['actual_workflow_sha256']==sha(a.workflow_file) and r['actual_recipe_manifest_sha256']==sha(p/'manifest.json') and r['actual_uniform_policy_sha256']==sha(p/'SH-R5d-uniform-policy.json') and r['actual_adapter_sha256']==sha(p/'scripts/github_runner_scene001_R5d_uniform_full.py') and r['actual_runtime_recipe_sha256']==sha(p/'SH-R5d-matrix-runtime-setup.txt'),'actual exact authorization/workflow/recipe differs')
    fresh=r['fresh_native_sha256']
    need(fresh not in pol['prior_cloud_native_sha256']+pol['prior_hosted_native_sha256'] and r['historical_cloud_candidate_native_sha256']==pol['approved_cloud_current_native_sha256'] and r['same_native_binary_claim'] is False and r['mixed_cloud_pixels'] is False and r['mixed_prior_matrix_pixels'] is False and r['one_fresh_native_all102'] is True and r['source_media_accessed'] is False and r['whole_scene_source_qa_pass'] is False and r['no_raw_source_or_native_artifact'] is True,'actual fresh uniform native lineage or source truth mismatch')
    need(r['all16_original_rig_fingerprint_equal'] is True and r['actual_current_required_misc_clean_reopen'] is True and n['fresh_native_sha256']==n['actual_clean_reopened_native_sha256']==raw['actual_native_sha256']==m['actual_native_sha256']==fresh,'native clean reopen original rig/Misc lineage differs')
    need(r['actual_input_manifest_sha256']==digest(n['actual_input_manifest']) and r['actual_runtime_sha256']==digest(r['runtime']) and r['runtime']['dependency_manifest_sha256']==digest(n['actual_dependency_manifest']),'actual input/runtime proof mismatch')
    need(r['actual_world_track']['sha256']==sha(d/'actual-native-world-track.json') and r['actual_normalized_native_world_track']['sha256']==sha(d/'actual-normalized-native-world-track.json') and r['framehash_manifest']['sha256']==sha(d/'actual-framehash-manifest.json'),'actual data receipt file hashes differ')
    need([v['ordinal'] for v in m['rows']]==[v['ordinal'] for v in n['rows']]==[v['ordinal'] for v in raw['rows']]==list(range(102)),'actual full source ordinal coverage missing')
    need([i for b in r['actual_native_batch_receipts'] for i in b['ordinals']]==list(range(102)) and all(b['actual_fresh_native_sha256']==fresh and len(b['ordinals'])<=16 for b in r['actual_native_batch_receipts']),'actual bounded native batch lineage differs')
    for f,(q,s,w) in enumerate(zip(m['rows'],n['rows'],raw['rows'])):
        wd=expected_world(s['evaluated_world'],{'actor_ids':pol['actor_ids']})
        need(q['source_pts']==s['source_pts']==w['pts']==f*512 and q['actual_native_sha256']==s['fresh_native_sha256']==w['scene_native_sha256']==fresh and q['native_raw_png_sha256']==w['native_raw_frame_sha256'] and q['actual_normalized_world_sha256']==s['world_sha256']==wd and
             q['native_world_json_sha256']==hashlib.sha256(json.dumps(w,indent=2).encode()).hexdigest(),'actual raw/normalized native world or frame link mismatch')
    full=digest([{'ordinal':q['ordinal'],'source_pts':q['source_pts'],'world_sha256':q['world_sha256']} for q in n['rows']])
    need(full==n['actual_full_native_clean_reopen_world_digest']==m['actual_full_normalized_current_world_sha256']==r['actual_full_native_clean_reopen_world_digest'],'actual whole native world mismatch')
    approved_file=p/'matrix-approved-cloud-numeric-anchors.json';need(sha(approved_file)==R5D_OFFICIAL['approved_cloud_numeric_anchor_manifest_sha256'],'approved source anchor bytes changed')
    approved={v['ordinal']:v for v in json.loads(approved_file.read_text())['anchors']}
    need({str(k):digest(v) for k,v in approved.items()}==R5D_ANCHOR_SHA,'approved source numeric subhash changed')
    r5d_downloaded_native(n,{'actual_full_normalized_current_world_sha256':full},approved)
    master=d/r['full_lossless_master']['file'];preview=d/r['derived_preview']['file']
    for q,rec in ((master,r['full_lossless_master']),(preview,r['derived_preview'])):
        need(rec['bytes']==q.stat().st_size and rec['sha256']==sha(q),'actual media receipt mismatch')
        z=probe(q);need(z['silent'] and z['size']==(540,960) and z['elapsed']==[Fraction(f,30) for f in range(102)],'actual complete silent media PTS/size differs')
    need(pixel_hashes(master)==[q['captioned_render_rgb24_sha256'] for q in m['rows']],'lossless exact actual RGB differs')
    def dec(p):return subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(p),'-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    x=dec(master);y=dec(preview);mae=[]
    for f in range(102):
        size=540*960*3;a0=x.stdout.read(size);b0=y.stdout.read(size)
        need(len(a0)==len(b0)==size,'actual preview decode missing')
        mae.append(float(np.abs(np.frombuffer(a0,dtype=np.uint8).astype(np.int16)-np.frombuffer(b0,dtype=np.uint8).astype(np.int16)).mean()))
    need(not x.stdout.read(1) and not y.stdout.read(1) and x.wait()==0 and y.wait()==0 and max(mae)<12 and abs(max(mae)-r['actual_preview_to_master_max_per_frame_RGB_MAE'])<1e-8,'actual preview RGB relationship mismatch')
    print('ACTUAL R5D SINGLE UNIFORM FULL102 DERIVED VIDEO VERIFIED',fresh,sha(master),sha(preview),full,flush=True)
if __name__=='__main__':main()

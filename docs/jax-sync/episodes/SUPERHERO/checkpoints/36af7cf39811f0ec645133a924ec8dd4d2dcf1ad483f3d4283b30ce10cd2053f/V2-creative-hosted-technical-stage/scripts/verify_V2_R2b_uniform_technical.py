"""Verify six generated-only actual V2 technical files. Live GitHub/independent review still mandatory; not formal source/cold QA."""
import argparse,hashlib,json,re,sys,subprocess,math
from pathlib import Path
from fractions import Fraction
from check_remote_native import probe,pixel_hashes,digest
from PIL import Image

def dump_sha(x,unicode=False):return hashlib.sha256((json.dumps(x,indent=2,ensure_ascii=not unicode)+"\n").encode()).hexdigest()

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def check(out,numeric,expected_run,expected_head,expected_auth):
    prefix='Agent2-SUPERHERO-SCENE001-GITHUB-V2-R2b-TECHNICAL-'
    names=[prefix+'lossless.mp4',prefix+'preview.mp4','actual-V2-fresh-native-proof.json','actual-V2-native-world-track.json','actual-V2-framehash-manifest.json','actual-V2-hosted-technical-candidate.json']
    assert set(p.name for p in out.iterdir())==set(names) and all(p.is_file() and not p.is_symlink() for p in out.iterdir())
    master,preview,build,world,manifest,receipt=[out/n for n in names]
    r=load(receipt);b=load(build);w=load(world);f=load(manifest);n=load(numeric);vp=b['actual_new_creative_native'];line=b['actual_new_technical_lineage']
    assert sha(numeric)==r['actual_numeric_sha256']=='4041d6c5cae62f9ae835338df552277b5d9e446d91d6f0a6a52fe4cb129d336e'
    assert r['status']=='ACTUAL_GITHUB_V2_R2B_UNIFORM_FULL138_TECHNICAL_SOURCE_AND_COLD_PENDING'
    assert r['actual_github']['GITHUB_RUN_ID']==str(expected_run) and r['actual_github']['GITHUB_SHA']==expected_head and r['actual_authorization_basis_sha256']==expected_auth
    assert line['actual_github_run_id']==str(expected_run) and line['actual_github_head_sha']==expected_head and line['actual_root_technical_authorization_basis_sha256']==expected_auth
    assert r['actual_formal_source_or_cold_pass'] is False and r['source_media_accessed'] is False and r['no_prior_or_cloud_or_matrix_pixels'] is True and r['same_native_binary_claim'] is False
    assert b['no_native_output'] is True and b['actual_source_or_cold_PASS'] is False and line['formal_source_or_cold_pass'] is False
    assert {q['file'] for q in r['files']}==set(names[:-1])
    for q in r['files']:
        p=out/q['file'];assert sha(p)==q['sha256'] and p.stat().st_size==q['bytes']
    new=r['actual_fresh_v2_native_sha256'];scaffold=r['actual_fresh_scaffold_native_sha256']
    assert re.fullmatch('[0-9a-f]{64}',new) and re.fullmatch('[0-9a-f]{64}',scaffold) and new!=scaffold and new not in line['prior_cloud_or_hosted_native_hashes'] and scaffold not in line['prior_cloud_or_hosted_native_hashes']
    assert new==vp['actual_fresh_V2_native_sha256']==w['actual_native_sha256']==f['actual_native_sha256'] and scaffold==vp['actual_fresh_R5d_scaffold_native_sha256']==line['actual_fresh_R5d_scaffold_native_sha256']
    assert vp['actual_hosted_new_technical_lineage_sha256']==dump_sha(line,unicode=True)
    assert vp['all16_original_rig_exact'] is True and vp['original_rig_fingerprints']==n['original_rig_fingerprints']
    assert vp['actual_all138_current_numeric_comparison_within_1e_5'] is True and vp['no_text_audio_music'] is True and vp['actual_complete_scene_visual_approval_pending'] is True
    assert vp['render_settings']=={'engine':'BLENDER_EEVEE_NEXT','dimensions':[360,640],'samples':4,'fps':30,'actual_global_shadows':True}
    assert [q['v2_ordinal'] for q in vp['actual_current_native_rows']]==[q['v2_ordinal'] for q in w['rows']]==[q['ordinal'] for q in f['rows']]==list(range(138))
    assert f['no_old_or_cloud_or_matrix_pixels'] is True and f['frame_count']==r['actual_full_scene_frame_count']==138 and f['v2_fps']=='30/1' and f['v2_time_base']=='1/15360'
    assert digest(w['rows'])==w['actual_full_world_rows_sha256']==r['actual_full_world_rows_sha256']
    collected={};gpu=None;misc=None;rig=None
    for batch in b['actual_same_native_batches']:
        z=batch['receipt'];assert batch['actual_receipt_sha256']==dump_sha(z) and z['actual_native_proof_sha256']==dump_sha(vp,unicode=True) and z['actual_hosted_new_technical_lineage_sha256']==dump_sha(line,unicode=True)
        assert z['native_sha256']==new and z['actual_fresh_R5d_scaffold_native_sha256']==scaffold
        assert z['all16_original_rig_fingerprints_equal'] is True and z['actual_no_source_or_cold_PASS'] is True and z['no_visible_diegetic_text'] is True
        assert z['actual_native_render_original_rig_fingerprint_sha256']==digest(vp['original_rig_fingerprints']) and z['actual_native_render_original_misc_fingerprint_sha256']==digest(z['actual_native_original_misc_packed_and_decoded'])
        if gpu is None:gpu=z['actual_render_gpu'];misc=z['actual_native_render_original_misc_fingerprint_sha256'];rig=z['actual_native_render_original_rig_fingerprint_sha256']
        assert gpu==z['actual_render_gpu'] and misc==z['actual_native_render_original_misc_fingerprint_sha256'] and rig==z['actual_native_render_original_rig_fingerprint_sha256']
        assert 1<=len(batch['ordinals'])<=12 and batch['ordinals']==z['actual_current_batch_ordinals']==[q['ordinal'] for q in z['rows']]
        for q in z['rows']:assert q['ordinal'] not in collected;collected[q['ordinal']]=(q,batch['actual_receipt_sha256'])
    assert sorted(collected)==list(range(138)) and len(b['actual_same_native_batches'])==r['actual_native_reopened_batches']
    assert gpu and gpu['driver_binary_sha256'] and gpu==r['actual_dependency_input_proof']['actual_native_gpu']
    for i,(wr,fr,ex) in enumerate(zip(w['rows'],f['rows'],n['actual_current_numeric_rows'])):
        q,bs=collected[i]
        assert wr['current_native_sha256']==fr['actual_native_sha256']==new and wr['v2_ordinal']==fr['ordinal']==ex['ordinal']==i and fr['pts']==i*512
        assert wr['actual_current_numeric_row_sha256']==digest(ex) and wr['actual_same_native_numeric_compare'] is True and wr['no_captions_audio_text'] is True
        assert wr['actual_raw_png_sha256']==fr['actual_raw_png_sha256']==q['actual_raw_sha256'] and fr['actual_world_row_sha256']==digest(wr) and fr['actual_world_json_sha256']==q['actual_world_sha256']==dump_sha(wr) and fr['actual_chunk_receipt_sha256']==bs
        assert not wr['actual_visible_actor_pair_intersections'] and not wr['actual_piano_state']['actual_actor_piano_mesh_collision_pairs']
        assert wr['actual_original_native_hero_misc']==ex['hero_misc'] and wr['actual_piano_visibility']==ex['piano_visible'] and wr['actual_cash_visibility']==ex['cash_visible']
        def near(a,b):
            if type(b) in (int,float):return type(a) in (int,float) and math.isfinite(a) and math.isfinite(b) and abs(a-b)<=1e-5
            if isinstance(b,list):return isinstance(a,list) and len(a)==len(b) and all(near(x,y) for x,y in zip(a,b))
            if isinstance(b,dict):return isinstance(a,dict) and set(a)==set(b) and all(near(a[k],v) for k,v in b.items())
            return type(a)==type(b) and a==b
        assert all(near(wr[k],ex[l]) for k,l in [('actual_camera_world','camera_world'),('actual_lens_mm','camera_lens'),('actual_cash_world_matrix','cash_world'),('actual_hero_root','hero_root'),('actual_hero_left_hand_world','hero_left_hand_world'),('actual_hero_sole_z','hero_sole_z'),('actual_real_piano_main_foot_z','piano_feet_z')])
        if i>=101:assert .00125<=wr['actual_exact_projected_native_held_surface_gap']['actual_min_vertical_surface_witness']['actual_min_gap']<=.00175
    for p in (master,preview):
        z=probe(p);assert z['silent'] and tuple(z['size'])==(360,640) and z['elapsed']==[Fraction(i,30) for i in range(138)]
    assert pixel_hashes(master)==[q['actual_raw_rgb24_sha256'] for q in f['rows']]
    import numpy as np
    def proc(p):return subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(p),'-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    x=proc(master);y=proc(preview);mae=[];sz=360*640*3
    for i in range(138):
        a=x.stdout.read(sz);b=y.stdout.read(sz);assert len(a)==len(b)==sz
        mae.append(float(np.abs(np.frombuffer(a,dtype=np.uint8).astype(np.int16)-np.frombuffer(b,dtype=np.uint8).astype(np.int16)).mean()))
    assert not x.stdout.read(1) and not y.stdout.read(1) and x.wait()==y.wait()==0 and max(mae)<12 and abs(max(mae)-r['actual_preview_max_per_frame_rgb_mae'])<1e-6
    return {'status':'TECHNICAL_CURRENT_V2_MEDIA_AND_NUMERIC_ONLY_NOT_SOURCE_OR_COLD_PASS','rendered_frames':138,'native_sha256':new,'actual_verified_master_sha256':sha(master),'actual_verified_preview_sha256':sha(preview),'actual_full_world_rows_sha256':r['actual_full_world_rows_sha256']}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--artifact',type=Path,required=True);ap.add_argument('--numeric',type=Path,required=True);ap.add_argument('--run',required=True);ap.add_argument('--head',required=True);ap.add_argument('--auth',required=True)
    a=ap.parse_args()
    try:print(json.dumps(check(a.artifact,a.numeric,a.run,a.head,a.auth),indent=2))
    except Exception as e:print('BLOCKED:',type(e).__name__,str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())

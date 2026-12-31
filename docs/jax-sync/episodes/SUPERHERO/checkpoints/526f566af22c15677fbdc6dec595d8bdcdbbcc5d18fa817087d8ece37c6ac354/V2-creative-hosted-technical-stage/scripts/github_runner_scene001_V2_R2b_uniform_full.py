"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Creative V2 R2b technical uniform full138 on a fresh verified R5d scaffold; no source/cold/final approval.

Run on the authorized public GitHub Actions repository, not as a formal scene QA
receipt. No original reference footage, restricted rig binary, source frames, or
private production approvals are included in the artifact. Temporary copies of
upstream-provided rig/face assets and native scenes stay inside the runner.
"""
from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from datetime import datetime, timezone
import importlib.metadata, platform, math
from scene_matrix_recipe import SCHEMA, PIN_FIELDS, RUNTIME_FIELDS, expected_world, plan, digest, sha as shared_sha, pts_at, R5D_PROFILE, R5D_OFFICIAL, R5D_ANCHOR_SHA, r5d_downloaded_native
from check_remote_native import probe, pixel_hashes

BASE='80a4d152e7f34c38513b5b0d8279552b41dc468f'
SOURCE='1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133'
RAW_CASH='e18717706f657f93f28d0be374c333168e04ae4c4e8bd5e68b944e2196d4874f'
COMPAT_CASH='63e4c7882d4a280424d7b8bdea7853579de428837e7eafed28c7bbd6bcd4c277'
URL='https://tevy.dev/models/banknote-stack/v1/lod0.glb'
STAGES=('rebuild_native_cast','build_scene001_native','stabilize_scene001_camera','refine_scene001_after_actual_anchors','finalize_scene001_preview_camera','repair_scene001_R5_actual','refine_scene001_R5b','repair_scene001_R5c_source_head_yaw')
MATRIX_HELPERS=('repair_scene001_R5d_remote_cash_readability','render_scene001_R5d_remote_current_exact')
REQUIRED=(*STAGES,'rebuild_cast_atlas','convert_cash_donor',*MATRIX_HELPERS)

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p): return json.loads(Path(p).read_text())
def save(p,x): Path(p).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def run(*args,cwd=None):
    print('RUN',*map(str,args),flush=True)
    subprocess.run([str(v) for v in args],cwd=cwd,check=True)

def unpack(z,dest):
    with zipfile.ZipFile(z) as f:
        for member in f.infolist():
            if not (dest/member.filename).resolve().is_relative_to(dest.resolve()):
                raise ValueError('Upstream ZIP unsafe path')
        f.extractall(dest)

def replace_once(text,old,new):
    assert text.count(old)==1, 'Original build script changed: '+old[:100]
    return text.replace(old,new,1)

def approved_anchor_subset(w,expected):
    actual={'ordinal':w['ordinal'],'source_pts':w['pts'],'camera_world_matrix':w['camera_matrix'],
            'camera_lens_mm':w['camera_lens'],'actor_samples':{role:{'root_world_matrix':v['root_world_matrix'],
            'misc':v['misc'],'left_distal':v['left_hand']['distal_endpoint_world_xyz'],
            'right_distal':v['right_hand']['distal_endpoint_world_xyz'],'left_sole':v['left_foot']['evaluated_sole_xyz'],
            'right_sole':v['right_foot']['evaluated_sole_xyz'],'rig_equivalent':v['rig_equivalent']} for role,v in w['actor_samples'].items()},
            'piano_root_world_xyz':w['piano']['root_world_xyz'],'piano_physical_clearance_hero_y':w['piano']['physical_clearance_hero_y'],
            'cash_world_matrix':w['cash']['world_matrix'],'cash_visible':w['cash']['visible'],
            'cash_mesh_vertices':w['cash']['source_mesh_vertices'],'global_shadows':w['global_shadows']}
    if 'cash_actual_triangular_underside_support' in expected:
        support=w['cash']['actual_triangular_underside_support']
        actual['cash_actual_triangular_underside_support']={k:support[k] for k in expected['cash_actual_triangular_underside_support']}
    return actual

def numeric_equal(a,b,tol):
    if b is None or isinstance(b,(bool,str)):return type(a)==type(b) and a==b
    if type(b) in (int,float):
        return type(a) in (int,float) and math.isfinite(a) and math.isfinite(b) and (a==b if type(b) is int else abs(a-b)<=tol)
    if isinstance(b,list):return isinstance(a,list) and len(a)==len(b) and all(numeric_equal(x,y,tol) for x,y in zip(a,b))
    if isinstance(b,dict):return isinstance(a,dict) and set(a)==set(b) and all(numeric_equal(a[k],v,tol) for k,v in b.items())
    return False

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--docs',required=True,type=Path,help='Pinned public SUPERHERO docs directory including manifest.json')
    ap.add_argument('--output',required=True,type=Path,help='Fresh full-scene-derived-video-only artifact folder')
    ap.add_argument('--blender',default='blender')
    ap.add_argument('--authorization-basis-sha256',required=True)
    ap.add_argument('--workflow-file',type=Path,required=True)
    ap.add_argument('--workflow-sha256',required=True)
    ap.add_argument('--runtime-recipe',type=Path,required=True)
    ap.add_argument('--runtime-recipe-sha256',required=True)
    ap.add_argument('--uniform-policy',type=Path,required=True)
    ap.add_argument('--uniform-policy-sha256',required=True)
    ap.add_argument('--blender-archive',type=Path,required=True)
    ap.add_argument('--official-blender-archive-sha256',required=True)
    ap.add_argument('--v2-docs',required=True,type=Path)
    ap.add_argument('--v2-manifest-sha256',required=True)
    ap.add_argument('--v2-policy',required=True,type=Path)
    ap.add_argument('--v2-policy-sha256',required=True)
    a=ap.parse_args();docs=a.docs.resolve();out=a.output.resolve();v2docs=a.v2_docs.resolve()
    v2policy=load(a.v2_policy)
    assert sha(a.v2_policy)==a.v2_policy_sha256
    v2m=v2docs/'V2-R2b-native-helpers-public-safe-stage-manifest.json'
    assert sha(v2m)==v2policy['producer_helpers_manifest_sha256']
    vinv=load(v2m)['files']
    for name,meta in vinv.items():
        pp=(v2docs/name).resolve()
        assert pp.is_relative_to(v2docs) and pp.is_file() and sha(pp)==meta['sha256'] and pp.stat().st_size==meta['bytes'],name
    v2manifest=v2docs/'manifest.json'
    assert sha(v2manifest)==a.v2_manifest_sha256
    for name,meta in load(v2manifest)['files'].items():
        pp=(v2docs/name).resolve()
        assert pp.is_relative_to(v2docs) and pp.is_file() and sha(pp)==meta['sha256'] and pp.stat().st_size==meta['bytes'],name
    numeric=v2docs/'V2-R2b-actual-approved-direction-numeric.json'
    assert sha(numeric)==v2policy['numeric_sha256']=='4041d6c5cae62f9ae835338df552277b5d9e446d91d6f0a6a52fe4cb129d336e'
    v2expected=load(numeric)
    assert v2expected['dimensions']==[360,640] and v2expected['fps']==30 and v2expected['ordinal_range']==[0,137] and v2expected['audio_text_captions'] is False
    assert (v2policy['standard_runner_count'],v2policy['first'],v2policy['last'],v2policy['fps'],v2policy['dimensions'],v2policy['samples'])==(1,0,137,30,[360,640],4)
    assert v2policy['approved_v1_scaffold_manifest_sha256']==sha(docs/'manifest.json')=='af24cc66a05936734a295c2a3c60153d8fb1b45bbab42721cf498646801aee9a'
    assert v2policy['approved_v1_scaffold_adapter_sha256']=='e9a717f6d03675a3252d493edeb294bc21199b8ed510fef86dd4628a379b8933'
    assert sha(docs/'scripts/github_runner_scene001_R5d_uniform_full.py')==v2policy['approved_v1_scaffold_adapter_sha256']
    assert v2policy['one_fresh_native_only'] is True and v2policy['no_source_or_cold_PASS'] is True and v2policy['no_old_or_cloud_or_matrix_pixels'] is True
    # Actual explicit GitHub technical probe context; never fabricate production review or receipt.
    assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='decadentnz03-svg/ro'
    github={k:os.environ.get(k,'') for k in ('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_WORKFLOW')}
    assert github['GITHUB_RUN_ID'].isdigit() and re.fullmatch('[0-9a-f]{40}',github['GITHUB_SHA'])
    assert not out.exists(), 'Use fresh artifact output directory'
    policy=load(a.uniform_policy)
    for path,expected_hash in ((a.workflow_file,a.workflow_sha256),(a.runtime_recipe,a.runtime_recipe_sha256),(a.uniform_policy,a.uniform_policy_sha256),(a.blender_archive,a.official_blender_archive_sha256)):
        assert re.fullmatch('[0-9a-f]{64}',expected_hash) and sha(path)==expected_hash, path.name
    assert re.fullmatch('[0-9a-f]{64}',a.authorization_basis_sha256)
    assert a.official_blender_archive_sha256==policy['official_blender_archive_sha256']
    assert policy['source_sha256']==SOURCE and policy['original_upstream_commit']==BASE
    assert policy['cash_raw_sha256']==RAW_CASH and policy['cash_compatible_sha256']==COMPAT_CASH
    assert (policy['first'],policy['last'],policy['width'],policy['height'],policy['fps'],policy['source_time_base'],policy['source_first_pts'])==(0,101,540,960,'30','1/15360',0)
    assert policy['standard_runner_count']==1 and policy['one_fresh_native_only'] is True and policy['no_old_or_matrix_shard_pixels'] is True and policy['common_anchors']==[77,90,93]
    assert policy['prior_failed_matrix_run_id']==52875389891 and policy['prior_actual_diag_run_id']==52879417544
    assert policy['current_official_cloud_release_receipt_sha256']==R5D_OFFICIAL['official_cloud_release_receipt_sha256'] and policy['approved_cloud_scene_basis_sha256']==R5D_OFFICIAL['approved_cloud_scene_basis_sha256']
    inv=load(docs/'manifest.json')['files']
    # Verify *all* listed public ordinary bytes so adapter never quietly mixes checkpoints.
    for name,meta in inv.items():
        p=(docs/name).resolve();assert p.is_relative_to(docs) and p.is_file() and sha(p)==meta['sha256'],name
    expected=load(docs/'native-build-R5b-proof.json');assert expected['source_sha256']==SOURCE
    baseline=load(docs/'runner-probe-cloud-f77-fingerprints.json');assert baseline['ordinal']==77 and baseline['native_scene_sha256']==expected['native_scene_sha256']
    cast_expected=load(docs/'recovery-native-build-proof.json')
    assert len(cast_expected['roles'])==16
    version=subprocess.check_output([a.blender,'--version'],text=True).strip()
    assert version.splitlines()[0]=='Blender 4.3.2',version
    out.mkdir(parents=True)
    # Everything native/restricted remains in this temporary path; only explicitly selected derived videos and numeric JSON leave it.
    with tempfile.TemporaryDirectory(prefix='jax-superhero-V2-R2b-uniform-',dir=os.environ.get('RUNNER_TEMP')) as td:
        E=Path(td); R=E/'repo'; P=E/'preflight'; N=E/'scene001'; S=E/'recovery'; D=E/'source-spec'
        for p in (R,P,N,S,D,P/'face-input',P/'props',N/'asset-tools'):p.mkdir(parents=True,exist_ok=True)
        approved_file=docs/'matrix-approved-cloud-numeric-anchors.json'
        approved=load(approved_file)
        assert approved['source_sha256']==SOURCE and approved['approved_cloud_native_sha256']=='cd942f1e81a94bad3b719e9eb65bc9737321e29ac60a64273d352b7aa3b5c2dc'
        assert approved['same_provider_matrix_cross_job_world_and_decoded_rgb_must_be_bit_exact'] is True
        assert approved['actual_cc0_donor_compatible_sha256']==COMPAT_CASH
        assert approved['numeric_position_tolerance_for_fresh_approved_source_fit']==.005
        assert [x['ordinal'] for x in approved['anchors']]==policy['common_anchors']
        assert approved['approved_cloud_scene_basis_sha256']==R5D_OFFICIAL['approved_cloud_scene_basis_sha256']
        assert sha(approved_file)==R5D_OFFICIAL['approved_cloud_numeric_anchor_manifest_sha256']
        assert {str(x['ordinal']):digest(x) for x in approved['anchors']}==R5D_ANCHOR_SHA
        shutil.copy2(approved_file,E/approved_file.name)
        assert sha(E/approved_file.name)==sha(approved_file)
        run('git','init',R)
        run('git','-C',R,'remote','add','origin','https://github.com/18032010thanh-stack/jaxstory.git')
        run('git','-C',R,'fetch','--depth=1','--filter=blob:none','origin',BASE)
        run('git','-C',R,'sparse-checkout','init','--cone')
        run('git','-C',R,'sparse-checkout','set','assets/cast','scripts','lab/v2','handoff/face')
        run('git','-C',R,'checkout','--detach','FETCH_HEAD')
        assert subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD'],text=True).strip()==BASE
        assert sha(R/'assets/cast/jax/avatar.json')==cast_expected['native_source_body_mesh_sha256']
        assert sha(R/'lab/v2/face.py')==cast_expected['binder_sha256']
        actual_upstream_input={}
        for allowed_path in ('assets/cast','scripts','lab/v2','handoff/face'):
            for inp in sorted((R/allowed_path).rglob('*')):
                if inp.is_file():
                    assert not inp.is_symlink()
                    actual_upstream_input[str(inp.relative_to(R))]=sha(inp)
        for n in ('RbxFacePanelRig_v0.1_MrXen0.zip','exporter-773bc81.zip'):
            unpack(R/'handoff/face'/n,P/'face-input')
        # Public numeric diagnostics are sufficient for all camera fit stages; original RGB source is never downloaded.
        srcmeta=docs/'SCENE001-recovery-source-landmark-diagnostics.json';shutil.copy2(srcmeta,D/srcmeta.name)
        scope={'type':'GITHUB_ACTIONS_TECHNICAL_FULL_SCENE_CANDIDATE','formal_qa_pass':False,'formal_production_start':False,'no_private_reference_input':True,'upstream_commit':BASE,'source_identity_sha256':SOURCE,'docs_manifest_sha256':sha(docs/'manifest.json'),'source_landmark_sha256':sha(srcmeta),'actual_github':github,'created_utc':datetime.now(timezone.utc).isoformat(),'scope_ordinal':77,'scope_range':[0,101],'uniform_native_candidate':True,'current_outer_technical_scope':'V2_R2B_FRESH_R5D_SCAFFOLD_PRECURSOR_ONLY_NO_V1_REAPPROVAL','root_authorization_basis_sha256':a.authorization_basis_sha256}
        save(E/'runner-technical-lineage.json',scope)
        patches={}
        for name in REQUIRED:
            inp=docs/'scripts'/f'{name}.py';t=inp.read_text();patch=[]
            if name=='build_scene001_native':
                t=replace_once(t,"L=json.loads((E/'SUPERHERO-recovery-scene-ledger.json').read_text());A=L['scenes'][0]['v1_attempts'][0];assert A['attempt_started_utc'] and A['receipt'] and all(A['authorization'][k]['decision']=='PASS' for k in ('qa5_review','review'))","probe=E/'runner-technical-lineage.json';lineage=json.loads(probe.read_text());assert lineage['type']=='GITHUB_ACTIONS_TECHNICAL_FULL_SCENE_CANDIDATE' and lineage['formal_qa_pass'] is False and lineage['scope_ordinal']==77;L={'source':{'video':{'sha256':lineage['source_identity_sha256']}}};A={'receipt':{'path':probe.name,'sha256':hashlib.sha256(probe.read_bytes()).hexdigest(),'kind':'technical_probe_not_production_receipt'}}")
                t=replace_once(t,"assert sha(native)=='65de5208763d657681bf58434fc4fc7f821138e579535da778b9f4604319f781'","assert sha(native)==json.loads((P/'recovery-native-build-proof.json').read_text())['native_blend_sha256']")
                patch=['Separate true runner lineage instead of private approval/receipt','Verify fresh native cast SHA against actual fresh build proof; compare original rig fingerprint separately']
            if name in ('stabilize_scene001_camera','refine_scene001_after_actual_anchors'):
                t=replace_once(t,"L=json.loads((E/'SUPERHERO-recovery-scene-ledger.json').read_text());assert L['scenes'][0]['v1_attempts'][0]['attempt_started_utc']","lineage=json.loads((E/'runner-technical-lineage.json').read_text());assert lineage['type']=='GITHUB_ACTIONS_TECHNICAL_FULL_SCENE_CANDIDATE' and lineage['formal_production_start'] is False")
                patch=['Link actual runner technical scope; no fabricated formal production start']
            dst=S/inp.name;dst.write_text(t);patches[name]={'public_script_sha256':sha(inp),'runner_copy_sha256':sha(dst),'explicit_adaptation':patch}
        # Real CC0 donor from its verified authorized direct source. Pin decoder exact packages and verify converted bytes.
        cash=P/'props/banknote-stack-v1-lod0.glb';run('curl','-fL','--retry','2','--max-time','120',URL,'-o',cash);assert sha(cash)==RAW_CASH
        tool=N/'asset-tools';save(tool/'package.json',{'name':'asset-tools','private':True,'dependencies':{'basis_universal':'1.16.4-1','meshoptimizer':'1.3.0'}})
        run('npm','--prefix',tool,'install','--ignore-scripts','--no-audit','--no-fund')
        lock=load(tool/'package-lock.json');assert lock['packages']['node_modules/basis_universal']['version']=='1.16.4-1' and lock['packages']['node_modules/meshoptimizer']['version']=='1.3.0'
        # npm may preserve the prebuilt package binary without execute bits on GitHub Linux.
        basis=tool/'node_modules/basis_universal/bin/basisu';assert sha(basis)=='d93861f7ff4dd64ef80fb1d826c24740ec6f4a39b8bf21e4f295e25672bb5117', 'Exact pinned decoder executable bytes differ'
        basis.chmod(basis.stat().st_mode|0o111)
        run(sys.executable,S/'convert_cash_donor.py',cwd=E)
        assert sha(P/'props/banknote-stack-v1-blender-compatible.glb')==COMPAT_CASH, 'Converted donor differs: do not proceed as equivalent'
        run(sys.executable,S/'rebuild_cast_atlas.py',cwd=E)
        def blender(name,*extra):run(a.blender,'-t','2','-b','--disable-autoexec','--python-exit-code','89','--python',S/(name+'.py'),*extra,cwd=E)
        blender(STAGES[0]);cast=load(P/'recovery-native-build-proof.json')
        assert sha(P/'SUPERHERO-recovery-preflight-cast.blend')==cast['native_blend_sha256']
        for role,old in cast_expected['roles'].items():
            new=cast['roles'][role];assert new['rig_equivalent'] and old['body_parts']==new['body_parts'] and old['texture_id']==new['texture_id'],role
        assert cast['binder_sha256']==cast_expected['binder_sha256'] and cast['original_misc_uv_slopes']==cast_expected['original_misc_uv_slopes']
        for stage in STAGES[1:]:blender(stage)
        nproof=load(N/'native-build-R5c-proof.json')
        nblend=N/'SCENE001-recovery-V1-native-R5c.blend';assert sha(nblend)==nproof['native_scene_sha256']
        assert nproof['cash_donor_sha256']==RAW_CASH and nproof['cash_isolated_native_component_vertices']==expected['cash_isolated_native_component_vertices']
        assert nproof['global_shadows'] is True
        action=nproof['source_head_yaw_R5c'];assert action['actual_changed_ordinals']==list(range(59,64)) and action['only_euler_z_channel'] and action['all_other_objects_transforms_and_visibility_unchanged_all102'] and action['all_other_frames_all_objects_unchanged']

        # Current correction and world contracts are supplied by the R5d producer.
        # Only actual freshly reconstructed native state is acceptable, never cloud bytes.
        blender(MATRIX_HELPERS[0])
        dproof=load(N/'native-build-R5d-proof.json')
        correction=load(N/'actual-R5d-cash-only-native-save-proof.json')
        dnative=N/'SCENE001-recovery-V1-native-R5d.blend'
        fresh=sha(dnative)
        assert dproof['native_scene_sha256']==fresh and fresh not in policy['prior_cloud_native_sha256']+policy['prior_hosted_native_sha256']
        assert correction['current_native_sha256']==fresh and correction['prior_native_sha256']==sha(nblend)
        # Exact actual producer proof + independently reviewed approved numeric witnesses; no cloud binary substitution.
        expected_cash=load(docs/'cloud-R5d-cash-local-native-save-status.json')
        assert expected_cash['current_native_sha256']==approved['approved_cloud_native_sha256'] in policy['prior_cloud_native_sha256']
        assert correction['source_sha256']==SOURCE and correction['actual_all_non_cash_and_f0_84_state_unchanged'] is True and correction['all_source_causal_visibility_same'] is True and correction['original_native_hero_rig_untouched'] is True
        assert correction['actual_changed_visible_asset_scope']==list(range(85,102)) and correction['actual_changed_cash_pose_ordinals']==list(range(88,102))
        assert correction['actual_static_non_cash_lock_before']==correction['actual_static_non_cash_lock_after']
        assert correction['cash_geometry_and_uv_actual_sha256']==approved['approved_cloud_cash_geometry_and_UV_sha256']==expected_cash['cash_mesh_UV_sha256']
        cash_tex=correction['cash_texture'];assert cash_tex['paper_only_texel_count']==approved['actual_cash_paper_texels_recolored']==expected_cash['actual_paper_texels_recolored']
        assert cash_tex['preserved_nonpaper_texels_count']==approved['actual_cash_other_texels_preserved']==expected_cash['actual_other_texels_preserved']
        assert cash_tex['current_packed_sha256']==approved['actual_cash_print_variant_packed_sha256'] and cash_tex['original_cc0_compatible_glb_sha256']==COMPAT_CASH
        assert [x['ordinal'] for x in correction['actual_support_rays']]==list(range(93,102)) and all(.0005<=x['actual_min_surface_gap']<.004 and x['actual_close_underside_support_samples']>=3 for x in correction['actual_support_rays'])
        assert correction['source_actual_landing_ordinal']==93
        # The validated fresh R5d binary is only an intermediate scaffold. The
        # following creative native is a new technical identity, not V1 approval.
        v2scripts=('build_scene001_V2_R2b_hosted_current','render_scene001_V2_R2b_hosted_current','exact_projected_native_surface_gap')
        for name in v2scripts:
            inp=v2docs/'scripts'/f'{name}.py';dst=S/inp.name;shutil.copy2(inp,dst)
            assert sha(inp)==sha(dst)==v2policy['helper_sha256'][name],name
        shutil.copy2(numeric,E/numeric.name)
        prior=list(dict.fromkeys(policy['prior_cloud_native_sha256']+policy['prior_hosted_native_sha256']+
                                 [approved['approved_cloud_native_sha256'],v2expected['prior_actual_cloud_direction_native_sha256']]+v2policy['prior_approved_hosted_native_sha256']))
        assert fresh not in prior
        lineage={'status':'AUTHORIZED_HOSTED_V2_TECHNICAL_CANDIDATE_ONLY','formal_source_or_cold_pass':False,
                 'actual_numeric_expectation_sha256':sha(numeric),'actual_github_run_id':github['GITHUB_RUN_ID'],'actual_github_head_sha':github['GITHUB_SHA'],
                 'actual_root_technical_authorization_basis_sha256':a.authorization_basis_sha256,'actual_fresh_R5d_scaffold_native_sha256':fresh,
                 'actual_fresh_R5d_cash_proof_sha256':sha(N/'actual-R5d-cash-only-native-save-proof.json'),'prior_cloud_or_hosted_native_hashes':prior}
        lin=E/'runner-v2-technical-lineage.json';save(lin,lineage)
        blender(v2scripts[0])
        VD=E/'v2-scene001';VP=VD/'actual-native-build-V2-R2b-hosted-proof.json';vr=load(VP)
        vn=VD/'SCENE001-V2-R2b-hosted-native.blend';vsha=sha(vn)
        assert vsha not in prior+[fresh] and vr['actual_fresh_V2_native_sha256']==vsha
        assert vr['actual_fresh_R5d_scaffold_native_sha256']==fresh and vr['actual_numeric_expectation_sha256']==sha(numeric) and vr['actual_hosted_new_technical_lineage_sha256']==sha(lin)
        assert vr['all16_original_rig_exact'] is True and vr['original_rig_fingerprints']==v2expected['original_rig_fingerprints']
        assert vr['actual_all138_current_numeric_comparison_within_1e_5'] is True and vr['no_text_audio_music'] is True
        assert vr['actual_complete_scene_visual_approval_pending'] is True
        assert vr['render_settings']=={'engine':'BLENDER_EEVEE_NEXT','dimensions':[360,640],'samples':4,'fps':30,'actual_global_shadows':True}
        assert vr['required_original_native_misc']==v2expected['required_original_native_misc']
        assert [q['v2_ordinal'] for q in vr['actual_current_native_rows']]==list(range(138))
        exp={r['ordinal']:r for r in v2expected['actual_current_numeric_rows']}
        assert list(exp)==list(range(138))
        print('ACTUAL HOSTED V2 FRESH UNIQUE NATIVE ALL138 BUILD VERIFIED',vsha,sha(VP),flush=True)
        W=VD/'renders';batch_proofs=[];world=[];frame_rows=[];gpu=None;misc=None;rig=None
        from PIL import Image
        def near(x,y,tol=1e-5):
            if type(y) in (int,float):return type(x) in (int,float) and math.isfinite(x) and math.isfinite(y) and abs(x-y)<=tol
            if isinstance(y,list):return isinstance(x,list) and len(x)==len(y) and all(near(v,w,tol) for v,w in zip(x,y))
            if isinstance(y,dict):return isinstance(x,dict) and set(x)==set(y) and all(near(x[k],v,tol) for k,v in y.items())
            return type(x)==type(y) and x==y
        for j in range(0,138,12):
            ch=list(range(j,min(j+12,138)))
            blender(v2scripts[1],'--',','.join(map(str,ch)))
            bp=W/f'actual-clean-batch-{ch[0]}-{ch[-1]}.json';b=load(bp)
            assert b['native_sha256']==vsha and b['actual_native_proof_sha256']==sha(VP) and b['actual_fresh_R5d_scaffold_native_sha256']==fresh
            assert b['actual_numeric_expectation_sha256']==sha(numeric) and b['actual_hosted_new_technical_lineage_sha256']==sha(lin)
            assert b['actual_no_source_or_cold_PASS'] is True and b['all16_original_rig_fingerprints_equal'] is True and b['no_visible_diegetic_text'] is True
            assert b['actual_render_settings']==vr['render_settings'] and b['actual_current_batch_ordinals']==ch and [q['ordinal'] for q in b['rows']]==ch
            assert b['actual_native_render_original_rig_fingerprint_sha256']==digest(vr['original_rig_fingerprints'])
            assert b['actual_native_render_original_misc_fingerprint_sha256']==digest(b['actual_native_original_misc_packed_and_decoded'])
            assert set(vr['required_original_native_misc'])<=set(b['actual_native_original_misc_packed_and_decoded'])
            if j==0:gpu=b['actual_render_gpu'];misc=b['actual_native_render_original_misc_fingerprint_sha256'];rig=b['actual_native_render_original_rig_fingerprint_sha256']
            assert gpu==b['actual_render_gpu'] and misc==b['actual_native_render_original_misc_fingerprint_sha256'] and rig==b['actual_native_render_original_rig_fingerprint_sha256']
            for r in b['rows']:
                f=r['ordinal'];raw=W/f'raw-f{f:04d}.png';wp=W/f'world-f{f:04d}.json';w=load(wp);ex=exp[f]
                assert sha(raw)==r['actual_raw_sha256']==w['actual_raw_png_sha256'] and sha(wp)==r['actual_world_sha256']
                assert w['v2_ordinal']==f and abs(w['elapsed']-f/30)<1e-9 and w['current_native_sha256']==vsha
                assert w['actual_current_numeric_row_sha256']==digest(ex) and w['actual_same_native_numeric_compare'] is True and w['no_captions_audio_text'] is True
                assert w['actual_original_native_hero_misc']==ex['hero_misc'] and near(w['actual_camera_world'],ex['camera_world']) and near(w['actual_lens_mm'],ex['camera_lens'])
                assert near(w['actual_cash_world_matrix'],ex['cash_world']) and near(w['actual_hero_root'],ex['hero_root']) and near(w['actual_hero_left_hand_world'],ex['hero_left_hand_world'])
                assert w['actual_cash_visibility']==ex['cash_visible'] and w['actual_piano_visibility']==ex['piano_visible'] and near(w['actual_hero_sole_z'],ex['hero_sole_z']) and near(w['actual_real_piano_main_foot_z'],ex['piano_feet_z'])
                assert not w['actual_visible_actor_pair_intersections'] and not w['actual_piano_state']['actual_actor_piano_mesh_collision_pairs']
                if f>=101:assert .00125<=w['actual_exact_projected_native_held_surface_gap']['actual_min_vertical_surface_witness']['actual_min_gap']<=.00175
                with Image.open(raw) as pic:
                    assert pic.size==(360,640);rgb=hashlib.sha256(pic.convert('RGB').tobytes()).hexdigest()
                world.append(w);frame_rows.append({'ordinal':f,'pts':f*512,'actual_native_sha256':vsha,'actual_raw_png_sha256':sha(raw),'actual_raw_rgb24_sha256':rgb,'actual_world_json_sha256':sha(wp),'actual_world_row_sha256':digest(w),'actual_chunk_receipt_sha256':sha(bp)})
            batch_proofs.append({'ordinals':ch,'actual_receipt_sha256':sha(bp),'receipt':b})
            assert sha(vn)==vsha and sha(dnative)==fresh
            print('ACTUAL HOSTED V2 SAME FRESH NATIVE CHUNK',ch[0],ch[-1],vsha,sha(bp),flush=True)
        assert [x['ordinal'] for x in frame_rows]==list(range(138))
        assert sorted(p.name for p in W.glob('raw-f*.png'))==[f'raw-f{f:04d}.png' for f in range(138)]
        assert all(gpu[k] for k in ('renderer','vendor','version','backend','driver_binary_sha256'))
        assert gpu['driver_binary_sha256'] and all(re.fullmatch('[0-9a-f]{64}',s) for s in gpu['driver_binary_sha256'].values())
        from fractions import Fraction
        master=out/'Agent2-SUPERHERO-SCENE001-GITHUB-V2-R2b-TECHNICAL-lossless.mp4'
        preview=out/'Agent2-SUPERHERO-SCENE001-GITHUB-V2-R2b-TECHNICAL-preview.mp4'
        enc=('ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n','-framerate','30','-start_number','0','-i',W/'raw-f%04d.png','-frames:v','138','-an')
        run(*enc,'-c:v','libx264rgb','-threads','2','-preset','ultrafast','-crf','0','-pix_fmt','rgb24','-video_track_timescale','15360',master)
        run(*enc,'-c:v','libx264','-threads','2','-preset','medium','-crf','18','-pix_fmt','yuv420p','-video_track_timescale','15360','-movflags','+faststart',preview)
        for p in(master,preview):
            z=probe(p);assert z['silent'] and tuple(z['size'])==(360,640) and z['elapsed']==[Fraction(f,30) for f in range(138)]
        assert pixel_hashes(master)==[r['actual_raw_rgb24_sha256'] for r in frame_rows]
        import numpy as np
        def proc(p):return subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(p),'-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
        x=proc(master);y=proc(preview);mae=[];sz=360*640*3
        for f in range(138):
            aa=x.stdout.read(sz);bb=y.stdout.read(sz);assert len(aa)==len(bb)==sz
            mae.append(float(np.abs(np.frombuffer(aa,dtype=np.uint8).astype(np.int16)-np.frombuffer(bb,dtype=np.uint8).astype(np.int16)).mean()))
        assert not x.stdout.read(1) and not y.stdout.read(1) and x.wait()==y.wait()==0 and max(mae)<12
        build=out/'actual-V2-fresh-native-proof.json';save(build,{'actual_new_creative_native':vr,'actual_new_technical_lineage':lineage,'actual_same_native_batches':batch_proofs,
          'actual_source_or_cold_PASS':False,'no_native_output':True,'actual_cash_scaffold_proof_sha256':sha(N/'actual-R5d-cash-only-native-save-proof.json')})
        wm=out/'actual-V2-native-world-track.json';save(wm,{'actual_native_sha256':vsha,'actual_v2_clock':'30/1','rows':world,'actual_full_world_rows_sha256':digest(world)})
        fm=out/'actual-V2-framehash-manifest.json';save(fm,{'actual_native_sha256':vsha,'v2_time_base':'1/15360','v2_fps':'30/1','frame_count':138,'decoded_master_rgb_exact_all':True,'no_old_or_cloud_or_matrix_pixels':True,'rows':frame_rows})
        def ref(p):return {'file':p.name,'sha256':sha(p),'bytes':p.stat().st_size}
        receipt=out/'actual-V2-hosted-technical-candidate.json'
        dep={'public_upstream_commit':BASE,'actual_upstream_input_hashes':actual_upstream_input,'raw_cash_sha256':sha(cash),'converted_cash_sha256':sha(P/'props/banknote-stack-v1-blender-compatible.glb'),'actual_scaffold_recipe_manifest_sha256':sha(docs/'manifest.json'),'actual_stage_script_adaptations':patches,'actual_native_gpu':gpu,'runtime_recipe':sha(a.runtime_recipe),'actual_host_image':{k:os.environ.get(k) for k in ('ImageOS','ImageVersion')},'ffmpeg_sha256':sha(shutil.which('ffmpeg')),'ffprobe_sha256':sha(shutil.which('ffprobe')),'blender_archive_sha256':sha(a.blender_archive),'blender_version':version,'blender_executable_sha256':sha(a.blender),'python':platform.python_version(),'numpy':importlib.metadata.version('numpy'),'pillow':importlib.metadata.version('Pillow'),'npm_package_integrity':{k:v.get('integrity') for k,v in lock['packages'].items() if k}}
        assert all(dep['actual_host_image'].values())
        save(receipt,{'status':'ACTUAL_GITHUB_V2_R2B_UNIFORM_FULL138_TECHNICAL_SOURCE_AND_COLD_PENDING','actual_github':github,'actual_authorization_basis_sha256':a.authorization_basis_sha256,'actual_workflow_sha256':sha(a.workflow_file),'actual_adapter_sha256':sha(Path(__file__)),'actual_v2_manifest_sha256':sha(v2manifest),'actual_v2_policy_sha256':sha(a.v2_policy),'actual_numeric_sha256':sha(numeric),'actual_fresh_scaffold_native_sha256':fresh,'actual_fresh_v2_native_sha256':vsha,'same_native_binary_claim':False,'no_prior_or_cloud_or_matrix_pixels':True,'source_media_accessed':False,'actual_formal_source_or_cold_pass':False,'actual_native_reopened_batches':len(batch_proofs),'actual_full_scene_frame_count':138,'actual_dependency_input_proof':dep,'actual_full_world_rows_sha256':digest(world),'actual_preview_max_per_frame_rgb_mae':max(mae),'files':[ref(p) for p in (master,preview,build,wm,fm)]})
        assert set(x.name for x in out.iterdir())=={x.name for x in (master,preview,build,wm,fm,receipt)} and all(p.is_file() and not p.is_symlink() for p in out.iterdir())
        print('ACTUAL HOSTED V2 UNIFORM FULL138 DERIVED TECHNICAL CANDIDATE SOURCE AND COLD PENDING',vsha,sha(master),sha(preview),sha(receipt),flush=True)
if __name__=='__main__':main()

"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Diagnostic-only fresh public R5d rebuild, no render, no video, no stitching.

Run on the authorized public GitHub Actions repository, not as a formal scene QA
receipt. No original reference footage, restricted rig binary, source frames, or
private production approvals are included in the artifact. Temporary copies of
upstream-provided rig/face assets and native scenes stay inside the runner.
"""
from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from datetime import datetime, timezone
import importlib.metadata, platform, math
from scene_matrix_recipe import digest, R5D_OFFICIAL, R5D_ANCHOR_SHA, r5d_numeric_from_world, close_numeric


BASE='80a4d152e7f34c38513b5b0d8279552b41dc468f'
SOURCE='1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133'
RAW_CASH='e18717706f657f93f28d0be374c333168e04ae4c4e8bd5e68b944e2196d4874f'
COMPAT_CASH='63e4c7882d4a280424d7b8bdea7853579de428837e7eafed28c7bbd6bcd4c277'
URL='https://tevy.dev/models/banknote-stack/v1/lod0.glb'
STAGES=('rebuild_native_cast','build_scene001_native','stabilize_scene001_camera','refine_scene001_after_actual_anchors','finalize_scene001_preview_camera','repair_scene001_R5_actual','refine_scene001_R5b','repair_scene001_R5c_source_head_yaw')
MATRIX_HELPERS=('repair_scene001_R5d_remote_cash_readability_diagnostic','diagnose_scene001_R5d_material_state')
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
    ap.add_argument('--diagnostic-id',choices=['LEFT','RIGHT'],required=True)
    ap.add_argument('--authorization-basis-sha256',required=True)
    ap.add_argument('--workflow-file',type=Path,required=True)
    ap.add_argument('--workflow-sha256',required=True)
    ap.add_argument('--runtime-recipe',type=Path,required=True)
    ap.add_argument('--runtime-recipe-sha256',required=True)
    ap.add_argument('--matrix-policy',type=Path,required=True)
    ap.add_argument('--matrix-policy-sha256',required=True)
    ap.add_argument('--blender-archive',type=Path,required=True)
    ap.add_argument('--official-blender-archive-sha256',required=True)
    a=ap.parse_args();docs=a.docs.resolve();out=a.output.resolve()
    # Actual explicit GitHub technical probe context; never fabricate production review or receipt.
    assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='decadentnz03-svg/ro'
    github={k:os.environ.get(k,'') for k in ('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_WORKFLOW')}
    assert github['GITHUB_RUN_ID'].isdigit() and re.fullmatch('[0-9a-f]{40}',github['GITHUB_SHA'])
    assert not out.exists(), 'Use fresh artifact output directory'
    policy=load(a.matrix_policy)
    for path,expected_hash in ((a.workflow_file,a.workflow_sha256),(a.runtime_recipe,a.runtime_recipe_sha256),(a.matrix_policy,a.matrix_policy_sha256),(a.blender_archive,a.official_blender_archive_sha256)):
        assert re.fullmatch('[0-9a-f]{64}',expected_hash) and sha(path)==expected_hash, path.name
    assert re.fullmatch('[0-9a-f]{64}',a.authorization_basis_sha256)
    assert a.official_blender_archive_sha256==policy['official_blender_archive_sha256']
    assert policy['source_sha256']==SOURCE and policy['original_upstream_commit']==BASE
    assert policy['cash_raw_sha256']==RAW_CASH and policy['cash_compatible_sha256']==COMPAT_CASH
    assert (policy['first'],policy['last'],policy['width'],policy['height'],policy['fps'],policy['source_time_base'],policy['source_first_pts'])==(0,101,540,960,'30','1/15360',0)
    assert policy['matrix_shards']==2 and policy['halo']==3 and policy['common_anchors']==[77,90,93] and policy['shard_labels']==['LEFT','RIGHT']
    diagnostic_ordinals=[48,77,90,93]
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
    with tempfile.TemporaryDirectory(prefix='jax-superhero-R5d-material-diagnostic-',dir=os.environ.get('RUNNER_TEMP')) as td:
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
        scope={'type':'GITHUB_ACTIONS_TECHNICAL_FULL_SCENE_CANDIDATE','formal_qa_pass':False,'formal_production_start':False,'no_private_reference_input':True,'upstream_commit':BASE,'source_identity_sha256':SOURCE,'docs_manifest_sha256':sha(docs/'manifest.json'),'source_landmark_sha256':sha(srcmeta),'actual_github':github,'created_utc':datetime.now(timezone.utc).isoformat(),'scope_ordinal':77,'scope_range':[0,101],'uniform_native_candidate':True,'current_outer_technical_scope':'R5d_DIAGNOSTIC_ONLY_NO_RENDER','matrix_diagnostic_label':a.diagnostic_id,'root_authorization_basis_sha256':a.authorization_basis_sha256}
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
        assert dproof['native_scene_sha256']==fresh and fresh not in policy['prior_cloud_native_sha256']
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

        # Actual original native clean-reopen material diagnostic, no b.ops.render.
        blender(MATRIX_HELPERS[1],'--','R5d',','.join(map(str,diagnostic_ordinals)))
        p=N/'actual-R5d-material-diagnostic.json';d=load(p)
        assert d['fresh_native_sha256']==d['actual_clean_reopened_native_sha256']==fresh==sha(dnative) and d['clean_reopen_actual'] is True
        assert d['actual_render_call_count']==0 and d['renderer_never_invoked'] is True and d['actual_source_media_accessed'] is False and d['actual_source_qa_pass'] is False
        assert d['actual_all16_original_rig_fingerprint_equal'] is True and d['no_raw_pixels_native_or_rig_artifact'] is True
        assert d['actual_cash_source_variant_packed_sha256']==cash_tex['current_packed_sha256'] and d['actual_cash_geometry_UV_sha256']==correction['cash_geometry_and_uv_actual_sha256']
        assert [x['ordinal'] for x in d['actual_material_states']]==diagnostic_ordinals
        assert len(d['legacy_static_inputs']['rows'])==2 and d['legacy_static_inputs']['fresh_native_sha256']==fresh
        for v in d['actual_material_states']:
            assert digest(v['actual_legacy_material_rows'])==v['actual_legacy_material_state_sha256']
            assert digest(v['actual_semantic_diagnostic_only_rows'])==v['actual_semantic_diagnostic_only_sha256']
            assert digest(v['actual_normalized_world_row']['evaluated_world'])==v['actual_normalized_world_row']['world_sha256']
            assert v['actual_normalized_world_row']['evaluated_world']['lighting']['material_state_sha256']==v['actual_legacy_material_state_sha256']
        approved_anchor_checks=[]
        for e in approved['anchors']:
            v=next(x for x in d['actual_material_states'] if x['ordinal']==e['ordinal'])
            cur=r5d_numeric_from_world(v['actual_normalized_world_row'],e)
            assert close_numeric(cur,e,.005),('current source numeric anchor differs',e['ordinal'])
            approved_anchor_checks.append({'ordinal':e['ordinal'],'actual_numeric_subset_sha256':digest(cur),'expected_approved_numeric_subset_sha256':digest(e),'actual_numeric_compatibility':True})
        input_proof={'actual_upstream_commit':BASE,'actual_upstream_input_hashes':actual_upstream_input,
            'actual_raw_cash_sha256':sha(cash),'actual_compatible_cash_sha256':sha(P/'props/banknote-stack-v1-blender-compatible.glb'),
            'actual_public_recipe_manifest_sha256':sha(docs/'manifest.json'),'approved_cloud_numeric_anchor_manifest_sha256':sha(approved_file),
            'actual_stage_script_adaptations':patches}
        # Native no-render host runtime details; a GPU/driver is deliberately not
        # claimed or guessed without an actual render context.
        cpu=[]
        for line in Path('/proc/cpuinfo').read_text().splitlines():
            key,sep,value=line.partition(':')
            if sep and key.strip() in ('vendor_id','model name','flags','Features'):
                cpu.append((key.strip(),' '.join(sorted(value.split())) if key.strip() in ('flags','Features') else value.strip()))
        assert cpu
        runtime={'blender_archive_sha256':sha(a.blender_archive),'blender_executable_sha256':sha(a.blender),'blender_version':version,
                 'host_image':{'os':os.environ.get('ImageOS'),'version':os.environ.get('ImageVersion')},
                 'cpu_arch':platform.machine(),'cpu_model_flags_sha256':digest(sorted(set(cpu))),
                 'font_sha256':sha('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
                 'python':platform.python_version(),'numpy':importlib.metadata.version('numpy'),'Pillow':importlib.metadata.version('Pillow'),
                 'basis_decoder_sha256':sha(basis),'npm_package_integrity':{k:v.get('integrity') for k,v in lock['packages'].items() if k},
                 'no_render_GPU_driver_not_measured':True}
        assert all(runtime['host_image'].values())
        # Exact original numeric proof remains private/historical. This new
        # diagnostic reports only material/metadata rows and hashes, no bytes.
        shutil.copy2(p,out/'actual-material-diagnostic.json')
        receipt={'status':'ACTUAL_FRESH_HOSTED_MATERIAL_DIAGNOSTIC_ONLY_NO_RENDER_NO_STITCH_NO_APPROVAL','provider':'GitHub Actions standard hosted',
            'actual_github':github,'diagnostic_label':a.diagnostic_id,'actual_authorization_basis_sha256':a.authorization_basis_sha256,
            'actual_workflow_sha256':sha(a.workflow_file),'actual_adapter_sha256':sha(Path(__file__)),
            'actual_recipe_manifest_sha256':sha(docs/'manifest.json'),'actual_policy_sha256':sha(a.matrix_policy),
            'actual_runtime_recipe_sha256':sha(a.runtime_recipe),'actual_public_input_proof':input_proof,
            'actual_public_input_proof_sha256':digest(input_proof),'actual_no_render_runtime':runtime,'actual_no_render_runtime_sha256':digest(runtime),
            'actual_fresh_native_sha256':fresh,'clean_reopen_actual':True,'actual_original_rig_sha256':d['original_rig_sha256'],
            'actual_original_misc_sha256':d['original_misc_sha256'],'actual_legacy_static_world_sha256':d['legacy_static_world_sha256'],
            'actual_approved_source_numeric_anchor_checks':approved_anchor_checks,
            'actual_material_diagnostic_sha256':sha(out/'actual-material-diagnostic.json'),
            'actual_render_call_count':0,'actual_source_media_accessed':False,'actual_source_qa_pass':False,'no_raw_pixels_native_or_rig_artifact':True,
            'historical_failed_matrix_run_id':52875389891,'historical_failed_matrix_artifacts':[18292623673,18292413604]}
        save(out/'actual-material-diagnostic-receipt.json',receipt)
        assert {x.name for x in out.iterdir()}=={'actual-material-diagnostic.json','actual-material-diagnostic-receipt.json'} and all(x.is_file() and not x.is_symlink() for x in out.iterdir())
        print('ACTUAL HOSTED R5D MATERIAL DIAGNOSTIC NO RENDER',a.diagnostic_id,fresh,d['legacy_static_world_sha256'],sha(out/'actual-material-diagnostic.json'),flush=True)

if __name__=='__main__':main()

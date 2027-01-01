"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Current source-approved R5d uniform full102 GitHub technical fallback, single fresh native, no historical shard/cloud frames.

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
    a=ap.parse_args();docs=a.docs.resolve();out=a.output.resolve()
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
    render_ordinals=list(range(102))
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
    with tempfile.TemporaryDirectory(prefix='jax-superhero-R5d-uniform-',dir=os.environ.get('RUNNER_TEMP')) as td:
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
        scope={'type':'GITHUB_ACTIONS_TECHNICAL_FULL_SCENE_CANDIDATE','formal_qa_pass':False,'formal_production_start':False,'no_private_reference_input':True,'upstream_commit':BASE,'source_identity_sha256':SOURCE,'docs_manifest_sha256':sha(docs/'manifest.json'),'source_landmark_sha256':sha(srcmeta),'actual_github':github,'created_utc':datetime.now(timezone.utc).isoformat(),'scope_ordinal':77,'scope_range':[0,101],'uniform_native_candidate':True,'current_outer_technical_scope':'R5d_SINGLE_UNIFORM_FALLBACK_NO_CLOUD_OR_MATRIX_PIXELS','root_authorization_basis_sha256':a.authorization_basis_sha256}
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
        # Per-shard actual Blender render + exact all102 current world readback
        # creates persistent planted-foot references independent of shard range.
        W=N/'renders-R5d';W.mkdir(exist_ok=True)
        frames={};raw_world={};anchor_checks={};batch_receipts=[]
        gpu=None;common=None;common_rows=None;render_settings=None
        for j in range(0,len(render_ordinals),16):
            chunk=render_ordinals[j:j+16]
            extra=['--eval-all-world'] if j==0 else []
            blender(MATRIX_HELPERS[1],'--','R5d',','.join(map(str,chunk)),*extra)
            receipt_file=W/f'native-runtime-batch-{chunk[0]}-{chunk[-1]}.json';receipt=load(receipt_file);batch_receipts.append({'ordinals':chunk,'actual_runtime_batch_receipt_sha256':sha(receipt_file),'actual_fresh_native_sha256':receipt['fresh_native_sha256']})
            assert receipt['fresh_native_sha256']==receipt['actual_clean_reopened_native_sha256']==fresh and receipt['clean_reopen_actual'] is True
            assert receipt['actual_required_resources_packed_resolved'] is True and receipt['actual_all16_original_rig_fingerprint_equal'] is True
            assert all(re.fullmatch('[0-9a-f]{64}',receipt[k]) for k in ('original_rig_sha256','original_misc_sha256','static_world_sha256'))
            if j==0:
                common=receipt
                world_all=load(N/'matrix-evaluated-all102-world-R5d.json')
                assert world_all['fresh_native_sha256']==fresh
                assert world_all['actual_evaluated_world_row_count']==102
                assert [v['ordinal'] for v in world_all['rows']]==list(range(102))
                assert world_all['actual_full_normalized_world_sha256']==digest([{'ordinal':v['ordinal'],'source_pts':v['source_pts'],'world_sha256':v['world_sha256']} for v in world_all['rows']])
                assert receipt['actual_full_normalized_world_sha256']==world_all['actual_full_normalized_world_sha256'] and receipt['actual_full_normalized_world_file_sha256']==sha(N/'matrix-evaluated-all102-world-R5d.json')
                for v in world_all['rows']:
                    assert v['source_pts']==v['ordinal']*512 and v['fresh_native_sha256']==fresh
                    assert digest(v['evaluated_world'])==v['world_sha256']
                common_rows={v['ordinal']:v for v in world_all['rows']}
                print('ACTUAL R5D UNIFORM CURRENT NATIVE CLEAN REOPEN',fresh,receipt['original_rig_sha256'],receipt['original_misc_sha256'],receipt['static_world_sha256'],flush=True)
                gpu=receipt['actual_render_gpu'];render_settings=receipt['actual_render_settings']
            # Actual runtime and immutable native common proof must be stable across
            # every fresh process, not just the first batch. 
            assert all(receipt[k]==common[k] for k in ('original_rig_sha256','original_misc_sha256','static_world_sha256','actual_render_gpu','actual_render_settings','actual_dependency_audit_sha256','actual_cash_source_variant_packed_sha256','actual_cash_geometry_UV_sha256'))
            assert receipt['actual_batch_ordinals']==chunk and receipt['actual_source_qa_pass'] is False
            assert receipt['actual_cash_source_variant_packed_sha256']==cash_tex['current_packed_sha256'] and receipt['actual_cash_geometry_UV_sha256']==correction['cash_geometry_and_uv_actual_sha256'] and receipt['actual_cash_save_proof_sha256']==sha(N/'actual-R5d-cash-only-native-save-proof.json')
            for f in chunk:
                raw=W/f'raw-f{f:04d}.png';actual=load(W/f'world-f{f:04d}.json');normalized=load(W/f'normalized-world-f{f:04d}.json')
                assert actual['ordinal']==f and actual['pts']==f*512 and actual['scene_native_sha256']==fresh and actual['native_raw_frame_sha256']==sha(raw)
                assert normalized['ordinal']==f and normalized['source_pts']==f*512 and normalized['fresh_native_sha256']==fresh
                assert normalized['evaluated_world']==common_rows[f]['evaluated_world']
                assert normalized['world_sha256']==common_rows[f]['world_sha256']==digest(normalized['evaluated_world'])
                frames[f]={**normalized,'native_raw_frame_sha256':actual['native_raw_frame_sha256']}
                raw_world[f]=actual
                if f in policy['common_anchors']:
                    e=next(x for x in approved['anchors'] if x['ordinal']==f)
                    current=approved_anchor_subset(actual,e)
                    assert numeric_equal(current,e,.005),('approved cloud source numerical anchor differs',f)
                    anchor_checks[f]={'ordinal':f,'actual_numeric_subset_sha256':digest(current),'expected_approved_numeric_subset_sha256':digest(e),'approved_source_numeric_comparison_within_tolerance':True}
            assert sha(dnative)==fresh
        assert common is not None and common_rows is not None and set(frames)==set(raw_world)==set(render_ordinals) and gpu is not None and set(anchor_checks)==set(policy['common_anchors'])
        assert sorted(p.name for p in W.glob('raw-f*.png'))==[f'raw-f{f:04d}.png' for f in range(102)] and sha(dnative)==fresh
        assert all(gpu[k] for k in ('renderer','vendor','version','backend','driver_binary_sha256'))
        assert isinstance(gpu['driver_binary_sha256'],dict) and gpu['driver_binary_sha256'] and all(re.fullmatch('[0-9a-f]{64}',v) for v in gpu['driver_binary_sha256'].values())
        # Bind actual environment/version and installed dependency bytes; ignore host-path names.
        cpu=[]
        for line in Path('/proc/cpuinfo').read_text().splitlines():
            key,sep,val=line.partition(':')
            if sep and key.strip() in ('vendor_id','model name','flags','Features'):
                cpu.append((key.strip(),' '.join(sorted(val.split())) if key.strip() in ('flags','Features') else val.strip()))
        assert cpu
        ffmpeg=shutil.which('ffmpeg');ffprobe=shutil.which('ffprobe');assert ffmpeg and ffprobe
        dependency={
            'python':platform.python_version(),'numpy':importlib.metadata.version('numpy'),'Pillow':importlib.metadata.version('Pillow'),
            'ffmpeg_sha256':sha(ffmpeg),'ffprobe_sha256':sha(ffprobe),'blender_executable_sha256':sha(a.blender),
            'font_sha256':sha('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
            'basis_decoder_sha256':sha(basis),'npm_package_integrity':{k:v.get('integrity') for k,v in lock['packages'].items() if k},
            'gpu':gpu,
        }
        assert dependency['numpy']=='2.3.5' and dependency['Pillow']=='13.0.0'
        host_image={'os':os.environ.get('ImageOS'),'version':os.environ.get('ImageVersion')}
        assert all(host_image.values()),'Actual hosted runner image identity missing'
        runtime={'blender_archive_sha256':sha(a.blender_archive),'blender_version':version,
                 'host_image':host_image,'mesa_renderer':{k:gpu[k] for k in ('renderer','vendor','version','backend')},
                 'cpu_arch':platform.machine(),'threads':2,'engine':common['actual_render_settings']['engine'],
                 'samples':common['actual_render_settings']['samples'],'driver_sha256':digest(gpu['driver_binary_sha256']),
                 'dependency_manifest_sha256':digest(dependency),'pixel_format':'rgb24',
                 'cpu_model_and_flags_sha256':digest(sorted(set(cpu)))}
        assert set(runtime)==RUNTIME_FIELDS and runtime['engine']=='BLENDER_EEVEE_NEXT' and runtime['samples']==12 and int(render_settings['threads'])==2
        dependency_inputs={'public_upstream_commit':BASE,'actual_upstream_inputs':actual_upstream_input,
                           'raw_cash_sha256':sha(cash),'converted_cash_sha256':sha(P/'props/banknote-stack-v1-blender-compatible.glb'),
                           'actual_stage_script_adaptations':patches,'public_recipe_manifest':sha(docs/'manifest.json'),'approved_cloud_source_numeric_anchor_manifest_sha256':sha(approved_file)}

        # No matrix, stitch, cloud pixels, or independent native SHA mixtures.
        scope2={k:policy[k] for k in ('source_sha256','source_time_base','fps','source_first_pts','first','last','width','height','actor_ids')}
        for f,w in common_rows.items():
            assert expected_world(w['evaluated_world'],scope2)==w['world_sha256'],f
        full_world=digest([{'ordinal':f,'source_pts':common_rows[f]['source_pts'],'world_sha256':common_rows[f]['world_sha256']} for f in range(102)])
        assert full_world==common['actual_full_normalized_world_sha256']
        from PIL import Image,ImageDraw,ImageFont
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32)
        captions=[(0,0,''),(1,11,'EVERYONE'),(12,15,'IN'),(16,18,'MY'),(19,27,'CITY'),(28,32,'THINKS'),(33,35,"I'M"),(36,38,'A'),(39,56,'SUPERHERO'),(57,61,"I'M"),(62,69,'NOT'),(70,72,"I'M"),(73,76,'JUST'),(77,94,'INSANELY'),(95,101,'LUCKY')]
        rows=[];native_rows=[]
        for f in range(102):
            v=frames[f];w=v['evaluated_world'];wd=expected_world(w,scope2);raw=W/f'raw-f{f:04d}.png';wf=W/f'world-f{f:04d}.json'
            with Image.open(raw) as q:im=q.convert('RGB')
            assert im.size==(540,960)
            caption=next(t for x,y,t in captions if x<=f<=y);raw_rgb=hashlib.sha256(im.tobytes()).hexdigest()
            if caption:ImageDraw.Draw(im).text((270,162),caption,font=font,anchor='mm',fill='white',stroke_width=3,stroke_fill=(13,13,16))
            png=W/f'c{f:07d}.png';im.save(png)
            rows.append({'ordinal':f,'source_pts':f*512,'native_raw_png_sha256':sha(raw),'native_raw_rgb24_sha256':raw_rgb,
                         'captioned_render_png_sha256':sha(png),'captioned_render_rgb24_sha256':hashlib.sha256(im.tobytes()).hexdigest(),
                         'native_world_json_sha256':sha(wf),'actual_native_sha256':fresh,'caption':caption,'actual_normalized_world_sha256':wd})
            native_rows.append({'ordinal':f,'source_pts':f*512,'fresh_native_sha256':fresh,'world_sha256':wd,'evaluated_world':w})
        # Only one freshly built native's actual current 102 rendered frames.
        master=out/'Agent2-SUPERHERO-SCENE001-GITHUB-R5d-UNIFORM-lossless.mp4'
        preview=out/'Agent2-SUPERHERO-SCENE001-GITHUB-R5d-UNIFORM-CANDIDATE.mp4'
        common_encode=('ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n','-framerate','30','-start_number','0','-i',W/'c%07d.png','-frames:v','102','-an')
        run(*common_encode,'-c:v','libx264rgb','-threads','2','-preset','ultrafast','-crf','0','-pix_fmt','rgb24','-video_track_timescale','15360',master)
        run(*common_encode,'-c:v','libx264','-threads','2','-preset','medium','-crf','18','-pix_fmt','yuv420p','-video_track_timescale','15360','-movflags','+faststart',preview)
        from fractions import Fraction
        for p in (master,preview):
            q=probe(p);assert q['silent'] and q['size']==(540,960) and q['elapsed']==[Fraction(f,30) for f in range(102)]
        assert pixel_hashes(master)==[r['captioned_render_rgb24_sha256'] for r in rows]
        # Technical compact preview binding to actual lossless master (not source).
        import numpy as np
        def rgb_proc(p):return subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(p),'-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
        x=rgb_proc(master);y=rgb_proc(preview);mae=[]
        for f in range(102):
            n=540*960*3;aa=x.stdout.read(n);bb=y.stdout.read(n);assert len(aa)==len(bb)==n
            mae.append(float(np.abs(np.frombuffer(aa,dtype=np.uint8).astype(np.int16)-np.frombuffer(bb,dtype=np.uint8).astype(np.int16)).mean()))
        assert not x.stdout.read(1) and not y.stdout.read(1) and x.wait()==y.wait()==0 and max(mae)<12
        core=out/'actual-native-world-track.json';save(core,{'actual_native_sha256':fresh,'scene_declared_range':[0,101],'rows':[raw_world[f] for f in range(102)]})
        normalized=out/'actual-normalized-native-world-track.json'
        proof={'fresh_native_sha256':fresh,'actual_clean_reopened_native_sha256':fresh,'clean_reopen_actual':True,'actual_required_resources_packed_resolved':True,
               'actual_dependency_audit_sha256':common['actual_dependency_audit_sha256'],'original_rig_sha256':common['original_rig_sha256'],
               'original_misc_sha256':common['original_misc_sha256'],'static_world_sha256':common['static_world_sha256'],'adapter_sha256':sha(Path(__file__)),
               'world_exporter_sha256':sha(docs/'scripts'/f'{MATRIX_HELPERS[1]}.py'),'actual_evaluated_world_row_count':102,'rows':native_rows,
               'actual_full_native_clean_reopen_world_count':102,'actual_full_native_clean_reopen_world_digest':full_world,
               'actual_all16_original_rig_fingerprint_equal':True,'actual_current_cash_only_proof_sha256':sha(N/'actual-R5d-cash-only-native-save-proof.json'),
               'actual_approved_cloud_numeric_anchor_sha256':sha(approved_file),'actual_approved_current_source_numeric_anchor_checks':[anchor_checks[f] for f in policy['common_anchors']],
               'actual_dependency_manifest':dependency,'actual_input_manifest':dependency_inputs}
        # Reuse the strengthened no-waiver numeric subsection and complete
        # downloaded-world checks as a source-compatible technical verifier.
        r5d_downloaded_native(proof,{'actual_full_normalized_current_world_sha256':full_world},{x['ordinal']:x for x in approved['anchors']})
        save(normalized,proof)
        man=out/'actual-framehash-manifest.json';save(man,{'actual_native_sha256':fresh,'source_identity_sha256':SOURCE,'source_time_base':'1/15360','source_fps':'30/1','frame_count':102,
            'decoded_master_rgb_exact_all':True,'cuts':[16,29,54,67,85],'rows':rows,'actual_full_normalized_current_world_sha256':full_world})
        def movie(p):
            return {'file':p.name,'sha256':sha(p),'bytes':p.stat().st_size,'frames':102,'fps':'30/1','time_base':'1/15360','audio_streams':0}
        receipt=out/'actual-github-full-scene-candidate.json'
        # Keep original remote companion receipt naming/layout where applicable;
        # exact new remote technical lineage only, user source not on runner.
        save(receipt,{'status':'ACTUAL_GITHUB_SINGLE_UNIFORM_R5D_FULL102_CANDIDATE_SOURCE_QA_PENDING','scope':scope,
            'actual_github':github,'actual_authorization_basis_sha256':a.authorization_basis_sha256,'actual_workflow_sha256':sha(a.workflow_file),
            'actual_adapter_sha256':sha(Path(__file__)),'actual_recipe_manifest_sha256':sha(docs/'manifest.json'),'actual_uniform_policy_sha256':sha(a.uniform_policy),
            'actual_runtime_recipe_sha256':sha(a.runtime_recipe),'actual_input_manifest_sha256':digest(dependency_inputs),'actual_runtime_sha256':digest(runtime),'runtime':runtime,
            'fresh_cast_sha256':cast['native_blend_sha256'],'fresh_native_sha256':fresh,'historical_cloud_candidate_native_sha256':approved['approved_cloud_native_sha256'],
            'same_native_binary_claim':False,'mixed_cloud_pixels':False,'mixed_prior_matrix_pixels':False,'one_fresh_native_all102':True,
            'source_visual_qa_pending':True,'whole_scene_source_qa_pass':False,'no_raw_source_or_native_artifact':True,'source_media_accessed':False,
            'all16_original_rig_fingerprint_equal':True,'actual_current_required_misc_clean_reopen':True,'actual_full_native_clean_reopen_world_digest':full_world,
            'actual_approved_current_source_numeric_anchor_checks':proof['actual_approved_current_source_numeric_anchor_checks'],
            'actual_native_batch_receipts':batch_receipts,'cash_raw_sha256':sha(cash),'cash_compatible_sha256':sha(P/'props/banknote-stack-v1-blender-compatible.glb'),
            'full_lossless_master':movie(master),'derived_preview':movie(preview),'actual_preview_to_master_max_per_frame_RGB_MAE':max(mae),
            'framehash_manifest':{'file':man.name,'sha256':sha(man)},'actual_world_track':{'file':core.name,'sha256':sha(core)},
            'actual_normalized_native_world_track':{'file':normalized.name,'sha256':sha(normalized)},'actual_rendered_frame_count':102,
            'historical_matrix_run_not_stitched':52875389891,'historical_material_diagnostic_run':52879417544})
        assert {x.name for x in out.iterdir()}=={master.name,preview.name,core.name,normalized.name,man.name,receipt.name}
        assert all(x.is_file() and not x.is_symlink() for x in out.iterdir())
        print('ACTUAL GITHUB UNIFORM R5D FULL102 SOURCE QA PENDING',fresh,sha(master),sha(preview),full_world,flush=True)
if __name__=='__main__':main()

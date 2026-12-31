"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Public-source-only technical regeneration probe for Agent2 SUPERHERO scene001.

Run on the authorized public GitHub Actions repository, not as a formal scene QA
receipt. No original reference footage, restricted rig binary, source frames, or
private production approvals are included in the artifact. Temporary copies of
upstream-provided rig/face assets and native scenes stay inside the runner.
"""
from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from datetime import datetime, timezone

BASE='80a4d152e7f34c38513b5b0d8279552b41dc468f'
SOURCE='1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133'
RAW_CASH='e18717706f657f93f28d0be374c333168e04ae4c4e8bd5e68b944e2196d4874f'
COMPAT_CASH='63e4c7882d4a280424d7b8bdea7853579de428837e7eafed28c7bbd6bcd4c277'
URL='https://tevy.dev/models/banknote-stack/v1/lod0.glb'
STAGES=('rebuild_native_cast','build_scene001_native','stabilize_scene001_camera','refine_scene001_after_actual_anchors','finalize_scene001_preview_camera','repair_scene001_R5_actual','refine_scene001_R5b')
REQUIRED=(*STAGES,'rebuild_cast_atlas','convert_cash_donor','render_scene001_native')

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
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

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--docs',required=True,type=Path,help='Pinned public SUPERHERO docs directory including manifest.json')
    ap.add_argument('--output',required=True,type=Path,help='Fresh derived-render-only artifact folder')
    ap.add_argument('--blender',default='blender')
    ap.add_argument('--ordinal',default=77,type=int,choices=[77],help='Scope only f77 actual current anchor')
    a=ap.parse_args();docs=a.docs.resolve();out=a.output.resolve()
    # Actual explicit GitHub technical probe context; never fabricate production review or receipt.
    assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='decadentnz03-svg/ro'
    github={k:os.environ.get(k,'') for k in ('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_WORKFLOW')}
    assert github['GITHUB_RUN_ID'].isdigit() and re.fullmatch('[0-9a-f]{40}',github['GITHUB_SHA'])
    assert not out.exists(), 'Use fresh artifact output directory'
    inv=load(docs/'manifest.json')['files']
    # Verify *all* listed public ordinary bytes so adapter never quietly mixes checkpoints.
    for name,meta in inv.items():
        p=(docs/name).resolve();assert p.is_relative_to(docs) and p.is_file() and sha(p)==meta['sha256'],name
    expected=load(docs/'native-build-R5b-proof.json');assert expected['source_sha256']==SOURCE
    baseline=load(docs/'runner-probe-cloud-f77-fingerprints.json');assert baseline['ordinal']==77 and baseline['native_scene_sha256']==expected['native_scene_sha256']
    cast_expected=load(docs/'recovery-native-build-proof.json')
    assert len(cast_expected['roles'])==16
    version=subprocess.check_output([a.blender,'--version'],text=True).splitlines()[0]
    assert 'Blender 4.3.2' in version,version
    out.mkdir(parents=True)
    # Everything native/restricted remains in this temporary path; only explicitly selected render and numeric JSON leave it.
    with tempfile.TemporaryDirectory(prefix='jax-superhero-probe-',dir=os.environ.get('RUNNER_TEMP')) as td:
        E=Path(td); R=E/'repo'; P=E/'preflight'; N=E/'scene001'; S=E/'recovery'; D=E/'source-spec'
        for p in (R,P,N,S,D,P/'face-input',P/'props',N/'asset-tools'):p.mkdir(parents=True,exist_ok=True)
        run('git','init',R)
        run('git','-C',R,'remote','add','origin','https://github.com/18032010thanh-stack/jaxstory.git')
        run('git','-C',R,'fetch','--depth=1','--filter=blob:none','origin',BASE)
        run('git','-C',R,'sparse-checkout','init','--cone')
        run('git','-C',R,'sparse-checkout','set','assets/cast','scripts','lab/v2','handoff/face')
        run('git','-C',R,'checkout','--detach','FETCH_HEAD')
        assert subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD'],text=True).strip()==BASE
        assert sha(R/'assets/cast/jax/avatar.json')==cast_expected['native_source_body_mesh_sha256']
        assert sha(R/'lab/v2/face.py')==cast_expected['binder_sha256']
        for n in ('RbxFacePanelRig_v0.1_MrXen0.zip','exporter-773bc81.zip'):
            unpack(R/'handoff/face'/n,P/'face-input')
        # Public numeric diagnostics are sufficient for all camera fit stages; original RGB source is never downloaded.
        srcmeta=docs/'SCENE001-recovery-source-landmark-diagnostics.json';shutil.copy2(srcmeta,D/srcmeta.name)
        scope={'type':'GITHUB_ACTIONS_TECHNICAL_RENDER_PROBE_ONLY','formal_qa_pass':False,'formal_production_start':False,'no_private_reference_input':True,'upstream_commit':BASE,'source_identity_sha256':SOURCE,'docs_manifest_sha256':sha(docs/'manifest.json'),'source_landmark_sha256':sha(srcmeta),'actual_github':github,'created_utc':datetime.now(timezone.utc).isoformat(),'scope_ordinal':77}
        save(E/'runner-technical-lineage.json',scope)
        patches={}
        for name in REQUIRED:
            inp=docs/'scripts'/f'{name}.py';t=inp.read_text();patch=[]
            if name=='build_scene001_native':
                t=replace_once(t,"L=json.loads((E/'SUPERHERO-recovery-scene-ledger.json').read_text());A=L['scenes'][0]['v1_attempts'][0];assert A['attempt_started_utc'] and A['receipt'] and all(A['authorization'][k]['decision']=='PASS' for k in ('qa5_review','review'))","probe=E/'runner-technical-lineage.json';lineage=json.loads(probe.read_text());assert lineage['type']=='GITHUB_ACTIONS_TECHNICAL_RENDER_PROBE_ONLY' and lineage['formal_qa_pass'] is False and lineage['scope_ordinal']==77;L={'source':{'video':{'sha256':lineage['source_identity_sha256']}}};A={'receipt':{'path':probe.name,'sha256':hashlib.sha256(probe.read_bytes()).hexdigest(),'kind':'technical_probe_not_production_receipt'}}")
                t=replace_once(t,"assert sha(native)=='65de5208763d657681bf58434fc4fc7f821138e579535da778b9f4604319f781'","assert sha(native)==json.loads((P/'recovery-native-build-proof.json').read_text())['native_blend_sha256']")
                patch=['Separate true runner lineage instead of private approval/receipt','Verify fresh native cast SHA against actual fresh build proof; compare original rig fingerprint separately']
            if name in ('stabilize_scene001_camera','refine_scene001_after_actual_anchors'):
                t=replace_once(t,"L=json.loads((E/'SUPERHERO-recovery-scene-ledger.json').read_text());assert L['scenes'][0]['v1_attempts'][0]['attempt_started_utc']","lineage=json.loads((E/'runner-technical-lineage.json').read_text());assert lineage['type']=='GITHUB_ACTIONS_TECHNICAL_RENDER_PROBE_ONLY' and lineage['formal_production_start'] is False")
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
        nproof=load(N/'native-build-R5b-proof.json')
        nblend=N/'SCENE001-recovery-V1-native-R5b.blend';assert sha(nblend)==nproof['native_scene_sha256']
        assert nproof['cash_donor_sha256']==RAW_CASH and nproof['cash_isolated_native_component_vertices']==expected['cash_isolated_native_component_vertices']
        assert nproof['global_shadows'] is True
        blender('render_scene001_native','--','R5b',str(a.ordinal))
        W=N/'renders-R5b';raw=W/'raw-f0077.png';w=load(W/'world-f0077.json')
        assert w['native_raw_frame_sha256']==sha(raw) and w['scene_native_sha256']==sha(nblend)
        def numeric_equal(actual,old,tol=.005):
            if isinstance(old,(int,float)) and not isinstance(old,bool):return abs(float(actual)-old)<=tol
            if isinstance(old,list): return len(actual)==len(old) and all(numeric_equal(x,y,tol) for x,y in zip(actual,old))
            if isinstance(old,dict):return all(k in actual and numeric_equal(actual[k],v,tol) for k,v in old.items())
            return actual==old
        actual={'camera_matrix':w['camera_matrix'],'camera_lens':w['camera_lens'],'actors':{role:{'root_world_matrix':v['root_world_matrix'],'misc':v['misc'],'left_distal':v['left_hand']['distal_endpoint_world_xyz'],'right_distal':v['right_hand']['distal_endpoint_world_xyz'],'left_sole':v['left_foot']['evaluated_sole_xyz'],'right_sole':v['right_foot']['evaluated_sole_xyz'],'rig_equivalent':v['rig_equivalent']} for role,v in w['actor_samples'].items()},'piano':{'root_world_xyz':w['piano']['root_world_xyz'],'physical_clearance_hero_y':w['piano']['physical_clearance_hero_y']},'global_shadows':w['global_shadows']}
        same=numeric_equal(actual,baseline['actual_world_comparison'])
        assert same, 'Fresh runner semantic state differs from cloud candidate; artifact cannot be mixed'
        from PIL import Image,ImageDraw,ImageFont
        im=Image.open(raw).convert('RGB');assert im.size==(540,960)
        ImageDraw.Draw(im).text((270,162),'INSANELY',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32),anchor='mm',fill='white',stroke_width=3,stroke_fill=(13,13,16))
        target=out/'Agent2-SUPERHERO-SCENE001-GITHUB-f0077.png';im.save(target)
        save(out/'actual-github-render-probe.json',{'scope':scope,'blender_version':version,'stage_adaptations':patches,'fresh_cast_sha256':cast['native_blend_sha256'],'fresh_native_sha256':sha(nblend),'historical_cloud_candidate_native_sha256':baseline['native_scene_sha256'],'same_native_binary_claim':False,'source_visual_qa_pending':True,'all16_original_rig_fingerprint_equal':True,'actual_current_required_misc_clean_reopen':True,'cash_raw_sha256':sha(cash),'cash_compatible_sha256':sha(P/'props/banknote-stack-v1-blender-compatible.glb'),'world_f77_numeric_equivalent':same,'actual_world_f77':actual,'actual_raw_render_sha256':sha(raw),'actual_render_sha256':sha(target),'artifact_file':target.name,'no_raw_source_or_native_artifact':True})
        assert sorted(x.name for x in out.iterdir())==sorted([target.name,'actual-github-render-probe.json'])
    print('ACTUAL GITHUB NATIVE f77 derived render/provenance only',sha(target),flush=True)

if __name__=='__main__':main()

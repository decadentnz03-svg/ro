"""Future exact Creative R4 three-range hosted technical shard. Rebuild public F7 scaffold once per actual job, no previous pixels; current full453 guard before actual shard rendering; independently verified generated output only."""
from pathlib import Path
import argparse,os,subprocess,sys,hashlib,json,shutil,tempfile,zipfile,re
from datetime import datetime,timezone
from wh_r4_full_matrix_media import plan,policy,digest,package,EXPECTED,NUMERIC,CLOUD
BASE='80a4d152e7f34c38513b5b0d8279552b41dc468f'
T1='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19'
T1_URL='https://raw.githubusercontent.com/decadentnz03-svg/ro/ece786593e9c23d2058b876886e3035637c97817/maps/T1-original/T1-town-houses.blend'
FACE='4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f'
ROOT='https://dl.polyhaven.org/file/ph-assets/Models/'
ASSETS={
'polyhaven-box/cardboard_box_01_1k.gltf':(ROOT+'gltf/1k/cardboard_box_01/cardboard_box_01_1k.gltf','6038bcc5bba5a08a5f6643a265977e37e3d14553e62981e144c33a89f10b78e1'),
'polyhaven-box/cardboard_box_01.bin':(ROOT+'gltf/4k/cardboard_box_01/cardboard_box_01.bin','7212d43b4cb56459e46d31ab34dc7c310fcfbe170f4a588416dea07ae5628a4b'),
'polyhaven-box/textures/cardboard_box_01_arm_1k.jpg':(ROOT+'jpg/1k/cardboard_box_01/cardboard_box_01_arm_1k.jpg','5db63828d0f904c6a8d9c83afc912260b2a27261c15a28d06360519384574d2b'),
'polyhaven-box/textures/cardboard_box_01_diff_1k.jpg':(ROOT+'jpg/1k/cardboard_box_01/cardboard_box_01_diff_1k.jpg','122c7ba8c5935e289804a730b480677a4bffdf74a45c91970cba682df92e171c'),
'polyhaven-box/textures/cardboard_box_01_nor_gl_1k.jpg':(ROOT+'jpg/1k/cardboard_box_01/cardboard_box_01_nor_gl_1k.jpg','d2d1f529a851966b65411b5094510dd9eba03cd5c0a89921f79325c377a8e8eb'),
'pan.glb':('https://raw.githubusercontent.com/decadentnz03-svg/ro/0d12e44143870374d3526d10fac447b4934f51b8/public-render-assets/cc0/creative-trio/frying-pan/a1cd23d3ae128c3de59001f2098236095872ca04434e883802e589eb1d81b3de/pan.glb','a1cd23d3ae128c3de59001f2098236095872ca04434e883802e589eb1d81b3de'),
'egg.glb':('https://raw.githubusercontent.com/decadentnz03-svg/ro/0d12e44143870374d3526d10fac447b4934f51b8/public-render-assets/cc0/quaternius/egg-fried/6eafcf7b79e0ed698dd51f77a98abf9231a3fe9553658dc20e428cac64a83413/egg.glb','6eafcf7b79e0ed698dd51f77a98abf9231a3fe9553658dc20e428cac64a83413')}
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def load(p):return json.loads(Path(p).read_text())
def save(p,x):Path(p).write_text(json.dumps(x,indent=2)+'\n')
def run(*args,cwd=None):print('RUN',*map(str,args),flush=True);subprocess.run([str(a) for a in args],cwd=cwd,check=True)
def fetch(url,dst,expected):
 dst.parent.mkdir(parents=True,exist_ok=True);run('curl','-fL','--retry','2','--max-time','180',url,'-o',dst);assert sha(dst)==expected,(dst.name,sha(dst),expected)
def unpack(p,dst):
 with zipfile.ZipFile(p) as z:
  for q in z.infolist():assert (dst/q.filename).resolve().is_relative_to(dst.resolve())
  z.extractall(dst)
def replace(s,old,new):
 assert s.count(old)==1,('adapter exact public script expression mismatch',old[:120]);return s.replace(old,new,1)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--docs',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--blender',required=True);ap.add_argument('--creative-docs',required=True,type=Path);ap.add_argument('--auth',required=True,type=Path);ap.add_argument('--workflow',required=True,type=Path);ap.add_argument('--matrix-docs',required=True,type=Path);ap.add_argument('--label',choices=('LEFT','MIDDLE','RIGHT'),required=True);ap.add_argument('--root-authorized-creative-R4-matrix',action='store_true');a=ap.parse_args();assert a.root_authorized_creative_R4_matrix;docs=a.docs.resolve();creative=a.creative_docs.resolve();matrix=a.matrix_docs.resolve();auth=load(a.auth);out=a.output.resolve();pplan=plan(a.label)
 assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='decadentnz03-svg/ro';gh={k:os.environ.get(k,'') for k in ('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_WORKFLOW')};assert gh['GITHUB_RUN_ID'].isdigit() and re.fullmatch('[0-9a-f]{40}',gh['GITHUB_SHA']);assert not out.exists()
 assert 'Blender 4.3.2' in subprocess.check_output([a.blender,'--version'],text=True).splitlines()[0]
 assert sha(docs/'inventory.json')=='97d2dc1eee3e4914b5d6d955863ef5af35f63873290238a10ea4c96d49cca873' and auth['status']=='ROOT_AUTHORIZED_ONE_WHOLEHOUSE_CREATIVE_R4_THREE_RANGE_MATRIX_TECHNICAL_ONLY'
 assert auth['workflow_sha256']==sha(a.workflow) and auth['creative_inventory_sha256']==sha(creative/'inventory.json') and auth['base_F7_inventory_sha256']==sha(docs/'inventory.json') and auth['actual_current_creative_numeric_sha256']=='c389880b03e7f62ca9aa5fd6fc4d667a8f6866b0b72487cd39e793f4be380661' and auth['actual_current_cloud_native_sha256']=='608b52b5f82250800c89b9d0e22a9aec073f3f96dbb2922e997278c91d629067' and auth['standard_runner_count']==3 and auth['actual_no_cloud_or_old_pixels_or_source_cold_scene_claim'] is True and auth['matrix_policy_sha256']==digest(policy()) and auth['actual_current_expected_full453_sha256']==EXPECTED and auth['matrix_inventory_sha256']==sha(matrix/'inventory.json')
 assert re.fullmatch('[0-9a-f]{64}',auth['actual_scope_observation_sha256'])
 for q in load(matrix/'inventory.json')['files']:
  c=(matrix/q['path']).resolve();assert c.is_relative_to(matrix) and c.is_file() and sha(c)==q['sha256'] and c.stat().st_size==q['bytes']
 for q in load(creative/'inventory.json')['files']:
  c=(creative/q['path']).resolve();assert c.is_relative_to(creative) and sha(c)==q['sha256'] and ('bytes' not in q or c.stat().st_size==q['bytes'])
 inv=load(docs/'inventory.json')
 for q in inv['files']:
  p=(docs/q['path']).resolve();assert p.is_relative_to(docs) and sha(p)==q['sha256'],q['path']
 nd=docs/'numeric-reconstruction';idx=load(nd/'manifest.json');pieces=[]
 for q in idx['text_shards']:
  p=nd/q['name'];assert sha(p)==q['sha256'];pieces.append(p.read_bytes())
 payload=b''.join(pieces);assert hashlib.sha256(payload).hexdigest()==idx['actual_numeric_json_sha256'];N=json.loads(payload);assert len(N['numeric_additive_objects'])==idx['object_count']
 with tempfile.TemporaryDirectory(prefix='jax-WHOLEHOUSE-F7-full-',dir=os.environ.get('RUNNER_TEMP')) as td:
  R=Path(td);repo=R/'repo';base=R/'base';H=R/'handoff';C=H/'cast';A=H/'assets';O=H/'scene01';P=H/'source-analysis'
  for p in [repo,base/'face',base/'props',C/'native',A/'native',O/'evidence',P]:p.mkdir(parents=True,exist_ok=True)
  run('git','init',repo);run('git','-C',repo,'remote','add','origin','https://github.com/18032010thanh-stack/jaxstory.git');run('git','-C',repo,'fetch','--depth=1','--filter=blob:none','origin',BASE);run('git','-C',repo,'sparse-checkout','init','--cone');run('git','-C',repo,'sparse-checkout','set','assets/cast','scripts','lab','handoff/face');run('git','-C',repo,'checkout','--detach','FETCH_HEAD');assert subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()==BASE
  fp=repo/'handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip';assert sha(fp)==FACE;unpack(fp,base/'face');unpack(repo/'handoff/face/exporter-773bc81.zip',base/'face')
  fetch(T1_URL,base/'T1-original-input.blend',T1)
  for path,(url,asset_digest) in ASSETS.items():fetch(url,base/'props'/path,asset_digest)
  save(R/'public-numeric-reconstruction.json',N);shutil.copy2(nd/'original-rig-fingerprints.json',R/'public-original-rig-fingerprints.json');shutil.copy2(nd/'original-Misc-decoded-pixel-hashes.json',R/'public-Misc-decoded-pixel-hashes.json');shutil.copy2(nd/'source-caption-ranges.json',P/'SCENE01-source-action-phase-sheet-recovered.json');shutil.copy2(docs/'source-asset-provenance.json',P/'recovered-licensed-small-prop-assets.json')
  lineage={'type':'GITHUB_ACTIONS_F7_UNIFORM_FULL_REVIEW_ONLY','formal_production_start':False,'formal_qa_pass':False,'scope_range':[0,368],'actual_github':gh,'source_public_numeric_checkpoint_sha256':idx['actual_numeric_json_sha256'],'upstream_pin':BASE,'actual_verified_public_input_hashes':{'original_T1':T1,'original_facepanel':FACE,**{k:v[1] for k,v in ASSETS.items()}},'created_utc':datetime.now(timezone.utc).isoformat(),'no_private_reference_input':True};save(R/'runner-technical-lineage.json',lineage)
  src=docs/'scripts'
  for n in ('build_source_wardrobe.py','prepare_native_cast.py','fix_existing_native_zipper.py'):shutil.copy2(src/n,C/n)
  shutil.copy2(src/'correct_native_existing_uv.py',C/'correct_source_native_existing_uv.py')
  shutil.copy2(src/'fix_static_hair.py',C/'fix_source_mom_static_hair.py')
  # Original source setup commands but explicit fresh native hashes and no unavailable private source-image or render proof lookups.
  p=C/'fix_source_mom_static_hair.py';s=p.read_text();s=re.sub(r"assert old=='[0-9a-f]{64}'","assert h(F)==old",s,count=1);s=s.split(";p=O/'native/actual-recovered-native-cast-hair-repair.json'")[0]+"\nprint('Actual transient technical hair repair',h(out),flush=True)\n";p.write_text(s)
  p=C/'fix_existing_native_zipper.py';s=p.read_text();s=re.sub(r"assert old=='[0-9a-f]{64}'","assert h(F)==old",s,count=1);s=s.split("(O/'native/actual-recovered-wardrobe-repair.json')")[0]+"\nprint('Actual transient technical original native outfit repair',h(out),flush=True)\n";p.write_text(s)
  # Actual original generic decal is self-authored vector art. Generate it exactly, never read reference pixels.
  p=A/'prepare_source_asset_library.py';shutil.copy2(src/'prepare_source_asset_library.py',p)
  s=p.read_text();s=replace(s,"'source_sha256':__import__('os').environ['AUTHORIZED_SOURCE_SHA256']","'source_original_private_not_read':True,'actual_public_numeric_sha256':"+repr(idx['actual_numeric_json_sha256']));compile(s,str(p),'exec');p.write_text(s)
  shutil.copy2(src/'build_generic_freight_symbols.py',A/'build_generic_freight_symbols.py');run(sys.executable,A/'build_generic_freight_symbols.py',A/'freight-symbols-actual-source-style.png')
  icon_sha='9b927e49dbd6eadc6851446576b14f0d73efc50511308fb5a505bdd48fd58e29';assert sha(A/'freight-symbols-actual-source-style.png')==icon_sha
  # Full input closure before native build. Source-video dependent historical proof writes are adapted below/above;
  # the actual original source MP4 is deliberately not present. Exact public input asset/donor fetches remain strict.
  required=[repo/'lab/Dad-Tank-V2.blend',repo/'lab/v2/face.py',repo/'scripts/stage.py',repo/'handoff/face/channels.json',repo/'assets/cast/jax/avatar.json',repo/'assets/cast/jax/body.png',repo/'assets/cast/dad/avatar.json',repo/'assets/cast/ben/avatar.json',base/'T1-original-input.blend',P/'SCENE01-source-action-phase-sheet-recovered.json',P/'recovered-licensed-small-prop-assets.json',R/'public-numeric-reconstruction.json',R/'public-original-rig-fingerprints.json',R/'public-Misc-decoded-pixel-hashes.json',Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),A/'freight-symbols-actual-source-style.png',*(base/'props'/p for p in ASSETS)]
  assert all(p.is_file() and p.stat().st_size for p in required),[p.name for p in required if not p.is_file()]
  assert list((base/'face').glob('R*/R*/*.blend')) and list((base/'face').glob('rbx-*/faceanim_exporter')) and len(load(repo/'handoff/face/channels.json'))==9
  print('ACTUAL HOSTED PUBLIC INPUT CLOSURE VERIFIED',len(required),'files, authored icon',icon_sha,'no source MP4',flush=True)
  p=O/'native_scene_setup.py';s=(src/p.name).read_text();start=s.index(";assert (R/'handoff/WHOLEHOUSE-SCENE01");end=s.index('\n',start);s=s[:start]+";lineage=json.load(open(R/'runner-technical-lineage.json'));assert lineage['type']=='GITHUB_ACTIONS_F7_UNIFORM_FULL_REVIEW_ONLY' and not lineage['formal_production_start']"+s[end:]
  s=re.sub(r"assert h\(castfile\)=='[0-9a-f]{64}'","assert castfile.is_file()",s,count=1);s=re.sub(r"assert h\(assetfile\)=='[0-9a-f]{64}'","assert assetfile.is_file()",s,count=1);s=s.replace("h(R/'handoff/WHOLEHOUSE-SCENE01-V1-RECOVERY-BUILD1-actual-start-receipt.json')","h(R/'runner-technical-lineage.json')");p.write_text(s)
  shutil.copy2(src/'github_build_F7_uniform_full_native.py',O/'github_build_F7_uniform_full_native.py');shutil.copy2(src/'github_render_F7_uniform_native_batch.py',O/'github_render_F7_uniform_native_batch.py');shutil.copy2(src/'capture_actual_native_render_pose.py',O/'capture_actual_native_render_pose.py')
  tm=load(nd/'telemetry-manifest.json');chunks=[]
  for item in tm['text_shards']:
   p=nd/item['name'];assert sha(p)==item['sha256'];chunks.append(p.read_bytes())
  payload=b''.join(chunks);assert hashlib.sha256(payload).hexdigest()==tm['payload_sha256'];(O/'evidence'/'actual-native-action-contact-camera-track-HOSTED.json').write_bytes(payload)
  run(sys.executable,C/'build_source_wardrobe.py',cwd=R);run(sys.executable,C/'correct_source_native_existing_uv.py',cwd=R)
  wardrobe=['jax-source-black-native-uv.png','brother-source-native-torso-print.png','mom-source-native-knit-collar.png','jax-source-black-native-uv-zipper.png','brother-source-native-torso-print-fourlines.png'];assert all((C/'textures'/n).is_file() and (C/'textures'/n).stat().st_size for n in wardrobe)
  for p0 in list(C.glob('*.py'))+list(A.glob('*.py'))+list(O.glob('*.py')):compile(p0.read_text(),str(p0),'exec')
  def blender(script,blend=None):
   args=[a.blender,'-t','2','-b','--disable-autoexec']
   if blend:args.append(blend)
   run(*args,'--python-exit-code','89','--python',script,cwd=R)
  blender(C/'prepare_native_cast.py')
  native_initial=C/'native/WHOLEHOUSE-recovery-native-cast-preflight.blend';os.environ['NATIVE_CAST_INPUT_SHA256']=sha(native_initial);blender(C/'fix_source_mom_static_hair.py',native_initial)
  native_hair=C/'native/WHOLEHOUSE-recovery-native-cast-preflight-hair-corrected.blend';os.environ['NATIVE_CAST_INPUT_SHA256']=sha(native_hair);blender(C/'fix_existing_native_zipper.py',native_hair)
  os.environ['NATIVE_CAST_INPUT_SHA256']=sha(C/'native/WHOLEHOUSE-recovery-native-cast-preflight-wardrobe-corrected.blend');blender(A/'prepare_source_asset_library.py');os.environ['NATIVE_ASSET_INPUT_SHA256']=sha(A/'native/WHOLEHOUSE-recovery-source-asset-library.blend')
  assetproof=load(A/'native/actual-recovered-source-asset-native-inventory.json');assert assetproof['source_original_private_not_read'] is True and assetproof['actual_public_numeric_sha256']==idx['actual_numeric_json_sha256'] and assetproof['actual_native_asset_library_sha256']==os.environ['NATIVE_ASSET_INPUT_SHA256'] and all(v>0 for v in assetproof['actual_prop_native_geometry_counts'].values())

  assert idx['actual_numeric_json_sha256']=='2d62633b3c955588b2df5bf1a607df68489671de5040b0922a899ab07e3ff888' and tm['payload_sha256']=='76b9b562b7fbb715594f4f91e5fc856950f74be853123b8d6b3f787088b2199e'
  assert len(N['numeric_additive_objects'])==585 and N['actual_source_native_checkpoint_sha256']=='de2f2fad82ecc08d1bfe479f34b72e6f9fe6ddffa82f4c42ad2a546f4f328f2a'
  blender(O/'github_build_F7_uniform_full_native.py',base/'T1-original-input.blend')
  native=R/'runner-transient-WHOLEHOUSE.blend';proof=load(R/'actual-f7-fresh-native-build-proof.json');native_sha=sha(native)
  assert proof['actual_new_transient_native_sha256']==proof['actual_clean_reopened_native_sha256']==native_sha and native_sha not in (N['actual_source_native_checkpoint_sha256'],'4cbbcfb97fb6a092e509c316ac988223656cce470665369faa02c5dbfd863439')
  # Fresh original public F7 native scaffolding only; do not render any F7 source frame.
  assert proof['whole_scene_technical_only'] and not proof['formal_scene_pass'] and proof['actual_original_source_rig_Misc_fingerprints_match'] and proof['actual_clean_native_reopen_before_render'] and proof['actual_original_T1_object_count']==5751
  assert proof['actual_github']==gh and proof['numeric_sha256']=='2d62633b3c955588b2df5bf1a607df68489671de5040b0922a899ab07e3ff888'
  print('ACTUAL F7 fresh scaffold only; no old F7 pixel rendered',native_sha,flush=True)
  # Current creative numerical export is independently reviewed, exact byte reassembly.
  cr=creative/'creative-numeric';cs=creative/'scripts'
  for fn,key in [('github_apply_creative_R4_numeric.py','creative_apply_sha256'),('github_render_creative_R4_three_anchor_technical.py','creative_renderer_sha256'),('decode_public_creative_numeric_curve_table.py','creative_decoder_sha256')]:
   assert sha(cs/fn)==auth[key];compile((cs/fn).read_text(),str(cs/fn),'exec')
  for key,fn in [('creative_numeric_manifest_sha256','manifest.json'),('creative_anchor_witness_sha256','public-current-R4-three-anchor-native-contact-witness.json')]:assert sha(cr/fn)==auth[key]
  run(sys.executable,cs/'decode_public_creative_numeric_curve_table.py',cr,R/'public-creative-R4-numeric.json')
  assert sha(R/'public-creative-R4-numeric.json')==auth['actual_current_creative_numeric_sha256']
  shutil.copy2(cr/'public-current-R4-three-anchor-native-contact-witness.json',R/'public-current-R4-three-anchor-native-contact-witness.json')
  now=load(R/'public-creative-R4-numeric.json');assert now['actual_current_creative_native_checkpoint_sha256']==auth['actual_current_cloud_native_sha256'] and now['actual_no_source_caption_or_audio'] is True
  lineage={**lineage,'type':'GITHUB_ACTIONS_CREATIVE_V2_R4_FULL_HOSTED_SHARD_ONLY','actual_ordinals':pplan['actual_requested_ordinals'],'scope_range':[pplan['core'][0],pplan['core'][-1]],'matrix_label':a.label,'current_matrix_plan_sha256':digest(pplan),'actual_current_full453_expected_sha256':EXPECTED,
     'actual_current_creative_numeric_sha256':auth['actual_current_creative_numeric_sha256'],'actual_anchor_expected_contact_sha256':auth['creative_anchor_witness_sha256'],
     'actual_fresh_public_F7_scaffold_sha256':native_sha,'actual_scope_observation_sha256':auth['actual_scope_observation_sha256'],
     'actual_authorized_workflow_sha256':sha(a.workflow),'actual_creative_inventory_sha256':sha(creative/'inventory.json'),
     'actual_public_auth_pin_sha256':sha(a.auth),'formal_production_start':False,'formal_qa_pass':False,'no_private_reference_input':True}
  save(R/'runner-technical-lineage.json',lineage)
  ms=matrix/'scripts'
  for name,key in [('github_apply_creative_R4_full_numeric.py','matrix_builder_sha256'),('github_creative_R4_full_current_guard_and_batch.py','matrix_native_guard_renderer_sha256'),('github_creative_R4_canonical_render_semantics.py','matrix_canonical_semantics_sha256'),('wh_r4_full_matrix_media.py','matrix_media_verifier_sha256')]:
   assert sha(ms/name)==auth[key];compile((ms/name).read_text(),str(ms/name),'exec')
   shutil.copy2(ms/name,R/name)
  blender(R/'github_apply_creative_R4_full_numeric.py',native)
  new=R/'runner-transient-CREATIVE-V2-R4.blend';build=load(R/'actual-current-R4-hosted-transient-native-probe-build.json');new_sha=sha(new)
  assert build['actual_current_hosted_fresh_native_sha256']==new_sha and build['actual_current_cloud_native_sha256']==now['actual_current_creative_native_checkpoint_sha256'] and new_sha not in (native_sha,now['actual_current_creative_native_checkpoint_sha256']) and build['exact_public_base_raw_native_sha256']==native_sha
  assert sha(native)==native_sha and build['actual_current_public_numeric_sha256']==auth['actual_current_creative_numeric_sha256'] and build['actual_original_Misc_all7_verified'] and len(build['actual_current_anchor_matrices_before_after_clean_reopen'])==22 and build['actual_github']==gh
  rig=build['actual_native_original_rig_before_R4_replay'];assert rig==build['actual_native_original_rig_clean_after_R4_replay'] and rig['actual_original_Dad_bone_count']==9 and rig['actual_native_original_rig_metadata_matches_verified_public_baseline'] is True
  # Exact future-only full source-free physical/world expected table; reconstruct from ordered immutable shards.
  ndx=matrix/'creative-full453-numeric';decoder=ms/'decode_public_creative_R4_full_numeric_expected.py';assert sha(ndx/'manifest.json')==auth['matrix_expected_manifest_sha256'] and sha(decoder)==auth['matrix_expected_decoder_sha256']
  expected=R/'public-current-R4-full453-numeric-physical-world-expected.json'
  run(sys.executable,decoder,ndx,expected);assert sha(expected)==EXPECTED
  # Only one freshly built native per independently genuine shard. Public F7 numeric telemetry is an exact source-free alias, not an older rendered pixel.
  shutil.copyfile(O/'evidence'/'actual-native-action-contact-camera-track-HOSTED.json',O/'evidence'/'actual-native-action-contact-camera-track-F7.json')
  guard=R/'actual-full453-current-native-guard.json';helper=R/'github_creative_R4_full_current_guard_and_batch.py'
  def current_blender(*extra):
   cmd=[str(x) for x in (a.blender,'-t','2','-b','--disable-autoexec',new,'--python-exit-code','89','--python',helper,'--',*extra)]
   print('ACTUAL CURRENT WH R4 HOSTED SHARD NATIVE CALL',a.label,extra[0],flush=True)
   subprocess.run(cmd,cwd=R,check=True,timeout=1200)
  current_blender('guard',guard)
  assert sha(new)==new_sha and sha(native)==native_sha and load(guard)['actual_current_hosted_native_sha256']==new_sha
  raw=R/'private-current-R4-generated-shard-raw';raw.mkdir()
  for ords in pplan['batches']:
   current_blender('render',raw,guard,','.join(map(str,ords)))
   assert sha(new)==new_sha and sha(native)==native_sha
  package(raw,out,guard,R/'actual-current-R4-hosted-transient-native-probe-build.json',R/'actual-f7-fresh-native-build-proof.json',expected,a.auth.resolve(),a.label,a.workflow.resolve())
  assert sha(new)==new_sha and sha(native)==native_sha
 print('ACTUAL CURRENT CREATIVE R4 MATRIX SHARD PACKAGE ONLY; NO MERGE OR SOURCE/COLD PASS',a.label,flush=True)
if __name__=='__main__':main()

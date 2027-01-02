"""Fresh public-only PRINCIPAL creative V2 reconstruction and actual GitHub runner render.
This deliberately runs a *separate, unapproved* CI reconstruction path. Existing guarded production
scripts and authentic production receipt/history remain untouched; no fake ledger/START.
All original public donor downloads and generated native .blend are temporary runner work only.
Artifact directory contains only actual runner render-only images (smoke) or one complete silent MP4,
plus hashes and reconstruction proof, never original source, raw model/texture or native .blend.
"""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,re,shutil,subprocess,sys,urllib.request,zipfile,time
from fractions import Fraction
import numpy as np
from PIL import Image
ap=argparse.ArgumentParser();ap.add_argument('--payload',type=Path,default=Path(__file__).resolve().parents[1]);ap.add_argument('--work',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--blender',default='blender');ap.add_argument('--frames',default='104');args=ap.parse_args();payload=args.payload.resolve();data=payload/'ci-public-principal-r5d';W=args.work.resolve();out=args.output.resolve();S=payload/'scripts';V2DATA=payload/'ci-public-principal-v2-r4';assert V2DATA.is_dir();sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();H=lambda b:hashlib.sha256(b).hexdigest()
assert data.is_dir() and S.is_dir() and not W.exists() and not out.exists() and W!=out
assert os.environ.get('GITHUB_ACTIONS')=='true' or os.environ.get('PRINCIPAL_ALLOW_LOCAL_CI_DIAGNOSTIC')=='1','CI reproduction must be explicitly separate from guarded production.'
if args.frames!='full':
 ids=[int(v) for v in args.frames.split(',')];assert ids and all(0<=i<214 for i in ids) and len(ids)==len(set(ids))
W.mkdir(parents=True);out.mkdir(parents=True);(W/'scripts').mkdir();(W/'ci-data').mkdir();(W/'preflight/props/cc0-food').mkdir(parents=True);(W/'source/facepanel').mkdir(parents=True);(W/'research').mkdir();(W/'production/SCENE01').mkdir(parents=True)
manifest=json.loads((data/'public-inputs.json').read_text());numeric=json.loads((data/'SCENE01-R5d-numeric-native-recipe.json').read_text());marker={'purpose':'PUBLIC_CI_RECONSTRUCTION_NOT_APPROVAL','production_approval':False,'production_receipt':None,'source_media_available':False,'source_reference_sha256':numeric['source_reference_sha256'],'cloud_native_reference_sha256':numeric['cloud_native_reference_sha256'],'numeric_recipe_sha256':sha(data/'SCENE01-R5d-numeric-native-recipe.json')};(W/'ci-public-job.json').write_text(json.dumps(marker,indent=2)+'\n');env=dict(os.environ,PRINCIPAL_PUBLIC_RECONSTRUCTION='1',PRINCIPAL_PUBLIC_V2_RECONSTRUCTION='1',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
# Pin existing public files; no user private Drive/library URL, no network fetch of source film/audio.
allowed_prefix=('https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/80a4d152e7f34c38513b5b0d8279552b41dc468f/','https://raw.githubusercontent.com/shorepine/kenney/3694c6879e487c108f55677be7dd2ca75b07cc3b/3d/food/')
for row in manifest['inputs']:
 pp=PurePosixPath(row['runner_relative_path']);assert not pp.is_absolute() and '..' not in pp.parts and row['url'].startswith(allowed_prefix)
 dest=W/pp;dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists()
 for attempt in range(3):
  try:
   req=urllib.request.Request(row['url'],headers={'User-Agent':'Principal-Public-Only-CI/1'});b=urllib.request.urlopen(req,timeout=90).read();assert len(b)==row['bytes'] and H(b)==row['sha256'];dest.write_bytes(b);break
  except Exception:
   if attempt==2:raise
   time.sleep(2*(attempt+1))
 print('verified existing public CI source',row['runner_relative_path'],row['sha256'],flush=True)
face=W/'repo/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip';count=0
with zipfile.ZipFile(face) as z:
 for info in z.infolist():
  p=PurePosixPath(info.filename)
  if re.fullmatch(r'texture\.\d{4}\.png',p.name) and '/textures/Misc/' in info.filename:
   assert not p.is_absolute() and '..' not in p.parts;dest=W/'source/facepanel'/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(info));count+=1
assert count==140,('native upstream Misc count changed',count)
# Retain only original public donor textures in temp runner. No native/source images in artifacts.
for n in ('SCENE01-R5d-numeric-native-recipe.json','own-authored-knit-numeric-recipe.json','public-inputs.json'):shutil.copyfile(data/n,W/'ci-data'/n)
shutil.copyfile(data/'SCENE01-caption-exact.json',W/'research/SCENE01-caption-exact.json')
for n in ('cast_plan.py','cast_materials.py','build_recovery_cast.py','cast_repair_R2.py','cast_repair_R3.py','scene01_props.py'):
 shutil.copyfile(S/n,W/'scripts'/n)
for n in ('ci_apply_numeric_scene01.py','ci_render_numeric_scene01.py','ci_native_contact_readback.py'):shutil.copyfile(data/n,W/'scripts'/n)
# Explicit compatibility copies solely for public CI. Existing production scripts hold actual QA
# gates. No current source media/receipt exists in CI, so never create a fake production ledger.
guard="""import os
ci=json.loads((P/'ci-public-job.json').read_text())
assert os.environ.get('PRINCIPAL_PUBLIC_RECONSTRUCTION')=='1' and ci['purpose']=='PUBLIC_CI_RECONSTRUCTION_NOT_APPROVAL' and not ci['production_approval'] and ci['production_receipt'] is None
assert not (P/'scene-ledger-recovery.json').exists(), 'CI cannot masquerade as actual production'
"""
def patch(name,start,end,replacements=()):
 s=(S/name).read_text();i=s.index(start);j=s.index(end,i);s=s[:i]+guard+s[j:]
 for a,b in replacements:assert s.count(a)==1,(name,a);s=s.replace(a,b)
 dest=W/'scripts'/('ci_'+name);dest.write_text(s);compile(s,str(dest),'exec');return dest
initial=patch('build_scene01_recovery.py','l=json.loads(L.read_text());','O.mkdir(parents=True,exist_ok=True)',[("'source_sha256':l['source']['video']['sha256'],'actual_scene_start_receipt_sha256':a['receipt']['sha256']","'source_reference_sha256':ci['source_reference_sha256'],'production_receipt':None,'fresh_public_reconstruction':True"),("single stable JAX and MOM, source V1 current candidate, no QA pass","single stable JAX and MOM, fresh public CI candidate, NO production QA or source media")])
r2=patch('repair_scene01_R2b.py','a=json.loads((P/\'scene-ledger-recovery.json\')','assert Path(b.data.filepath).name==')
r3=patch('repair_scene01_R3.py','l=json.loads((P/\'scene-ledger-recovery.json\')','assert Path(b.data.filepath).name==',[("'actual_base_R2b_native_sha256':'0d3a8bd117282cd49168414b0a431c0365008b32494c957bae62332125d13f14'","'actual_base_R2b_native_sha256':ci_base_native_sha"),("b.context.preferences.filepaths.save_version=0","b.context.preferences.filepaths.save_version=0\nsha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()\nci_base_native_sha=hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest()"),("\'source_R2b_review_actual\':True","\'cloud_R2b_reference_review_actual\':True,\'runner_source_review_available\':False")])
print('temporary CI guard explicitly separated, not production gate bypass',flush=True)
def run(cmd):print('public CI step:',Path(cmd[0]).name,' '.join(map(str,cmd[1:4])),flush=True);subprocess.run([str(x) for x in cmd],cwd=W,env=env,check=True)
ver=subprocess.check_output([args.blender,'--version'],text=True).splitlines()[0];assert 'Blender 4.3.2' in ver,ver
run([sys.executable,W/'scripts/cast_materials.py'])
# Reconstruct exact synthetic Mom knit pixel luminance delta only, no source/Misc pixel data stored.
knit=json.loads((data/'own-authored-knit-numeric-recipe.json').read_text());kdir=W/'preflight/materials-R3';kdir.mkdir()
for k in knit['entries']:
 n=k['authored_name'];assert n in ('mom-arm.png','mom-torso.png','mom-torso-back.png');a=np.asarray(Image.open(W/'preflight/materials'/n).convert('RGB'),dtype=np.uint8);assert H(a.tobytes())==k['base_rgb_pixel_sha256'],('synthetic base garment differs; fail public reconstruction not substitute',n)
 rows_file=data/k['numeric_rows_file'];assert rows_file.parent==data and sha(rows_file)==k['numeric_rows_file_sha256'];rows=json.loads(rows_file.read_text())['rows'];assert len(rows)==384 and all(len(rr)==384 and all(type(v) is int and -128<=v<=127 for v in rr) for rr in rows);d=np.asarray(rows,dtype=np.int8).reshape(384,384,1);assert H(d.tobytes())==k['scalar_delta_sha256'];r=np.clip(a.astype(np.int16)+d,0,255).astype(np.uint8);assert H(r.tobytes())==k['target_own_authored_rgb_pixel_sha256'];Image.fromarray(r).save(kdir/n)
print('own procedural garment exact RGB pixel hashes verified; no source pixels',flush=True)
def blender(script,native=None,extras=(),metrics=None):
 q=[args.blender,'-b'];
 if native:q.append(str(native))
 q+=['-t','2','--disable-autoexec','--python-exit-code','1','--python',str(script)]
 if extras:q+=['--',*extras]
 if metrics is not None and Path('/usr/bin/time').is_file():q=['/usr/bin/time','-v','-o',str(metrics),*q]
 run(q)
blender(W/'scripts/build_recovery_cast.py')
blender(W/'scripts/cast_repair_R2.py',W/'preflight/cast-native-recovery.blend')
blender(W/'scripts/cast_repair_R3.py',W/'preflight/cast-native-recovery-R2.blend')
blender(W/'scripts/scene01_props.py')
blender(initial)
blender(r2,W/'production/SCENE01/scene01-native-initial.blend')
blender(r3,W/'production/SCENE01/scene01-native-R2b.blend')
blender(W/'scripts/ci_apply_numeric_scene01.py',W/'production/SCENE01/scene01-native-R3.blend')
NATIVE=W/'production/SCENE01/scene01-ci-public-reconstructed.blend';rec=json.loads((W/'ci-rebuild-actual.json').read_text());assert rec['not_source_QA_pass'] and rec['actual_pose_checks_all130'] and rec['actual_Misc_native_all130'] and sha(NATIVE)==rec['actual_reconstructed_native_sha256']

# A distinct fresh V2 native built from the freshly recreated public V1 donor only, never a V1 image or private native.
v2numeric=V2DATA/'SCENE01-V2-actual-current-native-numeric-recipe.json';v2n=json.loads(v2numeric.read_text());assert v2n['version']=='V2' and v2n['scene_id']=='SCENE01' and v2n['frame_count']==214 and v2n['fps']==60 and v2n['no_words_or_audio'] and sha(v2numeric)=='d3ee4d9e80fccf3b9650e328d54e1195f6b4606be832911798e013fd35973a54'
for n in ('ci_apply_public_numeric_principal_V2.py','ci_native_contact_readback_V2.py','ci_render_numeric_scene01_V2.py'):shutil.copyfile(V2DATA/n,W/'scripts'/n)
shutil.copyfile(v2numeric,W/'ci-data'/v2numeric.name)
job={'purpose':'PUBLIC_CREATIVE_V2_NUMERIC_RECONSTRUCTION_NOT_APPROVAL','source_media_available':False,'actual_scene_approval':False,'source_reference_sha256':v2n['source_reference_sha256'],'numeric_relative_path':'ci-data/'+v2numeric.name,'exact_numeric_sha256':sha(v2numeric),'verified_reference_local_native_sha256':v2n['reference_local_native_sha256']}
(W/'ci-data/ci-public-v2-job.json').write_text(json.dumps(job,indent=2)+'\n')
blender(W/'scripts/ci_apply_public_numeric_principal_V2.py',NATIVE,('ci-data/ci-public-v2-job.json',))
NATIVE=W/'production/SCENE01-V2-CREATIVE/scene01-V2-public-fresh-reconstructed.blend'
rec=json.loads((W/'actual_V2_public_fresh_native_reconstruction.json').read_text());native_sha=sha(NATIVE);assert native_sha==rec['actual_fresh_native_sha256']!=v2n['reference_local_native_sha256'] and rec['actual_native_original_12_R6_geometry_parent_pivot'] and rec['actual_original_native_Misc_all214'] and rec['actual_numeric_transform_camera_track_all214'] and rec['actual_font_objects_hidden'] and rec['not_formal_scene_pass']
shutil.copyfile(W/'actual_V2_public_fresh_native_reconstruction.json',out/'actual-public-reconstruction.json')
tick=time.perf_counter();blender(W/'scripts/ci_native_contact_readback_V2.py',NATIVE,('fresh-public-V2',));readback_seconds=time.perf_counter()-tick
rw=W/'production/SCENE01-V2-CREATIVE/fresh-public-V2-actual-V2-native-readback.json';rb=json.loads(rw.read_text());assert rb['fresh_public_V2'] and rb['actual_current_native_sha256']==native_sha and len(rb['actual_current_all214_rows'])==214 and not rb['actual_native_Misc_or_grip_errors'] and not rb['actual_unintended_contact_candidates'] and rb['no_current_cold_or_final_PASS'];shutil.copyfile(rw,out/'actual-native-readback.json')
renders=W/'ci-results/actual-V2-frames';allrows=[];chunks=[];chunkdir=W/'ci-results/V2-chunk-receipts';chunkdir.mkdir(parents=True,exist_ok=True)
requested=list(range(214)) if args.frames=='full' else ids
for off in range(0,len(requested),12):
 inds=requested[off:off+12];assert sha(NATIVE)==native_sha;metrics=chunkdir/f'chunk-{off:04d}-time.txt';tick=time.perf_counter();blender(W/'scripts/ci_render_numeric_scene01_V2.py',NATIVE,(','.join(map(str,inds)),),metrics=metrics);wall=time.perf_counter()-tick
 child_path=W/'ci-results/actual-V2-runner-frames.json';child=json.loads(child_path.read_text());assert child['actual_fresh_native_sha256']==native_sha and [r['ordinal'] for r in child['actual_frames']]==inds and sha(NATIVE)==native_sha
 for row in child['actual_frames']:
  k=row['ordinal'];raw=renders/f'f{k:04d}.png';assert raw.is_file() and sha(raw)==row['actual_render_sha256'] and raw.stat().st_size==row['actual_bytes'] and row['creative_output_pts_numeric']==k*1000
  im=Image.open(raw).convert('RGB');assert im.size==(360,640);row.update({'actual_render_decoded_rgb_sha256':H(im.tobytes()),'render_width':360,'render_height':640,'creative_output_elapsed_rational':str(Fraction(k,60))})
 allrows.extend(child['actual_frames']);rss=None
 if metrics.is_file():
  m=re.search(r'Maximum resident set size \(kbytes\):\s*(\d+)',metrics.read_text());rss=int(m.group(1)) if m else None
 chunks.append({'actual_ordinals':inds,'native_sha256':native_sha,'process_wall_seconds_cold_load_render':wall,'actual_process_peak_RSS_kib':rss,'actual_child_manifest_sha256':sha(child_path),'actual_blender_frame_seconds':[r['actual_native_render_wall_seconds'] for r in child['actual_frames']]});(chunkdir/f'chunk-{off:04d}-actual.json').write_text(json.dumps(child,indent=2)+'\n');print('ACTUAL PUBLIC CI V2 CHUNK COMPLETE',len(allrows),'/',len(requested),native_sha,flush=True)
assert [r['ordinal'] for r in allrows]==requested
final={'scope':'Uniform fresh public-donor V2 creative output, original source/QA/words/audio absent; reference is output clock, not V1 frame equivalence.','actual_fresh_native_sha256':native_sha,'reference_local_native_sha256':job['verified_reference_local_native_sha256'],'source_reference_sha256_metadata':job['source_reference_sha256'],'numeric_recipe_sha256':job['exact_numeric_sha256'],'actual_frames':allrows,'actual_native_readback_sha256':sha(rw),'separate_lineage_do_not_mix':True,'no_cold_or_final_PASS':True}
if args.frames=='full':
 def stream_timeline(p):
  z=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_frames','-show_entries','stream=index,codec_type,width,height,time_base,avg_frame_rate:frame=media_type,stream_index,best_effort_timestamp','-of','json',str(p)]));assert len(z['streams'])==1;v=z['streams'][0];assert v['codec_type']=='video' and (v['width'],v['height'])==(360,640) and Fraction(v['avg_frame_rate'])==60;tb=Fraction(v['time_base']);pts=[int(r['best_effort_timestamp']) for r in z['frames'] if r['media_type']=='video'];assert len(pts)==214 and [(x-pts[0])*tb for x in pts]==[Fraction(i,60) for i in range(214)];return {'time_base':str(tb),'pts':pts,'width':360,'height':640,'frames':214,'fps':'60','silent':True,'duration_seconds':'107/30'}
 def decoded_rgb(p):
  rows=[l.split(',')[-1].strip() for l in subprocess.check_output(['ffmpeg','-v','error','-threads','2','-noautorotate','-i',str(p),'-map','0:v:0','-an','-fps_mode','passthrough','-pix_fmt','rgb24','-c:v','rawvideo','-threads','2','-f','framehash','-hash','sha256','-'],text=True).splitlines() if l and not l.startswith('#')]
  assert len(rows)==214;return rows
 assert sorted(p.name for p in renders.glob('f*.png'))==[f'f{f:04d}.png' for f in range(214)]
 master=out/'Agent1-PRINCIPAL-CI-V2-SCENE01-actual-lossless-RGB-master.mp4';preview=out/'Agent1-PRINCIPAL-CI-V2-SCENE01-actual-whole-scene-silent.mp4'
 tick=time.perf_counter();run(['ffmpeg','-v','error','-threads','2','-framerate','60','-start_number','0','-i',renders/'f%04d.png','-frames:v','214','-an','-c:v','libx264rgb','-crf','0','-preset','ultrafast','-pix_fmt','rgb24','-threads','2','-video_track_timescale','60000',master]);me=time.perf_counter()-tick;mt=stream_timeline(master);dec=decoded_rgb(master);assert dec==[r['actual_render_decoded_rgb_sha256'] for r in allrows]
 for i,r in enumerate(allrows):r.update({'lossless_master_actual_pts':mt['pts'][i],'lossless_master_time_base':mt['time_base'],'lossless_master_decoded_rgb_sha256':dec[i]})
 tick=time.perf_counter();run(['ffmpeg','-v','error','-threads','2','-framerate','60','-start_number','0','-i',renders/'f%04d.png','-frames:v','214','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-threads','2','-movflags','+faststart','-video_track_timescale','60000',preview]);pe=time.perf_counter()-tick;pt=stream_timeline(preview)
 final.update({'actual_lossless_master':{'name':master.name,'sha256':sha(master),'bytes':master.stat().st_size,'timeline':mt,'exact_actual_raw_RGB_binding_verified':True},'actual_compact_silent_preview':{'name':preview.name,'sha256':sha(preview),'bytes':preview.stat().st_size,'timeline':pt,'lossy_preview_not_lossless_master':True}})
else:
 for r in allrows:
  p=renders/f'f{r["ordinal"]:04d}.png';assert sha(p)==r['actual_render_sha256'];shutil.copyfile(p,out/('INTERNAL-CI-V2-SMOKE-'+p.name))
 me=pe=None
manifest=out/'actual-runner-frame-hashes.json';manifest.write_text(json.dumps(final,indent=2)+'\n')
(out/'actual-full-render-receipt.json').write_text(json.dumps({'scope':'Fresh hosted actual V2, no V1 pixel use or formal scene/cold approval','github_run_id':os.environ.get('GITHUB_RUN_ID'),'github_workflow_commit':os.environ.get('GITHUB_SHA'),'blender_version':ver,'actual_native_sha256':native_sha,'actual_frame_count':len(allrows),'actual_native_readback_seconds':readback_seconds,'actual_native_readback_sha256':sha(rw),'actual_chunk_metrics':chunks,'actual_lossless_encode_seconds':me,'actual_preview_encode_seconds':pe,'frame_manifest_sha256':sha(manifest),'full_candidate_only_if_214':args.frames=='full','source_cold_QA_pending':True},indent=2)+'\n')
allowed=('.json','.mp4') if args.frames=='full' else ('.json','.png');assert all(p.suffix in allowed for p in out.iterdir())
(out/'README.txt').write_text('Actual fresh public-only authored creative V2 native. No source media/native rig asset in artifact, no V1 output pixel reuse, no words/audio, not source/cold/final approval. Full variant has lossless native RGB and compact silent movie; smoke is internal only.\n')
print('ACTUAL PUBLIC V2 OUTPUT ONLY',len(allrows),native_sha,flush=True)

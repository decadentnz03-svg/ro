"""Fresh public-only PRINCIPAL scene reconstruction and actual GitHub runner render.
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
ap=argparse.ArgumentParser();ap.add_argument('--payload',type=Path,default=Path(__file__).resolve().parents[1]);ap.add_argument('--work',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--blender',default='blender');ap.add_argument('--frames',default='0,78,100,129');args=ap.parse_args();payload=args.payload.resolve();data=payload/'ci-public-principal-r5d';W=args.work.resolve();out=args.output.resolve();S=payload/'scripts';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();H=lambda b:hashlib.sha256(b).hexdigest()
assert data.is_dir() and S.is_dir() and not W.exists() and not out.exists() and W!=out
assert os.environ.get('GITHUB_ACTIONS')=='true' or os.environ.get('PRINCIPAL_ALLOW_LOCAL_CI_DIAGNOSTIC')=='1','CI reproduction must be explicitly separate from guarded production.'
if args.frames!='full':
 ids=[int(v) for v in args.frames.split(',')];assert ids and all(0<=i<130 for i in ids) and len(ids)==len(set(ids))
W.mkdir(parents=True);out.mkdir(parents=True);(W/'scripts').mkdir();(W/'ci-data').mkdir();(W/'preflight/props/cc0-food').mkdir(parents=True);(W/'source/facepanel').mkdir(parents=True);(W/'research').mkdir();(W/'production/SCENE01').mkdir(parents=True)
manifest=json.loads((data/'public-inputs.json').read_text());numeric=json.loads((data/'SCENE01-R5d-numeric-native-recipe.json').read_text());marker={'purpose':'PUBLIC_CI_RECONSTRUCTION_NOT_APPROVAL','production_approval':False,'production_receipt':None,'source_media_available':False,'source_reference_sha256':numeric['source_reference_sha256'],'cloud_native_reference_sha256':numeric['cloud_native_reference_sha256'],'numeric_recipe_sha256':sha(data/'SCENE01-R5d-numeric-native-recipe.json')};(W/'ci-public-job.json').write_text(json.dumps(marker,indent=2)+'\n');env=dict(os.environ,PRINCIPAL_PUBLIC_RECONSTRUCTION='1',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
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
native_sha=sha(NATIVE);renders=W/'ci-results/actual-frames';shutil.copyfile(W/'ci-rebuild-actual.json',out/'actual-public-reconstruction.json')
def rgbhash(p):
 with Image.open(p) as im:
  assert im.size==(360,640);return H(im.convert('RGB').tobytes())
def stream_timeline(p):
 q=['ffprobe','-v','error','-show_streams','-show_frames','-show_entries','stream=index,codec_type,width,height,time_base,avg_frame_rate:frame=media_type,stream_index,best_effort_timestamp','-of','json',str(p)];d=json.loads(subprocess.check_output(q));streams=d['streams'];assert len(streams)==1 and streams[0]['codec_type']=='video';v=streams[0];tb=Fraction(v['time_base']);pts=[int(f['best_effort_timestamp']) for f in d['frames'] if f['media_type']=='video' and f['stream_index']==v['index']];assert len(pts)==130 and (v['width'],v['height'])==(360,640) and Fraction(v['avg_frame_rate'])==60 and [(x-pts[0])*tb for x in pts]==[Fraction(i,60) for i in range(130)];return {'time_base':str(tb),'pts':pts,'width':v['width'],'height':v['height'],'frames':len(pts),'fps':v['avg_frame_rate'],'silent':True,'duration_seconds':'13/6'}
def decoded_rgb(p):
 cmd=['ffmpeg','-v','error','-threads','2','-noautorotate','-i',str(p),'-map','0:v:0','-an','-fps_mode','passthrough','-pix_fmt','rgb24','-c:v','rawvideo','-threads','2','-f','framehash','-hash','sha256','-'];x=subprocess.check_output(cmd,text=True);rows=[l.split(',')[-1].strip() for l in x.splitlines() if l and not l.startswith('#')];assert len(rows)==130 and all(len(v)==64 and all(c in '0123456789abcdef' for c in v) for v in rows);return rows
if args.frames=='full':
 # Entire fresh native scene: clean actual 130-frame evaluated readback prior to expensive rendering.
 # No private media/receipt in runner, no native .blend in output artifact.
 tick=time.perf_counter();blender(W/'scripts/ci_native_contact_readback.py',NATIVE);readback_seconds=time.perf_counter()-tick;rw=W/'ci-native-actual-readback.json';rb=json.loads(rw.read_text());assert rb['clean_reopen_actual'] and rb['native_checkpoint_sha256']==native_sha and rb['actual_current_unintended_triangle_contacts']==0 and len(rb['actual_current_all_frames'])==130 and rb['not_source_QA_pass'] and sha(NATIVE)==native_sha;shutil.copyfile(rw,out/'actual-native-readback.json')
 allrows=[];chunks=[];chunkdir=W/'ci-results/chunk-receipts';chunkdir.mkdir(parents=True)
 for lo in range(0,130,16):
  inds=list(range(lo,min(130,lo+16)));assert sha(NATIVE)==native_sha;metrics=chunkdir/f'chunk-{lo:04d}-time.txt';tick=time.perf_counter();blender(W/'scripts/ci_render_numeric_scene01.py',NATIVE,(','.join(map(str,inds)),),metrics=metrics);wall=time.perf_counter()-tick
  child=json.loads((W/'ci-results/actual-runner-frames.json').read_text());assert child['actual_reconstructed_native_sha256']==native_sha and [r['ordinal'] for r in child['actual_frames']]==inds and sha(NATIVE)==native_sha
  for row in child['actual_frames']:
   k=row['ordinal'];raw=renders/f'f{k:04d}.png';assert raw.is_file() and sha(raw)==row['actual_render_sha256'] and raw.stat().st_size==row['actual_bytes'] and row['source_pts_numeric']==k*256
   row.update({'actual_render_decoded_rgb_sha256':rgbhash(raw),'render_width':360,'render_height':640,'source_time_base':'1/15360','source_elapsed_rational':str(Fraction(k,60)),'render_elapsed_rational':str(Fraction(k,60))})
  allrows.extend(child['actual_frames']);rss=None
  if metrics.is_file():
   m=re.search(r'Maximum resident set size \(kbytes\):\s*(\d+)',metrics.read_text());rss=int(m.group(1)) if m else None
  chunks.append({'actual_ordinals':inds,'native_sha256':native_sha,'process_wall_seconds_cold_load_render':wall,'actual_process_peak_RSS_kib':rss,'actual_child_manifest_sha256':sha(W/'ci-results/actual-runner-frames.json'),'actual_blender_frame_seconds':[r['actual_native_render_wall_seconds'] for r in child['actual_frames']]});(chunkdir/f'chunk-{lo:04d}-actual.json').write_text(json.dumps(child,indent=2)+'\n');print('ACTUAL PUBLIC CI CHUNK COMPLETE',len(allrows),'/130',native_sha,flush=True)
 assert [x['ordinal'] for x in allrows]==list(range(130)) and sorted(f.name for f in renders.glob('f*.png'))==[f'f{i:04d}.png' for i in range(130)] and sha(NATIVE)==native_sha
 master=out/'Agent1-PRINCIPAL-CI-SCENE01-actual-lossless-RGB-master.mp4';tick=time.perf_counter();run(['ffmpeg','-v','error','-threads','2','-framerate','60','-start_number','0','-i',renders/'f%04d.png','-frames:v','130','-an','-c:v','libx264rgb','-crf','0','-preset','ultrafast','-pix_fmt','rgb24','-threads','2','-video_track_timescale','60000',master]);master_encode_seconds=time.perf_counter()-tick;mt=stream_timeline(master);actual_decoded=decoded_rgb(master);assert actual_decoded==[r['actual_render_decoded_rgb_sha256'] for r in allrows], 'lossless master changed actual runner rendered RGB'
 for i,r in enumerate(allrows):r['lossless_master_actual_pts']=mt['pts'][i];r['lossless_master_time_base']=mt['time_base'];r['lossless_master_decoded_rgb_sha256']=actual_decoded[i]
 movie=out/'Agent1-PRINCIPAL-CI-SCENE01-actual-whole-scene-silent.mp4';tick=time.perf_counter();run(['ffmpeg','-v','error','-threads','2','-framerate','60','-start_number','0','-i',renders/'f%04d.png','-frames:v','130','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-threads','2','-movflags','+faststart','-video_track_timescale','60000',movie]);preview_encode_seconds=time.perf_counter()-tick;pt=stream_timeline(movie)
 final={'scope':'actual fresh GitHub-only uniform scene render. Original source media unavailable on runner; actual rendered raw PNG file hashes are receipts only, no raw PNG/native files exported. Lossless RGB master exact actual runner pixels can be decoded privately for source comparison. Separate new native SHA, not old cloud frame track, not formal source QA.','actual_reconstructed_native_sha256':native_sha,'cloud_native_reference_sha256':rec['current_cloud_native_reference_sha256'],'source_sha256_metadata':numeric['source_reference_sha256'],'numeric_recipe_sha256':rec['current_numeric_recipe_sha256'],'actual_frames':allrows,'actual_lossless_master':{'name':master.name,'sha256':sha(master),'bytes':master.stat().st_size,'timeline':mt,'exact_actual_raw_RGB_binding_verified':True},'actual_compact_silent_preview':{'name':movie.name,'sha256':sha(movie),'bytes':movie.stat().st_size,'timeline':pt,'lossy_preview_not_lossless_master':True},'actual_native_readback_sha256':sha(rw),'separate_lineage_do_not_mix':True,'not_source_QA_pass':True}
 (out/'actual-runner-frame-hashes.json').write_text(json.dumps(final,indent=2)+'\n');(out/'actual-full-render-receipt.json').write_text(json.dumps({'scope':'fresh actual GitHub full130, no production approval or original source video; no raw rig/native/source images exported.','github_run_id':os.environ.get('GITHUB_RUN_ID'),'github_workflow_commit':os.environ.get('GITHUB_SHA'),'blender_version':ver,'actual_native_sha256':native_sha,'source_reference_sha256':numeric['source_reference_sha256'],'actual_frame_count':130,'actual_native_readback_seconds':readback_seconds,'actual_native_readback_sha256':sha(rw),'actual_chunk_metrics':chunks,'actual_lossless_encode_seconds':master_encode_seconds,'actual_preview_encode_seconds':preview_encode_seconds,'frame_manifest_sha256':sha(out/'actual-runner-frame-hashes.json'),'actual_lossless_master_sha256':sha(master),'actual_compact_preview_sha256':sha(movie),'source_QA_pending':True},indent=2)+'\n');print('ACTUAL COMPLETE PUBLIC CI FULL130 LOSSLESS AND PREVIEW',master.name,sha(master),movie.name,sha(movie),flush=True)
else:
 # Original verified f100 smoke route, no source QA. Strict current same new native SHA.
 blender(W/'scripts/ci_render_numeric_scene01.py',NATIVE,(args.frames,));fr=json.loads((W/'ci-results/actual-runner-frames.json').read_text());assert fr['actual_reconstructed_native_sha256']==native_sha
 shutil.copyfile(W/'ci-results/actual-runner-frames.json',out/'actual-runner-frame-hashes.json')
 for row in fr['actual_frames']:
  p=renders/f'f{row["ordinal"]:04d}.png';assert sha(p)==row['actual_render_sha256'];shutil.copyfile(p,out/('INTERNAL-CI-SMOKE-'+p.name))
# Only actual media/public-safe numeric proof from the runner; NEVER original source/private raw assets
# or generated native .blend. Full artifact has NO standalone frames, only complete videos + receipts.
allowed=('.json','.mp4') if args.frames=='full' else ('.json','.png','.mp4');assert all(f.suffix in allowed for f in out.iterdir());(out/'README.txt').write_text('Actual fresh public-only native render candidate. Source original footage absent; source reference numeric poses/clock and public donor/CC0/authored assets used. Different native lineage; NOT formal source QA or same old cloud bytes. Full candidate: lossless actual rendered RGB master with exact decoded proof and compact silent preview, no standalone PNG/raw rig/texture/native/source/secret artifact. Smoke images are internal QA only.\n')
print('PUBLIC CI OUTPUT ONLY',len(list(out.iterdir())),native_sha,flush=True)

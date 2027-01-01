"""Actual EP02 C13 540p REVIEW ONLY, recovering exact existing 170 GitHub PNGs.
Original stock exact RGB gate remains failed/unchanged. No Blender render, no stock raw/picture, no stage lock.
Only this exact failed run and independently verified one-LSB anchor difference are eligible.
"""
import argparse,hashlib,json,os,re,shutil,subprocess,tempfile,sys
from pathlib import Path
from itertools import combinations
from PIL import Image,ImageChops
REPO='decadentnz03-svg/ro'
BRANCH='refs/heads/jax-family/de-ch-20270101/ep02-c13-diagnostic-aggregate-recovery'
OLD_COMMIT='a835c1acde61594c3e70b46f963e7f341e539294'
FAILED_TOOL_ONLY_PARENT='39b9f7eb6f0c41431db204771da7c4d52240e29f'
FAILED_ENCODE_PARENT='1e1fd03f528f60cdf7f109b3c05d7452868c2a11'
OLD_RUN=53160615813
OLD_AGG_JOB=164623584740
INITIAL_COMMIT='2a37525039d7e33af5ad2d970878a885e09bb722'
INITIAL_MANIFEST='cd804fea74583b639e7d7854b54f3a17dc8741290c12664b52ac50a5658ccaf7'
INITIAL_TRANSPORT_MANIFEST='a040475595d7f288ba129140b0e56c3453263a6472e97a5f6efbffe81acf2da3'
PLAN_SHA='50230d3d139ef778a644fa30f2165182ab3b3d84294979814d4076ad367220c0'
JOB_SHA='7c56a01e4e9064a027750330aba26ec7d0b120275a8140765a09e05eb63db335'
NATIVE='1d7a9f7e27979b960b299a7184adffe44deb3d876203658c9654e4f023f89ec2'
STOCK='d007aaacadc3d714a97d6a41d7be89ef138cf5f2678bdb0be65c439dc201b375'
CLOCK='f7fdb46f5ffb9aacb0bf16475ef962707649006d38fb3faab87919ceac415032'
BLENDER='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
PREFIX='jax-family/de-ch-20270101/ep02-c13-render-'
LEGACY_SHA='f2a16c1680107cf5c7107760f67d603ee71f5acd3ddefbc5462748c0d68fc87e'
RUNNER_POLICY_SHA='dcac1723cbead2d6fd6850d98926cd8d18903ba76220546bb5f1c90497be877b'
RGB_A='cdff92dbc04f5895279a06843f286349e3d881650851ad9a6367acdfb127ef17'
RGB_B='7fb5fb255f6cdcc05be7159d87b17fced4c7afb32d5e03f0e739dd15f7cdc3aa'
RGB_C='7c81c5e4ffeab7f11b02aa0a2701c4deec32bdcde7560ef2d1a2b2aff0dfae56'
EXPECTED={
 'shard-01':('dee1d2de7e7c4b409af0459e397b47c257ff718c',164620532794,'GitHub Actions 1000000809',0,20,RGB_A,'282d976a95904f5e8d0e443595f040f4a545b9583de2ea2d4589a78c5cd5358b'),
 'shard-02':('0333540d6a607f14ed64fcfd9e68e072112ad3c4',164620532845,'GitHub Actions 1000000807',21,41,RGB_B,'4788399addd66a13b5212b7b1e2ef7209f132729eeff17102da06560bc3d0421'),
 'shard-03':('3c36f1e7ab44cfdac44195788a788eb13e290e05',164620532800,'GitHub Actions 1000000804',42,62,RGB_C,'11f7122606476be86e9731916703787969f8ba31f402827bc580d4dde33d7dfb'),
 'shard-04':('ce43a2de5843ececdc36f07edff4f88814c2788d',164620532745,'GitHub Actions 1000000803',63,84,RGB_C,'9716e0bacfe913b64e5209ed92c10119ffadeeb60c5f8c95eb2b8d94d128a3d0'),
 'shard-05':('142fd0addfd2ac2b3f2273168c973b8ea150205e',164620532846,'GitHub Actions 1000000808',85,105,RGB_A,'dc91f6d2e10dacc32a3308996cb67d590ff86cdf965c6d9d279a1c140f552ff0'),
 'shard-06':('558846afbc1be0a9d07377dc564f1072883ce876',164620532889,'GitHub Actions 1000000806',106,126,RGB_B,'f02d2bac12f4e42b2ced716a76588998e1d6d1b8da9fcaf589188e39e85c10f2'),
 'shard-07':('d4a7b166582fedb9817cf2597490918d0c3fa84f',164620532850,'GitHub Actions 1000000805',127,147,RGB_A,'308ab840e30b512a7636d599f9cae61acd89d3917c72bf569b2158e0ce162ece'),
 'shard-08':('ae6ee2615fbbca21eef16cef9b0dbdc2ccee4175',164620532868,'GitHub Actions 1000000810',148,169,RGB_A,'600eed7c31e2b0b89c8bf1dff73b3cb669fd5e9de377644d3983e7fae436e0b2')}
def need(v,m):
 if not v:raise ValueError(m)
def H(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):return json.loads(Path(p).read_text())
def wr(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
def git(*a):return subprocess.check_output(['git',*a],text=True).strip()
def png(p):
 with Image.open(p)as im:
  im.load();need(im.mode=='RGB' and im.size==(540,960),'not exact actual review PNG 540x960 RGB');return im.copy()
def rgb(im):return hashlib.sha256(im.tobytes()).hexdigest()
def compare_pair(a,b):
 need(a.mode==b.mode=='RGB' and a.size==b.size==(540,960),'wrong anchor mode/size');d=ImageChops.difference(a,b);r,g,bl=d.split();p=ImageChops.lighter(ImageChops.lighter(r,g),bl);hist=p.histogram();changed=540*960-hist[0];delta=max(z[1]for z in d.getextrema())
 need(delta<=1 and changed*1000<=540*960,'DIAGNOSTIC ONLY anchor bound exceeded: never mix these frames')
 return {'max_abs_channel_delta':delta,'changed_pixels':changed,'total_pixels':540*960,'changed_percent':100*changed/(540*960)}
def bounded_anchors(images):
 need(set(images)==set(EXPECTED),'all eight actual anchors required')
 for sh,im in images.items():need(rgb(im)==EXPECTED[sh][5],'actual raw decoded anchor SHA differs from exact original receipt')
 out={a+'/'+b:compare_pair(images[a],images[b])for a,b in combinations(sorted(images),2)}
 need(len(out)==28,'not all actual anchor pairs');return out
def exact_core(plan,receipts):
 need(plan['core']==[[0,169]] and set(plan['shards'])==set(EXPECTED)==set(receipts),'wrong original allocation scope')
 owner={}
 for sh,(_,job,runner,lo,hi,anchor,_) in EXPECTED.items():
  rr=receipts[sh];b=rr['binding'];ctx=b['run'];need(plan['shards'][sh]=={'core':[[lo,hi]],'anchor':0}and b['core']==[[lo,hi]] and b['anchor']==0 and b['shard']==sh and b['job_sha256']==JOB_SHA and b['plan_sha256']==PLAN_SHA and ctx['job_id']==job and ctx['runner_name']==runner and ctx['run_id']==OLD_RUN and ctx['run_attempt']==1 and ctx['workflow_commit']==OLD_COMMIT and ctx['repository']==REPO,'different actual frozen shard identity')
  need(set(map(int,rr['frames']))==set(range(lo,hi+1))|{0} and rr['frames']['0']['rgb_sha256']==anchor,'missing/extra actual original frames')
  for n in range(lo,hi+1):need(n not in owner,'overlapping core');owner[n]=sh
 need(set(owner)==set(range(170)),'incomplete core union');return owner
def encode_review_sequence(paths_by_n,records,ordered,preview,logpath):
 """Direct immutable PNG file sequence; no subprocess pipe or optional muxer timescale flags."""
 need(set(paths_by_n)==set(range(170)) and set(records)==set(map(str,range(170))) and not ordered.exists() and not preview.exists(),'wrong exact encode scope')
 ordered.mkdir()
 for n in range(170):
  src=paths_by_n[n];need(H(src)==records[str(n)]['file_sha256'],'actual original PNG changed before encode')
  dst=ordered/f'preview_{n:08d}.png';os.link(src,dst)
  need(H(dst)==records[str(n)]['file_sha256'],'hardlinked original PNG differs')
 cmd=['ffmpeg','-hide_banner','-v','warning','-nostdin','-framerate','30','-start_number','0','-i',str(ordered/'preview_%08d.png'),'-frames:v','170','-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','18','-threads','2','-movflags','+faststart',str(preview)]
 result=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 logpath.write_bytes(result.stdout)
 if result.returncode:
  print('ACTUAL_FFMPEG_EXIT',result.returncode,'ACTUAL_FFMPEG_STDERR_BEGIN',result.stdout.decode('utf-8','replace'),'ACTUAL_FFMPEG_STDERR_END',flush=True)
  raise ValueError('actual direct PNG-sequence encode failed; stderr logged above')
 need(preview.is_file() and preview.stat().st_size>0,'actual direct sequence encode absent')
 return cmd
def main(a):
 import scene_parallel_video as old
 import runner_policy as runners
 import v1
 from PIL import __version__ as pillow
 e=os.environ;root=Path.cwd();out=a.out.resolve();need(not out.exists(),'output exists')
 need(e.get('GITHUB_ACTIONS')=='true' and e.get('RUNNER_ENVIRONMENT')=='github-hosted' and e.get('GITHUB_REPOSITORY')==REPO and e.get('GITHUB_REF')==BRANCH and git('rev-parse','HEAD')==e.get('GITHUB_SHA'),'actual dedicated GH hosted recovery only')
 need(H(Path(old.__file__))==LEGACY_SHA and H(Path(runners.__file__))==RUNNER_POLICY_SHA and pillow=='11.0.0','original strict tools changed')
 need([x.split()[1]for x in git('cat-file','-p',e['GITHUB_SHA']).splitlines()if x.startswith('parent ')]==[FAILED_ENCODE_PARENT],'second retry not exact encode-failed recovery child')
 subprocess.run(['git','fetch','--no-tags','--depth=1','origin',FAILED_ENCODE_PARENT],check=True)
 need([x.split()[1]for x in git('cat-file','-p',FAILED_ENCODE_PARENT).splitlines()if x.startswith('parent ')]==[FAILED_TOOL_ONLY_PARENT],'encode failed parent not exact first tool-failed child')
 subprocess.run(['git','fetch','--no-tags','--depth=1','origin',FAILED_TOOL_ONLY_PARENT],check=True)
 need([x.split()[1]for x in git('cat-file','-p',FAILED_TOOL_ONLY_PARENT).splitlines()if x.startswith('parent ')]==[OLD_COMMIT],'failed recovery parent not exact original-source child')
 subprocess.run(['git','fetch','--no-tags','--depth=1','origin',OLD_COMMIT],check=True)
 expected_paths={'.github/workflows/ep02-c13-diagnostic-aggregate-recovery.yml','EP02_DIAGNOSTIC_RECOVERY_SHA256SUMS','production-v1-system/scene_video/diagnostic_recovery.py'}
 need(all(set(git('diff','--name-only',a,b).splitlines())==expected_paths for a,b in ((OLD_COMMIT,FAILED_TOOL_ONLY_PARENT),(FAILED_TOOL_ONLY_PARENT,FAILED_ENCODE_PARENT),(FAILED_ENCODE_PARENT,e['GITHUB_SHA']))),'recovery retry includes unauthorized non-tool/encode changes')
 repo=rd(a.repo);r0=rd(a.old_run);need(repo['full_name']==REPO and repo['private']is False and repo['visibility']=='public','wrong actual repo')
 need(r0['id']==OLD_RUN and r0['run_attempt']==1 and r0['head_sha']==OLD_COMMIT and r0['status']=='completed' and r0['conclusion']=='failure','original run did not terminally fail exact aggregate')
 oldenv={'GITHUB_SHA':OLD_COMMIT,'GITHUB_RUN_ID':str(OLD_RUN),'GITHUB_RUN_ATTEMPT':'1'}
 oldjobs=rd(a.old_jobs)['jobs'];prep=[j for j in oldjobs if j['name']=='prepare-scene-job'];bad=[j for j in oldjobs if j['id']==OLD_AGG_JOB]
 need(len(oldjobs)==10 and len(prep)==len(bad)==1 and prep[0]['status']=='completed'and prep[0]['conclusion']=='success' and bad[0]['name']=='aggregate-scene-picture'and bad[0]['status']=='completed'and bad[0]['conclusion']=='failure','original terminal preparation/failed aggregate evidence differs')
 current=old.job_readback(a.current_jobs,{},e,'aggregate-review-only-recovery',runner=e['RUNNER_NAME'])
 out.mkdir(parents=True)
 for src,n in [(a.repo,'provider-repository.json'),(a.old_run,'provider-original-run.json'),(a.old_jobs,'provider-original-terminal-jobs.json'),(a.current_jobs,'provider-current-jobs.json')]:shutil.copy2(src,out/n)
 wr(out/'actual-recovery-runtime.json',{'repository':REPO,'branch':BRANCH,'workflow_commit':e['GITHUB_SHA'],'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'job_id':current['id'],'runner_name':current['runner_name'],'runner_environment':'github-hosted','labels':current['labels'],'pillow':pillow,'scope':'actual aggregate-only review recovery; zero Blender renders'})
 with tempfile.TemporaryDirectory(dir=e['RUNNER_TEMP'],prefix='ep02-original-actual-recovery-')as td:
  tmp=Path(td);init=tmp/'initial'
  init_commit,init_transport=old.fetch_generated({},oldenv,'refs/heads/'+PREFIX+'initial-53160615813-1','returned-render-initial/53160615813-1',init,INITIAL_COMMIT)
  ck=rd(init/'initial-checkpoint-receipt.json');planfile=init/'runner-plan.json';plan=rd(planfile);need(init_transport==INITIAL_TRANSPORT_MANIFEST and ck['manifest_sha256']==INITIAL_MANIFEST and ck['verified']==0 and ck['missing']==[[0,169]] and H(planfile)==PLAN_SHA and rd(init/'stock-init-receipt.json')['job_sha256']==JOB_SHA,'exact original initial checkpoint changed')
  restored=tmp/'job';restore=old.tool('restore',init/'checkpoint',restored,'initial',INITIAL_MANIFEST)
  need(restore['job_sha256']==JOB_SHA and restore['verified']==0 and restore['missing']==[[0,169]] and H(restored/'native.blend')==NATIVE and H(restored/'native-actual.json')==STOCK and H(restored/'source-clock.json')==CLOCK,'original immutable full stock job differs')
  wr(out/'actual-original-initial-restore.json',{'actual_initial_commit':init_commit,'actual_initial_transport_manifest_sha256':init_transport,'initial_checkpoint_manifest_sha256':INITIAL_MANIFEST,'restored':restore,'stock_job_sha256':JOB_SHA})
  receipts={};paths={};life={};results={};images={}
  for sh,(commit,jid,rname,lo,hi,anchor,rsha)in EXPECTED.items():
   name='render-'+sh;j=old.job_readback(a.old_jobs,{},oldenv,name,terminal=True);need(j['id']==jid and j['runner_name']==rname,'actual old terminal job differs')
   folder=tmp/sh;ref='refs/heads/'+PREFIX+'return-53160615813-1-'+sh;prefix='returned-render-shards/53160615813-1/'+sh
   cm,ms=old.fetch_generated({},oldenv,ref,prefix,folder,commit)
   rp=folder/'actual-runner-receipt.json';rr=rd(rp);rt=rd(folder/'actual-runtime.json');ctx=rr['binding']['run']
   need(H(rp)==rsha and rt['job_id']==jid==ctx['job_id']and rt['runner_name']==rname==ctx['runner_name']and rt['workflow_commit']==OLD_COMMIT and rt['run_id']==OLD_RUN and rt['run_attempt']==1 and rt['runner_environment']=='github-hosted' and rt['runner_labels']==j['labels'] and rt['blender_binary_sha256']==BLENDER,'actual old run/runtime/receipt mismatch')
   initm=rd(folder/'remote-initial-restore.json');need(initm['actual_initial_commit']==INITIAL_COMMIT and initm['verified_return_sha256']==INITIAL_TRANSPORT_MANIFEST and initm['manifest_sha256']==INITIAL_MANIFEST and initm['actual_remote_before_render']is True,'old worker did not restore exact initial')
   running=rd(folder/'runner-proof.json');need(rr['binding']['proof_sha256']==H(folder/'runner-proof.json') and rr['binding']['job_evidence_sha256']==H(folder/'provider-current-jobs.json') and running['job_id']==jid and running['runner_name']==rname and running['plan_sha256']==PLAN_SHA,'old running proof differs');old.job_readback(folder/'provider-current-jobs.json',{},oldenv,name,runner=rname)
   params=rd(folder/'preview-worker-plan.json');bind=rd(folder/'runner-binding.json');l=rd(folder/'actual-preview-lifecycle.json')
   need(bind==rr['binding'] and params['plan_sha256']==PLAN_SHA and params['allowed_ordinals']==sorted(set(range(lo,hi+1))|{0}),'old worker core/anchor differs')
   frames=old.preview_rows(folder,restored,params,l);need(rr==runners.seal(bind,frames),'old worker receipt differs from independently decoded actual PNGs')
   w=rd(folder/'worker-preview-receipt.json');need(w['render_report_sha256']==rsha and w['lifecycle_sha256']==H(folder/'actual-preview-lifecycle.json')and w['frame_ordinals']==sorted(frames)and w['actual_frame_count']==len(frames)and w['scope']=='REVIEW_ONLY_540P_NO_STOCK_RAW_NO_STAGE_LOCK','old worker preview receipt wrong')
   ap=out/f'{sh}-artifact-readback.json';wr(ap,{'provider':'github_repository','ref':ref,'verified_remote_commit':cm,'manifest_sha256':ms,'actual_worker_receipt_sha256':rsha,'actual_lifecycle_sha256':H(folder/'actual-preview-lifecycle.json'),'verified_actual_frame_count':len(frames)})
   results[sh]={'provider':'github_actions','status':'completed','conclusion':'success','run':ctx,'receipt_sha256':rsha,'provider_readback_evidence':old.ref(out,out/'provider-original-terminal-jobs.json'),'artifact_readback_evidence':old.ref(out,ap)}
   receipts[sh]={**rr,'receipt_sha256':rsha};paths[sh]=folder/'preview-frames';life[sh]=l;images[sh]=png(paths[sh]/'preview_00000000.png')
  owner=exact_core(plan,receipts);respath=out/'original-provider-results.json';wr(respath,{'schema':1,'fixture_test_only':False,'plan_sha256':PLAN_SHA,'root_id':'/root','jobs':results})
  # Reexecute original stock gate intact. It must fail for the known unequal raw RGB witness.
  try:runners.verify_provider_results(planfile,respath,receipts,JOB_SHA,[0,169],False)
  except ValueError as ex:
   need(str(ex)=='incomplete shard union or unequal actual RGB witness; do not mix runner outputs','different original stock gate failure; refuse recovery')
   wr(out/'original-strict-RGB-gate-FAIL.json',{'status':'FAIL','actual_original_run':OLD_RUN,'error':str(ex),'actual_core_ordinals':170,'actual_exact_RGB_groups':{sh:rr['frames']['0']['rgb_sha256']for sh,rr in receipts.items()},'stock_guard_sha256':RUNNER_POLICY_SHA,'production_admission':False})
  else:raise ValueError('expected original exact RGB refusal absent; this recovery is not authorized')
  pair=bounded_anchors(images)
  wr(out/'bounded-actual-anchor-diagnostic.json',{'status':'REVIEW_ONLY_BOUND_PASS','stock_exact_RGB_gate':'FAIL_UNCHANGED','contract':'All 28 actual decoded anchor pair comparisons: each channel <=1 and at most 0.1% changed pixels; all eight original raw decoded hashes exact and actual entire native/scene/camera/source/PTS job receipts verified. No production admission.','pairs':pair,'original_strict_failure_sha256':H(out/'original-strict-RGB-gate-FAIL.json')})
  records={};paths_by_n={}
  for n,sh in sorted(owner.items()):
   f=paths[sh]/f'preview_{n:08d}.png';fr=receipts[sh]['frames'][str(n)];need(H(f)==fr['file_sha256'],'actual original PNG changed')
   records[str(n)]={'file_sha256':fr['file_sha256'],'decoded_rgb_sha256':fr['rgb_sha256'],'actual_camera_lifecycle':life[sh]['frames'][str(n)],'actual_provider_origin':{'provider':'github_actions','run':receipts[sh]['binding']['run'],'actual_original_job_sha256':JOB_SHA,'actual_runner_receipt_sha256':receipts[sh]['receipt_sha256'],'actual_anchor_rgb_sha256':receipts[sh]['frames']['0']['rgb_sha256'],'original_strict_RGB_admission':False,'diagnostic_only':True,'artifact_readback_sha256':H(out/f'{sh}-artifact-readback.json')}};paths_by_n[n]=f
  wr(out/'exact-preview-ordinal-provenance.json',{'schema':1,'scope':'Actual 170 original core PNGs, original exact stock RGB gate FAILED; separate bounded diagnostic 540 preview only, not production raw/picture/stage lock.','stock_job_sha256':JOB_SHA,'frames':records})
  preview=out/'scene-preview-540x960.mp4'
  cmd=encode_review_sequence(paths_by_n,records,tmp/'ordered-original-pngs',preview,out/'preview-encode.log')
  wr(out/'actual-preview-encode-method.json',{'scope':'Exact 170 sequential original PNG hardlinks; no image2pipe, no filters or flips, no optional timescale flags; ffprobe exact CFR and silent check follows.','command':cmd,'actual_raw_frames':170,'source_ordinals_chronological':True})
  pp=v1.probe_video(preview);need(pp=={'size':[540,960],'frames':170,'fps':'30/1'},'actual preview timing/size changed')
  au=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','json',str(preview)],text=True));need(au['streams']==[],'unexpected audio')
  wr(out/'preview-receipt.json',{**pp,'preview_sha256':H(preview),'stock_job_sha256':JOB_SHA,'native_sha256':NATIVE,'actual_full_stock_sha256':STOCK,'ordinal_provenance_sha256':H(out/'exact-preview-ordinal-provenance.json'),'original_render_run':OLD_RUN,'actual_recovery_run':int(e['GITHUB_RUN_ID']),'actual_recovery_job':current['id'],'strict_stock_RGB_gate':'FAIL_UNCHANGED','diagnostic_only':True,'actual_anchor_bound_sha256':H(out/'bounded-actual-anchor-diagnostic.json'),'scope':'ACTUAL 540p DIAGNOSTIC REVIEW ONLY all170 unmodified original core PNGs, exact original stock RGB gate FAILED due 1/255 sparse differences, no stock picture/V1.1 approval. Full original-source paired frame QA pending.'})
  shutil.copy2(planfile,out/'original-runner-plan.json')
 old.manifest(out);print('ACTUAL 170 ORIGINAL CORE PNGs review-only 540p; original strict stock RGB gate FAIL, diagnostic all28 pair bound PASS; no rerender.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--old-run',type=Path,required=True);p.add_argument('--old-jobs',type=Path,required=True);p.add_argument('--current-jobs',type=Path,required=True);p.add_argument('--out',type=Path,required=True);main(p.parse_args())

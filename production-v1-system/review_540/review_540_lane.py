"""Current EP04 S01 source-clock exact 540p review-only. All rendering only in authenticated actual GitHub standard jobs; no production raw/scene lock."""
import argparse,json,os,hashlib,subprocess,shutil,sys,tempfile,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent));import v1, style_guard as style
H=v1.digest;DATA=v1.data_bytes
REPO='decadentnz03-svg/ro';BRANCH='refs/heads/jax-family/de-ch-20270101/ep04-r15-production-s01';NATIVE='087cfc59bb28513b86f574e01b9d74e152781abe101b82fb89630bb6acf2ec34';SOURCE='a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2';SHARDS={'00':[0,37],'01':[38,74],'02':[75,111],'03':[112,148]};BLENDER='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
def need(x,m):
 if not x:raise ValueError(m)
def no_dup(rows):
 d={}
 for k,v in rows:need(k not in d,'duplicate JSON key: '+k);d[k]=v
 return d
def rd(p):return json.loads(Path(p).read_text(),object_pairs_hook=no_dup)
def fresh(p,d):need(not p.exists(),'refuse overwrite');p.write_bytes(DATA(d))
def git(*a):return subprocess.check_output(['git',*a],text=True).strip()
def env():
 e=os.environ;need(e.get('GITHUB_ACTIONS')=='true' and e.get('RUNNER_ENVIRONMENT')=='github-hosted' and e.get('GITHUB_REPOSITORY')==REPO and e.get('GITHUB_REF')==BRANCH and git('rev-parse','HEAD')==e.get('GITHUB_SHA'),'actual expected standard GH context required')
 return e
def ref(shard,e):return f"refs/heads/jax-family/de-ch-20270101/ep04-r15-preview-return-{e['GITHUB_RUN_ID']}-{e['GITHUB_RUN_ATTEMPT']}-{shard}"
def actual_job(api,shard,terminal=False,run_id=None,run_attempt=None,commit=None,runner=None,jobid=None):
 e=env();jobs=rd(api)['jobs'];r=int(e['GITHUB_RUN_ID'])if run_id is None else run_id;at=int(e['GITHUB_RUN_ATTEMPT'])if run_attempt is None else run_attempt;cm=e['GITHUB_SHA']if commit is None else commit
 match=[j for j in jobs if j['name']==('preview-shard-'+shard) and j['head_sha']==cm and j['run_id']==r and j['run_attempt']==at]
 need(len(match)==1,'missing/duplicate exact provider preview job');j=match[0];need(j['status']==('completed'if terminal else 'in_progress') and (not terminal or j['conclusion']=='success')and type(j['id'])is int and j['id']>0 and 'ubuntu-22.04'in j['labels'],'provider standard job state')
 if runner is not None:need(j['runner_name']==runner,'runner provider mismatch')
 if jobid is not None:need(j['id']==jobid,'provider job ID mismatch')
 return j
def stock_previous(plan,api):
 s=plan['actual_current_stock_return'];jobs=rd(api)['jobs'];need(s['provider_run']==53166160659 and s['provider_attempt']==1 and re.fullmatch(r'[0-9a-f]{40}',s['return_commit']),'exact current stock provider run')
 want={'stock-shard-'+k for k in SHARDS}|{'stock-aggregate'}
 matched=[j for j in jobs if j['name']in want and j['head_sha']==s['workflow_commit']and j['run_id']==s['provider_run']and j['run_attempt']==s['provider_attempt']]
 need(len(matched)==5 and {j['name']for j in matched}==want and all(j['status']=='completed'and j['conclusion']=='success'and 'ubuntu-22.04'in j['labels'] for j in matched),'all exact stock jobs not actual completed success')
 need(next(j['id']for j in matched if j['name']=='stock-aggregate')==s['aggregate_job_id'],'stock aggregate identity mismatch')
def data_gate(root,plan,prior_api):
 need(plan['schema']==1 and plan['purpose']=='source_clock_540p_scene_review_only_no_v11_stage_lock' and plan['repository']==REPO and plan['branch']==BRANCH and plan['native_sha256']==NATIVE and plan['source_sha256']==SOURCE and plan['shards']==SHARDS and plan['common_anchor_ordinal']==148 and plan['review_only_anchor_rgb_policy']=={'prefer_exact':True,'bounded_diagnostic_max_channel':1,'bounded_diagnostic_max_changed_fraction':0.001,'not_stock_production':True},'wrong exact review authorization/scope')
 need(plan['preview_resolution']==[540,960] and plan['preview_fps']=='30/1' and plan['temporary_resolution_percentage']==50,'not review-only 540p')
 auth=plan['authorization'];need(auth['free_standard_only']is True and auth['project_max_parallel']==20 and auth['allocated_preview_shards']==4 and auth['root_approved_after_full_stock']is True,'no authorized exact standard GH scope')
 s=rd(root/'spec.json');c=rd(root/'source-clock.json');f=rd(root/'native.json');p=rd(root/'physical.json')
 need(v1.profile(s,c)==(0,148) and s['resolution']==[1080,1920]and s['blender_first_frame']==1 and s['stage']=='V1.1' and not s.get('synthetic_fixture',False),'preserve stock raw profile and scene clock')
 need(H(root/s['native_blend'])==NATIVE and H(root/'native.json')==plan['current_full_stock_snapshot_sha256'] and f['native_sha256']==NATIVE and f['frame_range']==[0,148]and set(f['frames'])=={str(n)for n in range(149)},'wrong current exact provider full stock')
 for key,n in [('spec_sha256','spec.json'),('inventory_sha256','inventory.json'),('contract_sha256','contract.json'),('physical_sha256','physical.json'),('source_clock_sha256','source-clock.json'),('donor_sha256','donor.json'),('expression_ledger_sha256','R12-source-expression-timeline.json'),('native_face_proof_sha256','R14-Dad20-panel-proof.json'),('exact_camera_proof_sha256','R15-actual-source-camera-retest.json'),('current_physics_proof_sha256','R15-actual-all-art-targeted-retest.json')]:need(plan[key]==H(root/n),'changed immutable current '+n)
 need(c['source_sha256']==SOURCE and all(c['output_to_source_ordinal'][n]==2*n and c['source_pts'][2*n]==512*n for n in range(149))and c['time_base']=='1/15360','exact source clock')
 need(H(HERE/'review_540_lane.py')==plan['review_tools']['review_540_lane.py']and H(HERE/'review_540_blender.py')==plan['review_tools']['review_540_blender.py'],'wrong review tool')
 prior=plan['actual_current_stock_return'];prior_folder=Path(prior['return_folder'])
 need(prior_folder.as_posix()==f"returned-evidence/{prior['provider_run']}-{prior['provider_attempt']}" and prior_folder.is_dir(),'wrong generated full-stock folder')
 need(H(prior_folder/'SHA256SUMS')==prior['manifest_sha256'] and H(prior_folder/'prepare-result.json')==prior['prepare_result_sha256'],'provider return changed')
 subprocess.run(['sha256sum','--check','SHA256SUMS'],cwd=prior_folder,check=True)
 report=rd(prior_folder/'prepare-result.json');need(report['native_sha256']==NATIVE and report['native_evidence_sha256']==plan['current_full_stock_snapshot_sha256'] and report['frames']==149 and report['rendered_frames']==0 and report['global_numerical_gate_ok']is True,'actual current stock aggregate not passed')
 stock_previous(plan,prior_api)
 # Actual public stock return commit lineage and identical manifest/report, not merely a local copied hash.
 subprocess.run(['git','fetch','--no-tags','--depth=1','origin',prior['return_commit']],check=True)
 need(git('rev-parse','FETCH_HEAD')==prior['return_commit'],'prior provider return commit differs')
 parents=[x.split()[1]for x in git('cat-file','-p',prior['return_commit']).splitlines()if x.startswith('parent ')]
 need(parents==[prior['workflow_commit']],'prior provider return parent mismatch')
 for n in ('SHA256SUMS','prepare-result.json'):
  raw=subprocess.check_output(['git','show',prior['return_commit']+':'+str(prior_folder/n)])
  need(raw==(prior_folder/n).read_bytes(),'prior exact provider returned proof bytes changed')
 # Full production raw-size state validated numerically, but no v1.1 stage lock or raw job init for review-only video.
 state=style.validate(root,s,c)
 need(state['fixed_sha256']==plan['stock_fixed_sha256']and state['art_sha256']==plan['stock_art_sha256'],'current full stock style validator differs from exact reviewed physical/identity/cinematic evidence')
 subprocess.run(['sha256sum','--check','REVIEW_INPUTS_SHA256SUMS'],cwd=root,check=True)
 return state
def png_row(path):
 from PIL import Image
 with Image.open(path)as im:
  need(im.format=='PNG'and im.size==(540,960),'actual preview PNG dimensions');im.verify()
 with Image.open(path)as im:rgb=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
 return {'file':path.name,'bytes':path.stat().st_size,'sha256':H(path),'decoded_rgb_sha256':rgb}
def manifest(out):
 files=sorted(p for p in out.iterdir()if p.name!='SHA256SUMS');need(all(p.is_file()and not p.is_symlink()for p in files),'generated return must contain only regular files')
 (out/'SHA256SUMS').write_text(''.join(H(p)+'  '+p.name+'\n'for p in files))
def check_manifest(out):
 h={}
 for line in (out/'SHA256SUMS').read_text().splitlines():
  match=re.fullmatch(r'([0-9a-f]{64})  ([A-Za-z0-9_.-]+)',line);need(match is not None,'manifest line');sha,k=match.groups();need(k not in h and H(out/k)==sha,'returned file SHA mismatch');h[k]=sha
 need(set(h)=={p.name for p in out.iterdir()if p.name!='SHA256SUMS'},'extra or missing return file');return h
def render(args):
 e=env();root=args.root.resolve();out=args.out.resolve();need(not out.exists(),'fresh return dir required');out.mkdir(parents=True);plan=rd(root/'review-plan.json');repo=rd(args.repo)
 need(repo['full_name']==REPO and repo['private']is False and repo['visibility']=='public','wrong actual repo')
 j=actual_job(args.jobs,args.shard,runner=e['RUNNER_NAME']);need(e['GITHUB_JOB']=='preview-shards','wrong workflow job key')
 state=data_gate(root,plan,args.stock_jobs)
 binary=v1.exe('blender');need(H(binary)==BLENDER and subprocess.check_output([str(binary),'--version'],text=True).splitlines()[0]=='Blender 4.3.2','wrong actual Blender binary')
 rt={'schema':1,'shard':args.shard,'repository':REPO,'branch':BRANCH,'commit':e['GITHUB_SHA'],'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'job_id':j['id'],'job_key':e['GITHUB_JOB'],'runner_name':e['RUNNER_NAME'],'runner_labels':j['labels'],'runner_environment':e['RUNNER_ENVIRONMENT'],'blender_binary_sha256':H(binary),'blender_version':'Blender 4.3.2','cpu_model':subprocess.check_output(['lscpu'],text=True),'graphics':subprocess.check_output(['glxinfo','-B'],text=True)}
 fresh(out/'runtime.json',rt);fresh(out/'review-admission.json',{'schema':1,'status':'ACTUAL_FULL_CURRENT_STOCK_VALIDATED_540_REVIEW_ONLY','current_full_stock_style_validate_pass':True,'native_sha256':NATIVE,'plan_sha256':H(root/'review-plan.json'),'full_stock_sha256':plan['current_full_stock_snapshot_sha256'],'physical_sha256':plan['physical_sha256'],'stock_fixed_sha256':state['fixed_sha256'],'stock_art_sha256':state['art_sha256'],'job_id':j['id'],'shard':args.shard,'scope':SHARDS[args.shard]})
 with (out/'blender.log').open('wb')as log:
  subprocess.run([str(binary),'--disable-autoexec','-b',str(root/'JFCH04_S01_native.blend'),'-t','2','--python-exit-code','1','--python',str(HERE/'review_540_blender.py'),'--',str(root),str(out),args.shard],stdout=log,stderr=subprocess.STDOUT,check=True)
 r=rd(out/'actual-render-lifecycle.json');a,z=SHARDS[args.shard];required=sorted(set(range(a,z+1))|{148});need(r['common_anchor_ordinal']==148 and r['rendered_ordinals']==required and r['native_sha256']==NATIVE and r['native_unchanged']and r['plan_sha256']==H(root/'review-plan.json')and r['run_id']==rt['run_id']and r['job_id']==j['id']and r['source_range']==[a,z]and [x['n']for x in r['rows']]==required,'actual render lifecycle incomplete')
 index=[]
 for x in r['rows']:
  n=x['n'];p=out/f'preview_{n:08d}.png';v=png_row(p);need(v['sha256']==x['png_sha256']and v['bytes']==x['bytes']and x['source_F']==2*n and x['source_pts']==512*n and x['before_pre_post_after_same'],'actual PNG/clock/lifecycle mismatch');index.append({'n':n,'source_F':2*n,'source_pts':512*n,'time_base':'1/15360',**v})
 fresh(out/'preview-shard-receipt.json',{'schema':1,'native_sha256':NATIVE,'source_sha256':SOURCE,'plan_sha256':H(root/'review-plan.json'),'current_full_stock_snapshot_sha256':plan['current_full_stock_snapshot_sha256'],'range':[a,z],'common_anchor_ordinal':148,'rendered_ordinals':required,'shard':args.shard,'run_id':rt['run_id'],'job_id':j['id'],'temp_resolution':[540,960],'fps':'30/1','scope':'REVIEW_ONLY_NO_V11_LOCK','live_return_ref':ref(args.shard,e),'lifecycle_sha256':H(out/'actual-render-lifecycle.json'),'admission_sha256':H(out/'review-admission.json'),'runtime_sha256':H(out/'runtime.json'),'rows':index})
 shutil.copyfile(args.repo,out/'provider-repository-readback.json');shutil.copyfile(args.jobs,out/'provider-current-job-readback.json');manifest(out);check_manifest(out);need(H(root/'JFCH04_S01_native.blend')==NATIVE,'native changed')
def merge(args):
 e=env();root=args.root.resolve();out=args.out.resolve();need(not out.exists(),'fresh aggregate');out.mkdir(parents=True);plan=rd(root/'review-plan.json');repo=rd(args.repo);need(repo['full_name']==REPO and repo['private']is False,'actual repo');state=data_gate(root,plan,args.stock_jobs);index=[];proof=[];frames=[];ids=set();runners=set();anchors={}
 with tempfile.TemporaryDirectory(dir=e['RUNNER_TEMP'],prefix='ep03-preview-aggregate-')as td:
  temp=Path(td)
  for sh,rg in SHARDS.items():
   j=actual_job(args.jobs,sh,terminal=True);need(j['id']not in ids and j['runner_name']not in runners,'non-independent provider shards');ids.add(j['id']);runners.add(j['runner_name'])
   got=ref(sh,e);subprocess.run(['git','fetch','--no-tags','--depth=1','origin',got],check=True);commit=git('rev-parse','FETCH_HEAD')
   parent=[x.split()[1]for x in git('cat-file','-p',commit).splitlines()if x.startswith('parent ')];need(parent==[e['GITHUB_SHA']],'unexpected generated parent')
   prefix=f"returned-preview-shards/{e['GITHUB_RUN_ID']}-{e['GITHUB_RUN_ATTEMPT']}/{sh}/";paths=git('diff','--name-only',e['GITHUB_SHA'],commit).splitlines();need(paths and all(x.startswith(prefix)and '/'not in x[len(prefix):]for x in paths),'shard modified non-generated scope')
   d=temp/sh;d.mkdir()
   for p in paths:
    with (d/p[len(prefix):]).open('xb')as fp:subprocess.run(['git','show',f'{commit}:{p}'],stdout=fp,check=True)
   rows=check_manifest(d);r=rd(d/'preview-shard-receipt.json');rt=rd(d/'runtime.json');ad=rd(d/'review-admission.json');life=rd(d/'actual-render-lifecycle.json')
   need(r['native_sha256']==NATIVE and r['source_sha256']==SOURCE and r['plan_sha256']==H(root/'review-plan.json')and r['current_full_stock_snapshot_sha256']==plan['current_full_stock_snapshot_sha256']and r['range']==rg and r['shard']==sh and r['run_id']==int(e['GITHUB_RUN_ID'])and r['job_id']==j['id']and r['temp_resolution']==[540,960]and r['fps']=='30/1' and r['scope']=='REVIEW_ONLY_NO_V11_LOCK'and r['live_return_ref']==got,'wrong exact shard receipt')
   need(r['lifecycle_sha256']==H(d/'actual-render-lifecycle.json')and r['runtime_sha256']==H(d/'runtime.json')and r['admission_sha256']==H(d/'review-admission.json')and ad['stock_fixed_sha256']==plan['stock_fixed_sha256']and ad['stock_art_sha256']==plan['stock_art_sha256']and ad['current_full_stock_style_validate_pass']is True,'returned stock gate/lifecycle wrong')
   need(rt['run_id']==int(e['GITHUB_RUN_ID'])and rt['run_attempt']==int(e['GITHUB_RUN_ATTEMPT'])and rt['commit']==e['GITHUB_SHA']and rt['job_id']==j['id']and rt['runner_name']==j['runner_name']and rt['blender_binary_sha256']==BLENDER and rt['runner_environment']=='github-hosted','returned actual runtime changed')
   prev=actual_job(d/'provider-current-job-readback.json',sh,runner=j['runner_name'],jobid=j['id'])
   repo2=rd(d/'provider-repository-readback.json');need(repo2['full_name']==REPO and repo2['private']is False,'shard provider repo')
   required=sorted(set(range(rg[0],rg[1]+1))|{148});need(r['common_anchor_ordinal']==148 and r['rendered_ordinals']==required and life['rendered_ordinals']==required and [x['n']for x in r['rows']]==[x['n']for x in life['rows']]==required and life['native_unchanged'],'actual exact ordinal coverage')
   for x,y in zip(r['rows'],life['rows']):
    n=x['n'];p=d/f'preview_{n:08d}.png';check=png_row(p);need(all(x[k]==v for k,v in check.items())and y['png_sha256']==check['sha256']and y['before_pre_post_after_same']and x['source_F']==2*n and x['source_pts']==512*n and y['source_F']==2*n and y['source_pts']==512*n,'actual ordinal pixel/source mismatch')
    if n==148:anchors[sh]=(p,check)
    if not rg[0]<=n<=rg[1]:continue
    frames.append(p);index.append({**x,'actual_shard':sh,'provider_job_id':j['id'],'return_commit':commit,'return_ref':got,'lifecycle_camera':y['camera'],'actual_Misc':y['actual_visible_Misc'],'actual_dad_sculpt_face':y['actual_dad_sculpt_face'],'actual_caption_meshes':y['caption_meshes'],'actual_heart_meshes':y['heart_meshes']})
   proof.append({'shard':sh,'range':rg,'job_id':j['id'],'runner_name':j['runner_name'],'return_ref':got,'return_commit':commit,'manifest_sha256':H(d/'SHA256SUMS'),'receipt_sha256':H(d/'preview-shard-receipt.json'),'terminal':'success'})
  need([r['n']for r in index]==list(range(149))and len(frames)==149,'full disjoint 149 exact preview cover')
  # Compare all four actual authenticated same-source n148 PNGs, no second render for tiny differences. Exact is primary; bounded fallback ONLY review-only visual diagnostic, all-pair strict thresholds root authorized from actual EP02.
  from PIL import Image,ImageChops
  import itertools
  need(set(anchors)==set(SHARDS),'all four actual common source anchor PNGs required')
  strict=len({x[1]['decoded_rgb_sha256']for x in anchors.values()})==1;metrics=[]
  for x,y in itertools.combinations(sorted(anchors),2):
   with Image.open(anchors[x][0])as ia,Image.open(anchors[y][0])as ib:
    dif=ImageChops.difference(ia.convert('RGB'),ib.convert('RGB'));bands=dif.split();maximum=max(b.getextrema()[1]for b in bands);pixel=ImageChops.lighter(ImageChops.lighter(bands[0],bands[1]),bands[2]);changed=540*960-pixel.histogram()[0];fraction=changed/(540*960)
   metrics.append({'shards':[x,y],'max_channel_delta':maximum,'changed_pixels':changed,'changed_fraction':fraction})
  bounded=all(x['max_channel_delta']<=1 and x['changed_fraction']<=.001 for x in metrics)
  anchorproof={'schema':1,'source_ordinal':296,'output_ordinal':148,'source_pts':75776,'native_sha256':NATIVE,'strict_common_rgb_ok':strict,'bounded_review_only_common_rgb_ok':bounded,'all_pair_metrics':metrics,'actual_anchors':{k:v[1]for k,v in anchors.items()},'scope':'Actual 540p REVIEW ONLY, never a stock/production common RGB approval or V1.1 lock. No additional render; exactly four actual source anchors, 149 disjoint cores.'}
  fresh(out/'actual-common-anchor-diagnostic.json',anchorproof)
  need(strict or bounded,'actual common anchor mismatch exceeds Root-authorized diagnostic-only threshold; do not aggregate inconsistent picture')
  mp4=out/'EP04_S01_R15_540p_review_mute.mp4'
  # EP02 actual successful direct immutable numbered PNG sequence; no pipe or optional timescale flags.
  ordered=temp/'ordered-original-pngs';need(not ordered.exists()and not mp4.exists(),'fresh direct PNG sequence');ordered.mkdir()
  for n,(src,r) in enumerate(zip(frames,index)):
   need(r['n']==n and H(src)==r['sha256'],'actual source-ordered core PNG changed before encode');dst=ordered/f'preview_{n:08d}.png';os.link(src,dst);need(H(dst)==r['sha256'],'hardlinked PNG differs')
  cmd=['ffmpeg','-hide_banner','-v','warning','-nostdin','-framerate','30','-start_number','0','-i',str(ordered/'preview_%08d.png'),'-frames:v','149','-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','18','-threads','2','-movflags','+faststart',str(mp4)]
  ret=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(out/'encode.log').write_bytes(ret.stdout)
  if ret.returncode:
   print('ACTUAL_FFMPEG_EXIT',ret.returncode,'ACTUAL_FFMPEG_STDERR_BEGIN',ret.stdout.decode('utf-8','replace'),'ACTUAL_FFMPEG_STDERR_END',flush=True);raise ValueError('actual direct source PNG-sequence encode failed')
  need(mp4.is_file() and mp4.stat().st_size>0,'actual direct sequence encode absent');fresh(out/'actual-preview-encode-method.json',{'method':'direct numbered immutable original PNG hardlinks, no image2pipe, no filters, no flip/reverse, no optional timescale flags','frames':149,'source_ordinals_chronological':True,'command':cmd})
  need(v1.probe_video(mp4)=={'size':[540,960],'frames':149,'fps':'30/1'},'actual preview mp4 size/count/fps mismatch')
  media=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_frames','-show_entries','stream=time_base,duration_ts:frame=best_effort_timestamp','-of','json',str(mp4)],text=True));stream,=media['streams'];pts=[int(x['best_effort_timestamp'])for x in media['frames']]
  from fractions import Fraction
  tb=Fraction(stream['time_base']);duration_ticks=int(stream['duration_ts']);need(duration_ticks*tb==Fraction(149,30) and len(pts)==149 and all(t*tb==Fraction(n,30) for n,t in enumerate(pts)),'exact rational 30fps encoded MP4 PTS mismatch')
  audio=subprocess.check_output(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','json',str(mp4)],text=True);need(not json.loads(audio)['streams'],'visual review must be silent')
  fresh(out/'preview-frame-index.json',{'schema':1,'source_sha256':SOURCE,'native_sha256':NATIVE,'time_base':'1/15360','rows':index})
  fresh(out/'preview-receipt.json',{'schema':1,'source_sha256':SOURCE,'native_sha256':NATIVE,'plan_sha256':H(root/'review-plan.json'),'current_full_stock_snapshot_sha256':plan['current_full_stock_snapshot_sha256'],'stock_fixed_sha256':state['fixed_sha256'],'stock_art_sha256':state['art_sha256'],'review_only':True,'scene_stage_locked':False,'audio':'mute, actual de-CH voice and clean M&E pending','size':[540,960],'fps':'30/1','frames':149,'video_time_base':stream['time_base'],'video_duration_ticks':duration_ticks,'video_pts':pts,'scene_ordinals':[0,148],'mp4_name':mp4.name,'mp4_sha256':H(mp4),'frame_index_sha256':H(out/'preview-frame-index.json'),'common_anchor_sha256':H(out/'actual-common-anchor-diagnostic.json'),'strict_common_rgb_ok':strict,'bounded_review_only_common_rgb_ok':bounded,'provider_run':int(e['GITHUB_RUN_ID']),'provider_attempt':int(e['GITHUB_RUN_ATTEMPT']),'shards':proof,'scope':'Actual review pixels only; full original source per-frame producer/A5 motion QA pending'})
 shutil.copyfile(args.repo,out/'provider-repository-readback.json');shutil.copyfile(args.jobs,out/'provider-completed-preview-jobs.json');manifest(out);check_manifest(out);print('Actual 149 ordinal 540p silent review only, exact source clock, no stage lock',flush=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['render','merge']);p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--repo',type=Path,required=True);p.add_argument('--jobs',type=Path,required=True);p.add_argument('--stock-jobs',type=Path,required=True);p.add_argument('--shard',choices=SHARDS);args=p.parse_args();need(bool(args.shard)==(args.mode=='render'),'exact shard only render');(render if args.mode=='render'else merge)(args)
if __name__=='__main__':main()

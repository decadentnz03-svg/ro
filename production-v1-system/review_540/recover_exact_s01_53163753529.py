"""One run-specific, aggregate-only recovery of already-rendered authentic four GH workers. No rendering and no stock guard modifications."""
import argparse,hashlib,json,os,subprocess,sys,tempfile,itertools,shutil
from pathlib import Path
from fractions import Fraction
from PIL import Image,ImageChops
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE))
import v1,style_guard as style
H=lambda p:v1.digest(Path(p));need=lambda x,m:None if x else (_ for _ in ()).throw(ValueError(m))
rd=lambda p:json.loads(Path(p).read_text())
plan=rd('S01_R11_RECOVERY_PLAN.json');p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--repo',type=Path,required=True);p.add_argument('--jobs',type=Path,required=True);p.add_argument('--prior-jobs',type=Path,required=True);p.add_argument('--stock-jobs',type=Path,required=True);arg=p.parse_args();root=Path('JFCH03/S01');out=arg.out;need(not out.exists(),'fresh result folder');out.mkdir(parents=True)
e=os.environ;REPO='decadentnz03-svg/ro';BR='refs/heads/jax-family/de-ch-20270101/ep03-r11-540-recovery-53163753529';ORIG='22469af6a729cc993989ae5bf87b7b5c3d3c86e1';N='0866972239018b2b4337e20c8c92da05061b41328b9c23787c84a0521dfed127';RUN=53163753529;SRC='05acb9d2396d2bfea2790c73658cde6716e25ed40852de3a5a9be644bdb1d7fb';stock='f1ad2a83b6bb8fd737e4b6d36ef71b9ae4dd594a8445a1841ededfb55d391661'
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
def fresh(p,x):need(not p.exists(),'refuse overwrite');p.write_bytes(v1.data_bytes(x))
def check_manifest(d):
 x={}
 for line in (d/'SHA256SUMS').read_text().splitlines():
  h,n=line.split('  ',1);n=n.removeprefix('./');need('/'not in n and '\\'not in n and n not in x and (d/n).is_file()and H(d/n)==h,'exact immutable generated file sha or path');x[n]=h
 need(set(x)=={f.name for f in d.iterdir()if f.is_file()and f.name!='SHA256SUMS'},'actual generated extra/missing')
 return x
def png_row(f):
 with Image.open(f)as im:need(im.format=='PNG'and im.size==(540,960),'actual PNG size/format');im.verify()
 with Image.open(f)as im:return {'file':f.name,'bytes':f.stat().st_size,'sha256':H(f),'decoded_rgb_sha256':hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()}
need(e.get('GITHUB_ACTIONS')=='true'and e.get('RUNNER_ENVIRONMENT')=='github-hosted'and e.get('GITHUB_REPOSITORY')==REPO and e.get('GITHUB_REF')==BR and git('rev-parse','HEAD')==e['GITHUB_SHA'],'actual new standard GH context')
need(plan['purpose']=='historical_exact_run_only_review_recovery_no_render_no_stock_lock'and plan['repository']==REPO and plan['branch']==BR and plan['original_preview_run']==RUN and plan['original_preview_attempt']==1 and plan['original_preview_commit']==ORIG and plan['source_sha256']==SRC and plan['native_sha256']==N,'exact original source/run plan')
repo=rd(arg.repo);need(repo['full_name']==REPO and repo['private']is False and repo['visibility']=='public','exact public approved repo')
jobs=rd(arg.jobs)['jobs'];actual=[j for j in jobs if j['name']=='recovery-aggregate'and j['run_id']==int(e['GITHUB_RUN_ID'])and j['head_sha']==e['GITHUB_SHA']and j['runner_name']==e['RUNNER_NAME']and j['run_attempt']==int(e['GITHUB_RUN_ATTEMPT'])];need(len(actual)==1 and actual[0]['status']=='in_progress'and 'ubuntu-22.04'in actual[0]['labels'],'actual recovery only standard job')
oldjobs=rd(arg.prior_jobs)['jobs'];need(len(oldjobs)==5 and all(j['head_sha']==ORIG and j['run_id']==RUN and j['run_attempt']==1 and j['status']=='completed'and 'ubuntu-22.04'in j['labels']for j in oldjobs),'exact historical actual 5 terminal jobs')
oldagg=[j for j in oldjobs if j['id']==164663419303];need(len(oldagg)==1 and oldagg[0]['conclusion']=='failure'and plan['original_failed_aggregate_job']==oldagg[0]['id'],'retain historical actual failed aggregate')
# Exact original full current provider stock/scene style and all old immutable tools/input manifests, not a recovery production lock.
need(H(root/'review-plan.json')==plan['original_review_plan_sha256']=='028ed2c7b66a8e700ae1dd41c8bddd6f69144bd30684c50c51eec53ee45ed98b'and H('EP03_PREVIEW_TOOL_SHA256SUMS')==plan['original_tool_manifest_sha256']and H(root/'REVIEW_INPUTS_SHA256SUMS')==plan['original_input_manifest_sha256'],'exact original stock reviewed plan/manifests')
subprocess.run(['sha256sum','--check','EP03_PREVIEW_TOOL_SHA256SUMS'],check=True);subprocess.run(['sha256sum','--check','REVIEW_INPUTS_SHA256SUMS'],cwd=root,check=True)
review=rd(root/'review-plan.json');spec=rd(root/'spec.json');clock=rd(root/'source-clock.json');native=rd(root/'native.json')
need(H(root/'native.blend')==N and H(root/'native.json')==stock==review['current_full_stock_snapshot_sha256']and v1.profile(spec,clock)==(0,139)and clock['source_sha256']==SRC and native['frame_range']==[0,139]and all(clock['output_to_source_ordinal'][n]==2*n and clock['source_pts'][2*n]==512*n for n in range(140)),'original exact native/source clock')
oldstock=plan['original_stock_return'];need(oldstock==review['actual_current_stock_return']and oldstock['provider_run']==53160518970,'original actual stock binding')
prior=Path(oldstock['return_folder']);need(H(prior/'SHA256SUMS')==oldstock['manifest_sha256']and H(prior/'prepare-result.json')==oldstock['prepare_result_sha256'],'stock return actual hashes')
subprocess.run(['sha256sum','--check','SHA256SUMS'],cwd=prior,check=True);pr=rd(prior/'prepare-result.json');need(pr['native_sha256']==N and pr['native_evidence_sha256']==stock and pr['global_numerical_gate_ok']is True and pr['frames']==140 and pr['rendered_frames']==0,'original actual full stock provider')
sj=rd(arg.stock_jobs)['jobs'];need(len(sj)==5 and all(j['head_sha']==oldstock['workflow_commit']and j['run_id']==oldstock['provider_run']and j['run_attempt']==1 and j['status']=='completed'and j['conclusion']=='success'and 'ubuntu-22.04'in j['labels']for j in sj)and any(j['id']==oldstock['aggregate_job_id'] for j in sj),'actual original full stock jobs')
state=style.validate(root,spec,clock);need(state['fixed_sha256']==review['stock_fixed_sha256']and state['art_sha256']==review['stock_art_sha256'],'original current stock validate exact')
# Fetch exact old workflow parent and immutable return refs, all paths generated only; old core PNGs exactly retained by source index.
subprocess.run(['git','fetch','--no-tags','--depth=1','origin',ORIG],check=True);need(git('rev-parse','FETCH_HEAD')==ORIG,'exact original rendering commit')
cores=[];index=[];anchors={};returns=[]
with tempfile.TemporaryDirectory(dir=e['RUNNER_TEMP'],prefix='s01-recovery-')as td:
 t=Path(td)
 for sh in sorted(plan['exact_shards']):
  q=plan['exact_shards'][sh];rg=q['range'];j=[x for x in oldjobs if x['name']=='preview-shard-'+sh and x['id']==q['job_id']and x['runner_name']==q['runner_name']];need(len(j)==1 and j[0]['conclusion']=='success','actual original successful shard')
  got=q['ref'];cm=q['commit'];need(git('ls-remote','origin',got).split()[0]==cm,'old immutable shard ref changed')
  subprocess.run(['git','fetch','--no-tags','--depth=1','origin',got],check=True);need(git('rev-parse','FETCH_HEAD')==cm,'old actual return commit changed')
  parents=[x.split()[1]for x in git('cat-file','-p',cm).splitlines()if x.startswith('parent ')];need(parents==[ORIG],'wrong original generated parent')
  prefix=f'returned-preview-shards/{RUN}-1/{sh}/';paths=git('diff','--name-only',ORIG,cm).splitlines();need(paths and all(x.startswith(prefix)and '/'not in x[len(prefix):]for x in paths),'unexpected non-generated return changes')
  d=t/sh;d.mkdir()
  for f in paths:
   with (d/f[len(prefix):]).open('xb')as fp:subprocess.run(['git','show',f'{cm}:{f}'],stdout=fp,check=True)
  m=check_manifest(d);need(H(d/'SHA256SUMS')==q['manifest_sha256']and H(d/'preview-shard-receipt.json')==q['receipt_sha256']and H(d/'actual-render-lifecycle.json')==q['lifecycle_sha256']and H(d/'runtime.json')==q['runtime_sha256']and H(d/'review-admission.json')==q['admission_sha256'],'exact historical receipt pins')
  r=rd(d/'preview-shard-receipt.json');rt=rd(d/'runtime.json');a=rd(d/'review-admission.json');life=rd(d/'actual-render-lifecycle.json')
  need(r['native_sha256']==life['native_sha256']==N and r['source_sha256']==SRC and r['plan_sha256']==life['plan_sha256']==plan['original_review_plan_sha256']and r['current_full_stock_snapshot_sha256']==stock and r['range']==rg and r['shard']==sh and r['run_id']==rt['run_id']==RUN and r['job_id']==rt['job_id']==life['job_id']==q['job_id']and r['temp_resolution']==[540,960]and r['fps']=='30/1'and r['scope']=='REVIEW_ONLY_NO_V11_LOCK'and r['live_return_ref']==got,'wrong historical shard source/native/runtime receipt')
  need(rt['run_attempt']==1 and rt['commit']==ORIG and rt['runner_name']==q['runner_name']and rt['blender_binary_sha256']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'and rt['runner_environment']=='github-hosted','actual original runner identity')
  j0=[x for x in rd(d/'provider-current-job-readback.json')['jobs']if x['id']==q['job_id']and x['name']=='preview-shard-'+sh and x['run_id']==RUN and x['head_sha']==ORIG and x['runner_name']==q['runner_name']and x['status']=='in_progress'];need(len(j0)==1,'actual original in-progress provider record')
  need(rd(d/'provider-repository-readback.json')['full_name']==REPO and r['lifecycle_sha256']==q['lifecycle_sha256']and r['runtime_sha256']==q['runtime_sha256']and r['admission_sha256']==q['admission_sha256']and a['stock_fixed_sha256']==review['stock_fixed_sha256']and a['stock_art_sha256']==review['stock_art_sha256']and a['current_full_stock_style_validate_pass']is True,'exact actual prior source admission')
  required=sorted(set(range(rg[0],rg[1]+1))|{100});need(r['common_anchor_ordinal']==100 and r['rendered_ordinals']==life['rendered_ordinals']==required and [x['n']for x in r['rows']]==[x['n']for x in life['rows']]==required and life['native_unchanged']and life['temporary_resolution_percentage']==50,'exact immutable rendered coverage')
  for x,y in zip(r['rows'],life['rows']):
   n=x['n'];f=d/f'preview_{n:08d}.png';px=png_row(f)
   need(all(x[k]==v for k,v in px.items())and y['png_sha256']==px['sha256']and y['before_pre_post_after_same']and x['source_F']==y['source_F']==2*n and x['source_pts']==y['source_pts']==512*n and y['camera']==native['cinematic'][str(n)]['camera']['active'],'actual old source/PNG/lifecycle mismatch')
   if n==100:
    need(px['sha256']==q['anchor']['png_sha256']and px['decoded_rgb_sha256']==q['anchor']['decoded_rgb_sha256'],'exact approved anchor pixels changed');anchors[sh]=(f,px)
   if not rg[0]<=n<=rg[1]:continue
   cores.append(f);index.append({**x,'actual_shard':sh,'provider_job_id':j[0]['id'],'return_commit':cm,'return_ref':got,'lifecycle_camera':y['camera'],'actual_Misc':y['actual_visible_Misc'],'actual_caption_meshes':y['caption_meshes'],'actual_heart_meshes':y['heart_meshes']})
  returns.append({'shard':sh,'range':rg,'job_id':q['job_id'],'runner_name':q['runner_name'],'return_ref':got,'return_commit':cm,'manifest_sha256':q['manifest_sha256'],'receipt_sha256':q['receipt_sha256'],'terminal':'success'})
 need(len(cores)==140 and [r['n']for r in index]==list(range(140))and index[100]['actual_shard']=='02','all140 original assigned source cores, n100 retained actual 02')
 metrics=[]
 for x,y in itertools.combinations(sorted(anchors),2):
  with Image.open(anchors[x][0])as ia,Image.open(anchors[y][0])as ib:
   diff=ImageChops.difference(ia.convert('RGB'),ib.convert('RGB'));bands=diff.split();maximum=max(b.getextrema()[1]for b in bands);pix=ImageChops.lighter(ImageChops.lighter(bands[0],bands[1]),bands[2]);changed=540*960-pix.histogram()[0];fraction=changed/(540*960)
  expect=2711 if '02'in [x,y]else 0;need(changed==expect and maximum==(1 if expect else 0),'exact observed old anchor delta changed')
  metrics.append({'shards':[x,y],'max_channel_delta':maximum,'changed_pixels':changed,'changed_fraction':fraction})
 strict=len({x[1]['decoded_rgb_sha256']for x in anchors.values()})==1;oldbounded=all(x['max_channel_delta']<=1 and x['changed_fraction']<=.001 for x in metrics);rec=all(x['max_channel_delta']<=1 and x['changed_fraction']<=.006 for x in metrics)
 need(not strict and not oldbounded and rec and plan['anchor_scope']['run_only_root_authorized_fraction']==.006,'historical production/old diagnostic failures explicitly retained; exact run-only review recovery')
 fresh(out/'actual-common-anchor-diagnostic.json',{'schema':1,'original_provider_run':RUN,'source_ordinal':200,'output_ordinal':100,'source_pts':51200,'native_sha256':N,'strict_common_rgb_ok':strict,'original_bounded_review_only_common_rgb_ok':oldbounded,'exact_historical_run_only_recovery_anchor_ok':rec,'root_authorized_scope':plan['anchor_scope'],'all_pair_metrics':metrics,'actual_anchors':{k:v[1]for k,v in anchors.items()},'source_boundary_review':plan['approved_actual_boundary_review'],'scope':'Historical exact review recovery only. Strict/common old 0.1% FAIL preserved, no production lock or generalized policy change; all original core PNGs remain unchanged.'})
 ordered=t/'ordered-original-pngs';ordered.mkdir();mp4=out/'EP03_S01_R11_540p_review_mute.mp4'
 for n,(f,r)in enumerate(zip(cores,index)):
  need(r['n']==n and H(f)==r['sha256'],'old core before encode');dst=ordered/f'preview_{n:08d}.png';os.link(f,dst);need(H(dst)==r['sha256'],'hardlinked original changed')
 cmd=['ffmpeg','-hide_banner','-v','warning','-nostdin','-framerate','30','-start_number','0','-i',str(ordered/'preview_%08d.png'),'-frames:v','140','-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','18','-threads','2','-movflags','+faststart',str(mp4)]
 z=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(out/'encode.log').write_bytes(z.stdout);need(z.returncode==0 and mp4.is_file()and mp4.stat().st_size>0,'actual direct original PNG sequence encoder failed')
 fresh(out/'actual-preview-encode-method.json',{'method':'Original verified immutable numbered PNG hardlinks/image2; no render, reverse, mirror, filter, pixel replacement or image2pipe.','frames':140,'source_ordinals_chronological':True,'command':cmd})
 need(v1.probe_video(mp4)=={'size':[540,960],'frames':140,'fps':'30/1'},'actual exact 540 video profile')
 media=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_frames','-show_entries','stream=time_base,duration_ts:frame=best_effort_timestamp','-of','json',str(mp4)],text=True));stream,=media['streams'];pts=[int(x['best_effort_timestamp'])for x in media['frames']];tb=Fraction(stream['time_base']);duration_ticks=int(stream['duration_ts']);need(duration_ticks*tb==Fraction(140,30)and len(pts)==140 and all(t*tb==Fraction(n,30)for n,t in enumerate(pts)),'actual exact rational source chronology')
 audio=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','json',str(mp4)],text=True));need(not audio['streams'],'silent review only')
 fresh(out/'preview-frame-index.json',{'schema':1,'source_sha256':SRC,'native_sha256':N,'time_base':'1/15360','rows':index})
 fresh(out/'preview-receipt.json',{'schema':1,'source_sha256':SRC,'native_sha256':N,'plan_sha256':plan['original_review_plan_sha256'],'recovery_plan_sha256':H('S01_R11_RECOVERY_PLAN.json'),'current_full_stock_snapshot_sha256':stock,'stock_fixed_sha256':state['fixed_sha256'],'stock_art_sha256':state['art_sha256'],'review_only':True,'scene_stage_locked':False,'audio':'mute, actual de-CH voice and clean M&E pending','size':[540,960],'fps':'30/1','frames':140,'video_time_base':stream['time_base'],'video_duration_ticks':duration_ticks,'video_pts':pts,'scene_ordinals':[0,139],'mp4_name':mp4.name,'mp4_sha256':H(mp4),'frame_index_sha256':H(out/'preview-frame-index.json'),'common_anchor_sha256':H(out/'actual-common-anchor-diagnostic.json'),'strict_common_rgb_ok':False,'bounded_review_only_common_rgb_ok':False,'exact_historical_run_only_recovery_anchor_ok':True,'provider_run':RUN,'provider_attempt':1,'recovery_provider_run':int(e['GITHUB_RUN_ID']),'recovery_provider_job':actual[0]['id'],'original_failed_aggregate_job':164663419303,'shards':returns,'rendered_frames_in_recovery_job':0,'scope':'Historical actual renders recovered for motion REVIEW ONLY; full original source per-frame visual QA pending.'})
for src,n in [(arg.repo,'provider-repository-readback.json'),(arg.jobs,'provider-recovery-current-job-readback.json'),(arg.prior_jobs,'provider-original-terminal-jobs.json'),(arg.stock_jobs,'provider-stock-terminal-jobs.json')]:shutil.copy2(src,out/n)
(out/'SHA256SUMS').write_text(''.join(H(f)+'  '+f.name+'\n'for f in sorted(out.iterdir())if f.is_file()));check_manifest(out);print('Exact 140 actual original core frames recovery only, old gates FAIL retained, zero rendered in recovery.',flush=True)

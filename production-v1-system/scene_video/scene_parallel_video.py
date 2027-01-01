"""Actual GitHub 540p scene review-only orchestration. Stock full numeric/immutable input admission remains mandatory; no stock production raw or stage lock."""
import argparse,hashlib,json,os,re,subprocess,sys,tempfile,shutil,datetime,pathlib,gzip
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent));import v1,runner_policy as runners
H=lambda p:v1.digest(Path(p))
rd=lambda p:json.loads(Path(p).read_text())
def need(v,m):
 if not v:raise ValueError(m)
def wr(p,d):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v1.data_bytes(d))
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
def run(*args):subprocess.run([str(x)for x in args],check=True)
def tool(*args):return json.loads(subprocess.check_output([sys.executable,str(HERE.parent/'v1.py'),*map(str,args)],text=True))
def envplan(root):
 p=rd(root/'production-video-plan.json');e=os.environ
 need(p['schema']==1 and p['purpose']=='actual_full_scene_540p_review_only_not_v11_lock'and p['preview_resolution']==[540,960]and p['native_resolution']==[1080,1920]and p['episode']=='JFCH02'and p['scene']=='sky01'and p['range']==[0,169]and type(p['workers']) is int and 1<=p['workers']<=8 and p['repository']=='decadentnz03-svg/ro','bad exact scope')
 need(p['branch']=='refs/heads/jax-family/de-ch-20270101/ep02-c13-production-s01' and p['initial_return_ref_prefix']=='refs/heads/jax-family/de-ch-20270101/ep02-c13-render-initial-' and p['shard_return_ref_prefix']=='refs/heads/jax-family/de-ch-20270101/ep02-c13-render-return-','exact branch/prefix mismatch')
 need(type(p['stock_provider_run_id']) is int and p['stock_provider_run_id']>0 and p['stock_provider_attempt']==1 and all(re.fullmatch(r'[0-9a-f]{40}',p[k])for k in ('stock_provider_workflow_commit','stock_provider_return_commit')) and all(re.fullmatch(r'[0-9a-f]{64}',p[k])for k in ('native_sha256','source_clock_sha256','actual_full_stock_sha256','stock_provider_manifest_sha256','actual_capacity_jobs_sha256','physical_review_sha256','spec_sha256')),'bad prior immutable evidence references')
 need(p['stock_return_path']==f"returned-evidence/{p['stock_provider_run_id']}-{p['stock_provider_attempt']}" and p['actual_capacity_jobs_path']==p['stock_return_path']+'/provider-completed-shard-jobs.json','bad exact prior stock/capacity location')
 need(e.get('GITHUB_ACTIONS')=='true'and e.get('RUNNER_ENVIRONMENT')=='github-hosted'and e.get('GITHUB_REPOSITORY')==p['repository']and e.get('GITHUB_REF')==p['branch']and git('rev-parse','HEAD')==e['GITHUB_SHA'],'wrong real actual GitHub hosted context')
 need(H(root/'native.blend')==p['native_sha256']and H(root/'source-clock.json')==p['source_clock_sha256'] and H(root/'spec.json')==p['spec_sha256'] and H(root/'physical-assessment.json')==p['physical_review_sha256'],'exact native/source clock/spec/physical approval mutated')
 need(H(root.parent.parent/p['actual_capacity_jobs_path'])==p['actual_capacity_jobs_sha256'],'exact previous actual capacity evidence mutated')
 # Actual prior C12 stock receipts copied from exact returned provider evidence, no media/native duplicate.
 prior_c12={'provider-completed-shard-jobs.json':'02df899a2342b01e8d94b36ff20408b1198c59d6d5381fd6ca9cb4851c2fa6bb','prepare-result.json':'17c8b9a4a8906501b101ba581de5573773263c8642178e41d2ef92923346b82e','actual-runner-runtime.json':'3cbcdcee0784fe30648c5833de681d2d09ebc1e90c1b51eb3c9bf084f05993be','root-actual-jobs.json':'e98612f08358c6795d1ab4a0eb149515beb056b03aa76ab0388a416404c50424','SHA256SUMS':'010729bc0ebb2ccfb0cebb46a9d8e7fa2dc07b78c018f39ac5287ae2da8b4806'}
 need(p['c12_capacity_proof_sha256']==prior_c12 and p['c12_capacity_proof_dir']=='capacity-c12' and all(H(root/'capacity-c12'/k)==v for k,v in prior_c12.items()),'prior C12 actual provider proofs mutated')
 subprocess.run(['sha256sum','--check','VIDEO_TOOL_SHA256SUMS'],cwd=root.parent.parent,check=True)
 return p,e
def job_readback(path,p,e,name,terminal=False,runner=None):
 jobs=rd(path)['jobs'];v=[j for j in jobs if j.get('name')==name and j.get('head_sha')==e['GITHUB_SHA']and j.get('run_id')==int(e['GITHUB_RUN_ID'])and j.get('run_attempt')==int(e['GITHUB_RUN_ATTEMPT'])]
 need(len(v)==1,'actual current provider job not exactly one');j=v[0];need(type(j['id']) is int and j['id']>0 and 'ubuntu-22.04'in j['labels'],'not genuine standard hosted job')
 need(j['status']==('completed'if terminal else'in_progress')and(not terminal or j['conclusion']=='success'),'unexpected actual job state')
 if runner:need(j['runner_name']==runner,'actual runner identity wrong')
 return j
def ref(out,p):return {'path':p.relative_to(out).as_posix(),'sha256':H(p)}
def manifest(folder):
 files=sorted(x for x in folder.rglob('*')if x.is_file()and x!=folder/'SHA256SUMS')
 need(files and not any(x.is_symlink()or x.name=='.run.lock' or x.stat().st_size>95*1024*1024 for x in files),'unexpected generated lock/symlink or object exceeds Git transport safety limit')
 (folder/'SHA256SUMS').write_text(''.join(H(x)+'  '+x.relative_to(folder).as_posix()+'\n'for x in files))
def verify_manifest(folder):
 rows={}
 for line in (folder/'SHA256SUMS').read_text().splitlines():
  m=re.fullmatch(r'([0-9a-f]{64})  ([A-Za-z0-9_./-]+)',line);need(m,'bad exact return manifest');h,n=m.groups();n=n.removeprefix('./');q=Path(n)
  need(not q.is_absolute()and '..'not in q.parts and n not in rows and n!='SHA256SUMS','unsafe or duplicate path');rows[n]=h
 actual={x.relative_to(folder).as_posix()for x in folder.rglob('*')if x.is_file()and x!=folder/'SHA256SUMS'}
 need(set(rows)==actual and all(not x.is_symlink()for x in folder.rglob('*')),'incomplete or extra generated return')
 need(all(H(folder/n)==h for n,h in rows.items()),'generated return content SHA mismatch')
 return H(folder/'SHA256SUMS')
def fetch_generated(p,e,remote,prefix,dst,expected_commit=None):
 run('git','fetch','--no-tags','--depth=1','origin',remote)
 commit=git('rev-parse','FETCH_HEAD')
 if expected_commit:need(commit==expected_commit,'immutable remote checkpoint commit differs')
 parents=[x.split()[1]for x in git('cat-file','-p',commit).splitlines()if x.startswith('parent ')]
 need(parents==[e['GITHUB_SHA']],'generated-only return parent differs from exact job commit')
 paths=git('diff','--name-only',e['GITHUB_SHA'],commit).splitlines()
 need(paths and all(x.startswith(prefix+'/')for x in paths),'branch contains non-return modifications')
 dst.mkdir(parents=True,exist_ok=False)
 for x in paths:
  rel=Path(x[len(prefix)+1:]);need(not rel.is_absolute() and '..'not in rel.parts,'unsafe generated path')
  q=dst/rel;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb')as f:subprocess.run(['git','show',f'{commit}:{x}'],stdout=f,check=True)
 sha=verify_manifest(dst);return commit,sha
def runtime(root,p,e,provider,receipt_folder,name):
 j=job_readback(provider,p,e,name,runner=e['RUNNER_NAME']);exe=Path(shutil.which('blender')).resolve();need(H(exe)=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4','official Blender binary mismatch')
 version=subprocess.check_output(['blender','--version'],text=True).splitlines()[0];need(version=='Blender 4.3.2','actual Blender version mismatch')
 d={'repository':p['repository'],'branch':p['branch'],'workflow_commit':e['GITHUB_SHA'],'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'job_id':j['id'],'job_key':e['GITHUB_JOB'],'runner_name':j['runner_name'],'runner_environment':e['RUNNER_ENVIRONMENT'],'runner_labels':j['labels'],'blender_binary_sha256':H(exe),'blender_version':version}
 wr(receipt_folder/'actual-runtime.json',d);return d
def initial(args):
 root=args.root.resolve();p,e=envplan(root);out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
 repo=rd(args.repo);need(repo['full_name']==p['repository']and repo['private'] is False and repo['visibility']=='public','actual public standard repo unavailable')
 shutil.copy2(args.repo,out/'provider-repository.json');shutil.copy2(args.jobs,out/'provider-current-jobs.json')
 rt=runtime(root,p,e,args.jobs,out,'prepare-scene-job')
 # Actual prior full production stock returned by authenticated aggregate and locked source native.
 prev=root.parent.parent/p['stock_return_path'];need(verify_manifest(prev)==p['stock_provider_manifest_sha256'],'actual prior stock manifest differs')
 prior=rd(root/'actual-completed-provider-readback.json');need(prior['run_id']==p['stock_provider_run_id'] and prior['status']=='completed' and prior['conclusion']=='success' and prior['head_sha']==p['stock_provider_workflow_commit'] and prior['return_commit']==p['stock_provider_return_commit'] and prior['sha256sum_verified'] is True and prior['decoded_native_evidence_sha256']==p['actual_full_stock_sha256'] and prior['actual_ordinals']==list(range(170)),'actual terminal root/provider stock readback differs')
 report=rd(prev/'prepare-result.json');need(report['global_numerical_gate_ok'] is True and report['native_sha256']==p['native_sha256'] and report['native_evidence_sha256']==p['actual_full_stock_sha256'] and report['frames']==170 and report['rendered_frames']==0 and len(report['shards'])==4,'actual prior full clean stock scope not complete')
 parents=[x.split()[1]for x in git('cat-file','-p',e['GITHUB_SHA']).splitlines()if x.startswith('parent ')];need(parents==[p['stock_provider_return_commit']],'current render inputs not direct child of exact stock provider return')
 chunks=sorted(prev.glob('native.json.gz.part-*'));need(chunks,'actual full stock parts missing')
 joined=out/'previous-stock.json.gz'
 with joined.open('wb')as z:
  for q in chunks:
   with q.open('rb')as f:shutil.copyfileobj(f,z)
 with gzip.open(joined,'rb')as z,(root/'native-actual.json').open('xb')as f:shutil.copyfileobj(z,f)
 joined.unlink();need(H(root/'native-actual.json')==p['actual_full_stock_sha256'],'actual full170 provider snapshot differs')
 subprocess.run(['sha256sum','--check','VIDEO_INPUTS_SHA256SUMS'],cwd=root,check=True)
 auth=rd(root/'free-authorization.json');need(auth['root_id']=='/root'and auth['free_authorized']is True and auth['repository']==p['repository']and auth['branch']==p['branch']and auth['max_free_parallel_jobs']==p['workers'] and auth['native_sha256']==p['native_sha256'] and auth['actual_full_stock_sha256']==p['actual_full_stock_sha256'] and auth['owner_base_still_approved'] is True and auth['global_project_parallel_cap']==20,'no exact root capacity allocation')
 # Root has named the actual prior successful standard jobs that demonstrate the available lanes.
 # Evidence already independently verified from actual provider readback returned with stock, not a fabricated current runner ID.
 need(args.capacity_jobs.resolve()==(root.parent.parent/p['actual_capacity_jobs_path']).resolve() and H(args.capacity_jobs)==p['actual_capacity_jobs_sha256'],'current capacity readback path/SHA differs')
 c12=root/'capacity-c12';r12=rd(c12/'prepare-result.json');rt12=rd(c12/'actual-runner-runtime.json');j12=rd(c12/'root-actual-jobs.json')
 need(r12['global_numerical_gate_ok'] is True and r12['frames']==170 and r12['rendered_frames']==0 and r12['native_sha256']=='f40e9336461c7875380bb229fbb64dbee948394086f496af35a882e0d17a0a05'and r12['native_evidence_sha256']=='89f33d1e31d8b2d300d969267fb312926846fcc4fe2f0809f189b4e43c505485'and rt12['run']=='53157333370' and rt12['attempt']=='1' and rt12['commit']=='5f40ee136970e26fbbbd8e29fe2c4259f2366fb7' and rt12['blender_binary_sha256']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'and len(j12)==5 and all(j['run_id']==53157333370 and j['status']=='completed' and j['conclusion']=='success' for j in j12),'prior authentic C12 terminal capacity proof mismatch')
 sources=[(rd(args.capacity_jobs)['jobs'],report,p['stock_provider_run_id'],p['stock_provider_workflow_commit'],p['stock_provider_attempt']),(rd(c12/'provider-completed-shard-jobs.json')['jobs'],r12,53157333370,'5f40ee136970e26fbbbd8e29fe2c4259f2366fb7',1)]
 ids=set(auth['capacity_verified_job_ids']);seen=[]
 need(len(ids)==p['workers'] and len(auth['capacity_verified_job_ids'])==p['workers'],'capacity allocation must contain exact distinct actual job IDs')
 for rows,reportx,run_id,head,attempt in sources:
  for j in rows:
   if j['id'] in ids:
    need(j['status']=='completed'and j['conclusion']=='success' and 'ubuntu-22.04'in j['labels']and j['runner_name'] and j['run_id']==run_id and j['head_sha']==head and j['run_attempt']==attempt and any(x['terminal_job_id']==j['id'] and x['runner_name']==j['runner_name'] and x['terminal_status']=='completed' and x['terminal_conclusion']=='success' for x in reportx['shards']),'prior actual capacity job not verified current standard completed')
    seen.append(j)
 need(len(seen)==p['workers'] and {x['id']for x in seen}==ids and len({x['runner_name']for x in seen})==p['workers'],'insufficient verified standard prior capacity; coordinator must choose actual available allocation')
 shutil.copy2(args.capacity_jobs,out/'actual-prior-c13-capacity-jobs.json');shutil.copy2(root/'free-authorization.json',out/'free-authorization.json');shutil.copytree(c12,out/'prior-c12-capacity')
 wr(out/'capacity-provider-evidence.json',{'scope':'C12+C13 actual successful standard completed jobs and authenticated current init job; root confirmed project current free allocation max20, not a guarantee of immediately queued slots.','prior_verified_actual_jobs':seen,'actual_current_init_job':rt,'prior_c13_job_readback':ref(out,out/'actual-prior-c13-capacity-jobs.json'),'prior_c12_job_readback':ref(out,out/'prior-c12-capacity/provider-completed-shard-jobs.json'),'current_job_readback':ref(out,out/'provider-current-jobs.json')})
 wr(out/'capacity.json',{'schema':1,'fixture_test_only':False,'backend':'github_actions','free_authorized':True,'capacity_verified':True,'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root_id':'/root','repository':p['repository'],'workflow_commit':e['GITHUB_SHA'],'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'max_free_parallel_jobs':p['workers'],'provider_capacity_evidence':ref(out,out/'capacity-provider-evidence.json'),'authorization_evidence':ref(out,out/'free-authorization.json')})
 init=tool('init',root);wr(out/'stock-init-receipt.json',init)
 part=tool('runner-partition',root,out/'capacity.json',out/'runner-plan.json','--workers',p['workers']);wr(out/'partition-receipt.json',part)
 ck=tool('checkpoint',root,out/'checkpoint','initial');wr(out/'initial-checkpoint-receipt.json',ck)
 lock=out/'checkpoint/.run.lock'
 if lock.exists():lock.unlink()
 need(ck['verified']==0 and ck['missing']==[[0,169]],'current job unexpectedly contained previous raw pixels')
 manifest(out);print('Actual stock init/partition and checkpoint staged',ck['manifest_sha256'])
def preview_rows(folder,restored,params,lifecycle):
 from PIL import Image
 import math
 need(lifecycle['schema']==1 and lifecycle['purpose']==params['purpose'] and lifecycle['native_sha256']==params['native_sha256']==H(restored/'native.blend') and lifecycle['stock_job_sha256']==params['stock_job_sha256']==H(restored/'job.json') and lifecycle['stock_snapshot_sha256']==params['stock_snapshot_sha256']==H(restored/'native-actual.json') and lifecycle['runtime_sha256']==params['runtime_sha256']==H(folder/'actual-runtime.json') and lifecycle['binding_sha256']==params['binding_sha256']==H(folder/'runner-binding.json'),'actual preview lifecycle evidence differs')
 clock=rd(restored/'source-clock.json');need(H(restored/'source-clock.json')==params['source_clock_sha256'],'preview source clock differs')
 stock=rd(restored/'native-actual.json');rows=lifecycle['frames'];allowed=params['allowed_ordinals'];need(list(map(int,rows))==allowed or set(map(int,rows))==set(allowed),'wrong actual frame lifecycle ordinals')
 actual={q.name for q in (folder/'preview-frames').iterdir()};need(actual=={f'preview_{n:08d}.png' for n in allowed},'wrong actual preview file set')
 result={}
 for n in allowed:
  r=rows[str(n)];src=clock['output_to_source_ordinal'][n];expected=stock['cinematic'][str(n)]['camera'];q=folder/'preview-frames'/f'preview_{n:08d}.png'
  need(r['ordinal']==n and r['blender_frame']==n+1 and r['source_ordinal']==src and r['source_pts']==clock['source_pts'][src] and r['time_base']==clock['time_base'] and r['camera_before']==r['camera_after']==r['render_pre']==r['render_post'],'actual preview frame source/camera lifecycle mismatch')
  ca=r['camera_before'];need(ca['frame']==n+1 and ca['camera']==expected['active'] and ca['type']==expected['type'] and ca['engine']=='CYCLES' and ca['resolution']==[1080,1920] and ca['resolution_percentage']==50 and math.dist(ca['position'],expected['position'])<1e-5 and math.dist(ca['forward'],expected['forward'])<1e-5 and math.dist(ca['up'],expected['up'])<1e-5 and abs(ca['lens']-expected['lens'])<1e-5,'actual preview camera vs full native source stock differs')
  need(r['filename']==q.name and r['file_sha256']==H(q) and r['bytes']==q.stat().st_size,'actual preview raw file changed')
  with Image.open(q)as im:
   im.load();need(im.size==(540,960) and im.mode=='RGB','actual preview decoded size/mode differs');rgb=hashlib.sha256(im.tobytes()).hexdigest()
  result[n]={'file_sha256':H(q),'decoded_rgb_sha256':rgb}
 return result
def worker(args):
 root=args.root.resolve();p,e=envplan(root);out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
 sh=args.shard;need(re.fullmatch(r'shard-\d\d',sh),'bad shard')
 shutil.copy2(args.jobs,out/'provider-current-jobs.json');rt=runtime(root,p,e,args.jobs,out,'render-'+sh)
 with tempfile.TemporaryDirectory(dir=e['RUNNER_TEMP'],prefix=sh+'-')as temp:
  temp=Path(temp);store=temp/'verified-remote-init';commit,ms=fetch_generated(p,e,args.initial_ref,args.initial_prefix,store,args.initial_commit)
  ck=rd(store/'initial-checkpoint-receipt.json');need(ck['manifest_sha256']==args.initial_manifest and ck['verified']==0 and ck['missing']==[[0,169]],'initial checkpoint SHA/clean scope differs')
  plan=store/'runner-plan.json';need(H(plan)==args.plan_sha,'partition SHA differs')
  restored=temp/'job';rr=tool('restore',store/'checkpoint',restored,'initial',args.initial_manifest)
  wr(out/'remote-initial-restore.json',{'provider':'github_repository','actual_initial_commit':commit,'verified_return_sha256':ms,'restored':rr,'manifest_sha256':args.initial_manifest,'actual_remote_before_render':True})
  v=rd(plan);need(sh in v['shards'],'unallocated shard')
  wr(out/'runner-proof.json',{'fixture_test_only':False,'provider':'github_actions','shard':sh,'plan_sha256':args.plan_sha,'repository':p['repository'],'workflow_commit':e['GITHUB_SHA'],'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'job_id':rt['job_id'],'job_key':e['GITHUB_JOB'],'runner_name':rt['runner_name'],'status':'in_progress','job_evidence':ref(out,out/'provider-current-jobs.json')})
  # Stock job/partition are exact numerical admission and common-core allocation only. 540p isn't stock V1.1 raw.
  j=v1.load_job(restored,verify_tools=True);need(H(restored/'job.json')==ck['job_sha256'] if 'job_sha256'in ck else rr['job_sha256']==H(restored/'job.json'),'restored immutable stock job mismatch')
  bind,allowed=runners.binding(plan,sh,out/'runner-proof.json',H(restored/'job.json'),j['spec']['output_ordinals'],False)
  wr(out/'runner-binding.json',bind)
  params={'schema':1,'purpose':p['purpose'],'native_sha256':p['native_sha256'],'source_clock_sha256':p['source_clock_sha256'],'stock_snapshot_sha256':p['actual_full_stock_sha256'],'stock_job_sha256':H(restored/'job.json'),'plan_sha256':H(plan),'runtime_sha256':H(out/'actual-runtime.json'),'binding_sha256':H(out/'runner-binding.json'),'allowed_ordinals':sorted(allowed),'resolution':[540,960]}
  wr(out/'preview-worker-plan.json',params)
  with (out/'blender.log').open('wb')as log:
   proc=subprocess.run(['blender','--disable-autoexec','-b',str(restored/'native.blend'),'-t','2','--python-exit-code','1','--python',str(HERE/'scene_preview_blender.py'),'--',str(restored),str(out)],stdout=log,stderr=subprocess.STDOUT)
  need(proc.returncode==0,'actual 540p preview Blender failed; no accepted output')
  v1.load_job(restored,verify_tools=True)
  actual=rd(out/'actual-preview-lifecycle.json')
  frames=preview_rows(out,restored,params,actual)
  receipt=runners.seal(bind,frames);wr(out/'actual-runner-receipt.json',receipt)
  wr(out/'worker-preview-receipt.json',{'schema':1,'scope':'REVIEW_ONLY_540P_NO_STOCK_RAW_NO_STAGE_LOCK','actual_frame_count':len(frames),'frame_ordinals':sorted(frames),'stock_job_sha256':H(restored/'job.json'),'lifecycle_sha256':H(out/'actual-preview-lifecycle.json'),'render_report_sha256':H(out/'actual-runner-receipt.json')})
 manifest(out)
def aggregate(args):
 root=args.root.resolve();p,e=envplan(root);out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
 shutil.copy2(args.jobs,out/'provider-terminal-jobs.json')
 # Current actual aggregate standard hosted job + exact terminal shard jobs verified independently.
 runtime(root,p,e,args.jobs,out,'aggregate-scene-picture')
 with tempfile.TemporaryDirectory(dir=e['RUNNER_TEMP'],prefix='aggregate-scene-')as temp:
  temp=Path(temp);init_store=temp/'verified-initial';initcommit,initsha=fetch_generated(p,e,args.initial_ref,args.initial_prefix,init_store,args.initial_commit)
  plan=init_store/'runner-plan.json';need(H(plan)==args.plan_sha,'wrong partition SHA')
  q=rd(plan);restored=temp/'final-job';tool('restore',init_store/'checkpoint',restored,'initial',args.initial_manifest)
  results={};receipts={};paths={};lifecycles={}
  for sh in sorted(q['shards']):
   refname=p['shard_return_ref_prefix']+e['GITHUB_RUN_ID']+'-'+e['GITHUB_RUN_ATTEMPT']+'-'+sh;prefix='returned-render-shards/'+e['GITHUB_RUN_ID']+'-'+e['GITHUB_RUN_ATTEMPT']+'/'+sh
   folder=temp/('remote-'+sh);commit,ms=fetch_generated(p,e,refname,prefix,folder)
   terminal=job_readback(args.jobs,p,e,'render-'+sh,terminal=True)
   r=rd(folder/'actual-runner-receipt.json');rt=rd(folder/'actual-runtime.json');ctx=r['binding']['run']
   prior=rd(folder/'remote-initial-restore.json');need(prior['actual_initial_commit']==initcommit and prior['manifest_sha256']==args.initial_manifest and prior['verified_return_sha256']==initsha and prior['actual_remote_before_render'] is True,'worker did not restore exact previously remote initial')
   running=rd(folder/'runner-proof.json');need(r['binding']['proof_sha256']==H(folder/'runner-proof.json') and r['binding']['job_evidence_sha256']==H(folder/'provider-current-jobs.json') and running['job_id']==terminal['id'] and running['runner_name']==terminal['runner_name'] and running['plan_sha256']==args.plan_sha,'actual prior running proof differs')
   job_readback(folder/'provider-current-jobs.json',p,e,'render-'+sh,runner=terminal['runner_name'])
   need(ctx['job_id']==terminal['id']==rt['job_id']and ctx['runner_name']==terminal['runner_name']==rt['runner_name']and ctx['workflow_commit']==e['GITHUB_SHA']and ctx['run_id']==int(e['GITHUB_RUN_ID'])and ctx['run_attempt']==int(e['GITHUB_RUN_ATTEMPT']),'terminal provider vs actual shard receipt mismatch')
   params=rd(folder/'preview-worker-plan.json');binding=rd(folder/'runner-binding.json');need(binding==r['binding'] and params['plan_sha256']==H(plan) and params['allowed_ordinals']==sorted(runners.expand(q['shards'][sh]['core'])|{q['shards'][sh]['anchor']}),'worker actual preview scope differs')
   life=rd(folder/'actual-preview-lifecycle.json');frames=preview_rows(folder,restored,params,life)
   need(r==runners.seal(binding,frames),'actual worker receipt differs from independently decoded 540p pixels')
   wrp=rd(folder/'worker-preview-receipt.json');need(wrp['render_report_sha256']==H(folder/'actual-runner-receipt.json') and wrp['lifecycle_sha256']==H(folder/'actual-preview-lifecycle.json') and wrp['frame_ordinals']==sorted(frames) and wrp['actual_frame_count']==len(frames) and wrp['scope']=='REVIEW_ONLY_540P_NO_STOCK_RAW_NO_STAGE_LOCK','actual worker preview receipt wrong')
   a=out/f'{sh}-artifact-readback.json';wr(a,{'provider':'github_repository','ref':refname,'verified_remote_commit':commit,'manifest_sha256':ms,'actual_worker_receipt_sha256':H(folder/'actual-runner-receipt.json'),'actual_lifecycle_sha256':H(folder/'actual-preview-lifecycle.json'),'actual_remote_full_preview_ordinal_count':len(frames)})
   results[sh]={'provider':'github_actions','status':'completed','conclusion':'success','run':ctx,'receipt_sha256':H(folder/'actual-runner-receipt.json'),'provider_readback_evidence':ref(out,out/'provider-terminal-jobs.json'),'artifact_readback_evidence':ref(out,a)}
   receipts[sh]={**r,'receipt_sha256':H(folder/'actual-runner-receipt.json')};paths[sh]=folder/'preview-frames';lifecycles[sh]=life
  respath=out/'provider-results.json';wr(respath,{'schema':1,'fixture_test_only':False,'plan_sha256':H(plan),'root_id':'/root','jobs':results})
  owner,origins=runners.verify_provider_results(plan,respath,receipts,H(restored/'job.json'),[0,169],False)
  need(set(owner)==set(range(170)),'actual current review preview union incomplete')
  frames={n:paths[owner[n]]/f'preview_{n:08d}.png' for n in range(170)}
  records={str(n):{'file_sha256':H(frames[n]),'decoded_rgb_sha256':receipts[owner[n]]['frames'][str(n)]['rgb_sha256'],'actual_camera_lifecycle':lifecycles[owner[n]]['frames'][str(n)],'actual_provider_origin':origins[n]}for n in range(170)}
  wr(out/'exact-preview-ordinal-provenance.json',{'schema':1,'scope':'actual 540p review-only 170 original-camera pictures; stock production raw and V1.1 approval absent','stock_job_sha256':H(restored/'job.json'),'frames':records})
  preview=out/'scene-preview-540x960.mp4'
  with (out/'preview-encode.log').open('wb')as log:
   proc=subprocess.Popen(['ffmpeg','-hide_banner','-v','warning','-nostdin','-f','image2pipe','-framerate','30','-c:v','png','-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','18','-threads','2','-video_track_timescale','30000','-movie_timescale','48000','-movflags','+faststart',str(preview)],stdin=subprocess.PIPE,stdout=log,stderr=log)
   try:
    with proc.stdin:
     for n in range(170):
      need(H(frames[n])==records[str(n)]['file_sha256'],'preview PNG mutated before encode')
      with frames[n].open('rb')as f:shutil.copyfileobj(f,proc.stdin)
   finally:code=proc.wait()
   need(code==0,'exact raw preview encode failed')
  pp=v1.probe_video(preview);need(pp=={'size':[540,960],'frames':170,'fps':'30/1'},'preview wrong source timing/size')
  audio=subprocess.check_output(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','json',str(preview)],text=True);need(json.loads(audio)['streams']==[],'unexpected preview audio')
  wr(out/'preview-receipt.json',{**pp,'preview_sha256':H(preview),'stock_job_sha256':H(restored/'job.json'),'native_sha256':p['native_sha256'],'actual_full_stock_sha256':p['actual_full_stock_sha256'],'ordinal_provenance_sha256':H(out/'exact-preview-ordinal-provenance.json'),'verified_actual_common_RGB_witness':next(iter({v['common_rgb_witness']for v in origins.values()})),'independent_shards':len(receipts),'scope':'Actual 540p review-only scene preview, all170 exact original camera/source-clock frames, producer and A5 full paired source QA pending. No stock production raw or V1.1 lock/episode final.'})
  shutil.copy2(plan,out/'runner-plan.json')
 manifest(out)
def main():
 a=argparse.ArgumentParser();a.add_argument('mode',choices=['initial','worker','aggregate']);a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--jobs',type=Path,required=True)
 for k in ('repo','capacity-jobs'):a.add_argument('--'+k,type=Path)
 for k in ('shard','initial-ref','initial-prefix','initial-commit','initial-manifest','plan-sha'):a.add_argument('--'+k)
 o=a.parse_args();{'initial':initial,'worker':worker,'aggregate':aggregate}[o.mode](o)
if __name__=='__main__':main()

"""Orchestration only: real provider identity and capacity, never fake runner receipts."""
import json,hashlib,sys,os,datetime
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
phase=sys.argv[1];p=Path(sys.argv[2]);p.mkdir(exist_ok=True,parents=True)
e=os.environ;repo_id='decadentnz03-svg/ro';ref_id='refs/heads/jax-family/de-ch-20270101/ep02-active12-s01'
assert e.get('GITHUB_ACTIONS')=='true' and e.get('RUNNER_ENVIRONMENT')=='github-hosted' and e.get('GITHUB_REPOSITORY')==repo_id and e.get('GITHUB_REF')==ref_id
jobs=json.loads((p/'job-provider-readback.json').read_text())
matches=[j for j in jobs['jobs'] if j['name']==e['GITHUB_JOB'] and j['runner_name']==e['RUNNER_NAME'] and j['status']=='in_progress']
assert len(matches)==1 and int(matches[0]['id'])>0;job=matches[0];assert job.get('head_sha',e['GITHUB_SHA'])==e['GITHUB_SHA']
auth=json.loads((p/'free-authorization.json').read_text());assert auth['root_id']=='/root' and auth['free_authorized'] is True and auth['repository']==repo_id and auth['branch']==ref_id and auth['max_free_parallel_jobs']==1
repo=json.loads((p/'repo-provider-readback.json').read_text());assert repo['full_name']==repo_id and repo['private'] is False
def ref(n):return {'path':n,'sha256':sha(p/n)}
cam={'repository':repo_id,'workflow_commit':e['GITHUB_SHA'],'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT'])}
if phase=='capacity':
 dump(p/'capacity-provider-evidence.json',{'schema':1,'current_authenticated_job':job,'github_hosted_standard_runner':True,'actual_runner_name':e['RUNNER_NAME'],'public_repo_verified':True,'prior_stock_collect_receipt':auth['prior_verified_prepare'],'repo_readback':ref('repo-provider-readback.json'),'job_readback':ref('job-provider-readback.json'),'scope':'ONE current actual standard public GH-hosted job, authorized free runner only; no premium or concurrent allocation.'})
 dump(p/'capacity.json',{'schema':1,'fixture_test_only':False,'backend':'github_actions','free_authorized':True,'capacity_verified':True,'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root_id':'/root',**cam,'max_free_parallel_jobs':1,'provider_capacity_evidence':ref('capacity-provider-evidence.json'),'authorization_evidence':ref('free-authorization.json')})
elif phase=='proof':
 dump(p/'runner-proof.json',{'fixture_test_only':False,'provider':'github_actions','shard':'shard-01','plan_sha256':sha(p/'runner-plan.json'),**cam,'job_id':job['id'],'job_key':e['GITHUB_JOB'],'runner_name':e['RUNNER_NAME'],'status':job['status'],'job_evidence':ref('job-provider-readback.json')})
else:raise ValueError('unknown orchestration phase')

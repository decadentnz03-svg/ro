"""Acceptance contract for EP02. Checking a receipt cannot replace a human review or grant approval.
No owner messages/reference frames need to be copied into the repo: use an anonymized review date and verdict.
"""
import re
def check(data):
 g=data.get('environment_golden',{})
 def required(ok,why):
  if not ok:raise ValueError('Environment golden: '+why)
 required(g.get('style_spec')=='1.0','STYLE-SPEC 1.0 evidence required')
 required(type(g.get('run_id')) is int and g['run_id']>0,'positive GitHub Actions run ID required')
 required(bool(re.fullmatch(r'[0-9a-f]{40}',g.get('commit',''))),'exact rendering commit required')
 owner = g.get('owner_look_approved') is True and bool(re.fullmatch(r'20\d{2}-\d{2}-\d{2}',g.get('owner_review_date','')))
 delegated = g.get('review_authority')=='user_delegated_one_round' and g.get('self_review_approved') is True and bool(g.get('independent_reviewer')) and g.get('owner_personally_reviewed') is False
 required(owner or delegated,'record actual review by owner OR the specifically delegated one-round review; never claim personal owner viewing')
 required(g.get('empty_environment') is True,'golden must exclude rigs')
 rows=g.get('checks',{});ids={f'FR-{i:03d}' for i in range(1,13)};required(set(rows)==ids,'report all twelve criteria exactly once')
 for code in sorted(ids):
  row=rows[code];required(isinstance(row,dict),'invalid check '+code);v=row.get('status')
  required(v=='PASS' or (v=='N/A' and code=='FR-005'),code+' is not accepted or has no permitted nonapplicability')
  required(isinstance(row.get('evidence'),str) and len(row['evidence'].strip())>=16,code+' needs observable evidence; no generic green check')
  if v=='N/A':required('asphalt' in row['evidence'].casefold() or 'nhựa đường' in row['evidence'].casefold(),'specify absence of asphalt in the station shot')
 h=g.get('sha256',{});required(set(h)>={'ab_control','start','middle','end','motion'},'A/B, all three time samples and motion evidence are mandatory')
 digests=[h[k] for k in ('ab_control','start','middle','end','motion')];required(all(isinstance(v,str) and re.fullmatch(r'[0-9a-f]{64}',v) for v in digests) and len(set(digests))==5,'each media file requires its own verified SHA256')
 required(type(g.get('still_artifact_id')) is int and type(g.get('motion_artifact_id')) is int and g['still_artifact_id']>0 and g['motion_artifact_id']>0,'exact renderer evidence artifacts required')
 return True

def verify_github_receipt(data):
 """Verify the recorded run and the actual named bytes. Only invoked by the downstream GitHub Actions approval job."""
 import urllib.request,urllib.parse,os,json,zipfile,io,hashlib
 g=data['environment_golden'];repo=os.environ.get('GITHUB_REPOSITORY');token=os.environ.get('GITHUB_TOKEN')
 if repo!='decadentnz03-svg/ro' or not token:raise ValueError('Cannot independently verify the GitHub evidence for this repo')
 api='https://api.github.com/repos/'+repo
 class StripOnHostChange(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,req,fp,code,msg,headers,newurl):
   origin=urllib.parse.urlsplit(req.full_url);target=urllib.parse.urlsplit(newurl)
   if target.scheme!='https':raise ValueError('HTTPS required for Actions artifacts')
   nr=super().redirect_request(req,fp,code,msg,headers,newurl)
   if nr and origin.netloc!=target.netloc:nr.remove_header('Authorization')
   return nr
 opener=urllib.request.build_opener(StripOnHostChange())
 def get(path,limit=1200000):
  req=urllib.request.Request(api+path,headers={'User-Agent':'EP02-Environment-Receipt/1.0','Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'})
  with opener.open(req,timeout=45) as f:b=f.read(limit+1)
  if len(b)>limit:raise ValueError('Unexpected evidence payload size')
  return b
 run=json.loads(get('/actions/runs/'+str(g['run_id'])))
 if run.get('head_branch')!='roblox/episode-02-door' or run.get('head_sha')!=g['commit'] or run.get('status')!='completed' or run.get('conclusion')!='success':raise ValueError('Wrong branch/commit or incomplete GH run')
 if run.get('path')!='.github/workflows/episode02-golden.yml':raise ValueError('Evidence must come from the actual environment renderer')
 rid=str(g['run_id']);arts=json.loads(get('/actions/runs/'+rid+'/artifacts?per_page=100'))['artifacts']
 for name,idkey,files in [('stills','still_artifact_id',{'ab_control':'A-control-same-camera.png','start':'B-golden-001.png','middle':'B-golden-034.png','end':'B-golden-067.png'}),('motion','motion_artifact_id',{'motion':'ga-deo-may-khong-nguoi.mp4'})]:
  art=next((a for a in arts if a.get('id')==g[idkey]),None)
  if not art or art.get('expired') or art.get('name')!='EP02-environment-golden-'+name+'-'+rid:raise ValueError('Missing exact '+' / '.join([name,rid])+' evidence artifact')
  b=get('/actions/artifacts/'+str(g[idkey])+'/zip',50_000_000);sha=(art.get('digest') or '').removeprefix('sha256:')
  if sha and sha!=hashlib.sha256(b).hexdigest():raise ValueError('Artifact digest mismatch')
  with zipfile.ZipFile(io.BytesIO(b)) as z:
   if len(z.namelist())!=len(set(z.namelist())) or sum(q.file_size for q in z.infolist())>125_000_000:raise ValueError('Invalid artifact layout or size')
   if z.read('commit.txt').decode().strip()!=g['commit'] or not z.read('run.txt').decode().strip().endswith('/actions/runs/'+rid):raise ValueError('Artifact claims wrong run/commit')
   for k,filename in files.items():
    if hashlib.sha256(z.read(filename)).hexdigest()!=g['sha256'][k]:raise ValueError('Wrong verified '+k+' bytes')
   geo=json.loads(z.read('geometry.json'))
   if geo.get('no_people') is not True or geo.get('blender')!='4.3.2' or str(geo.get('run'))!=rid or geo.get('commit')!=g['commit']:raise ValueError('Invalid environment geometry receipt')
   if name=='stills' and geo.get('actual_clay_to_beauty_linear_rgb_mean_abs',0)<=.018:raise ValueError('Clay diagnostic was not actually proven different')
   if name=='motion':
    streams=json.loads(z.read('streams.json'))['streams'];v=next((s for s in streams if s.get('codec_type')=='video'),{})
    if not (int(v.get('nb_frames',0))==67 and v.get('r_frame_rate')=='24/1'):raise ValueError('Native renderer timing evidence missing')
 return True

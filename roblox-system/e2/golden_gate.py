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
 required(g.get('owner_look_approved') is True and bool(re.fullmatch(r'20\d{2}-\d{2}-\d{2}',g.get('owner_review_date',''))),'wait for actual owner review of this no-character environment')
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

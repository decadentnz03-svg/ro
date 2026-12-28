"""Print a bounded render matrix only after the project records concrete approval for this phase."""
import json,sys
from pathlib import Path
e=Path(__file__).parent
path=e/'review-request.json';r=json.loads(path.read_text())
if r.get('episode')!=2 or r.get('phase') not in {'place-qa','final'}:raise ValueError('EP2 review phase is required')
# No approved-place or final work may start until the latest environment acceptance exists.
from golden_gate import check as check_empty_environment,verify_github_receipt
import os
check_empty_environment(r)
if os.getenv('GITHUB_ACTIONS')=='true':verify_github_receipt(r)
for key in ('style','voice','first_place'):
 if not isinstance(r.get('approved',{}).get(key),str) or len(r['approved'][key].strip())<3:raise ValueError(f'Requires real review note for {key}')
shots=r.get('shots'); assert isinstance(shots,list) and len(shots)==len(set(shots)) and all(type(i) is int and 1<=i<=59 for i in shots) and len(shots)>0
if r['phase']=='final':
 if sorted(shots)!=list(range(1,60)) or not r.get('all_shots_visual_qa') or not r.get('final_approval'):raise ValueError('Full render requires reviewed start/mid/end and explicit final approval')
if r['phase']=='place-qa':
 chunks=[shots[i:i+4] for i in range(0,len(shots),4)];rows=[{'group':f'{i:03}','shots':','.join(map(str,c)),'first':0,'last':0} for i,c in enumerate(chunks)]
else:
 if not r.get('benchmark_and_resource_note'):raise ValueError('Record actual benchmark and acceptable cost before full final')
 plan=json.loads((e/'cue/plan.json').read_text());rows=[]
 for i in shots:
  z=plan['shots'][i-1];n=z['frame_out']-z['frame_in']+1
  for f in range(1,n+1,36):rows.append({'group':f'{len(rows):03}','shots':str(i),'first':f,'last':min(n,f+35)})
 assert len(rows)<=256
matrix={'include':rows}
print('matrix='+json.dumps(matrix,separators=(',',':')));print('phase='+r['phase'])

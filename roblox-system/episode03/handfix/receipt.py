"""Gomit receipt/hash exacts des seuls segments corrigés. Ne contient pas les assets privés."""
import sys,json,os,hashlib
from pathlib import Path
p=Path(sys.argv[1]);dest=Path(sys.argv[2]);q=json.loads((Path(__file__).resolve().parent/'request.json').read_text());plan=json.loads((Path(__file__).resolve().parents[1]/'data/plan.json').read_text());ss=sorted(p.glob('S*.mp4'));rows=[];have={}
for f in ss:
 m=json.loads(f.with_suffix('.json').read_text());i=int(m['shot'][1:]);h=hashlib.sha256(f.read_bytes()).hexdigest();assert i in q['shots'] and h==m['encoded_sha256'] and m.get('handfix') and m['source']==os.environ['GITHUB_SHA'] and len(m['hand_samples'])>=6
 have.setdefault(i,[]).extend(m['rendered']);rows.append({'name':f.name,'sha256':h,'source':m['source'],'lo':m['rendered'][0],'hi':m['rendered'][-1]})
for i in q['shots']:
 r=plan['shots'][i-1];assert sorted(have[i])==list(range(r['frame_in'],r['frame_out']+1));assert len(list(p.glob(f'S{i:02}-*.jpg')))==3
q.update(source=os.environ['GITHUB_SHA'],repair_run=os.environ['GITHUB_RUN_ID'],segments=rows);dest.write_text(json.dumps(q,indent=2))

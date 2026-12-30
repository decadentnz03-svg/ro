from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'qa/scene-v2'))
from check_scene_ledger import SceneGate
from check_ledger import attempt_receipt
p=R/'scene-ledger-recovery-R2.json';d=json.loads(p.read_text());g=SceneGate(d,R);g.preflight()
s=d['scenes'][0];status=g.start_scene('V1',s['id'])
a=s['v1_attempts'][-1];assert not a['attempt_started_utc'] and not a['receipt'] and status['last'] is None
print('AUTHORIZED ENTIRE SCENE RANGE; no formal internal shot gate.')
a['attempt_started_utc']=datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
r=R/'episode/SCENE01-recovery/BUILD1-actual-START-receipt.json'
with r.open('x') as f:f.write(json.dumps(attempt_receipt(a),ensure_ascii=False,indent=2)+'\n')
h=hashlib.sha256(r.read_bytes()).hexdigest();a['receipt']={'path':str(r.relative_to(R)),'sha256':h}
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('ACTUAL START',a['attempt_started_utc'],'receipt',h,'ledger',hashlib.sha256(p.read_bytes()).hexdigest())

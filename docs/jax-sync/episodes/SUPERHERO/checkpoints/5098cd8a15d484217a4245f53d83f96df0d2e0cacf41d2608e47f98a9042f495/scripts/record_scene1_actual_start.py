"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Official whole scene gate + actual immutable START receipt. Never run before real QA5root-reviewer auth."""
import json,hashlib,pathlib,sys,datetime
E=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(E/'qa-scene-v2'));import check_scene_ledger as g
p=E/'SUPERHERO-recovery-scene-ledger.json';l=json.loads(p.read_text());scene=l['scenes'][0];a=scene['v1_attempts'][-1]
assert a['attempt_started_utc'] is None and a['voided_utc'] is None and a['receipt'] is None
assert (a['authorization'].get('qa5_review')or{}).get('decision')=='PASS' and (a['authorization'].get('review')or{}).get('decision')=='PASS'
gate=g.SceneGate(l,E);gate.preflight();status=gate.start_scene('V1',scene['id']);assert status['last'] is None
print('AUTHORIZED ENTIRE SCENE RANGE; no formal internal shot gate.',flush=True)
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00','Z')
a['attempt_started_utc']=stamp;l['phase']='V1'
D=E/'scene001'/'receipts';D.mkdir(parents=True,exist_ok=True);r=D/'V1-BUILD1-START.json';assert not r.exists()
r.write_text(json.dumps(g.attempt_receipt(a),ensure_ascii=False,indent=2)+'\n')
a['receipt']=dict(path=str(r.relative_to(E)),sha256=hashlib.sha256(r.read_bytes()).hexdigest())
p.write_text(json.dumps(l,ensure_ascii=False,indent=2)+'\n')
print('ACTUAL START',stamp,'receipt SHA',a['receipt']['sha256'],'ledger SHA',hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)

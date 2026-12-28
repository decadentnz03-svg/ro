import json,sys,os,hashlib,shutil
from pathlib import Path
e=Path(__file__).resolve().parent.parent;patch=Path(sys.argv[1]);dst=Path(sys.argv[2]);p=dst/'corrected.json';data=json.loads(p.read_text());req=json.loads((e/'bodylink/request.json').read_text())
assert data['repair_run']==str(req['hand_run']) and data['source']==req['hand_source']
lookup={k['name']:k for k in data['segments']};newsha=os.environ['GITHUB_SHA'];report=json.loads((e/'bodylink/pose-report.json').read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for i,lo,hi in req['first_chunks']:
 shot=f'S{i:02}';stem=f'{shot}-{lo:05}';mp4=patch/(stem+'.mp4');meta=json.loads((patch/(stem+'.json')).read_text());r=lookup[mp4.name]
 assert meta['source']==newsha and meta.get('bodylink_verified') and meta['rendered']==list(range(lo,hi+1)) and meta['encoded_sha256']==sha(mp4)==meta.get('encoded_sha256')
 assert max(x[1] for x in meta['pose_head_shoulder_seat_every_frame'])<.035
 assert sha(dst/'parts'/mp4.name)==r['sha256'] and report['old_pose_meters'][shot]['max_after_first_chunk']<.035
 for f in patch.glob(shot+'-*'):
  if f.suffix in ('.jpg','.json','.mp4'):shutil.copyfile(f,dst/'parts'/f.name)
 r.update(sha256=sha(mp4),source=newsha,lo=lo,hi=hi,bodylink=True)
assert len({r['source'] for r in data['segments']})==2
(dst/'first-technical-receipt-v1.json').write_bytes(p.read_bytes());data.update(version=2,source=newsha,bodylink_run=os.environ['GITHUB_RUN_ID'],source_commits=sorted({v['source'] for v in data['segments']}));p.write_text(json.dumps(data,indent=2))

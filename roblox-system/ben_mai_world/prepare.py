"""Restore only pinned public CC BY/CC0 data, no secret or raw user assets."""
from pathlib import Path,PurePosixPath
import hashlib,json,zipfile,base64,io,urllib.request,concurrent.futures,stat
D=Path(__file__).resolve().parent;R=D.parent;AS=R/'04_blender/assets'
def sha(b):return hashlib.sha256(b).hexdigest()
def restore(seed,provenance_file):
 ix=json.loads((D/seed/'index.json').read_text());parts=[]
 for x in ix['parts']:
  b=(D/seed/x['name']).read_bytes();assert sha(b)==x['sha256'] and len(b)==x['chars'];parts.append(b)
 b=base64.b64decode(b''.join(parts),validate=True);assert sha(b)==ix['archive_sha256'] and len(b)==ix['archive_bytes']
 provenance=json.loads((D/provenance_file).read_text());allowed={x['path']:x for a in provenance['assets'] for x in a['derived_files']}
 records={f"04_blender/assets/sketchfab/{a['source']['uid']}/source.json":a['source'] for a in provenance['assets']}
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  for q in z.infolist():
   p=PurePosixPath(q.filename);assert not p.is_absolute() and '..' not in p.parts and not stat.S_ISLNK(q.external_attr>>16)
   if q.filename in allowed:
    data=z.read(q);x=allowed[q.filename];assert sha(data)==x['sha256'] and len(data)==x['bytes']
   elif q.filename in records:
    data=z.read(q);assert json.loads(data)==records[q.filename] and records[q.filename]['license']=='CC BY'
   elif q.filename=='ci/public-asset-provenance.json':assert json.loads(z.read(q))==provenance;continue
   else:raise ValueError(q.filename)
   target=R/q.filename;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
 return len(provenance["assets"]),len(allowed)
def prep():
 sizes=[restore("seed","asset-provenance.json"),restore("seed-extra","asset-extra-provenance.json")]
 def haven(a):
  assert a['license']=='CC0';t=AS/'polyhaven'/a['uid'];t.mkdir(parents=True,exist_ok=True)
  for f in a['files']:
   assert f['url'].startswith('https://dl.polyhaven.org/') or f['url'].startswith('https://cdn.polyhaven.com/');p=t/f['name']
   if p.is_file() and sha(p.read_bytes())==f['sha256']:continue
   req=urllib.request.Request(f['url'],headers={'User-Agent':'InThisTownStudio/1.0 (Ben Mai World Proof)'})
   with urllib.request.urlopen(req,timeout=120) as r:data=r.read()
   assert sha(data)==f['sha256'] and len(data)==f['bytes'],a['uid'];p.write_bytes(data)
  (t/'source.json').write_text(json.dumps(a,ensure_ascii=False,indent=2))
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:list(ex.map(haven,json.loads((D/'polyhaven-pins.json').read_text())))
 print('PINNED_ASSETS_PASS',sum(x[0] for x in sizes),sum(x[1] for x in sizes))
if __name__=='__main__':prep()

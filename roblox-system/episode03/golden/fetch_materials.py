"""Matériaux CC0 exacts; aucun jeton. Les archives privées ne sont pas lues."""
import json,hashlib,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];AS=ROOT/'04_blender/assets/polyhaven'
for row in json.loads((HERE/'materials.json').read_text()):
 assert row['license']=='CC0' and row['license_url']=='https://polyhaven.com/license'
 dst=AS/row['uid'];dst.mkdir(parents=True,exist_ok=True)
 for k,url in row['downloads'].items():
  assert url.startswith('https://dl.polyhaven.org/') and k in ['diff','normal','rough']
  q=dst/(k+'.jpg')
  if not q.is_file():
   req=urllib.request.Request(url,headers={'User-Agent':'InThisTownStudio/1.0 (https://github.com/decadentnz03-svg/ro)'})
   with urllib.request.urlopen(req,timeout=90) as r:q.write_bytes(r.read(12000000))
  assert hashlib.sha256(q.read_bytes()).hexdigest()==row['maps'][k]['sha256'],str(q)
 (dst/'source.json').write_text(json.dumps({k:v for k,v in row.items() if k!='downloads'},ensure_ascii=False,indent=2))
 print('CC0',row['uid'],list(row['downloads']))

# Un seul asset CC BY, vérifié de la même manière que les 10 du kit initial. Pas d'archive source privée.
import io,zipfile
leaf=b''.join(q.read_bytes() for q in sorted((HERE.parent/'gold_sources').glob('leaf.*')))
assert hashlib.sha256(leaf).hexdigest()=='3796e8ba9e92db4c964d65a3894b9bd34a008da6cb79a978c09171f5e4c4d8c7'
with zipfile.ZipFile(io.BytesIO(leaf)) as z:
 for n in z.namelist():
  if n=='ci/public-asset-provenance.json':continue
  assert n.startswith('04_blender/assets/sketchfab/0adf522a14634f4fab0252233ab5f48a/') and '..' not in Path(n).parts
  q=ROOT/n;q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(z.read(n))
 rec=json.loads(z.read('ci/public-asset-provenance.json'))['assets'][0]
 assert rec['source']['license']=='CC BY'
 for f in rec['derived_files']:assert hashlib.sha256((ROOT/f['path']).read_bytes()).hexdigest()==f['sha256']
print('CC BY verified',rec['source']['author'],rec['source']['url'])

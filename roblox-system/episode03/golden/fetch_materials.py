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

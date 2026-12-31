"""Download the exact public-licensed inputs and verify each actual bytes/SHA/header.
No API keys, no private source, no account session."""
from pathlib import Path
import urllib.request,hashlib,struct,json,sys
q=Path(__file__).resolve().parent
m=json.load(open(q/'public-donor-manifest.json'))
o=Path(sys.argv[1]);o.mkdir(parents=True,exist_ok=True)
for r in m['asset_records']:
 u=r['public_download_url'];req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 free licensed donor gallery'})
 with urllib.request.urlopen(req,timeout=90)as f:b=f.read()
 assert len(b)==r['actual_verified_model_bytes'] and hashlib.sha256(b).hexdigest()==r['actual_verified_model_sha256'],r['id']
 assert b[:4]==b'glTF' and struct.unpack_from('<II',b,4)==(2,len(b))
 p=o/r['filename'];p.write_bytes(b);print('VERIFIED actual public licensed asset',r['id'],p.stat().st_size,hashlib.sha256(b).hexdigest(),flush=True)

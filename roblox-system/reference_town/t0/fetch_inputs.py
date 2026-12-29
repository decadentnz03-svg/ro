"""Restore only permitted public CC0 T0 material/model bytes; verify pinned SHA256."""
from pathlib import Path
import argparse,hashlib,json,urllib.request,concurrent.futures
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args()
root=a.root.resolve();base=root/'roblox-system/reference_town';cache=base/'t0/cache';cache.mkdir(parents=True,exist_ok=True)
textures=json.loads((base/'assets/texture_manifest.json').read_text())
wanted=[x for x in textures if x['asset'] in ('leafy_grass','asphalt_02','kloofendal_48d_partly_cloudy_puresky')]
wanted.append(dict(filename='quaternius-bench.glb',url='https://static.poly.pizza/1361c268-20f7-4e73-a931-ce434c6b503e.glb',sha256='9e923fef29388cca35f8eb473e95bc5ef32fea733682e9e54b6b944e3c055204',bytes=21952))
def fetch(x):
 q=cache/x['filename']
 if not q.is_file() or hashlib.sha256(q.read_bytes()).hexdigest()!=x['sha256']:
  with urllib.request.urlopen(x['url'],timeout=75) as r:b=r.read()
  if hashlib.sha256(b).hexdigest()!=x['sha256'] or len(b)!=x['bytes']:raise RuntimeError('Unexpected actual asset bytes '+q.name)
  q.write_bytes(b)
 print('VERIFIED_CC0',q.name,q.stat().st_size,x['sha256'],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(fetch,wanted))
# Exact public prior H01 FBX cache, not a newly authored replacement.
src=json.loads((base/'assets/source_manifest.json').read_text())
for x in src['sources']:
 if x['id'] in ('q_tree1','q_tree4','q_streetlight_single'):
  b=(root/x['model_file']).read_bytes()
  if hashlib.sha256(b).hexdigest()!=x['model_sha256']:raise RuntimeError('FBX source mismatch '+x['id'])
  print('VERIFIED_EXISTING_CC0',x['id'],len(b),x['model_sha256'],flush=True)

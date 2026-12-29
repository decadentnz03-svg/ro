"""Fetch only pinned public Poly Haven material files; no credentials, verify exact bytes."""
import json,pathlib,hashlib,urllib.request,urllib.parse,concurrent.futures
D=pathlib.Path(__file__).resolve().parents[1]/'assets';manifest=json.loads((D/'texture_manifest.json').read_text());out=D/'textures';out.mkdir(exist_ok=True)
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def one(x):
 u=urllib.parse.urlsplit(x['url']);assert u.scheme=='https' and u.hostname=='dl.polyhaven.org' and not u.query
 name=pathlib.PurePosixPath(u.path).name;assert name==x['filename'];f=out/name
 if f.is_file() and f.stat().st_size==x['bytes'] and h(f)==x['sha256']:return name
 part=f.with_suffix(f.suffix+'.part')
 with urllib.request.urlopen(urllib.request.Request(x['url'],headers={'User-Agent':'ReferenceTownProof/1.0 (Blender)'}),timeout=90) as r,part.open('wb') as w:
  n=0
  while True:
   b=r.read(1024*1024)
   if not b:break
   n+=len(b);assert n<=x['bytes'];w.write(b)
 assert part.stat().st_size==x['bytes'] and h(part)==x['sha256'],'Source texture changed: '+name
 part.replace(f);return name
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
 for n in e.map(one,manifest):print('PINNED_CC0_TEXTURE',n,flush=True)

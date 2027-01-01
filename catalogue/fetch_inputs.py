import urllib.request,hashlib,json,pathlib,sys,concurrent.futures,zipfile,shutil,os
cfg=json.loads(pathlib.Path(sys.argv[1]).read_text());work=pathlib.Path(sys.argv[2]).resolve();work.mkdir(parents=True,exist_ok=True)
assert cfg['repository']=='18032010thanh-stack/jaxstory'
def fetch(q):
 p=pathlib.PurePosixPath(q['dest']);assert not p.is_absolute() and '..' not in p.parts
 url=f"https://raw.githubusercontent.com/{cfg['repository']}/{q['commit']}/{q['path']}"
 for _ in range(3):
  try:b=urllib.request.urlopen(url,timeout=90).read();break
  except Exception:continue
 else:raise RuntimeError('Fetch failed '+q['path'])
 assert len(b)==q['bytes'] and hashlib.sha256(b).hexdigest()==q['sha256'] and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==q['git_blob_sha1'],q['path']
 dest=work/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);return q['dest']
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 for d in ex.map(fetch,cfg['inputs']):print('ACTUAL SOURCE PIN VERIFIED',d,flush=True)
with zipfile.ZipFile(work/'panel.zip') as z:
 assert z.testzip() is None
 # Extract only genuine Misc PNGs, not the rest of the archive or any executable.
 files=[i for i in z.infolist() if not i.is_dir() and '/textures/Misc/' in i.filename and i.filename.lower().endswith('.png')]
 assert len(files)==141
 for i in files:
  p=pathlib.PurePosixPath(i.filename);assert not p.is_absolute() and '..' not in p.parts
  out=work/'panel'/p;out.parent.mkdir(parents=True,exist_ok=True)
  with z.open(i) as s,out.open('wb') as d:shutil.copyfileobj(s,d)
print('ACTUAL MISC ARCHIVE MATCHES USER AUTHORIZED SHA, 141 PNG members only in runner temp',flush=True)

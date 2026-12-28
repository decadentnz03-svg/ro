"""Only restore hashed project-specific public derivatives under their permitted roots."""
import json,hashlib,zipfile,io
from pathlib import Path
e=Path(__file__).resolve().parent;base=e.parent;cache=e/'cache';man=json.loads((e/'cache-hashes.json').read_text())
for f,sha in man.items():
 ps=sorted(cache.glob(f+'.[0-9][0-9][0-9]'));assert ps and all(p.name.endswith(f'.{i:03d}') for i,p in enumerate(ps))
 data=b''.join(p.read_bytes() for p in ps);assert hashlib.sha256(data).hexdigest()==sha,(f,'digest mismatch')
 if f.endswith('.ogg'):
  (e/f).write_bytes(data);continue
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  for i in z.infolist():
   p=Path(i.filename);assert not p.is_absolute() and '..' not in p.parts
   assert p.parts[:2]==('04_blender','assets') or str(p)=='ci/public-asset-provenance.json'
   dest=base/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(i))
 print('verified',f,sha)

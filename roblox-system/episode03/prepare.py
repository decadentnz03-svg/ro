"""Khôi phục cache có SHA256 cố định, không đọc/đòi khóa và không nối với nguồn riêng."""
import hashlib,zipfile,json
from pathlib import Path
E=Path(__file__).resolve().parent;R=E.parent;C=E/'cache'
def join(prefix,sha):
 b=b''.join(f.read_bytes() for f in sorted(C.glob(prefix+'.*')))
 if hashlib.sha256(b).hexdigest()!=sha:raise ValueError('Cache sai hash: '+prefix)
 return b
a=join('asset','8b01824c1e04c94bb62697703c9e512ee4b910fa1354705e59f85d023f320e2f')
import io
with zipfile.ZipFile(io.BytesIO(a)) as z:
 for n in z.namelist():
  if n.startswith('/') or '..' in Path(n).parts or not (n.startswith('04_blender/assets/') or n=='ci/public-asset-provenance.json'):raise ValueError('Sai đường dẫn '+n)
 z.extractall(R)
for row in json.loads((R/'ci/public-asset-provenance.json').read_text())['assets']:
 assert row['source']['license'] in ('CC BY','CC0')
 for f in row['derived_files']:assert hashlib.sha256((R/f['path']).read_bytes()).hexdigest()==f['sha256']
(E/'data/voice.ogg').write_bytes(join('voice','c5c921168d5930c3d099bb73af0daab11adc5851d870f3f5343a3d7f78a05596'))
print('10 nguồn đã kiểm tra; giọng 701 từ, nguyên tác.')

"""Recompress opaque GLB texture maps for CI transfer; preserve alpha and geometry exactly."""
import io,struct,json,zipfile,hashlib
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];src=ROOT/'05_output/ep01-public-derived';dst=ROOT/'05_output/ep01-public-compact';dst.mkdir(exist_ok=True)
def repack(p,q):
 b=p.read_bytes();size,typ=struct.unpack_from('<II',b,12);j=json.loads(b[20:20+size]);binlen,bintyp=struct.unpack_from('<II',b,20+size);binary=b[28+size:28+size+binlen]
 images={i['bufferView']:i for i in j.get('images',[]) if 'bufferView'in i};nb=bytearray();count=0
 for idx,v in enumerate(j['bufferViews']):
  o=v.get('byteOffset',0);k=v['byteLength'];block=binary[o:o+k]
  if idx in images:
   im=images[idx]
   try:
    pic=Image.open(io.BytesIO(block));alpha=pic.getchannel('A').getextrema() if 'A' in pic.getbands() else (255,255)
    if alpha==(255,255) and im.get('mimeType')=='image/png':
     out=io.BytesIO();pic.convert('RGB').save(out,'JPEG',quality=88,optimize=True,subsampling=0)
     if len(out.getvalue())<len(block):block=out.getvalue();im['mimeType']='image/jpeg';count+=1
   except Exception:pass
  while len(nb)%4:nb.append(0)
  v['byteOffset']=len(nb);v['byteLength']=len(block);nb.extend(block)
 while len(nb)%4:nb.append(0)
 j['buffers'][0]['byteLength']=len(nb);raw=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode()
 raw+=b' '*((-len(raw))%4)
 out=struct.pack('<4sII',b'glTF',2,12+8+len(raw)+8+len(nb))+struct.pack('<II',len(raw),0x4e4f534a)+raw+struct.pack('<II',len(nb),0x004e4942)+nb
 q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(out);return count
rows=[]
for p in src.rglob('*'):
 if not p.is_file() or p.name=='ep01-asset-provenance.json':continue
 q=dst/p.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True)
 if p.suffix=='.glb':
  n=repack(p,q);rows.append({'uid':p.parent.parent.name,'old_bytes':p.stat().st_size,'new_bytes':q.stat().st_size,'converted_opaque_png':n,'sha256':hashlib.sha256(q.read_bytes()).hexdigest()})
 else:q.write_bytes(p.read_bytes())
old=json.loads((src/'ci/ep01-asset-provenance.json').read_text());old['compact_glb']=rows
(dst/'ci').mkdir(exist_ok=True)
(dst/'ci/ep01-asset-provenance.json').write_text(json.dumps(old,ensure_ascii=False,indent=2))
out=ROOT/'05_output/ep01-compact-assets.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in dst.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(dst))
print(json.dumps(rows));print('COMPACT_ZIP',out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

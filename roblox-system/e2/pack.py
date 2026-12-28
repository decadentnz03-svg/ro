"""Redistributable derivative build; only allowlisted CC BY/CC0 texture/mesh files."""
import argparse,base64,hashlib,json,sys,zipfile,io
from pathlib import Path
from PIL import Image
a=argparse.ArgumentParser();a.add_argument('--root',type=Path,default=Path.cwd());a.add_argument('--group',choices=['station','school']);a.add_argument('--out',type=Path,required=True);a=a.parse_args()
assets=a.root/'04_blender/assets';ids={'station':'a8c64b5719564007838493cf12960f31','school':'dbc97b1e744348bdb01f440bc5d472e2'};uid=ids[a.group];src=assets/'sketchfab'/uid
meta=json.loads((src/'source.json').read_text());assert meta['license']=='CC BY' and meta['author'] and meta['url'].startswith('https://sketchfab.com/3d-models/')
base='04_blender/assets/sketchfab/'+uid+'/';m=src/'model';gl=json.loads((m/'scene.gltf').read_text());out={base+'source.json':(src/'source.json').read_bytes()}
for bf in gl['buffers']:
 name=bf['uri'];assert name=='scene.bin';out[base+'model/'+name]=(m/name).read_bytes()
for image in gl['images']:
 orig=image['uri'];assert orig.startswith('textures/') and '..' not in orig
 im=Image.open(m/orig).convert('RGB');limit=2048 if a.group=='station' and 'baseColor' in orig else 512 if a.group=='station' else 768
 im.thumbnail((limit,limit),Image.Resampling.LANCZOS);b=io.BytesIO();im.save(b,'JPEG',quality=86,optimize=True);n=str(Path(orig).with_suffix('.jpg'));image['uri']=n;image['mimeType']='image/jpeg';out[base+'model/'+n]=b.getvalue()
out[base+'model/scene.gltf']=json.dumps(gl,separators=(',',':'),ensure_ascii=False).encode()
out[base+'CHANGE.txt']=b'CC BY 4.0; source / creator / license in source.json; resized textures; JPEG encoded; unchanged geometry; imported at staged scale.'
with zipfile.ZipFile(a.out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for n,b in sorted(out.items()):z.writestr(n,b)
print(a.out,a.out.stat().st_size,hashlib.sha256(a.out.read_bytes()).hexdigest())

"""Inspect/distribute the official huge archive safely. No foreign scripts extracted/executed."""
from pathlib import Path,PurePosixPath
import hashlib,json,stat,zipfile,sys,os,shutil
Z=Path(sys.argv[1]);D=Path(sys.argv[2]);O=Path(sys.argv[3]);D.mkdir(parents=True,exist_ok=True);O.mkdir(parents=True,exist_ok=True)
assert Z.stat().st_size==2746288533,'unexpected official archive length'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
actual=sha(Z)
pin=Path(__file__).with_name('source-pin.json')
if pin.is_file():assert json.loads(pin.read_text())['archive_sha256']==actual
allowed={'.blend','.jpg','.jpeg','.png','.exr','.hdr','.tif','.tiff','.webp','.bmp','.tga','.dds','.jp2','.j2k','.abc','.vdb','.obj','.mtl','.stl','.gltf','.glb','.bin','.fbx','.txt','.md','.pdf','.json','.ocio','.cube','.ies','.xml','.csv','.bphys','.cache'}
with zipfile.ZipFile(Z) as z:
 info=z.infolist();rows=[];extract=[]
 for m in info:
  p=PurePosixPath(m.filename.replace('\\','/'))
  assert not p.is_absolute() and '..' not in p.parts and not stat.S_ISLNK(m.external_attr>>16),'Unsafe archive member'
  if m.is_dir():continue
  rows.append({'path':p.as_posix(),'bytes':m.file_size,'compressed':m.compress_size})
  if p.suffix.lower() in allowed or p.name.upper().startswith(('LICENSE','COPYING','README','CREDITS')):extract.append((m,p))
 total=sum(m.file_size for m,p in extract)
 print('SOURCE_ARCHIVE',actual,Z.stat().st_size,'all files',len(rows),'extracted bytes',total,flush=True)
 assert total+1073741824<shutil.disk_usage(D).free,'Not enough workspace for official source; no deletion workaround'
 for m,p in extract:
  f=D.joinpath(*p.parts);f.parent.mkdir(parents=True,exist_ok=True)
  with z.open(m) as a, f.open('wb') as b:shutil.copyfileobj(a,b,4*1024*1024)
 blends=[]
 for m,p in extract:
  if p.suffix.lower()!='.blend':continue
  f=D.joinpath(*p.parts)
  with f.open('rb') as b:h=b.read(12)
  blends.append({'path':p.as_posix(),'bytes':m.file_size,'sha256':sha(f),'header':h.decode('ascii','replace') if h.startswith(b'BLENDER') else h.hex()})
 blends.sort(key=lambda e:-e['bytes'])
 assert blends,'No Blender native scene in source'
 if pin.is_file():
  pinned=json.loads(pin.read_text())
  if 'scene_sha256' in pinned:
   assert any(x['path']==pinned['scene_file'] and x['sha256']==pinned['scene_sha256'] and x['bytes']==pinned['scene_bytes'] for x in blends),'Original native .blend hash/path changed'
 ext={}
 for r in rows:
  k=Path(r['path']).suffix.lower(); ext[k]=ext.get(k,0)+1
 notices=[]
 for m,p in extract:
  if p.name.upper().startswith(('LICENSE','COPYING','README','CREDITS')) and m.file_size<250000:
   notices.append({'path':p.as_posix(),'text':D.joinpath(*p.parts).read_text(errors='replace')[:10000]})
 result={'source_url':'https://dl.polyhaven.org/file/ph-assets/Scenes/pine_forest.zip','archive_sha256':actual,'archive_bytes':Z.stat().st_size,'file_count':len(rows),'extracted_files':len(extract),'extracted_bytes':total,'extensions':ext,'blends':blends,'notices':notices,'files':rows,'scripts_not_extracted':[r['path'] for r in rows if Path(r['path']).suffix.lower() in ('.py','.js','.exe','.dll','.sh','.bat')]}
 (O/'archive-inventory.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 print('BLEND_CANDIDATES',[(x['path'],x['bytes'],x['header']) for x in blends],flush=True)

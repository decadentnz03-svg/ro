"""Derive native texture sampling LOD from original pinned official maps, originals untouched."""
import json,sys,hashlib,shutil
from pathlib import Path
from PIL import Image
root,out,receipt=map(Path,sys.argv[1:4]);max_dim=int(sys.argv[4]) if len(sys.argv)>4 else 2048;assert max_dim in (1536,2048);out.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
rows=[]
for p in sorted(root.iterdir()):
 if not p.is_file():continue
 q=out/p.name
 if p.suffix.lower()=='.exr':
  # Keep licensed linear HDRI unchanged; Cycles source texture limit handles GPU/CPU memory.
  shutil.copyfile(p,q);rows.append({'name':p.name,'kind':'original HDRI','source_sha256':sha(p),'derived_sha256':sha(q)});continue
 if p.suffix.lower() not in ('.png','.jpg','.jpeg'):continue
 with Image.open(p) as im:
  size=list(im.size);mode=im.mode
  if max(size)<=max_dim:shutil.copyfile(p,q);after=size
  else:
   # Preserve alpha coverage and single-channel high bit-depth displacement where present.
   if im.mode=='P':im=im.convert('RGBA' if 'transparency' in im.info else 'RGB')
   if im.mode.startswith('I;16'):im=im.convert('I')
   im.thumbnail((max_dim,max_dim),Image.Resampling.LANCZOS)
   after=list(im.size)
   kw={'icc_profile':im.info['icc_profile']} if im.info.get('icc_profile') else {}
   if p.suffix.lower() in ('.jpg','.jpeg'):kw.update(quality=93,subsampling=0)
   if im.mode=='I' and p.suffix.lower()=='.png':im=im.convert('I;16')
   im.save(q,**kw)
  rows.append({'name':p.name,'source_size':size,'derived_size':after,'source_mode':mode,'source_sha256':sha(p),'derived_sha256':sha(q)})
 print('NATIVE_TEXTURE_LOD',p.name,rows[-1].get('source_size'),rows[-1].get('derived_size'),flush=True)
receipt.write_text(json.dumps({'scope':'texture sampling resolution only; original source archive and material nodes retained','max_dimension':max_dim,'files':rows},indent=2))

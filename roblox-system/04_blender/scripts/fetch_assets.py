"""Tải tài sản đã kiểm tra giấy phép. Khóa không nằm trong code, URL/log."""
import argparse, hashlib, json, os, shutil, stat, sys, tempfile, urllib.request, urllib.error, zipfile
from pathlib import Path, PurePosixPath
ROOT=Path(__file__).resolve().parents[2]; AS=ROOT/'04_blender/assets'
UA='InThisTownStudio/1.0 (Blender project; https://github.com/decadentnz03-svg/ro)'
CCBY='322a749bcfa841b29dff1e8a1bb74b0b'
def request(url,auth=None):
 if not url.startswith('https://'):raise RuntimeError('HTTPS required')
 headers={'User-Agent':UA};
 if auth is not None:
  if not url.startswith('https://api.sketchfab.com/v3/'):raise RuntimeError('Không gửi khóa ngoài API Sketchfab.')
  headers['Authorization']='Token '+auth
 return urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=60)
def api(url,auth=None):
 with request(url,auth) as r:return json.load(r)
def stream(url,dest,nmax=420_000_000):
 dest.parent.mkdir(parents=True,exist_ok=True);tmp=dest.with_suffix(dest.suffix+'.part');h=hashlib.sha256();n=0
 try:
  with request(url) as r,tmp.open('xb') as f:
   for chunk in iter(lambda:r.read(1024*1024),b''):
    n+=len(chunk)
    if n>nmax:raise RuntimeError('Asset vượt giới hạn.')
    h.update(chunk);f.write(chunk)
  tmp.replace(dest);return {'sha256':h.hexdigest(),'bytes':n}
 finally:
  if tmp.exists():tmp.unlink()
def unpack_glb(path,out):
 with zipfile.ZipFile(path) as z:
  if sum(m.file_size for m in z.infolist())>1_000_000_000:raise RuntimeError('Archive vượt giới hạn.')
  for m in z.infolist():
   p=PurePosixPath(m.filename.replace('\\','/'))
   if p.is_absolute() or '..' in p.parts or stat.S_ISLNK(m.external_attr>>16):raise RuntimeError('Archive có đường dẫn không an toàn.')
   if m.is_dir():continue
   if p.suffix.lower() not in {'.gltf','.glb','.bin','.png','.jpg','.jpeg','.webp','.ktx2','.dds','.tga','.txt','.md'}:continue
   d=out.joinpath(*p.parts);d.parent.mkdir(parents=True,exist_ok=True)
   with z.open(m) as r,d.open('xb') as f:shutil.copyfileobj(r,f)
def save_record(rec,out):out.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf-8')
def sketch(uid,token_path):
 url='https://api.sketchfab.com/v3/models/'+uid
 m=api(url);lic=m.get('license') or {}
 if not m.get('isDownloadable') or not (lic.get('uid')==CCBY or lic.get('label') in ['CC Attribution','Creative Commons Attribution']):raise RuntimeError('Không tải: giấy phép phải CC BY và cho tải tự do.')
 token=token_path.read_text(encoding='utf8').strip()
 if not token:raise RuntimeError('Tệp khóa trống.')
 d=api(url+'/download',token)
 del token
 gltf=d.get('gltf') or d.get('glb')
 if not gltf or not gltf.get('url'):raise RuntimeError('Không có glTF/GLB từ API chính thức.')
 target=AS/'sketchfab'/uid
 if target.exists():raise RuntimeError('Đích đã tồn tại; giữ nguyên.')
 target.mkdir(parents=True)
 p=target/'download.zip';meta=stream(gltf['url'],p);unpack_glb(p,target/'model')
 paths=list((target/'model').rglob('*.gltf'))+list((target/'model').rglob('*.glb'))
 if not paths:raise RuntimeError('Không có file model.')
 rec={'name':m['name'],'author':m.get('user',{}).get('displayName'),'license':'CC BY','license_url':lic.get('url') or 'https://creativecommons.org/licenses/by/4.0/','url':m.get('viewerUrl') or 'https://sketchfab.com/3d-models/'+uid,'uid':uid,'files':[str(x.relative_to(AS)) for x in paths],**meta}
 save_record(rec,target/'source.json');print(json.dumps(rec,ensure_ascii=False))
def haven(uid,res):
 url='https://api.polyhaven.com';m=api(url+'/info/'+uid);f=api(url+'/files/'+uid)
 target=AS/'polyhaven'/uid
 if target.exists():raise RuntimeError('Đích đã tồn tại; giữ nguyên.')
 target.mkdir(parents=True)
 # chỉ chọn định dạng HDR/EXR cho HDRI (không tải .blend từ mạng)
 hdri=f.get('hdri',{}).get(res,{})
 chosen=hdri.get('hdr') or hdri.get('exr')
 if not chosen:raise RuntimeError('Không có HDRI định dạng/độ phân giải yêu cầu.')
 ext='.'+('hdr' if 'hdr' in hdri else 'exr')
 p=target/(uid+ext);meta=stream(chosen['url'],p)
 rec={'name':m.get('name',uid),'author':list(m.get('authors',{})),'license':'CC0','license_url':'https://polyhaven.com/license','url':'https://polyhaven.com/a/'+uid,'uid':uid,'files':[str(p.relative_to(AS))],**meta}
 save_record(rec,target/'source.json');print(json.dumps(rec,ensure_ascii=False))
def main():
 p=argparse.ArgumentParser();q=p.add_subparsers(dest='source',required=True);s=q.add_parser('sketchfab');s.add_argument('uid');s.add_argument('--token-file',type=Path,required=True);h=q.add_parser('polyhaven');h.add_argument('uid');h.add_argument('--resolution',default='1k')
 a=p.parse_args()
 try:
  if a.source=='sketchfab':sketch(a.uid,a.token_file)
  else:haven(a.uid,a.resolution)
 except urllib.error.HTTPError as e:
  print(f'DỪNG: {a.source} API HTTP {e.code}; cần người dùng xác nhận trước thử phương án khác.',file=sys.stderr);sys.exit(2)
 except Exception as e:
  # lỗi không in URL tạm chứa token
  print(f'DỪNG: {a.source}: {type(e).__name__}; kiểm tra điều kiện tải/asset.',file=sys.stderr);sys.exit(2)
if __name__=='__main__':main()

"""One command for private Blender project setup. No automatic upload, no secret persistence."""
import argparse,json,subprocess,sys,shutil,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent;S=ROOT/'04_blender/scripts';A=ROOT/'04_blender/assets'
SKETCH=['548d4a0e62b54efcab4483fb6d0c3611','4038dd25616d420989b11c65a57fd35b','370ca970f4cd4c638f95fe17617d0bc1','8013d8e6af4645d1a7c3d5b24054bfc8','9d14f5bc63d94f49b23e94128bf797c0']
HDR='kloofendal_48d_partly_cloudy_puresky';TEX=['concrete_pavement_02','asphalt_02','leafy_grass']
def run(*args):subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,check=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('zips',type=Path,help='Thư mục bốn ZIP nguồn của bạn');p.add_argument('--token-file',type=Path,required=True,help='Đường dẫn khóa Sketchfab ngoài Git');a=p.parse_args()
 if not a.token_file.is_file():p.error('Thiếu tệp khóa. Không paste khóa vào chat/code.')
 if not (ROOT/'local/import/manifest.json').is_file():run(ROOT/'studio.py','import',a.zips.resolve())
 else:print('Đã có manifest 4 gói nguồn, dùng bản local.')
 for uid in SKETCH:
  if not (A/'sketchfab'/uid/'source.json').is_file():run(S/'fetch_assets.py','sketchfab',uid,'--token-file',a.token_file.resolve())
  else:print('Cache Sketchfab',uid)
 if not (A/'polyhaven'/HDR/'source.json').is_file():run(S/'fetch_assets.py','polyhaven',HDR,'--resolution','2k')
 for uid in TEX:
  if not (A/'polyhaven'/uid/'source.json').is_file():run(S/'fetch_tex.py',uid)
 if not (A/'roblox/manifest.json').is_file() or any(not (A/'roblox'/f'{i}.png').is_file() for i in (607785314,398633584,398634295,398633812,144076760,382537569,382538059,382537702,398635081)):run(S/'fetch_roblox.py')
 if any(not (A/'roblox/hair'/str(i)/'hair.json').is_file() for i in [1103003368,2956239660,376548738]):run(S/'fetch_hair.py')
 run(S/'make_window_mask.py');run(S/'atlas_padding.py')
 if not (ROOT/'local/asset-catalog.json').is_file():
  blender=os.environ.get('BLENDER') or shutil.which('blender')
  if not blender:raise RuntimeError('Đặt BLENDER vào đường dẫn blender.exe để inventory 7 rigs.')
  subprocess.run([blender,'-b','--factory-startup','--disable-autoexec','--python-exit-code','2','-P',str(S/'rig_inventory.py')],cwd=ROOT,check=True)
 print('Đã setup cache riêng. Dùng blender -b --disable-autoexec -P 04_blender/scripts/reference_sample.py -- --quality preview --label review-01')
if __name__=='__main__':main()

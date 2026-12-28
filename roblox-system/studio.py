"""Cổng lệnh của In This Town. Python 3.10+, Blender 4.3+."""
import argparse, csv, json, math, os, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def run(*args):subprocess.run([str(a) for a in args],check=True,cwd=ROOT)
def data(p):return json.loads(p.read_text(encoding="utf-8"))
def main():
 ap=argparse.ArgumentParser(description=__doc__);cmd=ap.add_subparsers(dest='cmd',required=True)
 cmd.add_parser('doctor');i=cmd.add_parser('import');i.add_argument('source',type=Path)
 for op in ['check','place','render']:
  s=cmd.add_parser(op);s.add_argument('--scene',type=Path,default=ROOT/'configs'/'stage.json')
  if op=='render':
   s.add_argument('--camera',default='test');s.add_argument('--frame',type=int,default=1);s.add_argument('--cast',action='store_true');s.add_argument('--draft',action='store_true');s.add_argument('--save-scene',action='store_true');s.add_argument('--sequence',action='store_true');s.add_argument('--until',type=int,default=0)
 args=ap.parse_args();blender=os.environ.get('BLENDER') or shutil.which('blender')
 if args.cmd=='doctor':
  print('Python',sys.version.partition(' ')[0]);print('Blender:',blender or 'chưa tìm thấy: đặt biến BLENDER trỏ tới blender.exe');print('4 gói đã nhập:',(ROOT/'local/import/manifest.json').exists());return
 if args.cmd=='import':run(sys.executable,ROOT/'scripts/import_assets.py',args.source.resolve());return
 scene=args.scene.resolve(); spec=data(scene); assert spec['schema']==1
 names=[x['n'] for x in spec['pieces']];assert len(set(names))==len(names),'Tên vật thể bị trùng'
 for a in spec['pieces']:
  assert a['mat'] in spec['materials']
  assert len(a['s'])==3 and min(a['s'])>0
  assert all(math.isfinite(v) for v in a['p']+a['s']+a.get('rot',[0,0,0]))
 assert spec['cameras'] and spec['anchors']
 shots=ROOT/'configs'/'shotlist.csv'
 rows=list(csv.DictReader(shots.open(encoding='utf-8')));end=0
 for row in rows:
  assert int(row['frame_in'])==end+1,'Hở hoặc chồng frame trong shotlist';end=int(row['frame_out']);assert end>=int(row['frame_in'])
 print(f"{spec['title']}: {len(names)} khối, {len(spec['anchors'])} mốc, {len(spec['cameras'])} camera; shotlist {end} frame.",flush=True)
 if args.cmd=='check':return
 (ROOT/'output').mkdir(exist_ok=True)
 if args.cmd=='place':run(sys.executable,ROOT/'scripts/place.py',scene,ROOT/'output'/(spec['id']+'.rbxlx'));return
 if not blender:ap.error('Chưa thấy Blender. Đặt biến BLENDER rồi chạy lại.')
 if args.camera not in spec['cameras']:ap.error('Tên camera có thể dùng: '+', '.join(spec['cameras']))
 if args.frame < 1:ap.error('frame phải >= 1')
 flags=(['--cast'] if args.cast else [])+(['--draft'] if args.draft else [])+(['--save-scene'] if args.save_scene else [])
 if args.sequence:flags+=['--sequence','--until',str(args.until)]
 run(blender,'-b','--factory-startup','--disable-autoexec','--python-exit-code','2','-P',ROOT/'scripts/render.py','--',scene,args.camera,args.frame,*flags)
if __name__=='__main__':main()

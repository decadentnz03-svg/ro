"""Headless geometry/continuity QA only; never render next places before user approves the first place."""
import sys,json,traceback,argparse
from pathlib import Path
from types import SimpleNamespace
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E));import direct
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--only',default='');p.add_argument('--resume',action='store_true');p.add_argument('--public-asset-root',type=Path,help='Preflight exact previously verified redistribution cache, e.g. /tmp/staging/04_blender/assets');args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);args.out.mkdir(parents=True,exist_ok=True)
if args.public_asset_root:
 import common,reference_world,lighting
 for mod in (common,reference_world,lighting):
  mod.AS=args.public_asset_root.resolve()
errors=[];shots=list(map(int,args.only.split(','))) if args.only else list(range(1,60))
for i in shots:
 f=args.out/(f'EP2_S{i:02}'+'.json')
 if args.resume and f.is_file():
  d=json.loads(f.read_text())
  if all(x.get('camera_path_clear_to_subject') for x in d['samples']):continue
 try:direct.do(SimpleNamespace(shot=i,mode='check',out=args.out,approval=False))
 except Exception as exc:errors.append({'shot':i,'error':str(exc)});traceback.print_exc()
coverage=[];warnings=[]
for f in sorted(args.out.glob('EP2_S*.json')):
 d=json.loads(f.read_text());coverage.append(d['shot']['shot'])
 if any(not x.get('camera_path_clear_to_subject',x['visibility_ray_to_center']) for x in d['samples']):warnings.append({'shot':d['shot']['shot'],'setup':d['shot']['setup'],'not_clear':[q['f'] for q in d['samples'] if not q.get('camera_path_clear_to_subject',q['visibility_ray_to_center'])]})
data={'checked':len(coverage),'stage':'geometry/animation only','coverage':coverage,'errors':errors,'warnings':warnings,'ready_for_final':False,'required':'place-one review, actual three-image QA and motion review per shot'};(args.out/'summary.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));print('EP2_SUMMARY',json.dumps(data,ensure_ascii=False))
if errors:raise ValueError('Some shots did not build.')

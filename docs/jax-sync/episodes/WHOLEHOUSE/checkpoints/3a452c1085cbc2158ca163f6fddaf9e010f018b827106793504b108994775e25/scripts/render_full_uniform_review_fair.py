"""Actual whole-scene uniform F4b 270x480/4spp source-clock render under fair shared Blender lock. No interpolation or mixed native lineage."""
import os,time,subprocess,hashlib,json,zipfile
from pathlib import Path
O=Path(__file__).parent;R=O.parents[1];tag='F4b';quality='review2704';outtag=tag+'-'+quality;D=O/'render'/outtag;E=O/'evidence';N=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-F4b.blend';h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
native=h(N);assert native=='5534e63d86b7a97aa4da412e20a7c301f0239c9ee2d30f6b99251099b8900b99';backup=json.load(open(E/'private-native-F4b-backup-confirmed.json'));assert backup['native_sha256']==native and backup['actual_private_backup_confirmed']
direction=json.load(open(E/'actual-F4b-uniform-preview-direction-authorized.json'));assert direction['native_sha256']==native and direction['actual_same_source_native_direction_reviewed'] and direction['quality']==quality
def valid(n):
 p=D/f'f{n:04d}.png';r=E/f'{outtag}-actual-render-frame-{n:04d}.json'
 if not p.exists() or not r.exists():return False
 q=json.load(open(r));f=q['frame'];assert q['actual_native_checkpoint_sha256']==native and q['actual_uniform_quality_mode']==quality and q['output_size']==[270,480] and f['ordinal']==n and f['source_pts']==n*256 and f['actual_native_sha256']==h(p),(n,'invalid same lineage frame; no silent overwrite')
 return True
B=O/'native/progress-private';B.mkdir(exist_ok=True);already=set()
for p in B.glob('actual-progress-*.json'):
 q=json.load(open(p));assert q['native_sha256']==native;already.update(q['ordinals'])
def archive(force=False):
 ns=[n for n in range(369) if valid(n) and n not in already]
 if len(ns)<24 and not force:return
 while ns:
  a=ns[:40];ns=ns[40:];name=f'actual-progress-{min(a):04d}-{max(a):04d}-{len(a):02d}';files=[]
  for n in a:files.extend([D/f'f{n:04d}.png',E/f'{outtag}-actual-render-frame-{n:04d}.json'])
  m={'scope':'Private actual native full-scene review frame progress only; not final scene pass, no source media','native_sha256':native,'quality':quality,'ordinals':a,'parts':[{'logical_name':str(p.relative_to(R)),'sha256':h(p),'bytes':p.stat().st_size} for p in files]};z=B/(name+'.zip')
  with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as f:
   for p in files:f.write(p,str(p.relative_to(R)))
   f.writestr('actual-progress-manifest.json',json.dumps(m,indent=2))
  m['archive_sha256']=h(z);m['archive_bytes']=z.stat().st_size;(B/(name+'.json')).write_text(json.dumps(m,indent=2));already.update(a);print('ACTUAL PRIVATE PROGRESS ARCHIVE READY',z.name,m['archive_sha256'],len(a),flush=True)
env=os.environ.copy();env.update({'OPENBLAS_NUM_THREADS':'2','OMP_NUM_THREADS':'2'});batch=10;fail=0
while True:
 missing=[n for n in range(369) if not valid(n)]
 if not missing:archive(True);print('ACTUAL FULL SOURCE-NATIVE 369/369 all verified, FORMAL QA still pending',flush=True);break
 selected=missing[:batch];first,last=selected[0],selected[-1];mem=next(t for t in Path('/proc/meminfo').read_text().splitlines() if t.startswith('MemAvailable'));print('FAIR AUTHORIZED NATIVE CHUNK',first,last,'remaining',len(missing),'quality',quality,mem,flush=True)
 log=O/f'actual-full-F4b-review270-chunk-{first:04d}-{last:04d}-{int(time.time())}.log';args=['flock','-w','1800',str(R.parent/'jax-blender-heavy.lock'),'blender','-b',str(N),'-t','2','--python-exit-code','89','--python',str(O/'render_native_whole_scene.py'),'--',tag,quality,*map(str,selected)]
 with log.open('w') as fh:res=subprocess.run(args,cwd=R,env=env,stdout=fh,stderr=subprocess.STDOUT)
 complete=[n for n in selected if valid(n)];print('ACTUAL CHUNK EXIT',res.returncode,'verified',len(complete),'/',len(selected),'total',sum(valid(n) for n in range(369)),flush=True);archive()
 if res.returncode!=0 or len(complete)!=len(selected):
  fail=fail+1 if not complete else 0;batch=max(4,batch//2)
  if res.returncode not in (0,137,-9) or fail>=3:archive(True);raise RuntimeError(('Native process incomplete; actual log preserved',log.name,res.returncode,complete))
 else:fail=0
 time.sleep(3.5)

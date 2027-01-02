"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Complete only missing actual native source frames, fair shared lock max16, preserve existing actual same-revision anchors."""
from pathlib import Path
import sys,json,hashlib,subprocess
E=Path(__file__).resolve().parents[1];N=E/'scene001';r=sys.argv[1];D=N/f'renders-{r}'
proof=json.loads((N/f'native-build-{r}-proof.json').read_text());native=N/f'SCENE001-recovery-V1-native-{r}.blend'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(native)==proof['native_scene_sha256']
ret=json.loads((N/f'actual-{r}-visual-retest-decision.json').read_text());assert ret['actual_material_direction_ready_for_full102'] is True and ret['native_scene_sha256']==sha(native)
def actual(f):
 a=D/f'raw-f{f:04d}.png';b=D/f'world-f{f:04d}.json'
 if not (a.exists() and b.exists()):return False
 x=json.loads(b.read_text());return x['native_raw_frame_sha256']==sha(a) and x['scene_native_sha256']==sha(native) and x['ordinal']==f
for first in range(0,102,16):
 batch=list(range(first,min(first+16,102)));missing=[f for f in batch if not actual(f)]
 if missing:
  log=N/f'render-{r}-full-{first:03d}-{batch[-1]:03d}.log'
  print('QUEUE FAIR WHOLE SCENE CHUNK',first,batch[-1],'missing',len(missing),flush=True)
  with log.open('w') as out:
   subprocess.run(['flock','-w','1800',str(E.parent/'jax-blender-heavy.lock'),'blender','-t','2','-b','--python-exit-code','89','--python',str(E/'recovery/render_scene001_native.py'),'--',r,','.join(map(str,missing))],cwd=E,stdout=out,stderr=subprocess.STDOUT,check=True)
 assert all(actual(f) for f in batch),batch
 subprocess.run(['python',str(E/'recovery/archive_native_chunk.py'),r,','.join(map(str,batch))],cwd=E,check=True)
 print('ACTUAL COMPLETE RANGE',first,batch[-1],'exact current total',sum(actual(f) for f in range(102)),flush=True)
subprocess.run(['python',str(E/'recovery/caption_and_compare_scene001.py'),r],cwd=E,check=True)
subprocess.run(['python',str(E/'recovery/package_scene001_actual_media.py'),r],cwd=E,check=True)

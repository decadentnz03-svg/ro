"""Continue one exact source scene native timeline after producer material direction review.
Seed only actual same-file native anchor frames; fair common lock each chunk<=16, no overwrites.
Requires explicit current native direction review with actual evidence and full source/rig receipt.
"""
from pathlib import Path
import sys,subprocess,shutil,hashlib,json,time,zipfile
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';tag=sys.argv[1];native=O/f'scene01-native-{tag}.blend';anchors=O/f'{tag}-anchor';dest=O/f'{tag}-full';readback=O/f'{tag}-native-readback.json';direction=O/f'{tag}-producer-direction.json';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert native.is_file() and readback.is_file() and direction.is_file();d=json.loads(direction.read_text());n=json.loads(readback.read_text());digest=sha(native)
assert d['actual_native_sha256']==n['native_checkpoint_sha256']==digest and d['all_current_anchor_source_review_complete'] and d['material_action_and_physical_contact_direction_clear'] and d['not_formal_scene_pass']
assert d['actual_readback_sha256']==sha(readback);assert len(n['actual_current_all_frames'])==130
assert d['actual_anchor_frames']=={p.name:sha(p) for p in sorted(anchors.glob('f*.png'))};assert d['notes'].strip()
lock=P.parent/'jax-blender-heavy.lock';assert lock.exists();dest.mkdir(exist_ok=True)
# Never substitute source frames or other candidate. Copy prior same native render bytes as actually measured.
for f in anchors.glob('f*.png'):
 t=dest/f.name
 if t.exists():assert sha(t)==sha(f)
 else:shutil.copyfile(f,t);assert sha(t)==sha(f)
# Durable upload is performed by coordinator through approved private Library after each 2 batches.
# Local zip delta is immutable, actual same-native ordinal hashes, no user-facing image preview.
checkpoint=O/f'{tag}-full-checkpoints';checkpoint.mkdir(exist_ok=True);done=set()
for z in checkpoint.glob('actual-frames-*.zip'):
 with zipfile.ZipFile(z) as f:
  m=json.loads(f.read('checkpoint-manifest.json'));assert m['native_sha256']==digest;done.update(m['ordinals'])
def checkpoint_ready(force=False):
 files={int(f.stem[1:]):f for f in dest.glob('f*.png')};fresh=sorted(set(files)-done)
 allm={'source_scene_id':'SCENE01','source_ordinals':list(range(130)),'native_sha256':digest,'completed':{str(i):sha(f) for i,f in sorted(files.items())},'count':len(files),'no_formal_scene_pass':True}
 tmp=checkpoint/'actual-completed-latest.tmp';tmp.write_text(json.dumps(allm,indent=2)+'\n');tmp.replace(checkpoint/'actual-completed-latest.json')
 if len(fresh)>=32 or force and fresh:
  z=checkpoint/f'actual-frames-{fresh[0]:04d}-{fresh[-1]:04d}-{len(fresh):03d}.zip';assert not z.exists()
  m={'native_sha256':digest,'source_scene_id':'SCENE01','ordinals':fresh,'frames':{str(i):sha(files[i]) for i in fresh},'no_formal_scene_pass':True}
  with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as f:
   for i in fresh:f.write(files[i],files[i].name)
   f.writestr('checkpoint-manifest.json',json.dumps(m,indent=2))
  with zipfile.ZipFile(z) as f:assert f.testzip() is None
  done.update(fresh);print('ACTUAL_PRIVATE_DELTA_READY',z.name,z.stat().st_size,sha(z),flush=True)
checkpoint_ready()
while True:
 assert sha(native)==digest
 missing=[i for i in range(130) if not (dest/f'f{i:04d}.png').is_file()]
 if not missing:break
 chunk=missing[:16];print('actual whole scene chunk queued',chunk[0],chunk[-1],'remaining',len(missing),flush=True)
 args=['flock','-w','1800',str(lock),'blender','-b',str(native),'-t','2','--disable-autoexec','--python-exit-code','1','--python',str(P/'scripts/render_scene01_candidate.py'),'--',tag+'-full',','.join(map(str,chunk))]
 subprocess.run(args,cwd=P,check=True)
 assert all((dest/f'f{i:04d}.png').is_file() for i in chunk)
 print('ACTUAL_FULL_CHUNK_COMPLETE',130-(len(missing)-len(chunk)),'/130. Shared lock released.',flush=True)
 checkpoint_ready(force=len(missing)==len(chunk));time.sleep(1.0)
checkpoint_ready(force=True)
print('ACTUAL_FULL_SCENE_NATIVE_COMPLETE',tag,130,digest,flush=True)

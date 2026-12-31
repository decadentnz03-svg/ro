"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Actual chunk only; never includes unrendered or fake frames. Upload resulting ZIP to private Library."""
from pathlib import Path
import json,sys,hashlib,zipfile
E=Path(__file__).resolve().parents[1];N=E/'scene001';r=sys.argv[1];ordinals=[int(x) for x in sys.argv[2].split(',')];D=N/f'renders-{r}'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proof=json.loads((N/f'native-build-{r}-proof.json').read_text())
raws=[p for f in ordinals for p in (D/f'raw-f{f:04d}.png',D/f'world-f{f:04d}.json')]
for f in ordinals:
 raw=D/f'raw-f{f:04d}.png';w=D/f'world-f{f:04d}.json';assert raw.exists() and w.exists(),f;q=json.loads(w.read_text());assert q['native_raw_frame_sha256']==sha(raw) and q['scene_native_sha256']==proof['native_scene_sha256'] and q['ordinal']==f
files=raws+[N/f'native-build-{r}-proof.json',N/'receipts/V1-BUILD1-START.json',E/'SUPERHERO-recovery-scene-ledger.json',E/'recovery/render_scene001_native.py']
name=f'Agent2-SUPERHERO-scene001-{r}-actual-native-chunk-{min(ordinals):03d}-{max(ordinals):03d}.zip';out=E/name
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in files:z.write(p,p.relative_to(E).as_posix())
 z.writestr('MANIFEST-SHA256.json',json.dumps({'actual_ordinals':ordinals,'native_scene_sha256':proof['native_scene_sha256'],'files':{p.relative_to(E).as_posix():sha(p) for p in files},'status':'actual native frames rendered, no scene PASS claimed'},indent=2))
print(out,out.stat().st_size,sha(out),flush=True)

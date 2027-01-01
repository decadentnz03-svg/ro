"""Verify every accepted native E raw file against its actual production log hash.
Partial mode ignores in-flight raw PNGs, never promotes them. Final mode requires
exactly 252 unique logged and archived native files, same immutable E.
"""
from pathlib import Path
from PIL import Image
import hashlib,json,re,sys
R=Path(__file__).resolve().parents[1];P=R/'episode/SCENE01-recovery';final='--final' in sys.argv

def ref(p):
 p=Path(p)
 with p.open('rb') as f: h=hashlib.file_digest(f,'sha256').hexdigest()
 return {'path':str(p.relative_to(R)),'sha256':h}

native=ref(P/'FIRSTWORD-SCENE01-native-E.blend');assert native['sha256']=='9302cc8da1236ad9e74e9a9ce075a5897e7fcc4b604fa8b929784c20ea2f4645'
refs={}; chunks=[]
def accept(n,p,h,identifier,log):
 assert 0<=n<252 and n not in refs and p==P/f'native-raw-E/f{n:04}.png', (n,p)
 rr=ref(p);assert rr['sha256']==h,(n,rr['sha256'],h)
 with Image.open(p) as im:
  assert im.size==(540,960),(n,im.size);im.verify()
 refs[n]={'ordinal':n,'source_pts':256*n,'actual_native_raw':rr,'actual_production_chunk':identifier,'actual_log':log}
planpath=P/'scene-E-forest-probe-rejected-render-plan.json';plan=json.loads(planpath.read_text());assert plan['actual_native']['sha256']==native['sha256']
log=P/'scene-E-render-probe.log';logged={int(n):h for n,h in re.findall(r'ACTUAL native same-source probe full E (\d+) ([0-9a-f]{64})',log.read_text())}
assert len(logged)==10
for a in plan['actual_full_anchor_refs']:
 n=a['ordinal'];rr=a['render_raw'];assert logged[n]==rr['sha256'];accept(n,R/rr['path'],rr['sha256'],'same-E-full-anchor',ref(log))
for m in sorted(P.glob('E-full-chunk*-actual-manifest.json')):
 a=json.loads(m.read_text());assert a['native_checkpoint']['sha256']==native['sha256'];lg=R/a['actual_log']['path'];assert ref(lg)['sha256']==a['actual_log']['sha256'];actual=[(int(n),h) for n,h in re.findall(r'ACTUAL native raw E (\d+) ([0-9a-f]{64})',lg.read_text())]
 assert len(actual)==len(a['actual_completed_ordinals'])
 for row,(n,h) in zip(a['actual_completed_ordinals'],actual):
  assert row['ordinal']==n and row['source_pts']==256*n and row['native_raw']['sha256']==h;accept(n,R/row['native_raw']['path'],h,a['actual_chunk'],ref(lg))
 chunks.append({'chunk':a['actual_chunk'],'actual_archive_manifest':ref(m),'actual_exit':a['process_exit_code'],'actual_completed':len(actual),'actual_timing_utc':a['actual_timing_utc']})
if final:
 assert sorted(refs)==list(range(252)),'actual completed 252 production receipts required'
 assert {int(x.stem[1:]) for x in (P/'native-raw-E').glob('f*.png')}==set(refs),'unlogged or absent raw PNG'
F=P/('FINAL-E-proof/actual-native-production-receipts.json' if final else 'E-current-native-production-receipts.json');F.parent.mkdir(exist_ok=True,parents=True)
F.write_text(json.dumps({'exact_native_checkpoint':native,'actual_full_anchor_plan':ref(planpath),'actual_render_mode':'full original T1, EEVEE8 540x960 same E, source exact 60fps, no cull','complete':final,'actual_completed_verified_count':len(refs),'actual_missing_ordinals':sorted(set(range(252))-set(refs)),'actual_chunks':chunks,'actual_frame_receipts':[refs[n] for n in sorted(refs)]},indent=2)+'\n')
print('ACTUAL logged full-E native receipts checked',len(refs),'of252',ref(F))

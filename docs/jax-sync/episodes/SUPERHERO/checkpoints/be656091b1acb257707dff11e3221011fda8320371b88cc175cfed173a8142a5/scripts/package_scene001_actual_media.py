"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Only after 102 actual current-revision native frames. Lossless exact media and private witness manifests."""
from pathlib import Path
from PIL import Image
from fractions import Fraction
import json,hashlib,subprocess,sys
E=Path(__file__).resolve().parents[1];N=E/'scene001';r=sys.argv[1];D=N/f'renders-{r}';OUT=N/f'qa-{r}';OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(E/'qa-scene-v2'));import check_scene_ledger as g
L=json.loads((E/'SUPERHERO-recovery-scene-ledger.json').read_text());scene=L['scenes'][0];source=L['source']['video']['sha256'];pts=json.loads((E/'source-spec/pts-manifest.json').read_text())['frames']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def ev(p):
 p=Path(p);return dict(path=str(p.relative_to(E)),sha256=sha(p))
def save(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n');return p
native=N/f'SCENE001-recovery-V1-native-{r}.blend';proof=json.loads((N/f'native-build-{r}-proof.json').read_text());assert sha(native)==proof['native_scene_sha256']
Q=E/'input/scene001-context/exact-native-rgb';world=[];rows=[]
for f in range(102):
 raw=D/f'raw-f{f:04d}.png';final=D/f'f{f:04d}.png';pair=D/f'pair-f{f:04d}.png';src=Q/f'f{f:04d}.png';wfile=D/f'world-f{f:04d}.json'
 assert all(p.is_file() for p in [raw,final,pair,src,wfile]),f
 w=json.loads(wfile.read_text());assert w['ordinal']==f and w['pts']==pts[f]['pts'] and w['scene_native_sha256']==sha(native) and w['native_raw_frame_sha256']==sha(raw) and w['captioned_actual_render_sha256']==sha(final)
 # Full decoded actual pair exact deterministic pixels as required by official scene checker.
 assert Image.open(pair).convert('RGB').tobytes()==g.compose_rgb(src,final).tobytes(),f
 sid=next(x['id'] for x in L['shots'][:6] if x['first']<=f<=x['last'])
 rows.append(dict(ordinal=f,shot_id=sid,source_pts=pts[f]['pts'],source_elapsed=pts[f]['elapsed'],render_elapsed=pts[f]['elapsed'],source=ev(src),render=ev(final),paired_view=ev(pair),native_raw=ev(raw),native_world=ev(wfile)));world.append(w)
pairs=save(OUT/'scene001-exact-pairs.json',dict(source_sha256=source,scene_id=scene['id'],version='V1',rows=rows))
worldfile=save(OUT/'scene001-actual-native-world-track.json',dict(source_sha256=source,native_scene_sha256=sha(native),scene_id=scene['id'],version='V1',rows=world))
def clip(name,pattern,first,n,rate='30',lossless=True):
 o=OUT/name
 cmd=['ffmpeg','-v','error','-y','-threads','2','-framerate',rate,'-start_number',str(first),'-i',str(D/pattern),'-frames:v',str(n),'-an']
 if lossless:cmd+=['-c:v','libx264rgb','-threads','2','-preset','ultrafast','-crf','0','-pix_fmt','rgb24']
 else:cmd+=['-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p']
 cmd+=['-video_track_timescale','60000','-fps_mode','passthrough',str(o)]
 subprocess.run(cmd,check=True)
 m=g.media_timeline(o);expect=Fraction(1,1)/Fraction(rate)
 assert not m['has_audio'] and len(m['pts'])==n and m['elapsed']==[i*expect for i in range(n)],name
 return o
master=clip('scene001-native-exact-lossless.mp4','f%04d.png',0,102)
normal=clip('scene001-source-native-exact-normal.mp4','pair-f%04d.png',0,102)
slow=clip('scene001-source-native-exact-quarter.mp4','pair-f%04d.png',0,102,'15/2')
preview=clip('Agent2-SUPERHERO-SCENE001-V1-CANDIDATE.mp4','f%04d.png',0,102,lossless=False)
# Verify decoded actual RGB against frame bytes, not just ffprobe.
for clipfile,pat in [(master,'f%04d.png'),(normal,'pair-f%04d.png'),(slow,'pair-f%04d.png')]:
 expected=[hashlib.sha256(Image.open(D/(pat%f)).convert('RGB').tobytes()).hexdigest() for f in range(102)]
 assert g.decoded_pixel_hashes(clipfile)==expected,clipfile
shot_files={}
for shot in L['shots'][:6]:
 a,z=shot['first'],shot['last'];sub=rows[a:z+1];sp=save(OUT/(shot['id']+'-pairs.json'),dict(source_sha256=source,shot_id=shot['id'],version='V1',rows=sub));motion=clip(shot['id']+'-actual-motion.mp4','pair-f%04d.png',a,z-a+1);misc=[]
 for role in shot['cast_variants']:
  sw=[]
  for f in range(a,z+1):
   name=world[f]['actor_samples'][role]['misc'];tid=int(name.split(' Misc ')[-1].split('.')[0])
   if not sw or sw[-1]['texture_id']!=tid:sw.append(dict(ordinal=f,texture_id=tid,active_native_packed_image=name))
  misc.append(dict(cast_variant=role,binding={'channel':'misc_fx','object':'Misc','material':'MT_Misc'},other_expression_layers=False,switches=sw))
 mf=save(OUT/(shot['id']+'-native-Misc.json'),dict(shot_id=shot['id'],version='V1',actors=misc,physical_static_portrait_texture=world[a]['portrait']['texture']))
 shot_files[shot['id']]=dict(pairs=ev(sp),motion=ev(motion),misc=ev(mf))
# Source exact causal contact measurements, not semantic assertion of PASS.
contacts={}
for f in [0,15,54,66,67,76,77,78,79,84,85,87,88,92,93,94,101]:
 w=world[f];contacts[str(f)]={'hero_left_distal':w['actor_samples']['Hero']['left_hand'],'hero_left_sole':w['actor_samples']['Hero']['left_foot'],'hero_right_sole':w['actor_samples']['Hero']['right_foot'],'piano':w['piano'],'cash':w['cash'],'native_raw_frame_sha256':w['native_raw_frame_sha256']}
contact_file=save(OUT/'critical-actual-native-contact-samples.json',dict(scene_id=scene['id'],version='V1',source_sha256=source,actual_world=ev(worldfile),samples=contacts,warning='Numeric geometry witnesses only; source/visual actual causal PASS requires actual full scene review and independent sign.'))
cut_files={}
for left,right in zip(L['shots'][:5],L['shots'][1:6]):
 a=list(range(left['last']-3,left['last']+1));c=list(range(right['first'],right['first']+4))
 def rr(seq):return [dict(ordinal=f,source_sha256=rows[f]['source']['sha256'],render_sha256=rows[f]['render']['sha256']) for f in seq]
 p=save(OUT/(left['id']+'-to-'+right['id']+'-cut.json'),dict(left_shot=left['id'],right_shot=right['id'],version='V1',before=rr(a),after=rr(c)))
 cut_files[right['id']]=ev(p)
receipt=save(OUT/'actual-media-ready.json',dict(status='ACTUAL_102_CURRENT_NATIVE_MEDIA_BYTES_AND_PTS_VERIFIED_NOT_VISUAL_APPROVAL',native_scene=ev(native),scene_pairs=ev(pairs),actual_world=ev(worldfile),contacts=ev(contact_file),full_scene_render=ev(master),normal_silent_comparison=ev(normal),slow_comparison=ev(slow),preview=ev(preview),shot_files=shot_files,cut_files=cut_files,source_rgb_and_output_rgb_checked=True,exact_count=102,slow_factor='4',pending='Producer full scene chronology + source contact/visual QA; independent QA5 and root formal whole scene afterward. No scene2.'))
print('ACTUAL FULL SCENE MEDIA READY',r,sha(receipt),preview.stat().st_size,sha(preview),flush=True)

"""Build actual whole-scene evidence from a single immutable native frame track and readback.
No issue/QA sign-off is issued here. Draft proof requires later direct producer motion + source review.
Run for final candidate only after all130 native frames and evaluated actual Blender readback exist.
"""
from pathlib import Path
import json,hashlib,sys,subprocess
from fractions import Fraction
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';sys.path.insert(0,str(P/'qa'))
from check_scene_ledger import compose_rgb,PHASE_FIELDS,decoded_pixel_hashes,scene_track_digest
from check_ledger import basis
TAG=sys.argv[1];NATIVE=O/f'scene01-native-{TAG}.blend';R=O/f'{TAG}-full';N=O/f'{TAG}-native-readback.json';D=O/f'{TAG}-actual-proof'
assert NATIVE.is_file() and N.is_file() and R.is_dir() and not D.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':p.relative_to(P).as_posix(),'sha256':sha(p)}
def out(n,x):
 p=D/n;p.write_text(json.dumps(x,indent=2)+'\n');return p
L=json.loads((P/'scene-ledger-recovery.json').read_text());sc=L['scenes'][0];a=sc['v1_attempts'][-1];src=L['source']['video']['sha256'];start=a['attempt_started_utc']
assert start and not a['voided_utc'] and sha(P/a['receipt']['path'])==a['receipt']['sha256']
native=json.loads(N.read_text());rows=native['actual_current_all_frames'];assert native['native_checkpoint_sha256']==sha(NATIVE) and native['source_sha256']==src and native['actual_scene_start_receipt_sha256']==a['receipt']['sha256']
assert len(rows)==130 and [x['ordinal'] for x in rows]==list(range(130)) and native['global_shadows']
assert all(r['tail_visible']==(r['ordinal']<79) and r['misc_expected']==r['misc_current'] and r['misc_MOM']==24 and r['clipper_grip_gap']<1e-4 and (r['tail_endpoint_gap'] is None or r['tail_endpoint_gap']<1e-4) for r in rows)
assert all(r['hair_attachment_influence']==(1.0 if r['ordinal']<=96 else 0.0) for r in rows)
assert sorted(p.name for p in R.glob('f*.png'))==[f'f{i:04d}.png' for i in range(130)]
D.mkdir();(D/'pairs').mkdir();(D/'boards').mkdir();allpairs=[];shotrows={sid:[] for sid in sc['shot_ids']}
for i in range(130):
 s=P/f'source/context174/f{i:04d}.png';r=R/f'f{i:04d}.png';p=D/'pairs'/f'f{i:04d}.png';compose_rgb(s,r).save(p)
 sid='P01' if i<72 else 'P02';elapsed=str(Fraction(i,60));x={'ordinal':i,'source_pts':i*256,'source_elapsed':elapsed,'render_elapsed':elapsed,'source':ref(s),'render':ref(r),'paired_view':ref(p)}
 shotrows[sid].append(x);allpairs.append(dict(x,shot_id=sid))
for k,rr in shotrows.items():out(k+'-pairs.json',{'source_sha256':src,'shot_id':k,'version':'V1','rows':rr})
aggregate={'source_sha256':src,'scene_id':'SCENE01','version':'V1','rows':allpairs};pa=out('scene-pairs.json',aggregate)
# Lossless exact decoded current pixels; never source audio. These are evidence clips, not user-facing recompression.
def video(pattern,dest,fps,first,count):
 subprocess.run(['ffmpeg','-v','error','-threads','2','-framerate',str(fps),'-start_number',str(first),'-i',str(pattern),'-frames:v',str(count),'-an','-c:v','libx264rgb','-crf','0','-preset','ultrafast','-pix_fmt','rgb24','-threads','2','-video_track_timescale','60000',str(dest)],check=True)
 return dest
full=video(R/'f%04d.png',D/'SCENE01-native-silent-lossless.mp4',60,0,130)
normal=video(D/'pairs/f%04d.png',D/'SCENE01-source-native-1x-lossless.mp4',60,0,130)
slow=video(D/'pairs/f%04d.png',D/'SCENE01-source-native-quarter-lossless.mp4',15,0,130)
for sid,lo,hi in [('P01',0,71),('P02',72,129)]:video(D/'pairs/f%04d.png',D/(sid+'-source-native-1x-lossless.mp4'),60,lo,hi-lo+1)
# Validate actual clip decode immediately; official gate independently verifies current pixel binding later.
def rgbsha(path):
 with Image.open(path) as im:return hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
expected=[rgbsha(R/f'f{i:04d}.png') for i in range(130)];expected_pairs=[rgbsha(D/'pairs'/f'f{i:04d}.png') for i in range(130)]
assert decoded_pixel_hashes(full)==expected and decoded_pixel_hashes(normal)==expected_pairs and decoded_pixel_hashes(slow)==expected_pairs
# All-frame direct review contact boards (source left, native right); no hidden gaps or still substitutions.
for lo in range(0,130,8):
 ns=list(range(lo,min(130,lo+8)));im=Image.new('RGB',(740,340*((len(ns)+1)//2)),(21,21,21));dr=ImageDraw.Draw(im)
 for idx,i in enumerate(ns):
  x=(idx%2)*370;y=(idx//2)*340;dr.text((x+3,y+3),f'Source | Agent1 actual {TAG} f{i:04d} / {i/60:.4f}s',fill='white')
  with Image.open(D/'pairs'/f'f{i:04d}.png') as pv:
   pv.thumbnail((362,318));im.paste(pv,(x+(370-pv.width)//2,y+18))
 im.save(D/'boards'/f'f{lo:04d}-f{ns[-1]:04d}.jpg',quality=90)
# Misc actual checked from evaluated scene, one source-stable actor switches costume state not body identity.
for shot in L['shots'][:2]:
 lo,hi=shot['first'],shot['last'];actors=[]
 for cv in shot['cast_variants']:
  id='MOM' if cv=='MOM' else 'JAX';key='misc_MOM' if id=='MOM' else 'misc_current';prev=None;sw=[]
  # The hair/bald cast IDs both reference one actual JAX; nominal appearance variant is not another native actor.
  for row in rows[lo:hi+1]:
   n=row[key]
   if n!=prev:sw.append({'ordinal':row['ordinal'],'texture_id':n});prev=n
  actors.append({'cast_variant':cv,'binding':{'channel':'misc_fx','object':'Misc','material':'MT_Misc'},'other_expression_layers':False,'switches':sw})
 out(shot['id']+'-misc.json',{'shot_id':shot['id'],'version':'V1','actors':actors,'actual_native_shared_actor_id':{'JAX_HAIR':'JAX','JAX_BALD':'JAX','MOM':'MOM'}})
# Exact 5+5 frame boundary; native camera hard cut, source pose/attachment proof shared.
cut={'left_shot':'P01','right_shot':'P02','version':'V1'}
for name,ordinals in [('before',range(67,72)),('after',range(72,77))]:cut[name]=[{'ordinal':i,'source_sha256':allpairs[i]['source']['sha256'],'render_sha256':allpairs[i]['render']['sha256']} for i in ordinals]
out('P01-P02-internal-cut.json',cut)
# Actual evaluated numeric QA evidence remains unedited; source visibility decisions and intent review
# must be supplied by reviewer explicitly before final action-phase PASS and official ledger.
summary={'scene_id':'SCENE01','source_sha256':src,'candidate':TAG,'actual_native_sha256':sha(NATIVE),'actual_all_frame_count':len(rows),'actual_scene_pairs':ref(pa),'actual_render_track_sha256':scene_track_digest(aggregate),'full_scene_render':ref(full),'normal_silent_comparison':ref(normal),'slow_comparison':ref(slow),'actual_evaluated_native':ref(N),'actual_pose_and_obstacle_candidates':[{k:r[k] for k in ('ordinal','foot_sole_min_z','tail_endpoint_gap','clipper_grip_gap','teeth_to_head_nearest_gap','teeth_head_BVH_overlap','overlap_candidates')} for r in rows],'actual_pixel_binding_verified':True,'producer_review_not_yet_recorded':True,'no_qa_or_scene_pass':True}
out('actual-proof-inventory.json',summary)
print('ACTUAL_PROOF_PACKAGED',TAG,sha(pa),sha(full),sha(normal),sha(slow),flush=True)

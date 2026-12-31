"""SANITIZED DOCS RECOVERY RECIPE ONLY. Requires separately authorized private local source/native inputs. This script cannot approve its own result."""
"""Only after 102 actual current-revision native frames. Lossless exact media and private witness manifests."""
from pathlib import Path
from PIL import Image
from fractions import Fraction
import json,hashlib,subprocess,sys
E=Path(__file__).resolve().parents[1];N=E/'scene001';r=sys.argv[1];D=N/f'renders-{r}';OUT=N/f'qa-{r}';OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(E/'qa-scene-v2'));import check_scene_ledger as g
assert r=='R5d-cloud';L=json.loads((E/'historic-R5b/SUPERHERO-recovery-scene-ledger.json').read_text());scene=L['scenes'][0];source=L['source']['video']['sha256'];pts=json.loads((E/'source-spec/pts-manifest.json').read_text())['frames']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def ev(p):
 p=Path(p);return dict(path=str(p.relative_to(E)),sha256=sha(p))
def save(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n');return p
native=N/f'SCENE001-recovery-V1-native-{r}.blend';proof=json.loads((N/f'native-build-{r}-proof.json').read_text());assert sha(native)==proof['native_scene_sha256'];reuse=json.loads((N/'R5d-cloud-actual-retention-completed-draft.json').read_text());assert reuse['all_source_changed_scope_fresh'] and reuse['current_native_sha256']==sha(native) and reuse['fresh_current_count']==19 and reuse['retained_prior_raw_count']==83
Q=E/'private-source/scene001-context/exact-native-rgb';world=[];rows=[]
for f in range(102):
 raw=D/f'raw-f{f:04d}.png';final=D/f'f{f:04d}.png';pair=D/f'pair-f{f:04d}.png';src=Q/f'f{f:04d}.png';wfile=D/f'world-f{f:04d}.json'
 assert all(p.is_file() for p in [raw,final,pair,src,wfile]),f
 w=json.loads(wfile.read_text());assert w['ordinal']==f and w['pts']==pts[f]['pts'] and w['scene_native_sha256']==sha(native) and w['native_raw_frame_sha256']==sha(raw) and w['captioned_actual_render_sha256']==sha(final)
 # Full decoded actual pair exact deterministic pixels as required by official scene checker.
 assert Image.open(pair).convert('RGB').tobytes()==g.compose_rgb(src,final).tobytes(),f
 sid=next(x['id'] for x in L['shots'][:6] if x['first']<=f<=x['last'])
 rows.append(dict(ordinal=f,shot_id=sid,source_pts=pts[f]['pts'],source_elapsed=pts[f]['elapsed'],render_elapsed=pts[f]['elapsed'],source=ev(src),render=ev(final),paired_view=ev(pair),native_raw=ev(raw),native_world=ev(wfile),raw_pixel_lineage=(w['raw_pixel_reuse_provenance'] if 'raw_pixel_reuse_provenance' in w else {'origin':'ACTUAL_FRESH_CURRENT_CLOUD_R5d_NATIVE_RENDER','current_render_native_sha256':sha(native),'no_GH_pixels':True})));world.append(w)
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
preview=clip('Agent2-SUPERHERO-SCENE001-CLOUD-R5d-V1-CANDIDATE.mp4','f%04d.png',0,102,lossless=False)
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

# Previous head-look actual proof is immutable historical R5b->R5c retest;
# current R5d independently proves noncash/head/camera dependency unchanged.
head_issue=N/'qa-R5c-cloud/source-head-turn-before-after-witness.json'
assert head_issue.is_file()
issue_rows=[];oldD=N/'renders-R5c-cloud'
for f in range(85,102):
 old=oldD/f'raw-f{f:04d}.png';ow=oldD/f'world-f{f:04d}.json';new=D/f'raw-f{f:04d}.png';oldworld=json.loads(ow.read_text());assert oldworld['native_raw_frame_sha256']==sha(old) and oldworld['scene_native_sha256']==reuse['prior_current_cloud_native_sha256'] and 'raw_pixel_reuse_provenance' not in world[f]
 issue_rows.append(dict(ordinal=f,source_pts=f*512,source=rows[f]['source'],prior_actual_R5c_raw=ev(old),prior_actual_R5c_world=ev(ow),current_fresh_R5d_raw=ev(new),current_captioned_R5d=rows[f]['render'],current_R5d_world=rows[f]['native_world'],actual_current_cash_underside_contact=world[f]['cash']['actual_triangular_underside_support']))
from PIL import ImageDraw
board=Image.new('RGB',(1620,5*200),'white');d=ImageDraw.Draw(board)
for i,f in enumerate([89,90,92,93,101]):
 y0={89:0,90:55,92:330,93:420,101:420}[f]
 for k,(p,label) in enumerate([(E/rows[f]['source']['path'],'Source original'),(oldD/f'f{f:04d}.png','R5c prior actual'),(D/f'f{f:04d}.png','R5d current actual')]):
  im=Image.open(p).convert('RGB').resize((540,960),Image.Resampling.LANCZOS);board.paste(im.crop((0,y0,540,y0+176)),(k*540,i*200+24));d.text((k*540+4,i*200+3),label+f' f{f}',fill='black')
bp=OUT/'actual-cash-source-before-after-private-1to1.jpg';board.save(bp,quality=94)
cash_issue=save(OUT/'actual-cash-readability-before-after-witness.json',dict(issue_id='SH-REC-SC1-I12',original_source_sha256=source,current_native_sha256=sha(native),actual_current_cash_only_scope_native_save=ev(N/'actual-R5d-cash-only-native-save-proof.json'),current_same_provider_unchanged_frame_witness=ev(N/'actual-R5d-cloud-cash-only-retention-witness.json'),actual_original_complaint='Source f89–90 printed cash face and held source white-grey banknote/yellow band at f93–101; prior actual R5c read as edge-on green/yellow bar, impairing punchline.',source_causal_catch_ordinal=93,actual_current_retest_ordinals=list(range(85,102)),rows=issue_rows,actual_internal_board=ev(bp),visual_review_pending=True))
origin_manifest=save(OUT/'actual-cloud-raw-frame-lineage.json',dict(source_sha256=source,current_native_sha256=sha(native),old_native_sha256=reuse['prior_current_cloud_native_sha256'],actual_witness_reuse_proof=ev(N/'actual-R5d-cloud-cash-only-retention-witness.json'),prior_actual_R5c_raw_lineage=ev(N/'qa-R5c-cloud/actual-cloud-raw-frame-lineage.json'),rows=[dict(ordinal=x['ordinal'],source_pts=x['source_pts'],actual_raw_png_sha256=x['native_raw']['sha256'],actual_current_evaluated_world_sha256=x['native_world']['sha256'],raw_pixel_lineage=x['raw_pixel_lineage']) for x in rows],reused_raw_count=sum('raw_pixel_reuse_provenance' in w for w in world),fresh_native_render_count=sum('raw_pixel_reuse_provenance' not in w for w in world),no_GH_pixels=True))
receipt=save(OUT/'actual-media-ready.json',dict(source_head_turn_issue_witness=ev(head_issue),head_retest_historical_current_noncash_equivalence=ev(N/'R5d-cloud-actual-full102-current-native-world-no-retention.json'),source_cash_readability_issue_witness=ev(cash_issue),source_context_evidence=ev(N/'actual-source-context-evidence-scene001.json'),cloud_raw_frame_lineage=ev(origin_manifest),cloud_same_provider_witness_reuse_proof=ev(N/'actual-R5d-cloud-cash-only-retention-witness.json'),status='ACTUAL_102_CURRENT_NATIVE_MEDIA_BYTES_AND_PTS_VERIFIED_NOT_VISUAL_APPROVAL',native_scene=ev(native),scene_pairs=ev(pairs),actual_world=ev(worldfile),contacts=ev(contact_file),full_scene_render=ev(master),normal_silent_comparison=ev(normal),slow_comparison=ev(slow),preview=ev(preview),shot_files=shot_files,cut_files=cut_files,source_rgb_and_output_rgb_checked=True,exact_count=102,slow_factor='4',pending='Actual cloud R5d source cash-only correction, prior same-provider actual raw retained only for proven unchanged dependency/world and actual runtime witness. All cash affected frames fresh. Independent visual review/issue and scene signatures pending. No GH pixels; no scene2.'))
print('ACTUAL FULL SCENE R5d MEDIA READY',sha(receipt),preview.stat().st_size,sha(preview),flush=True)

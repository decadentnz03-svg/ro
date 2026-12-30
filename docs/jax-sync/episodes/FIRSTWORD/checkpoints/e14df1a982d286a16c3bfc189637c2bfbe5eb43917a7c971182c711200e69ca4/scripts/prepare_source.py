from pathlib import Path
import hashlib,json,subprocess,ast
from fractions import Fraction
P=Path(__file__).resolve().parents[1]
def sha(x):
 with Path(x).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ref(x):
 p=Path(x)
 if not p.is_absolute():p=P/p
 return {'path':str(p.relative_to(P)),'sha256':sha(p)}
def write(p,j):
 p=P/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n');return ref(p)
old=json.load(open(P/'historical-recovered/scene-ledger.json'))
src=P/'source/FIRSTWORD.source.mp4'
s=sha(src);assert s=='0fe6dbbdf181e94e996a87ae6365bce370595dc9a5ed13019cf51d8f4e678ddb'
j=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_frames','-show_entries','stream=width,height,time_base,r_frame_rate:frame=best_effort_timestamp','-of','json',str(src)]))
t=Fraction(j['streams'][0]['time_base']);frames=[int(v['best_effort_timestamp']) for v in j['frames']]
assert len(frames)==2818 and all(f==n*256 for n,f in enumerate(frames)) and t==Fraction(1,15360)
clock={'source_sha256':s,'time_base':str(t),'frames':[{'ordinal':n,'pts':f,'elapsed':str(Fraction(f-frames[0])*t)} for n,f in enumerate(frames)]}
write('preflight/exact_pts.json',clock)
sc=[{k:z[k] for k in ('id','first','last','shot_ids','lead_in','payoff','intent')} for z in old['scenes']]
sh=[{k:z[k] for k in ('id','first','last')} for z in old['shots']]
assert sc[0]['first']==0 and sc[-1]['last']==2817 and len(sh)==44
write('preflight/global-source-semantic-partition-R2.json',{'source':ref(src),'exact_pts':ref('preflight/exact_pts.json'),'scene_partition':sc,'camera_partition':sh,'source_story_intent':old['source']['story_intent'],'method':'Original exact source video and source-derived partition restored; actual complete source decode PTS fresh. Prior source review evidence preserved; no native approval carried forward.','source_overview_boards':[ref(x) for x in sorted((P/'source').glob('overview-*.jpg'))],'source_cast_ref':ref('source/cast-refs.jpg'),'historical_scene_ledger_archive':ref('historical-recovered/scene-ledger.json')})
C=P/'source/scene01-context'
manifest=write('preflight/source-context-exact-R2.json',{'source_sha256':s,'scene_id':sc[0]['id'],'first':0,'last':263,'rows':[{'ordinal':n,'source_pts':frames[n],'elapsed':str(Fraction(n,60)),'source':ref(C/f'exact-sequence/f{n:04d}.png')} for n in range(264)]})
old_script=ast.parse((C/'build_scene1_action_sheet.py').read_text())
base={}
for x in old_script.body:
 if isinstance(x,ast.Assign) and len(x.targets)==1 and isinstance(x.targets[0],ast.Name) and x.targets[0].id in ('phases','caps','shots'):
  base[x.targets[0].id]=ast.literal_eval(x.value)
phases=[]
for i,row in enumerate(base['phases']):
 a,b=row['range']; actors=['Dad','Jax','Mom'] if a<115 else ['Dad','Jax','Mom','Brother'] if a<158 else ['Dad','Jax','Mom'] if a<192 else ['Dad','Mom','Brother']
 transfer='Dad seated and Jax native arm touches chair rail; bird and web attached to physical head; no transfer.'
 relative='Source chair/rail, body and supported prop stable; source camera alone moves.'
 endpoint='Existing native Dad armature and R6 empty joints, Jax near palm at rail. Feet/seat supported.'
 if 115<=a<158:transfer='Mom holds same blue slide in existing near hand/arm endpoint; Brother beside her.';relative='Source slide remains below hand, correct down/out arm, same grip, no invented prop swap.';endpoint='Existing Mom native arm only, same distal endpoint and same GLB asset; Dad chair/Jax rail unchanged.'
 elif 158<=a<=191:
  transfer='Existing head-bound bird/web start; source bird lift167–172, last visible182; same web descends from face170/171 and reaches real lawn186.' if a>=163 else 'Original held bird/web still at head, Jax rail, native seated Dad; no prop transfer.'
  relative='Source web rotates/peels down through chest/lap/under chair and softly flattens at lawn f186–191; bird moves up-left with visible source, absent183. No invented flight beyond source.'
  endpoint='Existing head joint attachment until actual release, then continuous physical world prop trajectory. Keep original mesh.'
 elif a>=192:
  if a<=211:transfer='Same Mom near native arm holds same slide; held through211.'
  elif a<=221:transfer='Near arm native rotates down at212; hold through221, actual source distal slide relative position.'
  elif a<=228:transfer='Source clear release222, then continuous world fall/rotation, no hand contact after222.'
  else:transfer='First source pad impact229, flat230; same physical mesh rests through251.'
  relative='Slide same native asset on actual distal endpoint, source held/spin/fall/contact phase and source near-foot position; no arbitrary finger/wrist.'
  endpoint='Existing Mom near-arm pivot and distal location; source hand/prop ownership before/after release. Native joints only; actual ground after impact.'
 phases.append({'id':f'phase{1+i:02}','first':a,'last':b,'key_ordinals':sorted(set([a,b,(a+b)//2])),'actor_ids':[f'FIRSTWORD-{x}-R2' for x in actors],
 'cause_and_effect':row['beat'],'actor_and_prop':row['beat']+' Actors: '+', '.join(actors),'hand_owner_before_contact_transfer_release_after':transfer,
 'hand_prop_relative_motion_and_deformation':relative,'native_attachment_and_distal_endpoint':endpoint,
 'root_vs_ground_background_camera':'Dad remains seated; standing family planted. Repositioning across source cuts only when visually proved and actual ground contact; source camera motions are not actor teleport.',
 'left_foot_plant_lift_land_gap_slip':'All source-visible stationary actors planted/seat supported throughout phase, no invented walk. Verify actual left contact/support world/visible close sequence, source crop noted.',
 'right_foot_plant_lift_land_gap_slip':'All source-visible stationary actors planted/seat supported throughout phase, no invented walk. Verify actual right contact/support world/visible close sequence, source crop noted.',
 'visibility_or_source_exception':'Source cut/crop can hide actor or prop; retain physical state and verify visible source chronology. Original native gray/black Dad owner override; no claim hidden action beyond source. No protected source audio.'})
sheet={'source_sha256':s,'scene_id':sc[0]['id'],'first':0,'last':251,'lead_in':None,'payoff':sc[0]['payoff'],'shots':sh[:5],'story_intent':sc[0]['intent'],
 'source_viewing':{'full_source':True,'normal_silent':True,'slow':True,'chronological':True,'method':'decoded_sequential_plus_tracking'},
 'source_context':{'frames':manifest,'normal_silent_clip':ref(C/'SCENE01-source-context-lossless-normal.mp4'),'slow_silent_clip':ref(C/'SCENE01-source-context-lossless-half.mp4'),'slow_factor':'2'},
 'phases':phases,'source_native_exact_captions':base['caps'],
 'source_action_measurements':[ref(C/'scene01-source-camera-landmarks.json'),ref(C/'scene01-source-prop-pixel-track.json'),ref(C/'scene01-source-clock-motion-proof.json')],
 'source_ordered_witness':[ref(x) for x in sorted(C.glob('*.jpg'))],
 'recovery_status':'Historical previous S001/S002 dual-approved output only exists as private preview Library; native original checkpoint and raw pairs purged. All252 fresh actual native renders must be rebuilt and independently reviewed. Do not reuse old start/approval. Historical F/E images and approved original cast as visual guidelines only. Fresh R2 cast native checkpoint and scene-specific root+QA5 scope required.',
 'source_ellipsis':'0–162 inclusive, absent163 onward','source_hard_cuts':[61,115,158,192,252],
 'source_specific_build':'All252 fresh within single coherent scene, native correct gray Dad, real support under Dad seated, source Jax rail, source physical Mom/Brother and current CC0 blue slide grip/release/impact, physical source bird/web, source self-built hero house and chair/pad/terrain using exact immutable T1 canonical input. True local natural source balanced shadows, no global grade. All 5 angles jointly authored; no formal shot gates. Native fresh backup before render. No scene2.'}
write('preflight/FIRSTWORD-SCENE01-source-intent-sheet-Recovery-R2.json',sheet)
print('fresh actual PTS',len(frames),'scene manifest',manifest,'source sheet',ref('preflight/FIRSTWORD-SCENE01-source-intent-sheet-Recovery-R2.json'))

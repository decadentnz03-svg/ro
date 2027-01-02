"""Actual full E semantic scene evidence package. DRAFT only until real whole source/native visual and motion review.
Do not run on partial render or fabricated native contact data. No private or public communications.
"""
from pathlib import Path
from fractions import Fraction
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,sys,subprocess
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'episode/SCENE01-recovery';V='E'
def ref(p):
 p=Path(p)
 if not p.is_absolute():p=R/p
 assert p.is_file() and p.stat().st_size>0,p
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return {'path':str(p.relative_to(R)),'sha256':h}
def put(name,doc):
 p=P/name;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n');return ref(p)
ledger_path=R/'scene-ledger-recovery-R3.json';l=json.loads(ledger_path.read_text());scene=l['scenes'][0];assert scene['v1_attempts'][0]['receipt']
raw=P/f'native-raw-{V}';render=P/f'actual-composited-{V}';pairs=P/f'paired-{V}'
assert sorted(int(p.stem[1:]) for p in raw.glob('f*.png'))==list(range(252)),'actual 252 raw native frames required'
subprocess.check_call([sys.executable,str(R/'recovery_scripts/audit_render_receipts.py'),'--final'])
contact_path=P/f'scene-{V}-actual-native-readback-contact.json'
contact=json.load(open(contact_path));assert contact['actual_source_range']==[0,251] and contact['canonical_raw_rest_equal'] and contact['native_actual_sha256']==ref(P/f'FIRSTWORD-SCENE01-native-{V}.blend')['sha256']
cf={x['ordinal']:x for x in contact['actual_native_contact_rows']};assert sorted(cf)==list(range(252))
subprocess.check_call([sys.executable,str(R/'recovery_scripts/composite_scene1.py'),V])
def enc(folder,first,last,fps,name,user=False):
 p=P/name
 cmd=['ffmpeg','-v','error','-y','-framerate',str(fps),'-start_number',str(first),'-i',str(folder/'f%04d.png'),'-frames:v',str(last-first+1),'-an','-threads','2']
 cmd+=['-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p'] if user else ['-c:v','libx264rgb','-preset','ultrafast','-crf','0','-pix_fmt','rgb24']
 cmd+=[str(p)];subprocess.check_call(cmd)
 return ref(p)
clock=l['source']['video']['sha256'];S=P/'FINAL-E-proof';S.mkdir(exist_ok=True)
rows=[];rawrefs=[]
for n in range(252):
 src=R/f'source/scene01-context/exact-sequence/f{n:04}.png';rr=render/f'f{n:04}.png';pp=pairs/f'f{n:04}.png';r0=raw/f'f{n:04}.png'
 for p in [src,rr,pp,r0]:
  with Image.open(p) as im:im.verify()
 shot=next(x for x in l['shots'][:5] if x['first']<=n<=x['last'])
 rows.append({'shot_id':shot['id'],'ordinal':n,'source_pts':n*256,'source_elapsed':str(Fraction(n,60)),'render_elapsed':str(Fraction(n,60)),'source':ref(src),'render':ref(rr),'paired_view':ref(pp)})
 rawrefs.append({'ordinal':n,'source_pts':n*256,'native_raw':ref(r0),'actual_render':ref(rr)})
agg=put('FINAL-E-proof/scene-pairs.json',{'source_sha256':clock,'scene_id':scene['id'],'version':'V1','rows':rows})
full=enc(render,0,251,60,'FIRSTWORD-SCENE01-E-native-lossless.mp4')
normal=enc(pairs,0,251,60,'FIRSTWORD-SCENE01-E-source-render-normal-lossless.mp4')
slow=enc(pairs,0,251,30,'FIRSTWORD-SCENE01-E-source-render-half-lossless.mp4')
user=enc(render,0,251,60,'FIRSTWORD-SCENE01-E-user-silent.mp4',user=True)
# True source/render sequential review boards for visual inspection. No generated fake screenshots.
fonts='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=ImageFont.truetype(fonts,16)
sheets=[]
for i in range(0,252,16):
 b=Image.new('RGB',(1440,1440),'#181d25');draw=ImageDraw.Draw(b)
 for j,n in enumerate(range(i,min(i+16,252))):
  x=(j%4)*360;y=(j//4)*360
  draw.text((x+4,y+6),f'Agent3 FIRSTWORD E f{n:04} / {n*256} PTS',font=font,fill='white')
  pp=Image.open(pairs/f'f{n:04}.png').convert('RGB').resize((360,320),Image.Resampling.LANCZOS);b.paste(pp,(x,y+29))
 p=S/f'ordered-source-native-pairs-{i:04}.jpg';b.save(p,quality=94);sheets.append(ref(p))
# Actual native source prop + original T1 evidence; authored source house set exists now in real E native checkpoint.
native=ref(P/f'FIRSTWORD-SCENE01-native-{V}.blend');nativecheck=ref(contact_path)
cp=put('FINAL-E-proof/native-checkpoint.json',{
 'native_scene':native,'source_video_sha256':clock,'exact_original_T1_preservation':ref(P/'scene-E-actual-recovered-map-preservation.json'),
 'actual_saved_native_readback':nativecheck,'actual_packed_misc_state_reopen':ref(P/'scene-E-actual-clean-reopen.json'),
 'scope_START_receipt':scene['v1_attempts'][0]['receipt'],
 'actual_additional_source_equivalence_attempt_receipts':[a['receipt'] for a in scene['v1_attempts'][1:] if a.get('receipt')],'native_authoring_proof':ref(P/'scene-E-build-record.json'),
 'actual_camera_tracks':ref(P/'scene-E-actual-recovered-camera-track.json'),'actual_prop_tracks':ref(P/'scene-E-actual-recovered-prop-track.json'),
 'actual_every_raw_logged_production_receipt':ref(P/'FINAL-E-proof/actual-native-production-receipts.json'),
 'actual_physical_lighting_only_fix':ref(P/'scene-E-physical-light-fix.json'),'actual_D_E_source_measurement':ref(P/'scene-E-actual-color-repair-f0115.json'),
 'actual_full_scene_no_forest_cull':ref(P/'scene-E-forest-probe-rejected-render-plan.json'),
 'source_authored_architecture_assets':['actual FW source-authored family yard collection','full main and entry house with physical door/wall openings, roof/eaves and window panes/light','actual real maroon chair with seat/rail/support','physical lawn fill/pale pad/concrete sidewalk/curb/asphalt','original licensed CC0 web, chick, slide'],
 'actual_frames':rawrefs,'actual_ordered_source_native_review_sheets':sheets,'user_silent_clip':user})
def check(reason,e,status='BLOCKED'):return {'status':status,'reason':reason,'na_kind':None,'evidence':e}
misc=json.load(open(P/'scene-E-native-misc-track.json'))['tracks']
keys_names=['camera','cast_appearance','misc_expression','native_rig','action_pose_timing_contact','props','environment_lighting','continuity','motion','render_integrity','story_comedy_beats']
for sh in l['shots'][:5]:
 a,b=sh['first'],sh['last'];rs=rows[a:b+1]
 mf=put(f"FINAL-E-proof/{sh['id']}-pairs.json",{'source_sha256':clock,'shot_id':sh['id'],'version':'V1','rows':rs})
 mv=enc(pairs,a,b,60,f"FINAL-E-proof/{sh['id']}-source-render-lossless.mp4")
 aa=[]
 for cid in sh['cast_variants']:
  role=cid.removeprefix('FIRSTWORD-').removesuffix('-R2');mt=misc[role];st=[next(x for x in reversed(mt) if x['first']<=a)]+[x for x in mt if a<x['first']<=b]
  aa.append({'cast_variant':cid,'binding':{'channel':'misc_fx','object':'Misc','material':'MT_Misc'},'other_expression_layers':False,'switches':[{'ordinal':max(a,x['first']),'texture_id':x['native_misc_index'],'actual_packed_image':x['actual_packed_image']} for x in st]})
 ms=put(f"FINAL-E-proof/{sh['id']}-native-misc-switches.json",{'shot_id':sh['id'],'version':'V1','actors':aa})
 ords={a,b}
 for p in sh['critical_beats']:ords.update([p['before'],p['beat'],p['after']])
 for k in ('setup','reaction','hold','payoff'):
  p=sh['comedy'][k]
  if p:ords.update([p['first'],p['last']])
 sh['v1']={'status':'DRAFT','pairs':mf,'motion_comparison':mv,'misc_switches':ms,'native_rig_proof':nativecheck,'key_ordinals':sorted(ords),'version_ids':{'rig':nativecheck['sha256'],'hair_outfit':'FIRSTWORD stable native R2 source cast original gray/black Dad override','camera':ref(P/'scene-E-actual-recovered-camera-track.json')['sha256'],'pose':nativecheck['sha256'],'timeline':agg['sha256'],'map_props':cp['sha256'],'misc':ms['sha256']},'checkpoint':cp,
 'checks':{k:check('Actual full native evidence assembled; producer whole-scene visual/action review pending, no PASS asserted.',nativecheck if k in ('native_rig','action_pose_timing_contact','props') else ms if k=='misc_expression' else cp if k=='environment_lighting' else mf) for k in keys_names},'landmark_pose_track':nativecheck,'physical_contact_state':nativecheck,'interpolation_witness':ref(P/'scene-E-actual-recovered-camera-track.json'),'produced_by':l['authority']['producer']}
l['cuts']=[]
for left,right in zip(l['shots'][:4],l['shots'][1:5]):
 before=list(range(left['last']-4,left['last']+1));after=list(range(right['first'],right['first']+5))
 def cutrows(ns):return [{'ordinal':n,'source_sha256':rows[n]['source']['sha256'],'render_sha256':rows[n]['render']['sha256']} for n in ns]
 cut=put(f"FINAL-E-proof/{left['id']}-{right['id']}-cut.json",{'left_shot':left['id'],'right_shot':right['id'],'version':'V1','before':cutrows(before),'after':cutrows(after),'actual_native_contact_and_camera':nativecheck})
 l['cuts'].append({'left_shot':left['id'],'right_shot':right['id'],'version':'V1','before':before,'after':after,'short_edge_reason':'Actual five exact source and render frames each side; source hard cut retained.','checks':{k:check('Actual cut sequence assembled; visual continuity review pending.',cut) for k in ('gaze','hands','feet','prop','pose','placement','camera','story_continuity')},'proof':cut,'produced_by':l['authority']['producer']})
# Scene action phase witnesses, source visibility explicit. Every source ordinal mapped to actual final renderer hash and actual native evaluation.
spec=json.load(open(R/scene['intent_sheet']['path']))
kinds=['hand_prop_track','native_attachment_distal_endpoint','root_vs_camera_world_track','left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy','phase_motion']
tracks={k:[] for k in kinds}
def vis(r,n,k,side=None):
 if r=='Dad':
  if n>=192 and k in ('hand_prop_track','native_attachment_distal_endpoint','left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy'):return ('OCCLUDED_IN_SOURCE','Source cut shows cropped Dad shoulder/arm, head/web/seat feet outside source frame; same actual native seated state retained.')
  return ('VISIBLE','Source seated Dad visible, cropped in later reaction; native feet suspended by seating, not planted on floor.')
 if r=='Mom':
  if 61<=n<=114 or 167<=n<=191:return ('OCCLUDED_IN_SOURCE','Source crop/other shot excludes Mom; actual scene retains physical source standing and same held slide.')
  if n<61 and k in ('left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy','hand_prop_track','native_attachment_distal_endpoint') and n<60:return ('OCCLUDED_IN_SOURCE','Source only narrow Mom edge; actual source native hold/foot state retained, detailed source contact occluded.')
  if n<=60 and k in ('left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy'):return ('OCCLUDED_IN_SOURCE','Mom feet outside original close crop; actual planted position preserved.')
  return ('VISIBLE','Source Mom visible (may be partial at early crop); native stable standing and source slide release trajectory.')
 if r=='Jax':
  if n>=182 and k in ('left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy'):return ('OCCLUDED_IN_SOURCE','Tighter source Dad push crops Jax lower legs; actual world supports tracked.')
  return ('VISIBLE','Source Jax left cropped but rail/contact or pose visible; actual standing support measured, native joints.')
 if r=='Brother':
  if n>=146 and n<=157 and k in ('left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy','native_attachment_distal_endpoint','hand_prop_track'):return ('OCCLUDED_IN_SOURCE','Source Brother near right crop increasingly exits frame; physical state stable.')
  return ('VISIBLE','Source Brother visible or partial right crop; stable native standing and reaction.')
 return ('NOT_APPLICABLE','No source actor.')
def samples(kind,phase,n):
 c=cf[n];out=[]
 for aid in phase['actor_ids']:
  role=aid.removeprefix('FIRSTWORD-').removesuffix('-R2');side='Left' if kind.startswith('left_') else 'Right'
  state,reason=vis(role,n,kind,side);z={'actor_id':aid,'visibility':state,'reason':reason}
  # Actual world measurements retained even for occluded source; explicit exceptions not claimed visible.
  if kind=='hand_prop_track':
   if role=='Dad':
    z.update({'hand':'NONE','owner':'Dad head' if n<167 else 'world effect','prop_id':'WEB/BIRD_BLUE','contact_state':('source physical web on face and bird perched' if n<=166 else 'source physical bird release and same web descent/lawn'), 'relative_motion':'Actual source indexed physical head-relative or released same props, held seated native body.','deformation_state':'Same actual web topology, source ground flatten f186 onward.'})
   elif role=='Jax':
    z.update({'hand':contact['jax_near_native_arm'].upper(),'owner':aid,'prop_id':'CHAIR_RAIL','contact_state':f"Actual native hand rail gap {c['actual_Jax_rail_gap_m']:.6f} m, source support.",'relative_motion':'Same world chair and native arm endpoint throughout; no arbitrary gesture.','deformation_state':'Existing native rigid R6 arm only.'})
   elif role=='Mom':
    z.update({'hand':contact['mom_near_native_arm'].upper(),'owner':aid if n<=221 else 'world','prop_id':'SLIPPER_BLUE','contact_state':f"{c['slide_owner']}; actual distal gap {c['actual_hand_slide_gap_m']:.6f} m.", 'relative_motion':'Source hold then native arm lower212, physical release222 then same asset rotates/falls to pad229, remains on pad after230.', 'deformation_state':'Same actual licensed scanned slide mesh with rigid physical rotation.'})
   else:z.update({'hand':'NONE','owner':None,'prop_id':None,'contact_state':'Source no hand prop; native stable Brother.', 'relative_motion':'Source standing reaction, no invented prop movement.', 'deformation_state':'Native rigid mesh only.'})
  elif kind=='native_attachment_distal_endpoint':
   if role=='Mom':pt=c['actual_Mom_distal'];parent=c['physical_props']['slide']['actual_parent_object'];att='Actual native arm distal world-keyed grip until221, source release222 then world; no fake wrist.'
   elif role=='Jax':pt=c['actual_Jax_distal'];parent=None;att='Existing native R6 distal rail contact, actual world target. Source no separate rig.'
   elif role=='Dad':pt=c['native_head_world_xyz']['Dad'];parent=c['physical_props']['web']['actual_parent_object'];att='Source head-relative physical prop keys with stable native head; release to world with actual visible source motion, no new facial geometry.'
   else:pt=c['native_hand_endpoints'][role]['Left'];parent=None;att='Source standing Brother has no object attached; actual existing native distal arm point.'
   z.update({'prop_parent':parent,'attachment_state':att,'distal_endpoint_world_xyz':pt})
  elif kind=='root_vs_camera_world_track':
   foot=c['native_foot_contacts'][role]['Left'];ground=[foot['actual_distal_contact_centroid'][0],foot['actual_distal_contact_centroid'][1],foot['support_z']]
   z.update({'root_world_xyz':c['native_actor_world_roots'][role],'ground_landmark_world_xyz':ground,'camera_world_xyz':c['camera_world'],'movement_note':'Native actor roots stay fixed for source entire family yard; source hard cuts and authored world camera movement, not actor teleport.'})
  elif kind in ('left_foot_eval_sole_gap_world_xy','right_foot_eval_sole_gap_world_xy'):
   foot=c['native_foot_contacts'][role][side];xyz=foot['actual_distal_contact_centroid'];ss=foot['support_z']
   z.update({'phase':'OTHER' if role=='Dad' else 'PLANTED','evaluated_sole_xyz':xyz,'world_xy':xyz[:2],'surface_z':ss,'sole_gap_z':xyz[2]-ss,'plant_reference_world_xy':None if role=='Dad' else cf[0]['native_foot_contacts'][role][side]['actual_distal_contact_centroid'][:2], 'planted_drift_xy':None if role=='Dad' else [xyz[i]-cf[0]['native_foot_contacts'][role][side]['actual_distal_contact_centroid'][i] for i in (0,1)],'source_contact_note':'Real seated source support; source feet not standing on lawn.' if role=='Dad' else 'Actual evaluated planted sole and true source pad/lawn, source partial crop exceptions recorded.'})
  else:
   z['motion_note']='Actual native source phase root, camera, existing native joints, physical prop and expression trace at exact ordinal; '+phase['cause_and_effect']
  out.append(z)
 return out
ph=[]
for phase in spec['phases']:
 pid=phase['id']
 for n in range(phase['first'],phase['last']+1):
  for kind in kinds:tracks[kind].append({'phase_id':pid,'ordinal':n,'source_pts':n*256,'source_sha256':rows[n]['source']['sha256'],'render_sha256':rows[n]['render']['sha256'],'actor_samples':samples(kind,phase,n)})
 ph.append({'id':pid,'result':'DRAFT',**{k:phase[k]+' Actual final native frame phase track supplied; visual motion review pending.' for k in ('cause_and_effect','actor_and_prop','hand_owner_before_contact_transfer_release_after','hand_prop_relative_motion_and_deformation','native_attachment_and_distal_endpoint','root_vs_ground_background_camera','left_foot_plant_lift_land_gap_slip','right_foot_plant_lift_land_gap_slip','visibility_or_source_exception')},'key_pairs':[{'ordinal':n,'source_sha256':rows[n]['source']['sha256'],'render_sha256':rows[n]['render']['sha256']} for n in phase['key_ordinals']]})
tr=put('FINAL-E-proof/actual-action-phase-tracks.json',{'source_sha256':clock,'scene_id':scene['id'],'version':'V1','tracks':tracks,'native_readback':nativecheck})
for z in ph:z['evidence']={kind:tr for kind in kinds}
aw=put('FINAL-E-proof/actual-action-phase-witness.json',{'source_sha256':clock,'scene_id':scene['id'],'version':'V1','phases':ph})
rev=put('FINAL-E-proof/scene-review-motion.json',{'normal_silent':False,'slow':False,'chronological':False,'intent_understood':False,'method':'decoded_sequential_plus_tracking','notes':'Pending actual complete rendered scene sequential review. Proof clips assembled, no visual pass or reviewer assertion.','normal_sha256':normal['sha256'],'slow_sha256':slow['sha256'],'pairs_sha256':agg['sha256']})
scene['v1']={'status':'DRAFT','produced_by':l['authority']['producer'],'started_utc':scene['v1_attempts'][0]['attempt_started_utc'],'scene_pairs':agg,'native_scene':native,'checkpoint':cp,'full_scene_render':full,'normal_silent_comparison':normal,'slow_comparison':slow,'slow_factor':'2','action_phase_witness':aw,'scene_review_motion':rev,'qa5_review':None,'review':None}
# All diagnosed actual visual issues retained as explicit before/same-source retest; independent signatures pending.
defs=[('FIX01',0,'B','blocking','Source camera too high / native seated composition and base path intrusion','Actual source camera and source-scale yard/roof, native source seat/hand pose, correct ground plot overlay on immutable T1.','Dad/Jax/chair/yard','camera_pose_ground','Over-high numeric camera fit and base path above local lawn.'),
('FIX02',61,'C','major','Mom source off-crop and physical chair/roof relative source proportions','Actual camera bounds, stable physical Mom/Brother+pad reposition, source-native seated pose/rail and real roof/entry geometry, original cast scale fixed.','Mom/Dad/chair/roof','camera_cast_continuity','Source projection required physical family block and vertical house/seat correction, not rig change.'),
('FIX03',115,'D','major','Cold teal source palette in D, source concrete/wall/shadows wrong','E native neutral ambient world and localized source real area lighting, true shadows; actual source/D/E semantic ROI measurement.','scene physical illumination','environment_lighting','Blue physical world illuminated shaded surfaces; no global grade.'),
('FIX04',186,'C','major','Source web lawn contact needed actual evaluated ground support proof','Same actual CC0 web mesh after physical descent and flatten, evaluated mesh bottom to source real lawn; actual current native per-frame gap proof.','WEB','physical_contact','C used authored fixed web z rather than actual mesh ground-evaluation contact.'),
('FIX05',230,'B','major','Source slide release/landing shape and actual physical contact needed final exact support','Same actual CC0 scanned slide blue source texture, native existing distal hand and exact release222/impact229/flat230, actual mesh evaluated ground proof.','SLIPPER_BLUE','physical_contact','Prior candidate fixed visual ground level without final actual evaluated support proof.')]
l['issues']=[]
for ident,n,beforev,sev,desc,chg,obj,cat,cause in defs:
 row=rows[n];sh=next(s for s in l['shots'][:5] if s['first']<=n<=s['last'])
 def item(rev):
  return {'ordinal':n,'source_pts':n*256,'elapsed':str(Fraction(n,60)),'source':row['source'],'render':ref(P/f'actual-composited-{rev}/f{n:04}.png'),'paired_view':ref(P/f'paired-{rev}/f{n:04}.png')}
 l['issues'].append({'id':'FIRSTWORD-SC01-E-'+ident,'scene_id':scene['id'],'shot_id':sh['id'],'version':'V1','severity':sev,'description':desc,'status':'OPEN','before':item(beforev),'after':item('E'),'change':chg,'regression':False,'rollback_checkpoint':None,'review':None,'actor_or_object':obj,'category':cat,'cause':cause,'qa5_review':None,'produced_by':l['authority']['producer'],'scope':'shot'})
ledger_path.write_text(json.dumps(l,indent=2,ensure_ascii=False)+'\n')
print('ACTUAL complete native scene package DRAFT',ref(ledger_path),'user silent clip',user,'lossless comparison',normal,slow)

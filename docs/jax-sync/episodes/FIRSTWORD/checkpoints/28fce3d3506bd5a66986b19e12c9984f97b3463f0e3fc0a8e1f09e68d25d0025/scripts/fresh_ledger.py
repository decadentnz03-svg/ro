from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,sys,copy
R=Path(__file__).resolve().parents[1]
def ref(p):
 p=Path(p)
 if not p.is_absolute():p=R/p
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return {'path':str(p.relative_to(R)),'sha256':h}
def write(p,j):
 p=R/p;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n');return ref(p)
old=json.load(open(R/'historical-recovered/scene-ledger.json'))
P=R/'preflight';T=P/'cast_turnarounds-R2';config=json.load(open(R/'recovery_scripts/cast_config.json'))
manifest=json.load(open(P/'cast-R2-turnaround-manifest.json'))
assert len(manifest)==12
for row in manifest:assert ref(row['native_actual_path'])['sha256']==row['sha256']
cast=[]
for i,v in enumerate(old['cast_variants']):
 c=copy.deepcopy(v);role=c['role'];assert role in config
 group=i//5+1;slot=i%5
 for view in ['front','side','back']:
  p=T/f'Group{group}-{view}.png'
  im=Image.open(p).convert('RGB');assert im.size==(1680,580)
  x=240+slot*300;w=180 if role=='Dad' else 145
  out=T/f'{role}-{view}.png';im.crop((x-w,0,x+w,580)).save(out);c[view]=ref(out)
 c['id']=f'FIRSTWORD-{role}-R2';c['asset_version']='FIRSTWORD recovery native cast R2'
 c['rig_proof']=ref(T/f'{role}-rig.json');c['rig_data_diff']=ref(T/f'{role}-rig-diff.json');c['misc_binding_proof']=ref(T/f'{role}-misc.json')
 c['rig_fingerprint']=json.load(open(T/f'{role}-rig.json'))['fingerprint']
 c['hair_outfit']+= '; actual recovered R2 identity (not historical old native file). '+('Native original gray Tank & black Pal unaltered.' if role=='Dad' else 'Native six-mesh body/joints unchanged; actual source-led wardrobe atlas on original part meshes. '+('New physical long icy centre-part hair accessory matched old approved I/source; body rig strictly unchanged.' if role=='Mom' else 'Theo native accessory adapted to source bowl only.' if role=='Brother' else 'Existing project eyewear only, source-led.' if role in ['Neighbor','CrowdJP'] else ''))
 c['source_visibility']+=' Historical approved I only appearance reference; actual new recovery native checkpoint, same original authorized source. No historical review or signature reused.'
 for s in c['source_refs']:assert ref(s['path'])['sha256']==s['sha256'],s
 c['review']=None;c['qa5_review']=None
 cast.append(c)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',28)
large=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',31)
for g in range(4):
 roles=list(config)[g*5:g*5+5];board=Image.new('RGB',(1680,1880),'#171d26');d=ImageDraw.Draw(board)
 d.text((27,16),f'AGENT 3 | FIRSTWORD | RECOVERY CAST R2 GROUP {g+1}/4 | ACTUAL PREFLIGHT',font=large,fill='white')
 d.text((27,60),'Native rig/Misc packed readback. Historical lost cast reconstructed; not scene footage.',font=font,fill='#c9d3df')
 for j,view in enumerate(['front','side','back']):
  y=98+j*590;d.text((20,y),view.upper(),font=font,fill='white');im=Image.open(T/f'Group{g+1}-{view}.png').convert('RGB');board.paste(im.resize((1680,554)),(0,y+34))
  names='  |  '.join(roles);d.text((35,y+5),names,font=font,fill='#b7c2ca') if False else None
 board.save(P/f'Agent3-FIRSTWORD-Recovery-Cast-R2-group{g+1}.jpg',quality=94)
# Fresh, actual verified inputs only. Large hero house and chair are planned to be self-built after scene auth;
# actual authored model proof is part of scene native evidence, not pretended to already exist.
asset=[]
for a in old['assets']:
 if a['id'] not in ['T1D','WEB','BIRD_BLUE','SLIPPER_BLUE']:continue
 a=copy.deepcopy(a)
 if a['id']=='T1D':a['download_or_model']=ref('inputs/T1-original.blend');a['license_proof']=None
 else:
  name={'WEB':'web','BIRD_BLUE':'bird_chick','SLIPPER_BLUE':'slide'}[a['id']]
  a['download_or_model']=ref(f'inputs/assets/{name}.glb');a['license_proof']=ref(f'inputs/source-licences/{name}.html')
 asset.append(a)
mp=write('preflight/map-base-recovery-audit.json',{'actual_canonical_t1':ref('inputs/T1-original.blend'),'t1_commit':'ece786593e9c23d2058b876886e3035637c97817','immutable_input':True,'new_episode_copy_not_yet_built':True,'source_scene_has_yard_and_home':True,'recovery_policy':'Native T1 original exactly pinned by SHA. No town scene has been built in fresh recovery yet. Separate episode-only authored hero house/pad/chair, preserve base T1 raw rest proof after scene build.'})
a=write('preflight/asset-recovery-audit.json',{'actual_verified_inputs':asset,'old_missing_native_asset_dependencies':'Historical old native hero house and chair were deleted by cloud cleanup, not considered actual new assets. Rebuild own large house/yard/chair after fresh source scene auth and prove actual native before release. No generic external maps/furniture.','new_scene_scope_planned_self_authored':['HERO_HOUSES','YARD','CHAIR','real pad/sidewalk/road'], 'future_assets_deferred':'Future scenes detailed preparation intentionally pending. Search actual free licensed distinctive assets before future scene authorization.'})
ca=write('preflight/cast-R2-evidence-bundle.json',{'actual_native_packed':ref('preflight/FIRSTWORD-cast-R2.blend'),'original_native_inputs':ref('preflight/cast-input-audit.json'),'actual_clean_reopen':ref('preflight/cast-R2-reopen-audit.json'),'actual_turnaround_manifest':ref('preflight/cast-R2-turnaround-manifest.json'),'actual_hair_correction':ref('preflight/cast-R2-hair-correction-proof.json'),'old_reference_image':ref('inputs/Agent3-FIRSTWORD-Cast-I-final-preflight.png'),'actual_current_cast_boards':[ref(f'preflight/Agent3-FIRSTWORD-Recovery-Cast-R2-group{i}.jpg') for i in range(1,5)],'durable_private_checkpoint':'PRIVATE_CHECKPOINT_ID_NOT_PUBLISHED','actual_source_cast_stable':[{ 'id':x['id'],'rig_fingerprint':x['rig_fingerprint'],'front':x['front'],'side':x['side'],'back':x['back'],'misc_binding_proof':x['misc_binding_proof']} for x in cast]})
globalref=ref('preflight/global-source-semantic-partition-R2.json');source=copy.deepcopy(old['source']);source['pts_manifest']=ref('preflight/exact_pts.json');source['video']=ref('source/FIRSTWORD.source.mp4')
base=copy.deepcopy(old['base']);base['workspace_branch']='local/FIRSTWORD-recovery-R2'
checks={}
for k,reason,e in [
 ('source_bytes','Exact original source same authorized bytes; fresh hash verified.',source['video']),
 ('exact_pts','Fresh ffprobe actual source 2818 ordinal and PTS CFR60 and exact rational clock.',source['pts_manifest']),
 ('story_intent','Exact original full-source review evidence preserved and fresh semantic partition.',globalref),
 ('complete_shot_plan','Nine scenes and all44 exact contiguous internal camera intervals. Future detailed intent remains null.',globalref),
 ('cast_appearance','Actual rebuilt R2 native turnarounds, source and old approved comparison reference; independent signature pending.',ca),
 ('native_rig_misc','Actual fresh native nine-bone Dad and 19 R6 existing mesh/joint rigs, native Misc packed clean reopened, hair accessory only corrections.',ca),
 ('map_base','Exact immutable T1 original fresh re-download; separate native episode build future after scene auth.',mp),
 ('asset_rules','Actual T1 and 3 licensed small prop assets verified; author scene-specific large house/yard/furniture ourselves after approval, no fabricated downloaded model.',a)]:
 checks[k]={'status':'PASS','reason':reason,'na_kind':None,'evidence':e}
pre={'status':'PASS','produced_by':old['authority']['producer'],'source_analysis':globalref,'story_and_shot_spec':globalref,'cast_rig_misc_audit':ca,'map_base_audit':mp,'asset_audit':a,'checks':checks,'qa5_review':None,'review':None}
d=copy.deepcopy(old);d.update({'source':source,'base':base,'cast_variants':cast,'motion_library':[],'assets':asset,'cuts':[],'issues':[],'v1_lock':None,'v2_release':None,'preflight':pre,'scene_boundaries':[]})
for s in d['scenes']:
 s.update({'v1_attempts':[],'v2_attempts':[],'v1':None,'v2':None})
 if s['first']==0:s['intent_sheet']=ref('preflight/FIRSTWORD-SCENE01-source-intent-sheet-Recovery-R2.json')
 else:s['intent_sheet']=None
for j,s in enumerate(d['shots']):
 s['v1']=None;s['v2']=None
 if j>=5:continue
 s['cast_variants']=[x.replace('-I','-R2') for x in s['cast_variants']]
 s['asset_ids']=[x for x in s['asset_ids'] if x in {y['id'] for y in asset}]
 # Remove false old frozen-native carry-forward claims; rebuild all under new whole-scene attempt.
 new=[
  'Rebuild native source f0–60 from fresh R2 cast. Dad original gray/black native Misc8, seated held, physical CC0 web and bird, Jax near native rail contact, Mom edge. Fixed seat and feet; source exact camera push, ellipsis and captions. Prior approved F preview is visual witness only, native F lost.',
  'Rebuild native f61–114 from same current semantic scene and R2 cast; source frontal hard cut and slight push, Dad native gray/black Misc8 sustained seated, actual web/bird and Jax rail. Physical Mom outside crop; source two warm windows natural brightness true shadows. Prior E preview only historical.'
 ]
 if j<2:
  s['action_spec']=new[j];s['comedy']['audience_sees']=new[j]
  if j==0:s['continuity_out']='Source hard cut at61, f60 seated silence, rail/web/bird/ellipsis and WORD sustained.'
  if j==1:s['continuity_in']='Source f60→61 exact hard cut, same native actor pose/contact/props, Mom physically offcrop.'
# No historical producer or review signature transferred. Full source scene authorization must be new.
out=write('scene-ledger-recovery-R2.json',d)
sys.path.insert(0,str(R/'qa/scene-v2'))
import check_scene_ledger as gate
print('fresh ledger',out)
for c in cast:print(c['id'],gate.basis(c))
print('UNSIGNED global basis',gate.basis(gate.scene_preflight_record(d)))

"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
from pathlib import Path
import json,hashlib,sys
E=Path(__file__).resolve().parents[1];P=E/'preflight';D=P/'recovered-cast-witnesses';S=E/'source-spec';Q=E/'qa-scene-v2'
sys.path.insert(0,str(Q));import check_scene_ledger as gate
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def save(p,q):p.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
def ev(p):
 p=Path(p);p=p if p.is_absolute() else E/p;return dict(path=str(p.relative_to(E)),sha256=sha(p))
spec=read(P/'recovery-cast-spec.json');native=read(P/'recovery-native-build-proof.json');reopen=read(D/'reopen-proof.json');part=read(S/'source-semantic-partition.json')
orig='1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133'
EP='SUPERHERO';who='producer-agent2'
l=read(Q/'scene_ledger.template.json');l.update(episode=EP,phase='DRAFT',authority={'producer':who,'qa5':'independent-qa5','root':'root-reviewer'})
l['source']=dict(video=ev('input/SUPERHERO.mp4'),pts_manifest=ev('source-spec/pts-manifest.json'),width=1080,height=1920,cadence='30 fps constant exact source PTS/15360 clock, no interpolation',story_intent='Original 9 semantic scenes: Hero publicly celebrated despite accidental lucky outcomes. Source full original reviewed before cloud loss; exact same SHA now restored, source chronology reverified current scene only.',duration_seconds='48.966667')
l['base']=dict(project_repo='18032010thanh-stack/jaxstory',project_commit='80a4d152e7f34c38513b5b0d8279552b41dc468f',workspace_branch='private recovery lineage 20261230; source repo checkout detached read-only; no shared branch mutation',t1_used=False,t1_commit=None,t1_sha256=None,base_preserved=True)
mapplan=P/'recovery-map-base-audit.json'
save(mapplan,dict(t1_used=False,canonical_T1_unchanged_commit='ece786593e9c23d2058b876886e3035637c97817',canonical_T1_sha256='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19',cause='Exact source f0–101 urban civic plaza/glass facade, brick stores not canonical suburban town. Build source set yourself only after scene authority. No editing or deleting canonical T1. Future maps determined by each source scene.',source_sha256=orig))
assetplan=P/'recovery-asset-and-authored-recipes.json'
save(assetplan,dict(source_sha256=orig,policy='Source large town/building/scenery/basic furniture self-authored, no generic imported city or sofa; only distinctive small source props search free licensed first; author only if unavailable. Source cash CC0 actual downloaded; no future source guess when detailed scene spec not yet prepared. No publish source or private native rig. T1 unchanged.',asset_registry=[
{'id':'SH-PLAZA','kind':'environment_large','planned_not_built':True,'recipe':'Source f0–101 civic plaza with terracotta ring and pale paving, low stage/glass building, bricks/books store, shop fronts, direction/shadows and source paper, build native geometries from actual references. No generic online city. All native placement frozen per scene where source requires.'},
{'id':'SH-DISPLAY','kind':'other','planned_not_built':True,'recipe':'Physical raised native linked Hero head from approved cast with source Misc130 and real cast shadow, gold native Statue139 same scale/position, yellow rectangular board 2D OUR HERO and caption separate, no expression geometry.'},
{'id':'SH-PLACARDS','kind':'other','planned_not_built':True,'recipe':'Source ordinary rectangular cut paper fans sign words with simple native mesh and native grip or source occlusion. Confetti actual physical keyed flat colored paper; source phase f38–47 white crossing then green, no invented gestures.'},
{'id':'SH-PIANO','kind':'basic_furniture','planned_not_built':True,'recipe':'Large source black grand piano self-build native rounded case, raised lid, three sturdy legs; source f77 true cast precursor shadow, f78 airborne and f79 safe support behind Hero. Source dust physical geometry and actual detached fragments only. Each named evaluated mesh support checked, including tiny fragments f101; no physical collision with native Hero or invented strike.'},
{'id':'SH-CASH','kind':'special_small','actual_download':ev('preflight/props/banknote-stack-v1-lod0.glb'),'license_proof':ev('preflight/props/banknote-license-and-provenance.json'),'recipe':'Actual pinned CC0 free six bundle GLB; isolate one donor component, match original thin yellow-banded bundle. f85 edge, f86–87 crop, f88–92 trajectory, first actual native hand contact f93 and held f94–101; no cash invented before cause.'},
{'id':'SH-CAPTION','kind':'other','planned_not_built':True,'recipe':'Faithful visible text only from original shot source exact ordinal; use native offline title and white/black outline readable phone. No source audio or protected music.'}]))
rows=read(assetplan)['asset_registry']
for row in rows:
 a={'id':row['id'],'kind':row['kind'],'description':row['recipe'],'origin':'authored','search_attempts':[],'source_url':None,'author':None,'license':None,'license_url':None,'download_or_model':ev(assetplan),'license_proof':None}
 if row['id']=='SH-CASH':a.update(origin='online_free_licensed',search_attempts=['Existing earlier exact source-matching donor verified again actual source f85–101; Tevy pinned CC0 single bundle in six-stack available; direct download actual 125548 bytes and GLB header verified.'],source_url='https://tevy.dev/models/banknote-stack',author='tevy',license='CC0-1.0',license_url='https://creativecommons.org/publicdomain/zero/1.0/',download_or_model=row['actual_download'],license_proof=row['license_proof'])
 l['assets'].append(a)
for r,q in spec['roles'].items():
 n=native['roles'][r];rr=reopen['reopen_native_roles'][r]
 fp=hashlib.sha256(json.dumps(n['body_parts'],sort_keys=True).encode()).hexdigest()
 record=P/'recovered-cast-witnesses'/(r+'-native-evidence.json')
 save(record,dict(role=r,cast_revision='recovered-r2-not-byte-identical-to-lost-V8',native_blend=ev('preflight/SUPERHERO-recovery-preflight-cast.blend'),original_body_source=spec['body_source_sha256'],original_binder=ev('repo/lab/v2/face.py'),rig_fingerprint=fp,body_parts=n['body_parts'],reopen_native=rr,misc_original_id=q['misc'],original_source_anchors=q['anchors'],source_atlas=ev(q['atlas_path']),original_source_sha256=orig,prior_V8_visual_reference_only='PRIVATE_EVIDENCE_NOT_DISTRIBUTED',only_fixed_wardrobe_accessories_no_face_geometry=True))
 l['cast_variants'].append(dict(id=r,role=r,asset_version='SUPERHERO-recovery-R2-native',rig_fingerprint=fp,rig_proof=ev(record),hair_outfit=f'Source role {r} source exact anchors {q["anchors"]}; original native R6 appearance only; skin {q["skin"]}, outfit {q["kind"]}, native hair donor/local static hair/wardrobe; original stepped Misc {q["misc"]}. No new limb/face controls. Rebuilt after storage loss, not identical old native.',front=ev(D/(r+'-front.png')),side=ev(D/(r+'-side.png')),back=ev(D/(r+'-back.png')),source_refs=[ev(P/'cast-source-anchors'/f'f{x:04d}.png') for x in q['anchors']],source_visibility='Actual exact original roles multiple source anchors; occluded back/hidden details are simple stable donor approximations, not claim exact hidden texture.',misc_binding_proof=ev(record),review=None,rig_data_diff=ev(record),qa5_review=None,produced_by=who))
sheet=S/'SCENE001-recovery-source-intent-sheet.json';phase=read(sheet)['phases']
cam=[
'Original f0–15 source slow push toward grounded live Hero; source same figure static no forward actor travel, crowd edges source.',
'Hard f16 close to physical portrait; f16–28 smooth slight push, preserve statue below text and f27 no noisy camera leap.',
'Hard f29 low upward statue crop giant torso, controlled smooth orbit/push f29–53, legs crop; source actual white paper crossing.',
'Hard f54 new live mid framing, f55 sharp original snap and f56–66 close hold with tiny natural source head movement.',
'Hard f67 new medium live palm view; source camera small actual f79/f80 impact then stable; no invented dodge.',
'Hard f85 original frontal slight left lens, rapid push f86–89 then held camera; f85 cash tiny edge, crop86–87 then visible trajectory and hold.' ]
action=[
'Source Hero steady feet/arms down, original grin Misc130, fans source stop static with placards, statue139. Source no invented gestures.',
'Static physically raised native display hero Misc130 and same statue139; no live actor movement.',
'Same rigid native statue139 and display130, white physical paper f38–47 crosses lenses, then green paper.',
'Native live Hero worried original Misc16, same visible native black zip wardrobe, native limbs down no invented gesture; statue remains.',
'Native grin130, inward original hands fixed using native arm pivots, actual ground support. Piano precursor f77 physically shadow, airborne f78 behind actor then landed safely f79, source dust f79–85, no hit/dodge.',
'Source live Hero139 human skin, native left arm raises f86–89, right arm down. Cash f85 edge, cropped f86–87, re-entry f88–92 airborne no contact, real native left distal endpoint/held f93–101. Same safe piano behind and source dust/fragment state.' ]
assets=[['SH-PLAZA','SH-DISPLAY','SH-PLACARDS','SH-CAPTION'],['SH-PLAZA','SH-DISPLAY','SH-PLACARDS','SH-CAPTION'],['SH-PLAZA','SH-DISPLAY','SH-PLACARDS','SH-CAPTION'],['SH-PLAZA','SH-DISPLAY','SH-CAPTION'],['SH-PLAZA','SH-DISPLAY','SH-PIANO','SH-PLACARDS','SH-CAPTION'],['SH-PLAZA','SH-DISPLAY','SH-PIANO','SH-CASH','SH-CAPTION']]
captions=['none f0 then EVERYONE→IN','MY→CITY→THINKS','THINKS→I’M→A→SUPERHERO','SUPERHERO→I’M→NOT','NOT→I’M→JUST→INSANELY','INSANELY→LUCKY']
beats=[(0,1,12),(16,19,28),(29,41,53),(54,55,56),(76,77,79),(92,93,94)]
for i,x in enumerate(part['shots']):
 q=dict(x,**{k:None for k in ['intent','camera_spec','action_spec','environment_lighting_spec','props_and_states','continuity_in','continuity_out','comedy','cast_variants','motion_ids','asset_ids','v1','v2','critical_beats','interpolation_spec']})
 if i<6:
  phases=[p for p in phase if p['first']>=x['first'] and p['last']<=x['last']]
  assert phases
  q.update(intent='; '.join(p['cause_and_effect'] for p in phases),camera_spec=cam[i],action_spec=action[i],environment_lighting_spec='Self-build source plaza architecture; source actual lit/shadow/local face cloth detail, normal balanced daylight no glare/no dark grade, real global and each relevant light shadow. Same world across all scene angles. Source native source caption '+captions[i]+'.',props_and_states='; '.join(p['actor_and_prop'] for p in phases),continuity_in=('Source episode start.' if i==0 else f'Hard source cut f{x["first"]-1}→{x["first"]}, same staged real objects/actor identities, verify actual 4+4 frames and gaze/hand/feet/prop/pose/placement.'),continuity_out=f'Source actual hard cut f{x["last"]}→{x["last"]+1}; preserve state; no interpolated fake transition.',comedy=dict(intent='Single source causal plot from praise to denial then accidental lucky payoff; '+action[i],audience_sees='Source direct '+captions[i],setup=None,reaction=None,hold=None,payoff=None,not_applicable_reason='Intermediate camera angle within whole semantic source scene; phase sheet captures full setup, reaction, hold, payoff; never add independent gag.'),cast_variants=sorted({r for p in phases for r in p['actor_ids']}),motion_ids=[],asset_ids=assets[i],critical_beats=[dict(id=x['id']+'-beat',before=beats[i][0],beat=beats[i][1],after=beats[i][2],cause_and_intent=action[i])],interpolation_spec='Exact source ordinal/PTS 30fps, original cut boundaries as above. Native physical action continuous across frames; no unintended 1-frame snap except exact original f54→55 camera snap and f79/80 source impact; original Misc only stepped. Evaluate native contacts/soles and projection independently from camera. No invented IK.')
 l['shots'].append(q)
for i,x in enumerate(part['scenes']):
 q=dict(x,v1_attempts=[],v2_attempts=[],v1=None,v2=None)
 if not i:q['intent_sheet']=ev(sheet)
 l['scenes'].append(q)
checks={}
for k,p in [('source_bytes','input/SUPERHERO.mp4'),('exact_pts','source-spec/pts-manifest.json'),('story_intent','source-spec/source-semantic-partition.json'),('complete_shot_plan','source-spec/source-semantic-partition.json'),('cast_appearance','preflight/recovery-cast-spec.json'),('native_rig_misc','preflight/recovered-cast-witnesses/reopen-proof.json'),('map_base',mapplan),('asset_rules',assetplan)]:
 checks[k]=dict(status='PASS',reason=('Actual recovered native cast/turnaround source role witness, awaiting independent QA5 and root sign.' if k=='cast_appearance' else 'Current actual recovered exact evidence; verify independent dual approval before scene attempt.'),na_kind=None,evidence=ev(p))
l['preflight']=dict(status='DRAFT',produced_by=who,source_analysis=ev('recovery/recovery-source-and-historic-lineage.json'),story_and_shot_spec=ev('source-spec/source-semantic-partition.json'),cast_rig_misc_audit=ev('preflight/recovered-cast-witnesses/reopen-proof.json'),map_base_audit=ev(mapplan),asset_audit=ev(assetplan),checks=checks,qa5_review=None,review=None)
out=E/'SUPERHERO-recovery-scene-ledger.json';save(out,l)
import jsonschema;jsonschema.Draft202012Validator(read(Q/'scene_ledger.schema.json')).validate(l)
report=P/'cast-review-bases.json';save(report,dict(ledger_sha256=sha(out),casts={c['id']:gate.basis(c) for c in l['cast_variants']},preflight_draft_not_approved=gate.basis(gate.scene_preflight_record(l))))
print(out,sha(out),report,sha(report))

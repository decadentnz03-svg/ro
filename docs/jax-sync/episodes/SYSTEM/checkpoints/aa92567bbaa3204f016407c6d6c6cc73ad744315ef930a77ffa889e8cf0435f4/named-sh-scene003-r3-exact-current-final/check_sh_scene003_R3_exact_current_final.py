#!/usr/bin/env python3
"""Exact all-fresh current SH Scene003 V1 final-only canonical scene/inbound route.
Checks the already officially frozen prior source/material result and exact previously
executed current preflight/START; no previous native/pixel substitution or new alias.
Read-only, no start/source/native/render/review creation, no generic final scope.
"""
import argparse,copy,hashlib,importlib.util,json,sys,subprocess
from pathlib import Path
from fractions import Fraction
import jsonschema

SOURCE_PIN='8172dc554c0bd1a029efaf528293d46c6a3e3424b7976130a4084fb87c793666'
START_PIN='297e4da79d440ce38f718a207651237fd8d0f755e530095bb473b4f1d04938c1'
STARTED=('SUPERHERO-V1-SCENE003-actual-START-ledger.json','ffe2b747e28057c204b986c93da7dddffd2acdd460f3c709c6ed1a106c53c3eb')
START_GATE=('scene003/ACTUAL-SCENE003-V1-BUILD1-pending-canonical-START-gate-20270101.json','feaff47b5f462286b4c3413f055aa5a8dd0fa524ca2944f6e86b47d791a59789')
START_GATE_LOG='df876e279fed222f90e238e6a709cdf2ae02f8555afc9535806a81b866cccdb4'
ACTUAL_START=('scene003/SCENE003-V1-BUILD1-actual-START-immutable-receipt.json','14d9cebae03b0a88055d909085bce0b138f1f8c8bf488f9fc7886fd24955efe3')
PRIOR_SC1_BASIS='a5a4a032c274208a543f2d553d061f7390542544703af1ac3100eb923b78d1f0'
PRIOR_SC1_RELEASE='9e529f631e9df7bf74912d5b1acfa5762cc7b676310824ac001fe3dc34393829'
PRIOR_EDGE='29207c56516cf54e635fd2fe03e05c37acac094f1cc625f267607076b0764e77'
PRIOR_MASTER='81727b1f25375b90daba596c10ab35481dfe8265f90289553440e7615c22d954'
SEED=('SUPERHERO-V1-SCENE003-R3-actual-current-candidate-UNSIGNED-PENDING-INDEPENDENT-QA.json','c9c00bf2a75a4c87f25f7ffaaa6cca006f41307662a8ad23ffb5acc08aa997cf')
SUMMARY=('scene003/qa-R3-cloud-current-whole/actual-current-SUPERHERO-scene003-R3-exact-unsigned-review-bases.json','275342855eda16b6a2b69671ba143a0f6fef40b39fc04f96ead6df93a0a433f6')
ISSUE_MERGE=('scene003/qa-R3-cloud-current-whole/actual-current-SCENE003-R3-genuine-dual-issue-reviews-and-unsigned-whole-basis.json','98020e8c3653eb39075e0314348b67a0141150e91ebb51f38d01549b31b568b9')
WHOLE_UNSIGNED=('SUPERHERO-V1-SCENE003-R3-actual-dual-issues-UNSIGNED-WHOLE-REVIEW.json','b1fc6e6ae0ba9dc845ed6987398bc9891dab4dd418156fe92f1aea2057691938')
WHOLE='893913aac9d8c663e8dabcd9ebd63f46c3751594c2ce8d1fb47f047074169cd6'
WHOLE_OWN={'qa5':'5763182d4ed393eeb36626c28b79b008b1a7ed83b2b96b154a400a93f5ee6209','root':'1b02edd7b77e5e71e614eba16185dc185942ea32a09f2f3cf9f634c8fdf73f14'}
INBOUND_UNSIGNED=('SUPERHERO-V1-SCENE003-R3-actual-dual-whole-pending-inbound-UNSIGNED.json','f395f3587d2d27bce71bf6a6f2a44fb2600654a0b2c4907cf95d437b52671228')
INBOUND_SUMMARY=('scene003/qa-R3-cloud-current-whole/actual-current-Scene002-to-Scene003-inbound-exact-unsigned-review-basis.json','fd91a78585d4c62fc11481b06cd1442a5a21697a1ee2b20631c9ed915be20e77')
INBOUND='ceb920cdc8694a29fc9ae50e91f434a6894190518316e3de0cd175323af59198'
INBOUND_PROOF='ccbe35cdd48f1edad01be9014f29494ebf6b393bbf1559de07376caf638aff00'
INBOUND_OWN={'qa5':'ef3510aa191875df78f55158f22e0e1573f540f9b297d058360094201b60e0ea','root':'bcdc297b06fe0f44f9776d6e107baeddd95a490e6e974aa529328b0b7a9b710a'}
FINAL_SIGNED=('SUPERHERO-V1-SCENE003-R3-ACTUAL-FULL-DUAL-WHOLE-AND-INBOUND-PENDING-FINAL-CANONICAL.json','94e2da34f6a68821ccac4635063c7eb8e1b755b93ffca64ff9d6e584d6b48688')
FOUR_MANIFEST=('scene003/qa-R3-cloud-current-whole/actual-current-SUPERHERO-SCENE003-R3-genuine-four-own-final-review-manifest.json','f7ab123825f03377e9e500991dc9a16e19685c706b95261e3d7d55c71abbb0b4')
PRIOR_RESTORE=('scene003/actual-recovered-prior-official-Scene002-S015-final25-exact-old-byte-references.json','bb7e0558105b762384ed927d899633a91b6df79c5903200bfe638520413b67e3')
SUPPORT=('scene003/actual-R3-current-all144-named-local-support-distal-static-readonly-proof.json','57c4a0629356726dbd51bfc9ffd5583e43b1e047eb5047d28d1d8ccb978655aa')
DIRECTION={'qa5':('scene003/qa-R3-cloud-current-whole/ACTUAL-QA5-independent-current-R3-whole144-source-aware-technical-direction-receipt.json','8177c039f7d0f4bd3a32044ead17294d4d63f0d788706241adec7ff7e00bb6dd'),'root':('scene003/qa-R3-cloud-current-whole/ROOT-actual-R3-whole144-source-aware-technical-candidate-review-receipt.json','0afe0a27cadb6f386b8adeb3076f9428380e660daadf37016b764030fdbcd325')}
ISSUE_PINS={'qa5':'04ab512230c720f099cf277c46de9b2c2fa48204189a0c5645c4322826b4ab1e','root':'24ca011d7f05e5f7b2f2e40299d78e3c8c1f8333257070b52e4577c6a6162f7b'}
ISSUES=['SH-REC-SC3-I01','SH-REC-SC3-I02','SH-REC-SC3-I03','SH-REC-SC3-I04','SH-REC-SC3-I05']
MEDIA=('scene003/qa-R3-cloud-current-whole/actual-media-ready.json','934fc91a4ef34b5ec61d16dd6bb3d953245f9d6a55c789f962b0511ccad08291')
NATIVE='1b2d2aca99c6faffe4a664181048f8856c75275ca112d3e9cbb5eec976b8d03f'
CHECKPOINT='7abff720be16facef3d30306f65a6f508b0fb8671a73d6c062c27be19608d9dd'
BUILD='0ea86f1d49a06a3cda66fecc60bd8448fd379ef09909918ff74ee0d8abbce482'
LINEAGE='a2e2de06d17b189526c87c8cc7b78c61f9f88ca2502de3431b87a9ba3f7cd47c'
WORLD='6950ed144c810837b5ca6618d4da31c1c4c3ef8aba66db115bb80fdd23d3b63e'
PAIRS='6dc5eaae5c9ded62d3835aeaee063abffb176e8adaa340d54f91a25f2d5a6812'
CLEAN='cd53feee1b070999f1c634d9c267a7af6135930b9ad90ba460a83a5e290a149e'
MASTER='761360b124841bdb1d89f9c64cef848652fbe90596c3dd6f461eb37bc9cf456e'
REJECTED='25e0b8a73b2894989eb0b9f8c23bdfbc16bc1c174071cda7d1bd64856ef71477'
RUNTIME='0288dcd699215781eff660cf6c72403b5a08571b9a68580633b7588dd74b5815'
RUNTIME_FIELDS=('actual_renderer_version','actual_renderer_build_hash','actual_renderer_executable_sha256','actual_render_settings','actual_render_gpu','actual_original_native_misc_packed_decoded','actual_original_native_source_alpha','actual_R2_current_source_guard_sha256','actual_R2_source_scope_sha256','actual_R3_current_source_start_sha256')
ORD=list(range(250,394));ROLES=('qa5','root')
CURRENT_EDGE=('SUPERHERO-S015','SUPERHERO-S016')

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def pair(x):return {'path':x[0],'sha256':x[1]}
def bare(x):return {k:x[k] for k in ('path','sha256')}
def read(a,root,ref,pin=None):
    if pin is not None:need(ref['sha256']==pin,'required exact private proof pin differs')
    return load(a.read_ref(root,ref))
def local_ref(root,p,pin):
    p=p.resolve();need(p.is_relative_to(root) and p.is_file() and sha(p)==pin,'exact authorized ledger-contained file differs')
    return {'path':p.relative_to(root).as_posix(),'sha256':pin}
def module(p,pin,name):
    p=p.resolve();need(sha(p)==pin,'exact prior scoped companion code differs')
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    need(Path(m.__file__).resolve()==p,'wrong exact scoped companion import')
    return m

def verify_frozen_prior_and_start(source,start,a,c,root):
    old=read(a,root,pair(source.OLD));rel=read(a,root,pair(source.RELEASE));gate=read(a,root,pair(source.GATE))
    # Rehash exact prior official frozen record, prior direct receipt refs, actual prior
    # successful conditioned gate and own reviewers. Do not rerun the older full scene
    # or synthesize its unavailable historical files after the reset.
    for r in a.byte_refs(rel):a.read_ref(root,r)
    need((rel['episode'],rel['scene_id'],rel['version'],rel['actual_gate_exit_code'])==(source.EP,'SUPERHERO-SCENE002','V1',0) and rel['actual_original_source_frame_range']==[102,249] and rel['actual_count']==148 and rel['actual_fps']==30 and bare(rel['actual_root_and_QA5_signed_final_ledger'])==pair(source.OLD) and rel['actual_final_whole_basis_sha256']==source.WHOLE and rel['actual_final_inbound_basis_sha256']==source.INBOUND and bare(rel['actual_final_conditioned_checker_receipt'])==pair(source.GATE) and rel['actual_final_conditioned_checker_log']['sha256']==source.LOG and rel['historical_missing_document_exact_hash_equivalence_claim'] is False and rel['actual_source_revalidation_covers_only_exact_approved_current_four_asset_materials_and_source_manifest'] is True and rel['actual_same_native_current_all148_fresh_uniform'] is True,'wrong previously official exact prior Scene002 conditioned release')
    need(gate['actual_gate_exit_code']==0 and gate['actual_scene_gate_structural_pass'] is True and gate['exact_adapter_sha256']==source.PRIOR_COMPANION and gate['actual_final_dual_signed_ledger_sha256']==source.OLD[1] and gate['actual_whole_basis_sha256']==source.WHOLE and gate['actual_inbound_basis_sha256']==source.INBOUND and gate['actual_log']['sha256']==source.LOG and 'SCENE STRUCTURE/MEDIA/TIMING CHECKS PASS' in a.read_ref(root,gate['actual_log']).read_text(),'actual prior conditioned canonical gate was not passed')
    prior1=read(a,root,rel['actual_prior_official_scene_release_unchanged'],PRIOR_SC1_RELEASE)
    s1,s2=old['scenes'][:2];r1=c.scene_record(old,s1,'V1');r2=c.scene_record(old,s2,'V1')
    oldb=next(x for x in old['scene_boundaries'] if x['left_scene']==s1['id'] and x['right_scene']==s2['id'] and x['version']=='V1');b2=c.boundary_record(old,oldb)
    need(prior1['actual_checker_exit_code']==0 and prior1['scene_basis_sha256']==rel['actual_prior_official_scene_basis_unchanged']==PRIOR_SC1_BASIS and c.basis(r1)==PRIOR_SC1_BASIS and c.basis(r2)==source.WHOLE and c.basis(b2)==source.INBOUND,'exact previously official Scene001/002 whole and inbound signed bases differ')
    c.signed(r1,'frozen prior Scene001',old['authority'])
    for kind,record in (('whole',r2),('inbound',b2)):
        for role,key in (('QA5','qa5_review'),('ROOT','review')):
            own=read(a,root,rel['actual_'+role+'_'+kind+'_receipt']);need(own['review']==record[key],'frozen prior official own reviewer differs')
    _,w=c.signed(r2,'frozen prior Scene002 whole',old['authority']);bq,br=c.signed(b2,'frozen prior Scene002 inbound',old['authority'])
    need(w<=bq<=br<=c.stamp_utc(rel['actual_release_recorded_utc'],'previous official final release'),'prior official approval chronology differs')
    # Previous source-only and pending-START were actually executed on the exact
    # original current source; rehash genuine historical gate/authorization snapshots.
    pending_path=root/start.SIGNED[0]
    pending,*others=start.inputs(source,a,c,root,pending_path)
    draft=start.verify_pending(source,a,c,root,pending,*others)
    inter=read(a,root,pair(source.INTERMEDIATE));source.verify_ledger_change(a,c,old,inter,draft)
    for x in (source.QA,source.ROOT,source.OLD_QA,source.OLD_ROOT):a.read_ref(root,pair(x))
    pending_gate=read(a,root,pair(START_GATE));pending_log=read(a,root,pending_gate['actual_log'],START_GATE_LOG)
    need(pending_gate['actual_exit_code']==0 and pending_gate['actual_companion_sha256']==START_PIN and pending_gate['actual_checked_dual_pending_ledger_sha256']==start.SIGNED[1] and pending_gate['actual_authorization_basis_sha256']==start.AUTH and pending_gate['actual_source_spec_basis_sha256']==source.SPEC and pending_gate['actual_source_only_prerequisite_sha256']==start.PREREQ[1] and pending_gate['actual_START_receipt_written'] is False and pending_gate['actual_native_or_scene_PASS'] is False and pending_log['status']=='ACTUAL_CURRENT_SH_SCENE003_CANONICAL_PENDING_BUILD1_AUTHORIZED_TO_RECORD_REAL_START' and pending_log['actual_canonical_start_scene_result']=={'first':None,'last':None,'mode':'BUILD','retained':None},'previous genuine typed current pending START gate differs')
    started=read(a,root,pair(STARTED));s=started['scenes'][2];attempt=s['v1_attempts'][0]
    need(attempt['receipt']==pair(ACTUAL_START) and attempt['attempt_started_utc'] and attempt['voided_utc'] is None and attempt['void_reason'] is None and c.stamp_utc(attempt['attempt_started_utc'],'actual original producer START')>=c.stamp_utc(pending_gate['actual_completed_utc'],'actual pending START gate completed'),'actual original current real START chronology differs')
    need(read(a,root,pair(ACTUAL_START))==c.attempt_receipt(attempt),'exact actual original canonical START receipt changed')
    shadow=copy.deepcopy(started);shadow['scenes'][2]['v1_attempts'][0]['attempt_started_utc']=None;shadow['scenes'][2]['v1_attempts'][0]['receipt']=None
    need(shadow==pending,'current started ledger changes other than real actual START/receipt')
    return old,started

def verify_seed(c,source,started,seed,summary):
    need(summary['ledger']==pair(SEED) and summary['actual_current_scene_basis_sha256']==WHOLE and summary['actual_scene_spec_basis_sha256_unchanged']==source.SPEC and summary['actual_prior_scene_bases_sha256_unchanged']==[PRIOR_SC1_BASIS,source.WHOLE],'exact producer current seed basis differs')
    need(set(seed)==set(started) and all(started[k]==seed[k] for k in seed if k not in ('scenes','shots','cuts','issues')),'prior/current unrelated canonical ledger changed')
    need(len(seed['scenes'])==len(started['scenes']) and len(seed['shots'])==len(started['shots']) and all(x==y for i,(x,y) in enumerate(zip(started['scenes'],seed['scenes'])) if i!=2) and all(x==y for i,(x,y) in enumerate(zip(started['shots'],seed['shots'])) if i not in range(15,22)),'prior approved or unrelated scene/shot changed')
    s=seed['scenes'][2];old=started['scenes'][2];need(s['id']==source.SC and s['first']==250 and s['last']==393 and all(s[k]==old[k] for k in s if k!='v1') and old['v1'] is None and s['v1']['status']=='PASS' and s['v1']['qa5_review'] is None and s['v1']['review'] is None,'only current scene exact unsigned evidence may be added')
    need(all(all(x[k]==y[k] for k in x if k!='v1') and x['v1'] is None and y['v1']['status']=='EVIDENCE_READY' for x,y in zip(started['shots'][15:22],seed['shots'][15:22])),'only current seven shot proof may be added')
    for key,count in (('cuts',6),('issues',5)):
        need(seed[key][:len(started[key])]==started[key] and len(seed[key])==len(started[key])+count,'prior rows changed or wrong current delta')
    need([(x['left_shot'],x['right_shot']) for x in seed['cuts'][-6:]]==list(zip(s['shot_ids'],s['shot_ids'][1:])) and [x['id'] for x in seed['issues'][-5:]]==ISSUES,'current exact six internal cuts/five issues')
    need(all(x['scene_id']==source.SC and x['version']=='V1' and x['status']=='FIXED' and x['qa5_review'] is None and x['review'] is None and c.basis(x)==summary['actual_current_issue_bases'][x['id']] for x in seed['issues'][-5:]),'current producer issue basis changed')
    need(c.basis(c.scene_preflight_record(seed))==summary['actual_global_preflight_basis_sha256_unchanged'] and c.basis(c.scene_spec_record(seed,s))==source.SPEC and c.basis(c.scene_record(seed,s,'V1'))==WHOLE,'current canonical whole/source/global basis changed')
    return s

def verify_dual_issues(c,a,root,seed,summary,whole):
    m=read(a,root,pair(ISSUE_MERGE));need(m['actual_input_unsigned_producer_ledger']==pair(SEED) and m['actual_current_dual_issues_unsigned_whole_ledger']==pair(WHOLE_UNSIGNED) and m['actual_current_scene_basis_sha256']==WHOLE and m['actual_current_issue_bases']==summary['actual_current_issue_bases'],'exact genuine five-issue merge pin differs')
    register=m['actual_unsigned_issue_register'];a.read_ref(root,register)
    own={role:read(a,root,m[key],ISSUE_PINS[role]) for role,key in (('qa5','actual_QA5_own_issue_receipt'),('root','actual_root_own_issue_receipt'))}
    for role,r in own.items():need(r['role']==role and r['reviewer']==whole['authority'][role] and r['actual_unsigned_issue_candidate_sha256']==register['sha256'] and [x['issue_id'] for x in r['reviews']]==ISSUES,'actual separate current issue review set differs')
    need(own['root']['actual_QA5_issue_receipts_sha256']==ISSUE_PINS['qa5'],'root issue review does not bind genuine QA5 review')
    shadow=copy.deepcopy(whole);times=[]
    for i,x in enumerate(shadow['issues'][-5:]):
        for role,key in (('qa5','qa5_review'),('root','review')):
            r=own[role]['reviews'][i]['review'];need(x[key]==r and r['reviewer']==whole['authority'][role] and r['role']==role and r['decision']=='PASS' and r['basis_sha256']==summary['actual_current_issue_bases'][x['id']],'actual current issue own review differs')
            times.append(c.stamp_utc(r['utc'],'genuine issue retest'));x[key]=None
    need(shadow==seed,'dual issue ledger differs beyond exact ten own reviews')
    return max(times)

def compare_final(source,c,whole,inbound_unsigned,signed):
    s=inbound_unsigned['scenes'][2];b=inbound_unsigned['scene_boundaries'][-1]
    need(len(inbound_unsigned['scene_boundaries'])==len(whole['scene_boundaries'])+1 and inbound_unsigned['scene_boundaries'][:-1]==whole['scene_boundaries'] and (b['left_scene'],b['right_scene'],b['left_shot'],b['right_shot'],b['version'])==('SUPERHERO-SCENE002',source.SC,*CURRENT_EDGE,'V1') and b['proof']['sha256']==INBOUND_PROOF and b['left_scene_basis_sha256']==source.WHOLE and b['right_scene_basis_sha256']==WHOLE and b['qa5_review'] is None and b['review'] is None,'only exact current unsigned inbound boundary addition permitted')
    need(b['before']==list(range(246,250)) and b['after']==list(range(250,254)) and c.basis(c.boundary_record(inbound_unsigned,b))==INBOUND,'exact prior/current four plus four boundary basis differs')
    shadow=copy.deepcopy(inbound_unsigned);shadow['scene_boundaries'].pop();shadow['scenes'][2]['v1']['qa5_review']=shadow['scenes'][2]['v1']['review']=None
    need(shadow==whole,'inbound unsigned ledger differs beyond current whole reviews and one unsigned boundary')
    sign=copy.deepcopy(signed);b2=sign['scene_boundaries'][-1];b2['qa5_review']=b2['review']=None
    need(sign==inbound_unsigned and c.basis(c.scene_record(signed,signed['scenes'][2],'V1'))==WHOLE and c.basis(c.boundary_record(signed,signed['scene_boundaries'][-1]))==INBOUND,'signed current ledger differs outside two new actual inbound review objects')
    return signed['scenes'][2],signed['scene_boundaries'][-1]

def verify_four_reviews(c,a,root,manifest,whole,inbound_unsigned,signed,issue_time,ledger_ref):
    need(manifest['actual_signed_ledger']==ledger_ref and manifest['actual_unsigned_whole_ledger']==pair(WHOLE_UNSIGNED) and manifest['actual_inbound_unsigned_ledger']==pair(INBOUND_UNSIGNED) and manifest['actual_current_whole_basis_sha256']==WHOLE and manifest['actual_current_inbound_basis_sha256']==INBOUND,'exact current four own reviews manifest bound to wrong ledger/bases')
    refs=manifest['actual_own_reviews'];need(set(refs)=={'whole','inbound'} and all(set(x)==set(ROLES) for x in refs.values()),'four distinct current actual independent own review refs')
    own_times=[];seen=set()
    for kind,record,basis in (('whole',signed['scenes'][2]['v1'],WHOLE),('inbound',signed['scene_boundaries'][-1],INBOUND)):
        for role,key in (('qa5','qa5_review'),('root','review')):
            rref=refs[kind][role];need(rref['sha256'] not in seen,'own review receipt reused');seen.add(rref['sha256'])
            own=read(a,root,rref,(WHOLE_OWN if kind=='whole' else INBOUND_OWN)[role]);r=record[key]
            need(own['review']==r and own['reviewer']==r['reviewer']==signed['authority'][role] and own['role']==r['role']==role and own['actual_utc']==r['utc'] and r['decision']=='PASS' and r['basis_sha256']==basis,'actual own genuine current formal review mismatch')
            if kind=='whole':
                need(own['actual_unsigned_candidate_ledger_sha256']==WHOLE_UNSIGNED[1] and own['actual_current_dual_issue_basis_proof_sha256']==ISSUE_MERGE[1] and own['actual_current_media_proof_sha256']==MEDIA[1] and own['actual_current_all144_same_native_named_support_proof_sha256']==SUPPORT[1] and own['actual_source_aware_current_media_direction_'+('QA5' if role=='qa5' else 'ROOT')+'_receipt_sha256']==DIRECTION[role][1],'actual current whole own review not bound to exact native candidate')
                a.read_ref(root,pair(DIRECTION[role]))
                if role=='root':need(own['actual_QA5_whole_current_receipt_sha256']==WHOLE_OWN['qa5'],'root whole review not bound to prior genuine QA5')
            else:
                need(own['actual_unsigned_inbound_candidate_sha256']==INBOUND_UNSIGNED[1] and own['actual_unsigned_inbound_review_basis_proof_sha256']==INBOUND_SUMMARY[1] and own['actual_original_prior_release_sha256']=='0ba7d7d3c206b7a3ca286f112b0e0a20e5985a497cd4be227c77e21671436de7' and own['actual_prior_scene_basis_sha256']=='c9922521f845310a0b2146ba3635416003aab6e9970b0fe67cd91ad93fa9f438' and own['actual_current_scene_basis_sha256']==WHOLE and own['actual_qa5_current_whole_receipt_sha256']==WHOLE_OWN['qa5'] and own['actual_root_current_whole_receipt_sha256']==WHOLE_OWN['root'] and own['actual_cut_proof_sha256']==INBOUND_PROOF and own['actual_prior_S015_exact_old_byte_restore_sha256']==PRIOR_RESTORE[1] and own['actual_reviewed_before_ordinals']==list(range(246,250)) and own['actual_reviewed_after_ordinals']==list(range(250,254)),'actual genuine separate inbound own review not bound to exact current boundary')
                if role=='root':need(own['actual_QA5_inbound_receipt_sha256']==INBOUND_OWN['qa5'],'root inbound review not bound to genuine QA5')
            own_times.append(c.stamp_utc(r['utc'],'actual current independent formal review'))
    need(issue_time<=own_times[0]<own_times[1]<own_times[2]<own_times[3],'genuine current issue then whole then inbound chronology differs')
    return own_times

def bind_all_fresh_native(a,g,root,proof,source):
    media=read(a,root,pair(MEDIA));need(media['scene_id']==source.SC and media['source_sha256']==a.SOURCE and media['native_scene']['sha256']==NATIVE and proof['native_scene']==media['native_scene'] and proof['checkpoint']['sha256']==CHECKPOINT and media['exact_count']==144 and media['source_rgb_and_output_rgb_checked'] is True and media['actual_formal_scene_PASS'] is False and media['actual_captioned_presentation_is_separate_CPU_exact_original_word_clock'] is True,'wrong all-fresh actual current media/named native')
    a.read_ref(root,proof['native_scene']);a.read_ref(root,proof['checkpoint'])
    for k in ('scene_pairs','full_scene_render','normal_silent_comparison','slow_comparison'):
        need(proof[k]==media[k],'current formal proof must use exact current source/native media '+k);a.read_ref(root,media[k])
    need(proof['scene_pairs']['sha256']==PAIRS and proof['full_scene_render']['sha256']==MASTER and media['actual_clean_native_lossless_master']['sha256']==CLEAN,'exact actual media/raw/clean master pins differ')
    build=read(a,root,media['native_build_proof'],BUILD);need(build['actual_current_native_sha256']==build['actual_clean_reopened_current_native_sha256']==NATIVE and build['actual_original16_rig_exact'] is True and not build['actual_errors'] and len(build['actual_all144_current_render_dependencies'])==144,'actual current exact clean native physical proof wrong')
    support=read(a,root,pair(SUPPORT));need(support['actual_current_native_sha256']==NATIVE and support['actual_current_native_proof_sha256']==BUILD and support['actual_original16_rig_equal'] is True and len(support['actual_rows'])==144 and not support['actual_physical_errors'] and support['actual_no_native_save_render'] is True,'actual independent current named support/physical proof differs')
    li=read(a,root,media['actual_uniform_raw_lineage'],LINEAGE);reject=read(a,root,li['actual_strict_historical_retention_rejected'],REJECTED)
    need(reject['actual_eligible_retention_candidate'] is False and li['native_sha256']==NATIVE and li['runtime_fingerprint_sha256']==RUNTIME and [r['ordinal'] for r in li['rows']]==ORD and len(li['actual_batch_receipts'])==12,'current exact all-fresh native, runtime, rejected retention proof required')
    seen={};receipts={}
    for ref in li['actual_batch_receipts']:
        r=read(a,root,ref);need(ref['sha256'] not in receipts and r['actual_current_native_sha256']==NATIVE and r['actual_current_native_proof_sha256']==BUILD and r['actual_original16_rig_exact'] is True and r['actual_readback_no_render'] is False and r['actual_start_utc']<r['actual_completed_utc'] and source.digest({k:r[k] for k in RUNTIME_FIELDS})==RUNTIME,'current actual genuine batch runtime/native identity differs')
        receipts[ref['sha256']]=ref
        for q in r['rows']:
            i=q['ordinal'];need(i in ORD and i not in seen and q['source_pts']==i*512,'wrong or duplicated current batch ordinal/PTS');seen[i]=(ref,q)
    need(sorted(seen)==ORD,'missing current actual all144 batch raw')
    pair_doc=read(a,root,media['scene_pairs'],PAIRS);world_doc=read(a,root,media['actual_world'],WORLD)
    need(pair_doc['source_sha256']==world_doc['source_sha256']==a.SOURCE and world_doc['native_sha256']==NATIVE and len(pair_doc['rows'])==len(world_doc['rows'])==144,'current source/world aggregate differs')
    sheet=read(a,root,pair_doc['actual_exact_caption_source_spec'],source.SOURCE_SHEET);captions={i:x['word'] for x in sheet['source_caption_runs'] for i in range(x['first'],x['last']+1)}
    need(sorted(captions)==ORD,'current exact source caption clock incomplete')
    raw_rgb=[]
    for r,w,pp in zip(li['rows'],world_doc['rows'],pair_doc['rows']):
        i=r['ordinal'];ref,q=seen[i];actual=read(a,root,r['actual_world'])
        need(r['native_sha256']==NATIVE and r['source_pts']==q['source_pts']==w['source_pts']==pp['source_pts']==i*512 and r['genuine_batch_receipt']==ref==pp['genuine_batch_receipt'] and r['raw']==pp['native_raw'] and r['actual_world']==pp['native_world'] and r['raw']['sha256']==q['actual_raw_sha256']==w['actual_raw_png_sha256'] and r['actual_world']['sha256']==q['actual_world_sha256'] and actual==w and w['ordinal']==pp['ordinal']==i and w['actual_current_native_sha256']==NATIVE and pp['caption_exact_source_word']==captions[i],'actual native raw/world/receipt/source presentation row differs')
        raw_rgb.append(g.image(r['raw']))
        need(g.image(pp['source'],True)==pp['actual_rgb_source_sha256'] and g.image(pp['render'])==pp['actual_rgb_render_sha256'],'actual source/current presentation RGB row differs')
    g.clip(media['actual_clean_native_lossless_master'],250,393,silent=True)
    need(g.pixels(media['actual_clean_native_lossless_master'])==raw_rgb==media['actual_clean_native_lossless_decoded_check']['actual_decoded_RGB_sha256'],'actual uniform raw native clean master decoded RGB differs')
    need(g.scene_rows[('V1',source.SC)]==pair_doc['rows'],'canonical current actual presentation and same-native raw lineage differ')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('ledger',type=Path);p.add_argument('--signed-ledger-sha256',required=True);p.add_argument('--four-review-manifest',type=Path,required=True);p.add_argument('--four-review-manifest-sha256',required=True);p.add_argument('--canonical-directory',type=Path,required=True);p.add_argument('--prior-companion',type=Path,required=True);p.add_argument('--source-companion',type=Path,required=True);p.add_argument('--pending-companion',type=Path,required=True);z=p.parse_args();root=z.ledger.resolve().parent
    source=module(z.source_companion,SOURCE_PIN,'exact_sh_scene003_source');start=module(z.pending_companion,START_PIN,'exact_sh_scene003_pending');a,c=source.load_prior(z.prior_companion,z.canonical_directory)
    ref=local_ref(root,z.ledger,z.signed_ledger_sha256);mr=local_ref(root,z.four_review_manifest,z.four_review_manifest_sha256);need(ref==pair(FINAL_SIGNED) and mr==pair(FOUR_MANIFEST),'only exact separately authorized final signed ledger and genuine four review manifest');l=read(a,root,ref);manifest=read(a,root,mr)
    jsonschema.Draft202012Validator(load(z.canonical_directory/'scene_ledger.schema.json'),format_checker=jsonschema.FormatChecker()).validate(l)
    old,started=verify_frozen_prior_and_start(source,start,a,c,root);seed=read(a,root,pair(SEED));summary=read(a,root,pair(SUMMARY));verify_seed(c,source,started,seed,summary)
    whole=read(a,root,pair(WHOLE_UNSIGNED));issue_time=verify_dual_issues(c,a,root,seed,summary,whole)
    iu=read(a,root,pair(INBOUND_UNSIGNED));ix=read(a,root,pair(INBOUND_SUMMARY));need(ix['ledger']==pair(INBOUND_UNSIGNED) and ix['actual_boundary_basis_sha256']==INBOUND and ix['left_scene_basis_sha256']==source.WHOLE and ix['right_scene_basis_sha256']==WHOLE and ix['proof']['sha256']==INBOUND_PROOF and ix['actual_prior_official_release']==pair(source.RELEASE),'exact current inbound proof index differs')
    for v in a.byte_refs(ix):a.read_ref(root,v)
    restore=read(a,root,pair(PRIOR_RESTORE));need(len(restore['all_25_original_exact_rows'])==25 and restore['actual_recovered_path_count']==86 and restore['old_checkpoint_sha256']=='fdbc828d031cad9f04b4c91aeec4162de84778c277cc90a248e0e0edc99f475e' and restore['old_native_proof_sha256']=='1d52baca6e8640a11492842167c0e9e24d561bf44ed761c1098f26c574214ece','actual exact selected prior S015 recovery proof differs')
    for rr in a.byte_refs(restore):a.read_ref(root,rr)
    s,b=compare_final(source,c,whole,iu,l);verify_four_reviews(c,a,root,manifest,whole,iu,l,issue_time,ref)
    # No prior historical authored-asset alias active here. The actual previous
    # conditioned final and current original source/START were already exactly passed.
    # Canonical current source/spec/media/physical/action/cuts/issues and inbound are unchanged.
    g=c.SceneGate(l,root);g.preflight();current=g.context('V1',2);need(current['previous_scene']['basis_sha256']==source.WHOLE and current['previous_inbound_boundary']['basis_sha256']==source.INBOUND,'exact official prior canonical snapshot differs')
    prev=l['scenes'][1];edge=g.shot_ids[CURRENT_EDGE[0]];need(edge==old['shots'][14] and edge['v1']['pairs']['sha256']==PRIOR_EDGE and prev['v1']['full_scene_render']['sha256']==PRIOR_MASTER,'exact selected prior approved last shot/master differs')
    oldrows=g.internal_shot(edge,'V1');prevpix=g.pixels(prev['v1']['full_scene_render'])
    need(len(prevpix)==148 and all(g.image(oldrows[i-edge['first']]['render'])==prevpix[i-prev['first']] for i in range(246,250)),'exact prior selected same-provider approved lossless RGB differs from actual inbound raw presentation')
    new_pass=g.scene(s,'V1',current);bind_all_fresh_native(a,g,root,s['v1'],source)
    previous_pass=c.stamp_utc(prev['v1']['review']['utc'],'prior frozen official whole');g.inbound(prev,s,'V1',previous_pass,new_pass)
    print('ACTUAL SH SCENE003 R3 EXACT ALL144 FRESH CURRENT CANONICAL SOURCE/SCENE/MEDIA/NATIVE RAW AND EXACT FROZEN PRIOR LOCAL SCENE002 INBOUND PASS; original prior conditioned scope and source/START unchanged; no historical raw reuse or provider mixing.')
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,subprocess.SubprocessError,jsonschema.ValidationError) as e:print('BLOCKED:',e,file=sys.stderr);sys.exit(2)

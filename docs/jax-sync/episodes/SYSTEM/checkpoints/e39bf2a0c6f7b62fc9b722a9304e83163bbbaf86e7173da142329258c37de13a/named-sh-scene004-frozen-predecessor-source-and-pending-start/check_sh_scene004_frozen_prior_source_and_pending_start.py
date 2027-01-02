#!/usr/bin/env python3
"""Named exact SH Scene004 V1 source prerequisites / pending first BUILD-only route.

Use the already-passed exact frozen prior official chain, not a rerun of prior
conditioned historical source gates. Current canonical global/source/asset/PTS/
decoded source and authorization gates are unchanged. No source or native edits,
new START, final approval, render, or generic override.
"""
import argparse,copy,hashlib,importlib,json,sys,subprocess
from fractions import Fraction
from pathlib import Path
import jsonschema

EP='SUPERHERO';SC='SUPERHERO-SCENE004';INDEX=3;FIRST=394;LAST=478
SOURCE='1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133'
SHOTS=[f'SUPERHERO-S{i:03d}' for i in range(23,27)]
GLOBAL='7e7bb3437611915ba7d12d384d254b4841fec2e1b1b45a24167b89b3d3131615'
SPEC='9a21c4b519d3d2fb3e313073c8b26a56db1f93417c27e2e32cd7fafdc7e6d3c7'
DRAFT=('SUPERHERO-V1-SCENE004-current-source-only-DRAFT-R1-consolidated-exact-original-not-authorized.json','6cf18518e1475e3548a94316a2ebd8d814a047a79d928b9a6f09ae2da8e26e54')
INDEX_REF=('scene004/actual-SCENE004-source-only-current-exact-review-bases.json','2ea94b81b4efe753ddb187a79c96764611029f0a29d38df2e12285c96e4f1b21')
SHEET='7d1c4e82a7e28cace4cbce2c9e190717d2fafe5ee4c0a72369c5ae0dacb60aba'
CONTEXT='af07c255c4ed19e47788363c7cb0131c9d6793bb70bca8f351497323428d09a2'
QA_SOURCE=('scene004/ACTUAL-QA5-independent-SCENE004-R1-consolidated-original-source-only-direction-material-Misc-preflight-receipt.json','43269e759ecedc1acdccf0dd39a0b7bbd9e0deeb1974e6d34ac8f03fe7420cc3')
ROOT_SOURCE=('scene004/ACTUAL-root-independent-SCENE004-R1-consolidated-original-source-only-direction-material-Misc-preflight-receipt.json','3053ba6c8474f255fddadb95185337cfcdf7a96d8f27de3594fb81015ebe4c60')
OLD=('SUPERHERO-V1-SCENE003-R3-ACTUAL-FULL-DUAL-WHOLE-AND-INBOUND-PENDING-FINAL-CANONICAL.json','94e2da34f6a68821ccac4635063c7eb8e1b755b93ffca64ff9d6e584d6b48688')
RELEASE=('scene003/qa-R3-cloud-current-whole/actual-final-scene003-current-R3-official-exact-typed-release-receipt.json','2a41a3cec65a0046d43b0185343d55e54ee9b08671b8a0b6e66bcc4a86c65cad')
WHOLE='893913aac9d8c663e8dabcd9ebd63f46c3751594c2ce8d1fb47f047074169cd6'
INBOUND='ceb920cdc8694a29fc9ae50e91f434a6894190518316e3de0cd175323af59198'
EARLIER1='a5a4a032c274208a543f2d553d061f7390542544703af1ac3100eb923b78d1f0'
EARLIER2='c9922521f845310a0b2146ba3635416003aab6e9970b0fe67cd91ad93fa9f438'
EARLIER2_EDGE='4b1c54e7e76ad13e67e0a7aa5d80751ff083133a2ff232048472e9597b9966a9'
EARLIER2_REL='0ba7d7d3c206b7a3ca286f112b0e0a20e5985a497cd4be227c77e21671436de7'
GATE='94e15afd21d25c2107d5e28e9232203eeb806a8cc80ba51a04075a952b6ac978'
LOG='cb35c511c1e43e27cf97e9c23f2e5c36f5e84230355f0e7f422b2462ff983894'
CODE='89f3bb72b8c3e71b000212af1f6e9c84d4018c16e3c13dad20f0b4fcd52cf4f5'
STAGE='70bc521f4282ec9d9d910cbd3419d89e1e0c591cd142a60eaa0cdb6fc09c93ba'
STATIC='bbe1aa2f2c03f8fc8a9b8e53b336709f9a2b169fe8db1c4db636faa7209d09e4'
FOUR='f7ab123825f03377e9e500991dc9a16e19685c706b95261e3d7d55c71abbb0b4'
PRIOR_START='14d9cebae03b0a88055d909085bce0b138f1f8c8bf488f9fc7886fd24955efe3'
NATIVE='1b2d2aca99c6faffe4a664181048f8856c75275ca112d3e9cbb5eec976b8d03f'
MASTER='761360b124841bdb1d89f9c64cef848652fbe90596c3dd6f461eb37bc9cf456e'
ASSETS={'SH-CAPTION','SH-DISPLAY','SH-PLAZA','SH2-LACES','SH3-GARDEN','SH3-REUSE-BANK','SH3-REUSE-CITY'}
CANONICAL={'check_scene_ledger.py':'d290256f8af4bba40b9e9636098268fbf86f7367b3e444c4d3703d8264c1930c','check_ledger.py':'568d651f8cd240fa42d3aa792fd563378db7a7af8efaf4f34b8f056285ce5500','scene_ledger.schema.json':'274aef8dcfefbd111ecc4ed76294050a8be6accfed96b34fd31b488f050b474a'}
PREREQ_STATUS='ACTUAL_EXACT_CURRENT_SH_SCENE004_SOURCE_ONLY_PREREQUISITE_EXECUTION'
SOURCE_PASS='ACTUAL_CURRENT_SH_SCENE004_PREREQUISITES_STRUCTURAL_PASS_ONLY'

def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def pair(x):return {'path':x[0],'sha256':x[1]}
def bare(x):return {k:x[k] for k in ('path','sha256')}
def refs(v):
    if isinstance(v,dict):
        if isinstance(v.get('path'),str) and isinstance(v.get('sha256'),str):yield v
        for x in v.values():yield from refs(x)
    elif isinstance(v,list):
        for x in v:yield from refs(x)
def file_ref(root,r,pin=None):
    need(pin is None or r['sha256']==pin,'exact required receipt pin differs')
    p=(root/r['path']).resolve()
    need(p.is_relative_to(root) and p.is_file() and sha(p)==r['sha256'],'exact required path/hash differs: '+r['path'])
    if 'bytes' in r:need(p.stat().st_size==r['bytes'],'exact required byte size differs')
    return p
def read(root,r,pin=None):return load(file_ref(root,r,pin))
def local_ref(root,p,pin):
    p=p.resolve();need(p.is_relative_to(root) and p.is_file() and sha(p)==pin,'unapproved exact ledger-contained path')
    return {'path':p.relative_to(root).as_posix(),'sha256':pin}

def load_canonical(d):
    d=d.resolve()
    for n,v in CANONICAL.items():need(sha(d/n)==v,'canonical checker pin changed: '+n)
    sys.path.insert(0,str(d));c=importlib.import_module('check_scene_ledger');g=importlib.import_module('check_ledger')
    need(Path(c.__file__).resolve()==d/'check_scene_ledger.py' and Path(g.__file__).resolve()==d/'check_ledger.py','wrong canonical import path')
    return c

def verify_prior(c,root):
    old=read(root,pair(OLD));r=read(root,pair(RELEASE))
    need((r['episode'],r['scene_id'],r['version'],r['actual_gate_exit_code'],r['actual_original_source_frame_range'],r['actual_count'],r['actual_fps'])==(EP,'SUPERHERO-SCENE003','V1',0,[250,393],144,30) and bare(r['actual_root_and_QA5_signed_final_ledger'])==pair(OLD) and r['actual_final_whole_basis_sha256']==WHOLE and r['actual_final_inbound_basis_sha256']==INBOUND and r['actual_original_global_preflight_basis_unchanged']==GLOBAL and r['actual_prior_official_scene_basis_unchanged']==EARLIER2 and r['actual_same_native_current_all144_fresh_uniform'] is True and r['actual_historical_raw_retention_or_provider_mix'] is False and r['next_scene_not_automatically_authorized'] is True and r['no_scene004_native_started'] is True,'wrong frozen actual previously approved scene3')
    for v in refs(r):file_ref(root,v)
    run=read(root,r['actual_final_exact_typed_checker_receipt'],GATE)
    need(run['actual_exit_code']==0 and run['actual_current_final_typed_canonical_gate_exit0'] is True and run['actual_checker_sha256']==r['actual_final_exact_checker']['sha256']==CODE and run['actual_checker_stage_manifest_sha256']==r['actual_final_exact_stage_manifest']['sha256']==STAGE and run['actual_QA5_static_review_sha256']==r['actual_independent_static_checker_QA5_receipt']['sha256']==STATIC and run['actual_current_signed_ledger_sha256']==OLD[1] and run['actual_four_independent_formal_review_manifest_sha256']==r['actual_current_four_own_review_manifest']['sha256']==FOUR and run['actual_current_whole_basis_sha256']==WHOLE and run['actual_current_inbound_basis_sha256']==INBOUND and run['actual_prior_official_release_sha256']==EARLIER2_REL and run['actual_prior_conditioned_scope_and_source_START_unchanged'] is True and run['actual_all144_current_fresh_no_retention_or_provider_mix'] is True and run['actual_native_or_source_files_mutated'] is False and bare(run['actual_log'])==bare(r['actual_final_exact_typed_checker_log']),'wrong prior exact executed final identity')
    need(file_ref(root,run['actual_log'],LOG).read_text().strip()=='ACTUAL SH SCENE003 R3 EXACT ALL144 FRESH CURRENT CANONICAL SOURCE/SCENE/MEDIA/NATIVE RAW AND EXACT FROZEN PRIOR LOCAL SCENE002 INBOUND PASS; original prior conditioned scope and source/START unchanged; no historical raw reuse or provider mixing.','previous genuine final check stdout differs')
    earlier=read(root,r['actual_prior_official_scene_release_unchanged'],EARLIER2_REL)
    need(earlier['actual_gate_exit_code']==0 and earlier['actual_final_whole_basis_sha256']==EARLIER2 and earlier['actual_final_inbound_basis_sha256']==EARLIER2_EDGE and earlier['historical_missing_document_exact_hash_equivalence_claim'] is False and earlier['actual_source_revalidation_covers_only_exact_approved_current_four_asset_materials_and_source_manifest'] is True,'prior exact conditioned original approval changed')
    earlier_run=read(root,earlier['actual_final_conditioned_checker_receipt'],'442e226d260e87ac58928946fe05090a78b68b17c32023782935cf101379e469')
    need(earlier_run['actual_gate_exit_code']==0 and earlier_run['actual_scene_gate_structural_pass'] is True and 'SCENE STRUCTURE/MEDIA/TIMING CHECKS PASS' in file_ref(root,earlier['actual_final_conditioned_checker_log']).read_text(),'earlier actual conditioned approval absent')
    earlier1=read(root,earlier['actual_prior_official_scene_release_unchanged'],'9e529f631e9df7bf74912d5b1acfa5762cc7b676310824ac001fe3dc34393829')
    need(earlier1['actual_checker_exit_code']==0 and earlier1['scene_basis_sha256']==EARLIER1,'earlier actual scene1 approval absent')
    need(c.basis(c.scene_preflight_record(old))==GLOBAL,'frozen original prior global changed')
    for i,h in enumerate((EARLIER1,EARLIER2,WHOLE)):
        z=c.scene_record(old,old['scenes'][i],'V1');need(c.basis(z)==h,'frozen earlier whole basis differs');c.signed(z,'frozen earlier whole',old['authority'])
    s=old['scenes'][2];b=next(v for v in old['scene_boundaries'] if v['right_scene']==s['id'] and v['version']=='V1')
    wr=c.scene_record(old,s,'V1');br=c.boundary_record(old,b)
    need(c.basis(br)==INBOUND,'frozen prior inbound changed')
    qa0,rt0=c.signed(wr,'prior current whole',old['authority']);qa1,rt1=c.signed(br,'prior current inbound',old['authority'])
    need(qa0<rt0<qa1<rt1<=c.stamp_utc(r['actual_gate_observed_finished_utc'],'prior actual gate')<=c.stamp_utc(r['actual_release_recorded_utc'],'prior frozen release'),'wrong original approval/execution chronology')
    m=read(root,r['actual_current_four_own_review_manifest'],FOUR)
    need(m['actual_signed_ledger']==pair(OLD) and m['actual_current_whole_basis_sha256']==WHOLE and m['actual_current_inbound_basis_sha256']==INBOUND,'prior exact four review basis differs')
    for kind,z in (('whole',wr),('inbound',br)):
        for role,key in (('qa5','qa5_review'),('root','review')):
            ref=m['actual_own_reviews'][kind][role];need(ref==bare(r['actual_'+role.upper()+'_'+kind+'_receipt']),'prior exact independent review identity differs')
            own=read(root,ref);need(own['review']==z[key] and own['reviewer']==old['authority'][role] and own['role']==role,'prior actual own reviewer changed')
    attempt=s['v1_attempts'][0];need(bare(r['actual_current_old_original_genuine_START_unchanged'])==attempt['receipt'] and attempt['receipt']['sha256']==PRIOR_START and read(root,attempt['receipt'])==c.attempt_receipt(attempt),'original prior actual START changed')
    need(s['v1']['native_scene']['sha256']==NATIVE and s['v1']['full_scene_render']['sha256']==MASTER,'wrong frozen prior native/master identity')
    for k in ('native_scene','full_scene_render','scene_pairs','checkpoint'):file_ref(root,s['v1'][k])
    return old

def verify_current(c,root,l,old):
    need(l['episode']==old['episode']==EP and l['source']['video']['sha256']==SOURCE,'wrong current original episode/source')
    need(set(l)==set(old) and all(l[k]==old[k] for k in old if k not in ('scenes','shots')),'global/asset/prior records changed')
    need(len(l['scenes'])==len(old['scenes']) and len(l['shots'])==len(old['shots']) and all(a==b for i,(a,b) in enumerate(zip(l['scenes'],old['scenes'])) if i!=INDEX) and all(a==b for i,(a,b) in enumerate(zip(l['shots'],old['shots'])) if i not in range(22,26)),'earlier approved or unrelated records changed')
    s=l['scenes'][INDEX];p=old['scenes'][INDEX]
    need((s['id'],s['first'],s['last'],s['shot_ids'],s['lead_in'],s['payoff'])==(SC,FIRST,LAST,SHOTS,{'first':390,'last':393},{'first':479,'last':482}) and all(s[k]==p[k] for k in p if k not in ('intent_sheet','v1_attempts')) and s['v1'] is None and s['v2'] is None and not s['v2_attempts'],'only exact current source and first pending BUILD supported')
    need(all(a[k]==b[k] for a,b in zip(l['shots'][22:26],old['shots'][22:26]) for k in ('id','first','last','v1','v2')) and {i for q in l['shots'][22:26] for i in q['asset_ids']}==ASSETS,'current partition/proofs or exact selected existing assets changed')
    need(c.basis(c.scene_preflight_record(l))==GLOBAL and c.basis(c.scene_spec_record(l,s))==SPEC and s['intent_sheet']['sha256']==SHEET,'current exact canonical original global/source spec differs')
    ix=read(root,pair(INDEX_REF));need(ix['actual_current_source_only_ledger']==pair(DRAFT) and ix['actual_current_source_intent_sheet']==s['intent_sheet'] and ix['actual_current_scene_source_spec_basis_sha256']==SPEC and ix['actual_previous_official_scene_bases_unchanged']==[EARLIER1,EARLIER2,WHOLE] and ix['actual_previous_official_scene003_release']==pair(RELEASE) and ix['actual_global_preflight_basis_sha256_unchanged']==GLOBAL,'exact current source review index differs')
    for v in refs(ix):file_ref(root,v)
    sheet=read(root,s['intent_sheet'],SHEET);prev=sheet['approved_previous_scene_frozen_base']
    need(prev['actual_previous_official_release']==pair(RELEASE) and bare(prev['actual_previous_signed_ledger'])==pair(OLD) and prev['actual_previous_official_final_checker']['sha256']==GATE and prev['actual_previous_scene_basis_sha256']==WHOLE and prev['actual_previous_current_native']==old['scenes'][2]['v1']['native_scene'],'current source does not bind exact previous approved native')
    for v in refs(sheet):file_ref(root,v)
    cm=read(root,sheet['source_context']['frames'],CONTEXT);prior_sheet=read(root,old['scenes'][2]['intent_sheet']);pm=read(root,prior_sheet['source_context']['frames']);oldrows={v['ordinal']:v for v in pm['rows']};newrows={v['ordinal']:v for v in cm['rows']}
    need(list(newrows)==list(range(390,483)) and len(newrows)==len(cm['rows'])==93,'current exact source context coverage differs')
    for i in range(390,394):
        a,b=oldrows[i],newrows[i];need(a['source']['sha256']==b['source']['sha256'] and a['source_pts']==b['source_pts'] and Fraction(a['elapsed'])==Fraction(b['elapsed']),'prior/current exact source lead edge differs');file_ref(root,a['source'])
    return s

def verify_qa_source(root,l):
    q=read(root,pair(QA_SOURCE))
    need(q['role']=='qa5' and q['reviewer']==l['authority']['qa5'] and q['decision']=='PASS_SOURCE_ONLY_DIRECTION_AND_PREFLIGHT' and bare(q['actual_exact_current_source_only_draft'])==pair(DRAFT) and q['actual_exact_current_source_intent']['sha256']==SHEET and q['actual_current_source_spec_basis_sha256']==SPEC and bare(q['actual_official_prior_scene3_release'])==pair(RELEASE) and bare(q['actual_prior_scene3_signed_frozen_ledger'])==pair(OLD) and q['actual_original_immutable_global_preflight_basis_sha256']==GLOBAL and q['actual_prior_scene3_whole_basis']==WHOLE and q['actual_prior_scene3_inbound_basis']==INBOUND and q['actual_context_frames']==93 and q['actual_scene_frames']==85 and q['actual_source_normal30_and_quarter7_5_every93_RGB_and_PTS_silent_independently_verified'] is True and q['actual_no_current_scene004_native_or_attempt_or_START'] is True and q['formal_BUILD1_or_native_or_scene_PASS'] is False,'exact current independent QA5 source-only review differs')
    for v in refs(q):file_ref(root,v)
    return q

def verify_source_reviews(c,root,l):
    q=verify_qa_source(root,l);r=read(root,pair(ROOT_SOURCE))
    need(r['role']=='root' and r['reviewer']==l['authority']['root'] and r['decision']=='PASS_SOURCE_ONLY_DIRECTION_AND_PREFLIGHT' and bare(r['actual_QA5_source_only_preflight_receipt'])==pair(QA_SOURCE) and c.stamp_utc(q['actual_utc'],'actual independent QA5 source')<c.stamp_utc(r['actual_utc'],'actual independent root source'),'exact separate chronological current source direction dual differs')
    for key in ('actual_exact_current_source_only_draft','actual_exact_current_source_intent','actual_current_source_spec_basis_sha256','actual_exact_source_context_receipt','actual_official_prior_scene3_release','actual_original_immutable_global_preflight_basis_sha256','actual_prior_scene3_whole_basis','actual_prior_scene3_inbound_basis','actual_CC0_donor_provenance','actual_no_current_scene004_native_or_attempt_or_START','formal_BUILD1_or_native_or_scene_PASS'):
        need(r[key]==q[key],'root current source direction receipt differs from exact independent QA5 source scope: '+key)
    need(r['no_native_or_media_modified_by_reviewer'] is True,'source direction was not read only')
    for v in refs(r):file_ref(root,v)
    return q,r

def verify_pending_delta(c,draft,unsigned,signed,qa,rt):
    s=signed['scenes'][INDEX];need(len(s['v1_attempts'])==1,'one exact current pending BUILD required')
    a=s['v1_attempts'][0];h=a['authorization'];need(all(a[k] is None for k in ('attempt_started_utc','voided_utc','void_reason','receipt')) and h['mode']=='BUILD' and h['prior_receipt_sha256'] is None and h['retained_from'] is None and h['scene_spec_basis_sha256']==SPEC,'only new first pending current BUILD allowed')
    need(qa==h['qa5_review'] and rt==h['review'] and qa['role']=='qa5' and rt['role']=='root' and qa['reviewer']!=rt['reviewer'] and qa['decision']==rt['decision']=='PASS' and qa['basis_sha256']==rt['basis_sha256']==c.basis(h),'actual separate current review objects differ')
    shadow=copy.deepcopy(signed);sh=shadow['scenes'][INDEX]['v1_attempts'][0]['authorization'];sh['qa5_review']=sh['review']=None
    need(shadow==unsigned,'signed ledger changed beyond exact two own review objects')
    shadow['scenes'][INDEX]['v1_attempts']=[];need(shadow==draft,'pending current attempt altered exact original source-only draft')
    return h

def make_gate(c,l,root,s):
    # Prior already-actual frozen official checks above. Do not replay old unavailable
    # historical source aliases/old scene pixels. Current spec and authorization are original methods.
    class FrozenPriorGate(c.SceneGate):
        def prerequisites(self,version,scene_id):
            need((version,scene_id)==('V1',SC) and version in self.authorized_after,'only exact current V1 Scene004')
            self.validate_scene_spec(s)
            cur=self.context(version,INDEX)
            need(cur['preflight']['basis_sha256']==GLOBAL and cur['previous_scene']['basis_sha256']==WHOLE and cur['previous_inbound_boundary']['basis_sha256']==INBOUND,'actual frozen official canonical prerequisite snapshots differ')
            return cur
    return FrozenPriorGate(l,root)

def source_result(cur):
    return {'status':SOURCE_PASS,'scene_id':SC,'scene_first':FIRST,'scene_last':LAST,'scene_spec_basis_sha256':SPEC,'actual_current_source_only_draft_sha256':DRAFT[1],'original_prior_whole_basis':WHOLE,'original_prior_inbound_basis':INBOUND,'actual_prior_official_scene003_release':pair(RELEASE),'actual_current_dual_source_direction_receipts_sha256':[QA_SOURCE[1],ROOT_SOURCE[1]],'prerequisites':cur,'actual_BUILD_START_or_native_or_scene_PASS':False,'historical_missing_document_equivalence_claim':False}

def verify_source_execution(root,pre,cur):
    need(pre['status']==PREREQ_STATUS and pre['actual_exit_code']==0 and pre['actual_checked_ledger_sha256']==DRAFT[1] and pre['actual_companion_sha256']==sha(Path(__file__)) and pre['actual_result_is_source_prerequisite_only'] is True and pre['actual_BUILD_START_or_native_or_scene_PASS'] is False,'actual current exact source-only execution not passed')
    need(read(root,pre['actual_log'])==source_result(cur),'prior actual source-only stdout differs from exact current canonical scope/prerequisite snapshots')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('ledger',type=Path);p.add_argument('--ledger-sha256',required=True);p.add_argument('--canonical-directory',type=Path,required=True);p.add_argument('--mode',choices=('prerequisites','start-scene'),required=True)
    for n in ('unsigned-authorization-ledger','qa5-own-review','root-own-review','actual-prerequisite-receipt','actual-scope'):
        p.add_argument('--'+n,type=Path);p.add_argument('--'+n+'-sha256')
    z=p.parse_args();root=z.ledger.resolve().parent;c=load_canonical(z.canonical_directory)
    schema=jsonschema.Draft202012Validator(load(z.canonical_directory/'scene_ledger.schema.json'),format_checker=jsonschema.FormatChecker())
    l=read(root,local_ref(root,z.ledger,z.ledger_sha256));schema.validate(l)
    draft=read(root,pair(DRAFT));schema.validate(draft);old=verify_prior(c,root);s=verify_current(c,root,l,old);verify_source_reviews(c,root,l)
    g=make_gate(c,l,root,s)
    names=('unsigned_authorization_ledger','qa5_own_review','root_own_review','actual_prerequisite_receipt','actual_scope')
    if z.mode=='prerequisites':
        need(z.ledger_sha256==DRAFT[1] and l==draft and not s['v1_attempts'] and all(getattr(z,n) is None and getattr(z,n+'_sha256') is None for n in names),'source only cannot accept pending START authority')
        g.preflight();print(json.dumps(source_result(g.prerequisites('V1',SC)),indent=2));return
    pins={};files={}
    for n in names:
        path,pin=getattr(z,n),getattr(z,n+'_sha256');need(path is not None and pin is not None,'actual separate exact pending scope, reviewer and prerequisite refs required');pins[n]=local_ref(root,path,pin);files[n]=read(root,pins[n])
    unsigned,qa,rt,pre,scope=(files[n] for n in names);schema.validate(unsigned)
    h=verify_pending_delta(c,draft,unsigned,l,qa,rt)
    need(pins['qa5_own_review']!=pins['root_own_review'] and h['scope_evidence']==pins['actual_scope'],'exact independent current scope and own reviews required')
    need(scope['episode']==EP and scope['scene_id']==SC and (scope['scene_first'],scope['scene_last'])==(FIRST,LAST) and scope['source_spec_basis_sha256']==SPEC and scope['original_global_preflight_basis']==GLOBAL and scope['actual_previous_approved_scene_basis']==WHOLE and scope['actual_previous_approved_inbound_basis']==INBOUND and scope['actual_official_prerequisites_exit0'] is True and scope['actual_official_prerequisites']==pins['actual_prerequisite_receipt'] and scope['actual_official_prerequisites_log']==bare(pre['actual_log']) and bare(scope['current_draft'])==pair(DRAFT),'actual exact BUILD scope does not bind current source/prior exact canonical execution')
    for v in refs(scope):file_ref(root,v)
    g.preflight();cur=g.prerequisites('V1',SC);verify_source_execution(root,pre,cur)
    need(h['prerequisites']==cur and c.stamp_utc(pre['actual_completed_utc'],'actual source-only prerequisite')<=c.stamp_utc(qa['utc'],'current QA5 own')<c.stamp_utc(rt['utc'],'current root own'),'actual fresh review chronology or prior snapshots differ')
    a=g.start_scene('V1',SC);need(a=={'first':None,'last':None,'mode':'BUILD','retained':None},'actual pending start must not have already run')
    print(json.dumps({'status':'ACTUAL_CURRENT_SH_SCENE004_CANONICAL_PENDING_BUILD1_AUTHORIZED_TO_RECORD_REAL_START','scene_id':SC,'version':'V1','actual_current_signed_ledger_sha256':z.ledger_sha256,'actual_current_authorization_basis_sha256':c.basis(h),'actual_source_spec_basis_sha256':SPEC,'actual_source_only_prerequisite_sha256':pins['actual_prerequisite_receipt']['sha256'],'actual_canonical_start_scene_result':a,'actual_START_receipt_written':False,'actual_native_or_scene_PASS':False},indent=2))

if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,subprocess.SubprocessError,jsonschema.ValidationError) as e:print('BLOCKED:',e,file=sys.stderr);sys.exit(2)

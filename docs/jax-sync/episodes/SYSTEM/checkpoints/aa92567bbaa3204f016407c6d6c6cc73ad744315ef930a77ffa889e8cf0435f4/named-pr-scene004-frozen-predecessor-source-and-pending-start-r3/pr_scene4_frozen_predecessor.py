#!/usr/bin/env python3
"""Exact current PRINCIPAL V1 Scene04 source prerequisites and pending START-only gate.

Uses the already OFFICIAL Scene03 typed final receipt and frozen official prior chain;
runs unchanged canonical current source/preflight and pending authority checks.
Read only: no new source/native, reviewer records, START receipt, scene/final, or render.
"""
import argparse,copy,hashlib,importlib,json,sys
from pathlib import Path
from fractions import Fraction
import jsonschema

RELEASE='06c3e9dcca396abc8b715556230de856f76454dc9b93aa8003e98653c337a22b'
PRIOR_SCENE03_FINAL='5ba9e67b1247c21926789d4519ab3a7de25b96a7b55df2986f2fba98faf06ef8'
PRIOR_LEDGER='111b2dbfc955db558a54fd9e1d6c11156e675deee0e30b71d5cb3fdb6eecaf17'
PRIOR_SCENE_BASIS='6e3020d77bd8be5fb7ae8cdce30d09aac6cbf633ed9db8dca25db7a566ec4dd3'
PRIOR_INBOUND_BASIS='08813de65c27a05b38bd6a12071054043543b8198894638b34615b0c88741416'
PRIOR_RUN='76e7c728321e5c7fe9a3983ea638b127f36e837263b7bf00fe542e5abf2871ac'
PRIOR_LOG='a7231520409ed2d83ed70ec2e57a6c3d13cd2c417ce8b15d431686b8bcc7ede0'
PRIOR_FAILED_RUN='9a35427e987fe682f978154c50800472053eb0140658c2e79e31640e05a8cc2d'
PRIOR_FAILED_LOG='bc22e2307e0e5fb8e0db98d7f28728fa7ccc2e10f8883c9444a39d7edbdf25d2'
PRIOR_REVIEW_MANIFEST='1102ac1fa923442fd09a4b746f06e95dfd0b0c4010f783f7a0580befa1090291'
PRIOR_STATIC='cc474ad799143739b499003a92af10e0a301b6ebb435054dcb21cda5456ec103'
PRIOR_STAGE_MANIFEST='a7873b176808469a26e4379691e3316bc3381047e2ad511ac9fca9bba51a9219'
PRIOR_CHECKER_ADDITIONAL={'MANIFEST.json':PRIOR_STAGE_MANIFEST,'pr_scene3_current_local_typed_final.py':PRIOR_SCENE03_FINAL,'pr_scene3_frozen_predecessor.py':'3c83e1189c4caabcfd3ba73d83869c7d91dccecf06f9b1b89759c15fd62e44ba','test_pr_scene3_current_local_typed_final.py':'3b70e08df1fb6c838650c03960deda55a8fa27e1b5e5e6e4907a28404004f3b5'}
PRIOR_LOG_TEXT='ACTUAL CURRENT LOCAL SCENE03 PINNED CANONICAL SOURCE/SCENE/MEDIA/ALL192 NATIVE LINEAGE AND EXACT FROZEN LOCAL SCENE02 P04->P05 INBOUND STRUCTURE PASS; prior remote Scene01 remains exact distinct official lineage.\n'
GLOBAL='1a42e348f4d5f032543a406c8317ae20142bf001d84f0039752d7bb1f0369818'
DRAFT=('scene04-source-only-actual-PRE-SCOPE-CANDIDATE-R3-FINAL-SOURCE-SHOE-VISIBILITY.json','70e0b38d2b2a8de75f71b29ff0bedcdb78bec5283f050d21804cd3ef945211ac')
SPEC='482d7be4a704a4527bf9eb84bb1ac826cec0a87b5098cbd538d4e61ff81ba771'
SCOPE=('research/SCENE04-source-only/SCENE04-V1-current-source-SCOPE-WITH-OFFICIAL-LOCAL-PREDECESSOR-R3-FINAL-SOURCE-SHOE-VISIBILITY-PENDING-DUAL.json','2221607843a8c93d59df6f6c843b81b6817ef6f9b32ace7e2c236170c755b7c9')
SHEET='14634d946673321d7974621bc853d590f656495c2c40cb6ae1927d74e6e91336'
CONTEXT='8826886aeb940f51fae93cf9217aee535a96b971ccb72e52327a09ba2564106f'
SHOT_IDS=['P08','P09','P10','P11','P12','P13','P14']
SCENE_INDEX=3
FIRST,LAST=467,835
EPISODE='PRINCIPAL-RECOVERY-20261230'
SOURCE='aecc03f6061811819399625638e9268feda546d54be36248199711124be41dfc'
ROLES=('qa5','root')
PREREQ_STATUS='ACTUAL_EXACT_CURRENT_PRINCIPAL_SCENE04_SOURCE_ONLY_PREREQUISITE_EXECUTION'

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def pair(t):return {'path':t[0],'sha256':t[1]}
def bare(r):return {k:r[k] for k in ('path','sha256')}
def local_ref(root,p,pin):
    p=p.resolve();need(p.is_relative_to(root) and p.is_file() and sha(p)==pin,'exact authorized ledger-contained private file differs')
    return {'path':p.relative_to(root).as_posix(),'sha256':pin}

def load_previous(directory):
    directory=directory.resolve();f=directory/'pr_scene3_current_local_typed_final.py'
    need(sha(f)==PRIOR_SCENE03_FINAL,'exact previous official final companion changed')
    sys.path.insert(0,str(directory));m=importlib.import_module('pr_scene3_current_local_typed_final')
    need(Path(m.__file__).resolve()==f,'wrong prior current final module')
    return m,m.load_prior(directory)

def verify_release(c,f,a,root,release_ref):
    r=load(a.prior.file_ref(root,release_ref,RELEASE))
    need(r['actual_exit_code']==0 and (r['episode'],r['scene_id'],r['version'],r['source_sha256'])==(EPISODE,'SCENE03','V1',SOURCE) and r['actual_source_ordinals']==[275,466] and r['actual_frame_count']==192 and r['fps']==60 and Fraction(r['actual_duration_seconds'])==Fraction(192,60) and r['actual_official_scene_basis_sha256']==PRIOR_SCENE_BASIS and r['actual_official_inbound_basis_sha256']==PRIOR_INBOUND_BASIS and r['actual_previous_official_scene02_release']['sha256']==a.RELEASE and r['actual_previous_official_scene02_whole_basis_sha256']==a.SCENE02_BASIS and r['actual_previous_official_scene02_inbound_basis_sha256']==a.INBOUND_BASIS and r['actual_previous_approved_remote_scene01_basis_sha256']==a.prior.REMOTE_BASIS and r['actual_current_local_native_sha256']==f.NATIVE,'wrong exact prior Scene03 official release')
    need(all(r[k] is True for k in ('actual_prior_local_and_current_native_distinct_no_pixel_mix','actual_previous_remote_scene1_distinct_official_not_local_assumed','actual_old_lost_unsigned_receipts_not_fabricated','actual_source_previous_prerequisite_files_exact_restored','all_current_five_issue_retests_authentic_dual','actual_new_source_only_next_scene_permitted')),'prior distinct approved release truth changed')
    need(len(r['files'])==55 and len({v['path'] for v in r['files']})==55,'exact prior release file inventory differs')
    for v in r['files']:a.prior.file_ref(root,v)
    expected={**a.prior.CANONICAL_PINS,**a.COMPANIONS,**PRIOR_CHECKER_ADDITIONAL}
    need(len(r['actual_checker_exact_files'])==len(expected) and {Path(v['path']).name:v['sha256'] for v in r['actual_checker_exact_files']}==expected,'exact prior executed checker pins differ')
    for v in r['actual_checker_exact_files']:a.prior.file_ref(root,v)
    log=a.prior.file_ref(root,r['actual_final_checker_log'],PRIOR_LOG)
    need(log.read_text()==PRIOR_LOG_TEXT,'genuine prior official final success output differs')
    run=load(a.prior.file_ref(root,r['actual_final_checker_run'],PRIOR_RUN))
    failed=load(a.prior.file_ref(root,r['actual_prior_failed_gate_receipt'],PRIOR_FAILED_RUN))
    a.prior.file_ref(root,r['actual_prior_failed_gate_log'],PRIOR_FAILED_LOG)
    need(run['actual_exit_code']==0 and run['actual_current_typed_canonical_gate_exit0'] is True and run['actual_log']['sha256']==PRIOR_LOG and run['actual_checker_sha256']==PRIOR_SCENE03_FINAL and run['actual_checker_stage_manifest_sha256']==PRIOR_STAGE_MANIFEST and run['actual_QA5_static_review_sha256']==PRIOR_STATIC and run['actual_current_signed_ledger_sha256']==PRIOR_LEDGER and run['actual_four_independent_formal_review_manifest_sha256']==PRIOR_REVIEW_MANIFEST and run['actual_current_whole_basis_sha256']==PRIOR_SCENE_BASIS and run['actual_current_inbound_basis_sha256']==PRIOR_INBOUND_BASIS and run['actual_prior_official_release_sha256']==a.RELEASE and run['actual_prior_failed_execution_receipt']['sha256']==PRIOR_FAILED_RUN and run['actual_prior_failed_execution_receipt']['actual_exit_code']==2 and run['actual_retry_only_exact_original_prior_raw_restored'] is True,'prior actual final run identity differs')
    need(failed['actual_exit_code']==2 and failed['actual_current_typed_canonical_gate_exit0'] is False and failed['actual_log']['sha256']==PRIOR_FAILED_LOG,'previous genuine blocked attempt changed')
    a.prior.file_ref(root,r['actual_QA5_static_current_final_wrapper'],PRIOR_STATIC)
    old=load(a.prior.file_ref(root,r['actual_final_dual_ledger'],PRIOR_LEDGER))
    unsigned=load(a.prior.file_ref(root,r['actual_current_unsigned_ledger'],f.UNSIGNED[1]))
    started=load(a.prior.file_ref(root,pair(f.STARTED)))
    before=a.verify_release(c,root,bare(r['actual_previous_official_scene02_release']))
    f.verify_delta(c,a,before,started,unsigned)
    manifest=load(a.prior.file_ref(root,r['actual_four_formal_review_manifest'],PRIOR_REVIEW_MANIFEST))
    s,b=f.verify_reviews(a,c,root,old,unsigned,manifest)
    refs={x['sha256'] for x in r['actual_current_all_genuine_independent_review_receipts']}
    expected_refs={x['sha256'] for y in manifest['actual_own_reviews'].values() for x in y.values()}
    need(len(refs)==4 and refs==expected_refs,'actual prior independent whole/inbound receipt inventory differs')
    for v in r['actual_current_all_genuine_independent_review_receipts']:a.prior.file_ref(root,v)
    scene=c.scene_record(old,s,'V1');boundary=c.boundary_record(old,b)
    need(c.basis(scene)==PRIOR_SCENE_BASIS and c.basis(boundary)==PRIOR_INBOUND_BASIS and old['scenes'][0]['v1'] is None,'exact frozen prior whole/inbound or distinct remote lineage differs')
    sq,sr=c.signed(scene,'frozen prior Scene03',old['authority']);bq,br=c.signed(boundary,'frozen prior Scene03 inbound',old['authority'])
    need(sq<sr<bq<br<=c.stamp_utc(r['actual_release_frozen_recorded_utc'],'actual prior frozen release'),'prior whole then inbound then release chronology differs')
    a.prior.file_ref(root,r['actual_current_native'],f.NATIVE)
    a.prior.file_ref(root,r['actual_current_native_lineage'],f.LINEAGE)
    master=a.prior.file_ref(root,r['actual_lossless_RGB_master'],f.MASTER);mt=c.media_timeline(master)
    need(not mt['has_audio'] and mt['elapsed']==[Fraction(i,60) for i in range(192)],'exact prior approved lossless clock changed')
    return old

def check_current_records(c,l,old):
    need(l['episode']==old['episode']==EPISODE and l['source']['video']['sha256']==SOURCE,'exact current episode/source required')
    need(set(l)==set(old) and all(l[k]==old[k] for k in old if k not in ('scenes','shots')),'global or prior records changed')
    need(len(l['scenes'])==len(old['scenes']) and len(l['shots'])==len(old['shots']),'partition changed')
    need(all(x==y for i,(x,y) in enumerate(zip(l['scenes'],old['scenes'])) if i!=SCENE_INDEX) and all(x==y for i,(x,y) in enumerate(zip(l['shots'],old['shots'])) if i not in range(7,14)),'earlier approved or other scene/shot records changed')
    s=l['scenes'][SCENE_INDEX];z=old['scenes'][SCENE_INDEX]
    need((s['id'],s['first'],s['last'],s['shot_ids'],s['lead_in'],s['payoff'])==('SCENE04',FIRST,LAST,SHOT_IDS,{'first':423,'last':466},{'first':836,'last':879}),'only exact current Scene04 partition supported')
    need(all(s[k]==z[k] for k in z if k not in ('intent_sheet','v1_attempts')) and s['intent_sheet']['sha256']==SHEET and s['v1'] is None and s['v2'] is None,'only current exact source scope/attempt may differ, no current scene proof')
    need(all(q[k]==p[k] for q,p in zip(l['shots'][7:14],old['shots'][7:14]) for k in ('id','first','last','v1','v2')),'current source-only shot partitions/proofs changed')
    need(c.basis(c.scene_preflight_record(l))==c.basis(c.scene_preflight_record(old))==GLOBAL and c.basis(c.scene_spec_record(l,s))==SPEC,'exact global preflight or current source spec differs')
    return s

def verify_draft_or_pending(c,l,draft,old,mode):
    s=check_current_records(c,l,old)
    need(not draft['scenes'][SCENE_INDEX]['v1_attempts'],'actual frozen current source-only draft already has an attempt')
    if mode=='prerequisites':
        need(l==draft and not s['v1_attempts'],'only exact current corrected source-only draft, no new attempt')
    else:
        need(mode=='start-scene' and len(s['v1_attempts'])==1,'one exact first current pending BUILD only')
        a=s['v1_attempts'][0];shadow=copy.deepcopy(l);shadow['scenes'][SCENE_INDEX]['v1_attempts']=[]
        need(shadow==draft and all(a[k] is None for k in ('attempt_started_utc','voided_utc','void_reason','receipt')) and a['authorization']['mode']=='BUILD' and a['authorization']['scope_evidence']==pair(SCOPE),'pending BUILD must leave exact current source-only draft, no START/VOID or changed scope')
    return s

def verify_scope(a,root,release_ref):
    q=load(a.prior.file_ref(root,pair(SCOPE)))
    need((q['episode'],q['scene_id'],q['version'],q['scene_first'],q['scene_last'],q['shot_ids'])==(EPISODE,'SCENE04','V1',FIRST,LAST,SHOT_IDS) and q['actual_current_source_spec_basis']==SPEC and q['actual_global_preflight_basis_unchanged']==GLOBAL and q['actual_prior_official_scene03_basis_unchanged']==PRIOR_SCENE_BASIS and q['actual_prior_inbound_02_03_basis']==PRIOR_INBOUND_BASIS and q['official_previous_scene03_frozen_release']==release_ref and q['actual_scope_source_only_ledger']==pair(DRAFT) and q['actual_source_reference_sha256']==SOURCE and q['actual_source_intent']['sha256']==SHEET and q['actual_source_context_all457']['sha256']==CONTEXT,'exact reviewed current source scope differs')
    # Rehash only direct original evidence refs in this scope; canonical validates actual current source context and specs.
    def refs(v):
        if isinstance(v,dict):
            if isinstance(v.get('path'),str) and isinstance(v.get('sha256'),str):a.prior.file_ref(root,v)
            for x in v.values():refs(x)
        elif isinstance(v,list):
            for x in v:refs(x)
    refs(q)
    return q

def make_gate(c,l,root,release_ref,s):
    class FrozenPriorGate(c.SceneGate):
        def prerequisites(self,version,scene_id):
            need((version,scene_id)==('V1','SCENE04') and version in self.authorized_after,'exact current Scene04 prerequisites only')
            self.validate_scene_spec(s)
            current=self.context(version,SCENE_INDEX)
            need(current['preflight']['basis_sha256']==GLOBAL and current['previous_scene']['basis_sha256']==PRIOR_SCENE_BASIS and current['previous_inbound_boundary']['basis_sha256']==PRIOR_INBOUND_BASIS,'previous exact frozen current-authority snapshot differs')
            return current
        def attempts(self,scene,version,current,pending_allowed=False):
            need((scene['id'],version,pending_allowed)==('SCENE04','V1',True),'only exact first current pending START')
            a=scene['v1_attempts'][0]['authorization'];need(a['scope_evidence']==pair(SCOPE) and self.read(a['scope_evidence'])['official_previous_scene03_frozen_release']==release_ref,'current new genuine signed scope must bind exact prior official release')
            return super().attempts(scene,version,current,pending_allowed)
    return FrozenPriorGate(l,root)

def compare_pending_signatures(unsigned,signed):
    shadow=copy.deepcopy(signed)
    auth=shadow['scenes'][SCENE_INDEX]['v1_attempts'][0]['authorization'];reviews={role:auth[key] for role,key in (('qa5','qa5_review'),('root','review'))}
    need(all(isinstance(q,dict) and q['decision']=='PASS' for q in reviews.values()),'both genuine current independent authorizations required')
    auth['qa5_review']=auth['review']=None
    need(shadow==unsigned,'pending signed current ledger altered anything beyond the two genuine review objects')
    return reviews

def verify_own_review(c,receipt,role,review,authority,auth_basis,unsigned_sha,source_log_sha):
    need(receipt['reviewer']==authority[role] and receipt['role']==role and receipt['decision']=='PASS' and receipt['actual_utc']==review['utc'] and receipt['review']==review and review['basis_sha256']==auth_basis and receipt['actual_unsigned_authorization_ledger_sha256']==unsigned_sha and receipt['actual_scope_sha256']==SCOPE[1] and receipt['actual_scope_authorization_basis_sha256']==auth_basis and receipt['actual_current_scene_spec_basis_sha256']==SPEC and receipt['actual_prerequisite_stdout_sha256']==source_log_sha and receipt['actual_previous_official_scene03_frozen_release_sha256']==RELEASE and receipt['no_start_or_scene_pass'] is True,'current own independent scope review does not bind exact pending canonical authorization')
    return c.stamp_utc(review['utc'],'actual independent current BUILD scope')

def verify_prereq_execution(a,root,receipt,current,release_ref):
    need(receipt['status']==PREREQ_STATUS and receipt['actual_exit_code']==0 and receipt['actual_checker_sha256']==sha(Path(__file__)) and receipt['actual_current_source_only_ledger_sha256']==DRAFT[1] and receipt['actual_current_scene_spec_basis_sha256']==SPEC and receipt['actual_scope_sha256']==SCOPE[1] and receipt['actual_previous_official_scene03_frozen_release_sha256']==RELEASE and receipt['actual_source_only_prerequisite_not_START_or_scene_PASS'] is True,'actual exact current source-only prerequisite execution different or not passed')
    log=a.prior.file_ref(root,receipt['actual_log']);q=load(log)
    need(q==source_result(current,release_ref),'actual passed source-only prerequisite stdout differs from canonical current scope/prior snapshot')
    return receipt['actual_log']['sha256']

def source_result(current,release_ref):
    return {'prerequisites':current,'scene_spec_basis_sha256':SPEC,'scene_id':'SCENE04','scene_first':FIRST,'scene_last':LAST,'shot_ids':SHOT_IDS,'official_previous_scene03_frozen_release':release_ref,'actual_scope_sha256':SCOPE[1],'actual_source_only_ledger_sha256':DRAFT[1],'current_source_context_checked':True,'no_actual_start':True}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('ledger',type=Path);p.add_argument('--ledger-sha256',required=True);p.add_argument('--canonical-dir',type=Path,required=True);p.add_argument('--prior-code-dir',type=Path,required=True);p.add_argument('--prior-frozen-release',type=Path,required=True);p.add_argument('--mode',choices=('prerequisites','start-scene'),required=True)
    for n in ('unsigned-authorization-ledger','qa5-own-review','root-own-review','actual-prerequisite-receipt'):
        p.add_argument('--'+n,type=Path);p.add_argument('--'+n+'-sha256')
    z=p.parse_args();root=z.ledger.resolve().parent
    f,a=load_previous(z.prior_code_dir);c=a.prior.load_canonical(z.canonical_dir.resolve())
    ref=local_ref(root,z.prior_frozen_release,RELEASE);a.prior.file_ref(root,ref);l=load(a.prior.file_ref(root,local_ref(root,z.ledger,z.ledger_sha256)))
    schema=jsonschema.Draft202012Validator(load(z.canonical_dir/'scene_ledger.schema.json'),format_checker=jsonschema.FormatChecker());schema.validate(l)
    draft=load(a.prior.file_ref(root,pair(DRAFT),DRAFT[1]));schema.validate(draft);old=verify_release(c,f,a,root,ref);verify_scope(a,root,ref)
    s=verify_draft_or_pending(c,l,draft,old,z.mode);g=make_gate(c,l,root,ref,s);g.preflight()
    if z.mode=='prerequisites':
        need(z.ledger_sha256==DRAFT[1] and all(getattr(z,n.replace('-','_')) is None and getattr(z,n.replace('-','_')+'_sha256') is None for n in ('unsigned-authorization-ledger','qa5-own-review','root-own-review','actual-prerequisite-receipt')),'source-only gate cannot accept pending authority files')
        print(json.dumps(source_result(g.prerequisites('V1','SCENE04'),ref),indent=2));return
    files={}
    for n in ('unsigned_authorization_ledger','qa5_own_review','root_own_review','actual_prerequisite_receipt'):
        path,pin=getattr(z,n),getattr(z,n+'_sha256');need(path is not None and pin is not None,'separately exact actual pending authority and source prerequisite records required')
        files[n]=load(a.prior.file_ref(root,local_ref(root,path,pin)))
    unsigned=files['unsigned_authorization_ledger'];schema.validate(unsigned);verify_draft_or_pending(c,unsigned,draft,old,'start-scene')
    reviews=compare_pending_signatures(unsigned,l);auth=s['v1_attempts'][0]['authorization'];auth_basis=c.basis(auth)
    current=g.prerequisites('V1','SCENE04');source_log_sha=verify_prereq_execution(a,root,files['actual_prerequisite_receipt'],current,ref)
    need(z.qa5_own_review_sha256!=z.root_own_review_sha256,'distinct actual independent review files required')
    times=[verify_own_review(c,files[role+'_own_review'],role,reviews[role],l['authority'],auth_basis,z.unsigned_authorization_ledger_sha256,source_log_sha) for role in ROLES]
    need(c.stamp_utc(files['actual_prerequisite_receipt']['actual_completed_utc'],'actual source prereq completion')<=times[0]<times[1],'current scope review chronology differs')
    result=g.start_scene('V1','SCENE04');need(result['first'] is None and result['last'] is None and result['mode']=='BUILD','only exact pending new canonical BUILD authorization, no actual START yet')
    print('AUTHORIZED EXACT CURRENT SCENE04 V1 PENDING BUILD; frozen prior official Scene03 local/Scene02 local/Scene01 remote chain kept; record actual START only when work begins. NO ACTUAL START WRITTEN.')
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,jsonschema.ValidationError) as e:
        print('BLOCKED:',e,file=sys.stderr);sys.exit(2)

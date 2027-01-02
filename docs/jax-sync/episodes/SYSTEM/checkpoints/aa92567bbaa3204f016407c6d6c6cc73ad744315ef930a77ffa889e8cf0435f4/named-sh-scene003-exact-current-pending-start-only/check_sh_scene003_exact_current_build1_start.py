#!/usr/bin/env python3
"""Explicit current SH Scene003 V1 BUILD1 pending START authorization only.
Reuse the exact independently accepted source-only predecessor gate, then call the
original canonical start_scene on the genuine exact dual-authorized current ledger.
This does not mint a START receipt, execute Blender, approve a scene, or supply a generic route.
"""
import argparse,copy,hashlib,importlib.util,json,sys,subprocess
from datetime import datetime
from pathlib import Path
SOURCE_COMPANION='8172dc554c0bd1a029efaf528293d46c6a3e3424b7976130a4084fb87c793666'
UNSIGNED=('SUPERHERO-V1-SCENE003-BUILD1-UNSIGNED-EXACT-SOURCE-AUTHORIZATION.json','256e0a50bbeb668166810ae0f60fff2a9892201dcf4d268737014f2ed5d50d80')
SIGNED=('SUPERHERO-V1-SCENE003-BUILD1-ACTUAL-DUAL-AUTHORIZED-PENDING-START.json','eeb7462fd207c887d1f73b69c4771a2471af63b145d6d5c0549f8036346d2324')
SCOPE=('source-spec/SCENE003-V1-BUILD1-actual-scope-request.json','d599f2bee212046e0680a69d56da677423d276949a5ae483eb66d137450962c9')
PREREQ=('scene003/ACTUAL-SCENE003-V1-source-only-exact-prerequisite-20270101.json','24a7768fd8bd6055530596920867ed7a822898b8176166fc4ba347755a03d36f')
PREREQ_LOG=('scene003/ACTUAL-SCENE003-V1-source-only-exact-prerequisite-20270101.log','61f0f530b6089d6f23ef25a72672a4d5d42afcbd02805ac6ce1a7002514046f0')
QA=('scene003/SCENE003-BUILD1-QA5-independent-authorization-receipt.json','a364d0fa7fdd769e5de596f41e9ef605c31e6321c98539fb060598465d9eb84a')
ROOT=('scene003/SCENE003-BUILD1-root-independent-authorization-receipt.json','10302e13d46e3d8fd3ec1aee295c8f77f5ccee8db49d8bfbc25a440544d9aa8b')
AUTH='e67db31baa8a176b2f016507ea8677e7b4fc8ff48e3bcd492142ae4f4b033122'

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def pair(t):return {'path':t[0],'sha256':t[1]}
def stamp(v):return datetime.fromisoformat(v.replace('Z','+00:00'))
def load_source(path):
    path=path.resolve();need(sha(path)==SOURCE_COMPANION,'exact source prerequisite companion changed')
    spec=importlib.util.spec_from_file_location('sh_scene003_exact_source_companion',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(Path(module.__file__).resolve()==path,'wrong source companion import');return module

def verify_pending(source,a,c,root,actual,unsigned,draft,qa,rt,scope,pre,log):
    # Old exact unsigned/source-only objects stay immutable. Only a detached deep copy
    # temporarily omits the new current attempt to revalidate the prior source-only route.
    scene=actual['scenes'][2];history=scene['v1_attempts']
    need(scene['id']==source.SC and len(history)==1,'only current single pending BUILD1')
    attempt=history[0];auth=attempt['authorization']
    need(all(attempt[k] is None for k in ('attempt_started_utc','voided_utc','void_reason','receipt')),'current attempt already started/voided/receipted')
    need((auth['episode'],auth['scene_id'],auth['version'],auth['mode'],auth['scene_index'],auth['attempt_index'],auth['scene_first'],auth['scene_last'])==(source.EP,source.SC,'V1','BUILD',2,1,250,393)
         and auth['prior_receipt_sha256'] is None and auth['retained_from'] is None and auth['scene_spec_basis_sha256']==source.SPEC and auth['scope_evidence']==pair(SCOPE),'wrong current scope/identity/native lineage')
    need(auth['qa5_review']==qa and auth['review']==rt and qa['reviewer']!=rt['reviewer'],'actual separate current signed reviews differ')
    for role,review in (('qa5',qa),('root',rt)):
        need(review['role']==role and review['reviewer']==actual['authority'][role] and review['decision']=='PASS' and review['basis_sha256']==AUTH and bool(review['notes'].strip()),'current actual independent signature invalid')
    need(stamp(rt['utc'])>=stamp(qa['utc'])>=stamp(pre['actual_completed_utc']),'new BUILD reviews predate actual prerequisite')
    need(c.basis(auth)==AUTH and c.basis(c.scene_spec_record(actual,scene))==source.SPEC,'stale exact current canonical authorization/spec basis')
    before=copy.deepcopy(actual);b=before['scenes'][2]['v1_attempts'][0]['authorization'];b['qa5_review']=None;b['review']=None
    need(before==unsigned,'signed current ledger differs outside two exact reviews')
    before['scenes'][2]['v1_attempts']=[]
    need(before==draft,'current unsigned BUILD attempt changed frozen source-only draft')
    need(pre['actual_exit_code']==0 and pre['actual_checked_ledger_sha256']==source.DRAFT[1] and pre['actual_companion_sha256']==SOURCE_COMPANION and source.bare(pre['actual_log'])==pair(PREREQ_LOG) and pre['actual_result_is_source_prerequisite_only'] is True and pre['actual_BUILD_START_or_native_or_scene_PASS'] is False,'actual prerequisite receipt not exact current source-only PASS')
    need(log['status']=='ACTUAL_CURRENT_SH_SCENE003_PREREQUISITES_STRUCTURAL_PASS_ONLY' and log['scene_id']==source.SC and log['scene_spec_basis_sha256']==source.SPEC and log['actual_current_source_only_draft_sha256']==source.DRAFT[1] and log['original_prior_whole_basis']==source.WHOLE and log['original_prior_inbound_basis']==source.INBOUND and log['actual_BUILD_START_or_native_or_scene_PASS'] is False and log['prerequisites']==auth['prerequisites'],'actual canonical prerequisite snapshot does not bind pending current BUILD')
    need(scope['episode']==source.EP and scope['scene_id']==source.SC and (scope['scene_first'],scope['scene_last'])==(250,393) and scope['source_spec_basis_sha256']==source.SPEC and scope['original_global_preflight_basis']==a.PREFLIGHT and scope['actual_previous_approved_scene_basis']==source.WHOLE and scope['actual_previous_approved_inbound_basis']==source.INBOUND and scope['actual_official_prerequisites_exit0'] is True and scope['actual_official_prerequisites']==pair(PREREQ) and scope['actual_official_prerequisites_log']==pair(PREREQ_LOG) and source.bare(scope['current_draft'])==source.pair(source.DRAFT),'exact BUILD material scope does not bind actual current source')
    for r in a.byte_refs(scope):a.read_ref(root,r)
    return before

def inputs(source,a,c,root,ledger):
    need(ledger.name==SIGNED[0] and ledger.resolve()==a.read_ref(root,pair(SIGNED)).resolve(),'only exact currently dual-signed pending V1 BUILD1 ledger')
    actual=load(ledger);unsigned=load(a.read_ref(root,pair(UNSIGNED)));draft=load(a.read_ref(root,source.pair(source.DRAFT)))
    qa=load(a.read_ref(root,pair(QA)));rt=load(a.read_ref(root,pair(ROOT)));scope=load(a.read_ref(root,pair(SCOPE)));pre=load(a.read_ref(root,pair(PREREQ)));log=load(a.read_ref(root,pair(PREREQ_LOG)))
    return actual,unsigned,draft,qa,rt,scope,pre,log

def main():
    import jsonschema
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('ledger',type=Path);p.add_argument('--canonical-directory',type=Path,required=True);p.add_argument('--prior-companion',type=Path,required=True);p.add_argument('--source-companion',type=Path,required=True)
    args=p.parse_args();root=args.ledger.resolve().parent;source=load_source(args.source_companion);a,c=source.load_prior(args.prior_companion,args.canonical_directory)
    actual,*rest=inputs(source,a,c,root,args.ledger)
    jsonschema.Draft202012Validator(load(args.canonical_directory/'scene_ledger.schema.json'),format_checker=jsonschema.FormatChecker()).validate(actual)
    draft=verify_pending(source,a,c,root,actual,*rest)
    material,original=source.verify_prior_and_new(a,c,root,draft)
    # Real canonical validation checks current signed BUILD/prerequisites, no old source
    # alias active for the new Scene003, no changes to scene/source/approval on disk.
    gate=a.build_gate(c,actual,root,material,original);gate.preflight();attempt=gate.start_scene('V1',source.SC)
    need(attempt['mode']=='BUILD' and attempt['first'] is None and attempt['last'] is None and attempt['retained'] is None,'unexpected previously executed attempt')
    print(json.dumps({'status':'ACTUAL_CURRENT_SH_SCENE003_CANONICAL_PENDING_BUILD1_AUTHORIZED_TO_RECORD_REAL_START','scene_id':source.SC,'version':'V1','actual_current_signed_ledger_sha256':SIGNED[1],'actual_current_authorization_basis_sha256':AUTH,'actual_source_spec_basis_sha256':source.SPEC,'actual_source_only_prerequisite_sha256':PREREQ[1],'actual_canonical_start_scene_result':attempt,'actual_START_receipt_written':False,'actual_native_or_scene_PASS':False},indent=2))

if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,subprocess.SubprocessError) as e:
        print('BLOCKED: '+str(e),file=sys.stderr);sys.exit(2)

#!/usr/bin/env python3
"""Exact current PRINCIPAL V1 Scene03 final-only adapter.
Preserve original prior official remote Scene01 + local Scene02 conditioned chain,
then run unchanged canonical current scene and actual P04->P05 inbound checks.
Never creates reviews/START, edits source/native, renders, or provides another scene route.
"""
import argparse,copy,hashlib,importlib,json,re,subprocess,sys
from pathlib import Path, PurePosixPath
import jsonschema
PRIOR3='3c83e1189c4caabcfd3ba73d83869c7d91dccecf06f9b1b89759c15fd62e44ba'
PRIOR_COMPANIONS={'pr_scene2_remote_predecessor.py':'06bec2ffc62c4bf563e89e0511bcd17dcf19a0a14f009cab52741e1471a19104','pr_scene2_source_context_rehydration.py':'2d8c7d82466c1e1a437b07ab9ca502110cc7caf578fb121922d8cb7fc67dfea8','pr_scene2_old_exclusion_rehydration.py':'ea9c65c6236a257c7a719715dbeb51f50961c244422757a653bae05a88c1d514'}
STARTED=('scene03-V1-BUILD1-ACTUAL-STARTED-DUAL-AUTHENTIC.json','1d4237f90c948731747a4905d63271d0594a1bf1983b5a16274dd8866bcaba37')
HISTORICAL_LOST_UNSIGNED='fd6c9ed5b596500447f7a7866e7cb7cb7357648a8078f36d6066f3652f9691ce'
UNSIGNED=('scene03-R5F-canonical-release-actual-REHYDRATED-R2-UNSIGNED.json','dcc4894f74b71efc3401bac992d490beef2495e0297600206c73915c6bf319fe')
CURRENT_BASIS='6e3020d77bd8be5fb7ae8cdce30d09aac6cbf633ed9db8dca25db7a566ec4dd3'
INBOUND_BASIS='08813de65c27a05b38bd6a12071054043543b8198894638b34615b0c88741416'
INDEX='452e6d4773164e295839983f87bb7587e82a64fea416df52a44a237914e596e8'
CURRENT_QA5_TECHNICAL='a3ee8ee430e4bf073c1431262bcf24fee3f49abb945054bf403f229b34927ec3'
NATIVE='7547140e063df78b63e727ce3a571ad5356162f73237413a94e8f760903a3947'
LINEAGE='6fa210d2430ccce6c469030493b668d9bc905bbd498e6fc4db47af81d6287780'
READBACK='01ad1c2f2e7cfb555ee2d03de2d28e269dbefd950a6648ab0095e930d820e798'
PAIRS='5c351acf9c8976b5d1b2584a096ad8c6cec85f529a494ec7857173a99995a0da'
MASTER='b02e5f5ea81c7c4ba652faa9df6afe2aade02e8ba98cfa64b86456a58688379d'
EDGE='7bd4bff8cfd86f50c0b86a3298b3ad5521a6989962497056c46f1ae6100fc6f1'
BOUNDARY='6333e01f2ea9f36a90015f7d9e6992ce64d6598219e09344a97541c416ca0647'
PRIOR_P04='07337199f26c81b841706191e322e2ad3936647fccd99cd5100353b91853ab26'
SEED_RECEIPT='401af6d51aff77d33e1c43af6318f8f0671180125ad6de43770a65d083a6cb29'
SEED_LOG='7a6ead09d7fda6e41352963a3e45328070faec9430bc50b3da01405f774a7f83'
SEEDS=[329,337,338,359,365,382,466];ORD=list(range(275,467));ISSUES=['P06-TEACHER-GRIN-FRAMING','P06-FLAT-PAGE-CAMERA-PERSPECTIVE','P06-GRADE-CIRCLE-READABILITY','P07-SAME-WORKSHEET-PROPORTION-FACE-AND-A','P06-LOCAL-PROJECTED-OVEREXPOSURE']
ROLES=('qa5','root')
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def pair(t):return {'path':t[0],'sha256':t[1]}
def bare(r):return {k:r[k] for k in ('path','sha256')}
def load_prior(directory):
    directory=directory.resolve()
    for n,h in {'pr_scene3_frozen_predecessor.py':PRIOR3,**PRIOR_COMPANIONS}.items():need(sha(directory/n)==h,'exact original published prior companion changed: '+n)
    sys.path.insert(0,str(directory));a=importlib.import_module('pr_scene3_frozen_predecessor')
    need(Path(a.__file__).resolve()==directory/'pr_scene3_frozen_predecessor.py','wrong actual prior Scene03 companion import');return a

def verify_delta(c,a,old,started,unsigned):
    # The previous actual START-only route remains independently intact. It checks global,
    # current source-only spec, prior exact frozen Scene02 and no invented local Scene01.
    a.exact_current_scope(c,started,old,'start-scene')
    need(set(started)==set(unsigned) and all(started[k]==unsigned[k] for k in started if k not in ('scenes','shots','cuts','issues','scene_boundaries')),'global or unrelated production ledger changed since actual START')
    need(len(started['scenes'])==len(unsigned['scenes']) and len(started['shots'])==len(unsigned['shots']) and all(x==y for i,(x,y) in enumerate(zip(started['scenes'],unsigned['scenes'])) if i!=2) and all(x==y for i,(x,y) in enumerate(zip(started['shots'],unsigned['shots'])) if i not in (4,5,6)),'older approved/current unrelated source/shot changed')
    s=started['scenes'][2];t=unsigned['scenes'][2];need(all(s[k]==t[k] for k in s if k!='v1') and s['v1'] is None and t['v1']['status']=='PASS' and t['v1']['qa5_review'] is None and t['v1']['review'] is None,'current Scene03 actual START/spec changed or unsigned scene already reviewed')
    for x,y in zip(started['shots'][4:7],unsigned['shots'][4:7]):need(all(x[k]==y[k] for k in x if k!='v1') and x['v1'] is None and y['v1']['status']=='EVIDENCE_READY','only current P05-P07 proof may be added')
    for tab,num in (('cuts',2),('issues',5),('scene_boundaries',1)):
        need(len(unsigned[tab])==len(started[tab])+num and unsigned[tab][:len(started[tab])]==started[tab],'prior records changed or wrong current delta: '+tab)
    newcuts=unsigned['cuts'][-2:];need([(q['left_shot'],q['right_shot'],q['version']) for q in newcuts]==[('P05','P06','V1'),('P06','P07','V1')],'wrong current internal cut scope')
    need([q['id'] for q in unsigned['issues'][-5:]]==ISSUES and all(q['scene_id']=='SCENE03' and q['version']=='V1' and q['status']=='FIXED' and q['qa5_review'] and q['review'] for q in unsigned['issues'][-5:]),'actual five current dual issue retests not exact')
    b=unsigned['scene_boundaries'][-1];need((b['left_scene'],b['right_scene'],b['left_shot'],b['right_shot'],b['version'])==('SCENE02','SCENE03','P04','P05','V1') and b['left_scene_basis_sha256']==a.SCENE02_BASIS and b['right_scene_basis_sha256']==CURRENT_BASIS and b['qa5_review'] is None and b['review'] is None,'wrong exact unsigned prior/current inbound')
    need(c.basis(c.scene_spec_record(unsigned,t))==a.SCENE03_SPEC and c.basis(c.scene_record(unsigned,t,'V1'))==CURRENT_BASIS and c.basis(c.boundary_record(unsigned,b))==INBOUND_BASIS,'current exact signed-basis inputs differ')
    return t,b

def merge_signature_only(unsigned,signed):
    shadow=copy.deepcopy(signed);records=(shadow['scenes'][2]['v1'],shadow['scene_boundaries'][-1]);reviews=[]
    for row in records:
        for k in ('qa5_review','review'):
            need(isinstance(row[k],dict) and row[k]['decision']=='PASS','genuine actual review missing/negative');reviews.append(row[k]);row[k]=None
    need(shadow==unsigned,'signed ledger changed anything but four actual reviewer fields')
    return reviews

def verify_reviews(a,c,root,signed,unsigned,manifest):
    actual=merge_signature_only(unsigned,signed);authority=signed['authority'];s=signed['scenes'][2];b=signed['scene_boundaries'][-1]
    need(manifest['status']=='ACTUAL_CURRENT_SCENE03_FOUR_INDEPENDENT_FORMAL_REVIEW_RECEIPTS_ONLY' and manifest['unsigned_ledger_sha256']==UNSIGNED[1] and manifest['current_whole_basis_sha256']==CURRENT_BASIS and manifest['current_inbound_basis_sha256']==INBOUND_BASIS and manifest['signed_ledger_sha256']==a.prior.sha(root/manifest['signed_ledger_path']),'exact actual signed scope manifest differs')
    refs=manifest['actual_own_reviews'];need(set(refs)=={'whole','inbound'} and all(set(refs[k])==set(ROLES) for k in refs),'four distinct actual review refs required')
    seen=set();times=[]
    for i,kind in enumerate(('whole','inbound')):
        for j,role in enumerate(ROLES):
            ref=refs[kind][role];own=load(a.prior.file_ref(root,ref));review=actual[i*2+j]
            need(ref['sha256'] not in seen and own['reviewer']==authority[role] and own['role']==role and own['review']==review and own['actual_utc']==review['utc'] and review['basis_sha256']==(CURRENT_BASIS if kind=='whole' else INBOUND_BASIS),'actual independent own receipt does not bind exact canonical scene/boundary review')
            seen.add(ref['sha256']);times.append(c.stamp_utc(review['utc'],'actual current independent review'))
    need(times==sorted(times) and len(set(times))==4,'actual independent whole then inbound chronology invalid')
    return s,b

def exact_path_marker(path,line,prefix):
    # Read actual historical exact Saved/Read-blend path; never accept a basename alone.
    q=re.fullmatch(re.escape(prefix)+r"[\"'](.+)[\"']",line.strip())
    if not q:return False
    actual=PurePosixPath(q.group(1));expected=PurePosixPath(path)
    return actual.is_absolute() and len(actual.parts)>=len(expected.parts) and actual.parts[-len(expected.parts):]==expected.parts

def validate_lineage(g,a,proof,b,only_structure=False):
    native=proof['native_scene'];need(native['sha256']==NATIVE and NATIVE!=a.APPROVED_NATIVE,'wrong distinct current actual native')
    a.prior.file_ref(g.root,native,NATIVE);p=g.read(b['proof']);need(b['proof']['sha256']==BOUNDARY and p['left_shot']=='P04' and p['right_shot']=='P05' and p['version']=='V1' and p['actual_previous_official_scene02_release']['sha256']==a.RELEASE and p['actual_edge_index']['sha256']==EDGE and p['actual_native_readback']['sha256']==READBACK and p['actual_current_frame_lineage']['sha256']==LINEAGE,'exact current inbound prior/native lineage evidence differs')
    readback=g.read(p['actual_native_readback']);edge=g.read(p['actual_edge_index']);need(readback['actual_native_sha256']==NATIVE and readback['actual_in_memory_pre_save_evaluation'] is False and readback['actual_global_shadows'] is True and len(readback['actual_current_source_192_ordered_native_rows'])==192 and not readback['actual_unintended_cross_actor_room_prop_or_support_failures'] and readback['no_old_provider_pixels'] is True and edge['actual_current_native_SHA']==NATIVE and edge['actual_current_clean192']['sha256']==READBACK,'actual current independent native/readback evidence differs')
    li=g.read(p['actual_current_frame_lineage']);need((li['scene_id'],li['version'],li['provider'],li['native_scene_sha256'],li['mixed_prior_pixels'])==('SCENE03','V1','ACTUAL_CURRENT_LOCAL_SCENE03',NATIVE,False) and len(li['actual_render_receipts'])==17,'exact actual current uniform lineage required')
    actual={};seen=set()
    for i,receipt in enumerate(li['actual_render_receipts']):
        need(receipt['sha256'] not in seen,'duplicate actual receipt');seen.add(receipt['sha256']);q=g.read(receipt)
        need((q['status'],q['scene_id'],q['version'],q['provider'],q['native_scene_sha256'])==('ACTUAL_CURRENT_LOCAL_SCENE03_NATIVE_CHUNK','SCENE03','V1','ACTUAL_CURRENT_LOCAL_SCENE03',NATIVE) and q['rows'],'wrong exact current actual chunk origin')
        log=a.prior.file_ref(g.root,q['actual_render_log']).read_text().splitlines();need(any(exact_path_marker(native['path'],s,'Read blend: ') for s in log) and 'Blender quit' in log,'actual current native clean reopen/process log missing')
        ords=[r['ordinal'] for r in q['rows']]
        if i==0:need(receipt['sha256']==SEED_RECEIPT and q['actual_render_log']['sha256']==SEED_LOG and ords==SEEDS and q['raw_current_native_only'] is True,'wrong genuine seven current seed anchor receipt')
        else:
            complete=[re.fullmatch(r'ACTUAL_NATIVE_RENDER_BATCH_COMPLETE V1 (\[.*\]) '+NATIVE,s) for s in log];complete=[x for x in complete if x]
            need(1<=len(ords)<=12 and 'ACTUAL_LOCAL_SCENE03_RENDER_SETTINGS 4.3.2 BLENDER_EEVEE_NEXT 20 360 640 60' in log and len(complete)==1 and json.loads(complete[0].group(1))==ords,'actual full batch settings/exact success log differs')
        need(sum(s.startswith('Saved: ') for s in log)==len(ords),'actual renderer Saved log count differs')
        for row in q['rows']:
            f=row['ordinal'];raw=row['actual_raw_frame'];a.prior.file_ref(g.root,raw)
            need(type(f) is int and f in ORD and f not in actual and row['source_pts']==f*256 and row['native_scene_sha256']==NATIVE and PurePosixPath(raw['path']).name==f'f{f:04d}.png' and any(exact_path_marker(raw['path'],s,'Saved: ') for s in log) and g.image(raw)==row['actual_raw_decoded_rgb_sha256'],'actual current ordinal/PTS/raw/RGB/save path differs')
            if i==0:need(any(s.startswith(f'ACTUAL_R5F_NATIVE_SOURCE_SIZE_ANCHOR_SAVED {f} {raw["sha256"]} ') for s in log),'actual seed raw saved hash missing')
            else:need(any(s.startswith(f'ACTUAL_NATIVE_RENDER_START V1 {f} {NATIVE} ') for s in log) and any(s.startswith(f'ACTUAL_NATIVE_RENDER_END V1 {f} {raw["sha256"]} ') for s in log),'actual proper native/raw render log markers missing')
            actual[f]=(row,receipt['sha256'])
    need(sorted(actual)==ORD and [r['ordinal'] for r in li['rows']]==ORD,'exact current192 actual unique frames required')
    pairs=g.read(proof['scene_pairs']);need(proof['scene_pairs']['sha256']==PAIRS and len(pairs['rows'])==192 and proof['full_scene_render']['sha256']==MASTER,'exact actual current192 media/row proof differs')
    for r,pairrow in zip(li['rows'],pairs['rows']):
        f=r['ordinal'];raw,rec=actual[f];need(r['ordinal']==pairrow['ordinal']==raw['ordinal'] and r['source_pts']==pairrow['source_pts']==raw['source_pts'] and r['native_scene_sha256']==raw['native_scene_sha256']==NATIVE and r['actual_render_receipt_sha256']==rec and r['actual_raw_frame']==raw['actual_raw_frame'] and r['raw_frame_sha256']==raw['actual_raw_frame']['sha256']==r['render_sha256']==pairrow['render']['sha256'] and r['decoded_rgb_sha256']==raw['actual_raw_decoded_rgb_sha256']==g.image(pairrow['render']),'actual full current native raw/log lineage not exact canonical rendered RGB')
    if not only_structure:need(g.scene_rows[('V1','SCENE03')]==pairs['rows'],'actual canonical current whole native rows differ from actual same-provider rendered lineage')
    return len(actual)

def verify_index(a,root,path):
    ix=load(path);need(sha(path)==INDEX and ix['historical_lost_prior_unsigned_sha256']==HISTORICAL_LOST_UNSIGNED and ix['original_immutable_started']['sha256']==STARTED[1] and ix['ledger']['sha256']==UNSIGNED[1] and ix['whole_scene_basis_sha256']==CURRENT_BASIS and ix['inbound_basis_sha256']==INBOUND_BASIS and ix['prior_official_scene02_basis']==a.SCENE02_BASIS and ix['actual_local_lineage']['sha256']==LINEAGE and ix['actual_current_native']['sha256']==NATIVE and ix['actual_native_clean']['sha256']==READBACK and ix['actual_corrected_QA5_restored_edge_candidate']['sha256']==CURRENT_QA5_TECHNICAL,'actual fresh restored current proof index differs; no lost old approval re-created')
    for k in ('original_immutable_started','ledger','actual_current_native','actual_native_clean','actual_local_lineage','actual_corrected_QA5_restored_edge_candidate'):a.prior.file_ref(root,ix[k])
    return ix

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('ledger',type=Path);p.add_argument('--signed-ledger-sha256',required=True);p.add_argument('--canonical-dir',type=Path,required=True);p.add_argument('--prior-companion-dir',type=Path,required=True);p.add_argument('--prior-frozen-release',type=Path,required=True);p.add_argument('--current-proof-index',type=Path,required=True);p.add_argument('--actual-reviews-manifest',type=Path,required=True);p.add_argument('--actual-reviews-manifest-sha256',required=True);z=p.parse_args();root=z.ledger.resolve().parent
    a=load_prior(z.prior_companion_dir);c=a.prior.load_canonical(z.canonical_dir.resolve());need(sha(z.ledger)==z.signed_ledger_sha256 and sha(z.actual_reviews_manifest)==z.actual_reviews_manifest_sha256,'exact separately authorized signed ledger/own review manifest pin differs');l=load(z.ledger)
    jsonschema.Draft202012Validator(load(z.canonical_dir/'scene_ledger.schema.json'),format_checker=jsonschema.FormatChecker()).validate(l)
    started=load(a.prior.file_ref(root,pair(STARTED)));unsigned=load(a.prior.file_ref(root,pair(UNSIGNED)));rref=a.local_ref(root,z.prior_frozen_release);old=a.verify_release(c,root,rref);verify_delta(c,a,old,started,unsigned)
    manifest=load(z.actual_reviews_manifest);need(manifest['signed_ledger_path']==z.ledger.name and manifest['signed_ledger_sha256']==z.signed_ledger_sha256,'actual final signed ledger ref differs');s,b=verify_reviews(a,c,root,l,unsigned,manifest)
    verify_index(a,root,z.current_proof_index)
    class FrozenCurrentGate(c.SceneGate):
        def attempts(self,scene,version,current,pending_allowed=False):
            need((scene['id'],version,pending_allowed)==('SCENE03','V1',False),'only exact already started current V1 scene final')
            for q in scene['v1_attempts']:need(self.read(q['authorization']['scope_evidence'])['official_previous_scene02_frozen_release']==rref,'current exact original signed START prior release differs')
            return super().attempts(scene,version,current,pending_allowed)
    g=FrozenCurrentGate(l,root);g.preflight();prev=l['scenes'][1];current=g.context('V1',2)
    need(current['previous_scene']['basis_sha256']==a.SCENE02_BASIS and current['previous_inbound_boundary']['basis_sha256']==a.INBOUND_BASIS,'exact previous local approved whole/inbound snapshot differs')
    # Only the genuine frozen previous P04 is read, with unchanged canonical shot checks.
    need(g.shot_ids['P04']==old['shots'][3] and g.shot_ids['P04']['v1']['pairs']['sha256']==PRIOR_P04,'prior P04 original approved actual evidence differs')
    priorrows=g.internal_shot(g.shot_ids['P04'],'V1');priorpixels=g.pixels(prev['v1']['full_scene_render']);need(len(priorpixels)==145 and all(g.image(priorrows[f-174]['render'])==priorpixels[f-130] for f in range(270,275)),'actual selected exact prior lossless edge RGB does not match approved P04')
    new_pass=g.scene(s,'V1',current);validate_lineage(g,a,s['v1'],b)
    previous_pass=c.stamp_utc(prev['v1']['review']['utc'],'exact frozen prior whole PASS');g.inbound(prev,s,'V1',previous_pass,new_pass)
    print('ACTUAL CURRENT LOCAL SCENE03 PINNED CANONICAL SOURCE/SCENE/MEDIA/ALL192 NATIVE LINEAGE AND EXACT FROZEN LOCAL SCENE02 P04->P05 INBOUND STRUCTURE PASS; prior remote Scene01 remains exact distinct official lineage.')
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,subprocess.SubprocessError,jsonschema.ValidationError) as e:print('BLOCKED:',e,file=sys.stderr);sys.exit(2)

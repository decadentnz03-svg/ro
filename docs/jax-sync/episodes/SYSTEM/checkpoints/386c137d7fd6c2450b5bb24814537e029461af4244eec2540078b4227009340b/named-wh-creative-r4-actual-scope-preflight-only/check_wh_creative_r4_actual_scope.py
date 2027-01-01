#!/usr/bin/env python3
"""Narrow actual WHOLEHOUSE Scene01 Creative V2 R4 scope/plan preflight only.
Reuse unmodified common Creative V2 plan_contract. No source/cold/whole pass,
no legacy runtime/geometry invention, and no alternative full-release command.
"""
import argparse,datetime,hashlib,importlib,json,sys,subprocess
from fractions import Fraction
from pathlib import Path
BASE_PINS={'check_creative_v2.py':'15d33b100dde62d15f5337246a719c36a7e539515486911081db3e64f6a34c21','check_remote_native.py':'c718957f27e7e482bd5433f6f5a5f6e04ac3d9e40fb9f19b642197893f5290ba','creative_v2_legacy_observed.py':'dccaa8bac773fcd70f9780e9f8af37ff190e8267096ee6ef9a3e876dc2f4a6db'}
PROFILE='f3d1f6de75713ea57330ab8845de3ef69b9762c746e671cfce8732613c5326fa'
SUPPLEMENT='8e404086ada516e59d0fe99ed0892dca092851148aa8e4d486c6194f8844d06d'
NORMALIZATION='9a0456e04bf1297ca999a91c896e18dfe6b75f141654f4073eeddd407e3487c5'
SOURCE='7cd2d6fe623ef1daea25f4d4488a241df3aa46301a0791955e83e1bd196b3653'
V1='de2f2fad82ecc08d1bfe479f34b72e6f9fe6ddffa82f4c42ad2a546f4f328f2a';V1_RELEASE='6006b12b983b96b8fa39e8b7b1e175d1ace480aec8452793012021cf721952de';V1_LEDGER='b704b75c0b2f86db45c1b62382268846778aa6717127385abb7457102052ca26';V1_BASIS='2dadceb733c5df0ec872fd2036c0724c9754ce5abcf28fab64cde5d3d0ad4191';T1='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19'
CURRENT='608b52b5f82250800c89b9d0e22a9aec073f3f96dbb2922e997278c91d629067';CLEAN='9484d0b2fd21a2a628aa05c24efe5ccfc52eec557103b962822cf69b39f6031e';GUARD='c0c5a361542ec8b7cf02e13d85b17a2de19c4071785f4ec4a2a1e20a202514ce';R2_PHYS='428e6761337e9485a9d5cd5097d219a847eff831055329669e84b8ebe500f665'
TARGET={'frames':453,'range':[0,452],'fps':'60/1','time_base':'1/60000'};SCENE='WHOLEHOUSE-SCENE01';EP='WHOLEHOUSE'
ATTEMPTS=[('BUILD1','b1322c81a46a32e91f7e05ed17642c270adb9e28535130b79b8587763d832dfc','5f65cc31d60c4c6673fc6a3f353d1e349cb789015b6c3e6a9b2e61383f04c811','00333607b7edfbdc1eba6fa186d60b92a674f5a9861fdaad0c6468340d45d665','69d4f85b3951598903555f7c5422ae82e9d6efd2109512a6a26ff4481ad2b34e','95a9bdd05aa7b1301d4006c32bf351509e4cbbc955a955dac4830570bab31718','approved_V1_native',V1),('R2','6ce8df31c968d9062571f08a965bf3489772876fd22ce7f92fcbb75de526a96e','5ddafd139b631bfc94bf99b8a47762982ee1e3e0c6eb9bb46b2224978e351d53','77ed769104c08a408427d21d7265ce849290d1ae57cc4fd3d05dda3a42db13ba','bda69512c2e40413d22271470817967dbb8e45c38343ff7e557d968667fe7b66','4c98bcc9d83eea7cff5200ac1554d732c6179a6deafe8f46ba5bbcf3eed47ea1','R1_native','921c930e58a4c41794baf9f9d5bb473a62472e79c0f05777ee6d38c0ebbff5fd'),('R3','580f7666eeab3a1c18d6d830be3d9419a067a5a3b8b99ecb20100769c3e431b6','7a38fa4898034e6de434965a01a75dc5907c46a5f19723e9d1aaf5bec17dca63','4599642e721d84325baf98061595fca27be9bab942cd9f9f09440fd9411ba6a0','efb5f8c8e86128a6f7ca32bd7a5887cb12cfdb7837098260c1fd37b66e1169a9','eca5fd1ce2dd418793fc57aa3979a82d3dbc4b7a78cac1ca50868f1dfb627a27','prior_R2_native','8b7e004e160973c06d2f20617bf4e7dc4c0d7cbc515104977549938b7d83ddec'),('R4','46ec832af38227dd04007ed21a7690115c44a6b9cba8b931b47f9d3972f0ff58','3513e26f1858a47f393ea17d71c68931a2d019e5c5b27fd52377b0d33b393c87','e36f629dbdb44b248007d3465760e44f98a33775067b388fe4cb91feab64de89','69bc6e5c24a562a05f20c78d05f2b79d0d63ab74cb177911ed85b524c5d88929','54de21eab7d5186cd50983ca734565f0c226247755a3ad1a072b36ddf4fa5ceb','prior_R3_native','23a6e14f62e2e643b1f45a7d23f17a188845422869e35773fe2ada575b4ee00d')]
ORIG_GRAPH='43cb5c37062cc11ea2d2c0b6b576b58b4b0010b5a0e83334533ebb0e67896c56';ORIG_PLAN='09a51b138a42a04da9ca92bf52e39a1cf7618eea37f6383de4655be70edebceb'

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_text())
def load_base(d):
    d=d.resolve()
    for name,h in BASE_PINS.items():need(sha(d/name)==h,'original common Creative checker/dependency changed')
    sys.path.insert(0,str(d));m=importlib.import_module('check_creative_v2');need(Path(m.__file__).resolve()==d/'check_creative_v2.py','common checker import not exact');return m

def ref(m,root,r,h=None):
    if h is not None:need(r['sha256']==h,'actual exact approved reference hash differs')
    return m.file_ref(root,r)
def recursively_rehash(m,root,x):
    if isinstance(x,dict):
        if set(x)>={'path','sha256'}:ref(m,root,x)
        else:
            for y in x.values():recursively_rehash(m,root,y)
    elif isinstance(x,list):
        for y in x:recursively_rehash(m,root,y)

def verify_profile(m,root,p,s,n):
    need((p['episode'],p['scene'],p['version'],p['actual_original_source_sha256'])==(EP,SCENE,'CREATIVE_V2',SOURCE) and p['actual_profile_only_no_formal_technical_or_whole_scene_PASS'] is True and all(p[k] is None for k in ('actual_current_pending_full_media','actual_independent_whole_source_aware_review','actual_genuine_context_free_cold_review','actual_independent_final_whole_scene_approval')),'not exact actual pending profile')
    ref(m,root,s['actual_prior_private_profile_ref'],PROFILE);ref(m,root,n['actual_prior_TYPED_source_authority_and_clock_supplement'],SUPPLEMENT)
    need([q['attempt'] for q in p['actual_authorized_attempts_in_original_order']]==[x[0] for x in ATTEMPTS] and [q['attempt'] for q in s['actual_genuine_original_authority_chain']]==[x[0] for x in ATTEMPTS],'actual authorized revision order differs')
    last=None;people=None;prev=None;starts=[]
    for q,t,pin in zip(p['actual_authorized_attempts_in_original_order'],s['actual_genuine_original_authority_chain'],ATTEMPTS):
        label,sc,st,qa,rr,basis,nk,nh=pin
        scope=load(ref(m,root,q['actual_scope'],sc));start=load(ref(m,root,q['actual_START'],st));a=load(ref(m,root,q['genuine_independent_qa5'],qa));b=load(ref(m,root,q['genuine_independent_root'],rr));ref(m,root,start[nk],nh)
        need(start['actual_scope']==q['actual_scope']==t['actual_scope'] and start['genuine_independent_qa5']==q['genuine_independent_qa5']==t['actual_QA5']['receipt'] and start['genuine_independent_root']==q['genuine_independent_root']==t['actual_root']['receipt'] and start['authorization_basis_sha256']==q['actual_authorization_basis_sha256']==t['actual_authorization_basis_sha256']==basis and q['actual_START']==t['actual_START'] and t['actual_authority_scope_only_not_final_scene_approval'] is True,'genuine revision scope/start/dual proof differs')
        need((start['episode'],start['scene'],start['version'])==(EP,SCENE,'CREATIVE_V2') and start['status']==q['actual_started_status']==t['actual_started_status'] and start['no_native_mutation_before_this_receipt'] is True and start['approved_V1_release']['sha256']==V1_RELEASE and all(start['target'][k]==v for k,v in TARGET.items()),'actual original revision target/start identity')
        for role,review,w in (('qa5',a,t['actual_QA5']),('root',b,t['actual_root'])):
            decision=review['review']['decision'] if label=='BUILD1' else review['decision'];rscope=review['actual_scope_sha256'] if label=='BUILD1' else review['scope_sha256'];rbasis=review['authorization_basis_sha256'] if label=='BUILD1' else review['scope_basis_sha256']
            need(review['role']==role==w['role'] and review['reviewer']==w['reviewer'] and decision==w['decision']=='PASS' and rscope==sc and rbasis==basis and review['actual_utc']==w['actual_utc'],'actual independent current review role/basis/time')
        auth=(start['producer'],a['reviewer'],b['reviewer']);need(len(set(auth))==3 and (people is None or people==auth),'independent actual roles changed within revision chain');people=auth
        qtime,rtime,stime=map(m.utc,(a['actual_utc'],b['actual_utc'],start['actual_utc']));need((last is None or last<qtime) and qtime<rtime<stime and start['actual_utc']==q['actual_START_utc']==t['actual_START_utc'],'actual revision authorization/start chronology invalid')
        if label=='BUILD1':need(scope['source_sha256']==SOURCE and scope['source_graph']['sha256']==ORIG_GRAPH and scope['proposed_creative_plan']['sha256']==ORIG_PLAN and scope['approved_V1_scene_basis_sha256']==V1_BASIS and b['actual_qa5_receipt_sha256']==qa,'original locked source/approved baseline changed')
        else:
            key={'R2':'prior_genuine_BUILD1_start','R3':'prior_genuine_R2_START','R4':'prior_genuine_R3_START'}[label]
            need(start[key]==q[key]==prev and scope[{'R2':'prior_genuine_BUILD1_start','R3':'genuine_prior_R2_START','R4':'genuine_prior_R3_START'}[label]]==prev,'actual previous exact revision start not linked')
        prev=q['actual_START'];last=stime;starts.append(st)
    # Exact immutable original baseline and current native; review source/clean evidence,
    # do not claim polygon indices or runtime fields that the original records did not emit.
    br=s['actual_original_V1_baseline_and_budget_cast_refs'];need(br['approved_V1_scene_basis_sha256']==V1_BASIS,'prior official V1 whole basis differs')
    v1=load(ref(m,root,br['approved_V1_actual_ledger'],V1_LEDGER));ref(m,root,br['approved_V1_release'],V1_RELEASE);ref(m,root,br['approved_V1_native'],V1);ref(m,root,br['immutable_T1'],T1);pts=load(ref(m,root,v1['source']['pts_manifest']));ref(m,root,v1['source']['video'],SOURCE)
    need(pts['source_sha256']==SOURCE and pts['time_base']=='1/15360' and [(x['ordinal'],x['pts']) for x in pts['frames']]==[(i,i*256) for i in range(2701)],'original full source exact clock changed')
    ref(m,root,p['actual_final_current_native'],CURRENT);clean=load(ref(m,root,p['actual_final_current_native_clean_physical_Misc_geometry_optics'],CLEAN));guard=load(ref(m,root,p['actual_R4_graphics_world_exact_guard'],GUARD));ref(m,root,p['actual_R2_direct_physical_original_current_equivalent'],R2_PHYS)
    need(clean['actual_native_sha256']==guard['actual_R4_native_sha256']==CURRENT and clean['actual_current_R4_clean_world_pose_and_geometry_guard_exact_all453'] is True and clean['actual_current_R4_graphics_scope_guard_sha256']==GUARD and clean['actual_prior_direct_R2_physical_readback_sha256']==R2_PHYS and not clean['actual_physical_issues'],'actual bounded R4 clean/native/source-physical proof differs')
    need(guard['actual_START_sha256']==starts[-1] and guard['actual_scope_sha256']==ATTEMPTS[-1][1] and guard['all453_world_pose_Misc_before']==guard['all453_world_pose_Misc_after'],'actual R4 before/after current world guard changed')
    rows=clean['actual_current_all453_rows'];sr=s['actual_all453_creative_native_clock_current'];need(len(rows)==len(sr)==453 and [(x['ordinal'],x['pts']) for x in rows]==[(i,i*1000) for i in range(453)]==[(x['ordinal'],x['pts']) for x in sr] and s['actual_all453_creative_native_clock_current_sha256']==m.digest(sr),'actual current all453 clock/ordered evidence changed')
    for i,q in enumerate(sr):
        w=rows[i];need(q['source_event_id']==w['source_intent_event_id'] and q['actual_native_donor_source_time_rational']==w['native_donor_source_time_rational'] and q['actual_existing_native_Misc']==w['existing_native_Misc'],'actual current event/donor/Misc evidence row changes')
    need(p['actual_final_current_native']==s['actual_current_native'] and p['actual_final_current_native_clean_physical_Misc_geometry_optics']==s['actual_current_clean_physical_Misc_geometry_optics'] and p['actual_R4_graphics_world_exact_guard']==s['actual_R4_guard'] and s['actual_no_claim_final_or_source_cold_PASS'] is True,'exact current typed profile relation or claims differ')
    need(n['actual_normalization_QA5_acknowledgment'] is None and n['actual_normalization_root_acknowledgment'] is None and n['actual_no_backdated_or_invented_receipts'] is True and n['actual_source_event_count']==8 and n['actual_native_creative_count']==453,'not exact current pending normalization; never mint an approval')
    # Delegate actual same original source/plan semantics structural tests to common existing gate.
    packet={'source':{'video':{'sha256':SOURCE},'scene_range':[0,368]},'scene_id':SCENE,'intent_graph':n['actual_normalized_intent_graph'],'creative_plan':n['actual_normalized_creative_plan'],'episode_plan':n['actual_normalized_episode_budget'],'original_cast_registry':n['actual_normalized_original_cast_registry'],'baseline':{'release':{'sha256':V1_RELEASE}}}
    got=m.plan_contract(packet,root,{'pts':[x['pts'] for x in pts['frames']]},Fraction(60));need(len(got[4])==8 and got[-1]==Fraction(73,10),'exact original creative event count or proposed episode budget differs')
    return {'actual_original_revision_START_shas':starts,'actual_current_native_sha256':CURRENT,'actual_current_frames':453,'actual_normalized_source_events':8,'actual_planned_episode_extra_seconds':'7.3','actual_normalization_independent_review_pending':True,'actual_whole_current_render_review_or_genuine_cold_PASS':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--common',type=Path,required=True);p.add_argument('--profile',type=Path,required=True);p.add_argument('--supplement',type=Path,required=True);p.add_argument('--normalization',type=Path,required=True);a=p.parse_args();m=load_base(a.common)
    need(sha(a.profile)==PROFILE and sha(a.supplement)==SUPPLEMENT and sha(a.normalization)==NORMALIZATION,'exact current existing pending profile files changed');print(json.dumps({'status':'ACTUAL_WH_CURRENT_R4_SCOPE_AND_NORMALIZED_PLAN_STRUCTURE_PREFLIGHT_ONLY_NO_CURRENT_WHOLE_COLD_PASS',**verify_profile(m,a.root,load(a.profile),load(a.supplement),load(a.normalization))},indent=2))
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,TypeError,OSError,ArithmeticError,subprocess.SubprocessError) as e:print('BLOCKED:',e,file=sys.stderr);sys.exit(2)

"""Synthetic fail-closed structural tests. No real ledger/scene/START/render."""
import copy,json,unittest,tempfile
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
import pr_scene4_frozen_predecessor as m

class C:
    def basis(self,o):return o
    def scene_preflight_record(self,l):return m.GLOBAL
    def scene_spec_record(self,l,s):return m.SPEC
    def stamp_utc(self,v,label):return datetime.fromisoformat(v.replace('Z','+00:00'))

def fixtures():
    def sc(n):return {'id':f'SCENE{n:02d}','first':1,'last':2,'shot_ids':['other'],'lead_in':{},'payoff':{},'intent':'same original','intent_sheet':{'path':'old.json','sha256':'0'*64},'v1_attempts':[],'v2_attempts':[],'v1':None,'v2':None}
    old={'episode':m.EPISODE,'source':{'video':{'sha256':m.SOURCE}},'base':{'unchanged':True},'scenes':[sc(i) for i in range(1,6)],'shots':[{'id':f'P{i:02d}','first':i,'last':i,'intent':'old','v1':None,'v2':None} for i in range(1,17)]}
    old['scenes'][3].update({'first':m.FIRST,'last':m.LAST,'shot_ids':m.SHOT_IDS,'lead_in':{'first':423,'last':466},'payoff':{'first':836,'last':879}})
    old['scenes'][2]['v1']={'status':'PASS','basis':m.PRIOR_SCENE_BASIS}
    d=copy.deepcopy(old);d['scenes'][3]['intent_sheet']={'path':'current.json','sha256':m.SHEET}
    for s in d['shots'][7:14]:s['intent']='current exact source'
    u=copy.deepcopy(d);u['scenes'][3]['v1_attempts']=[{'authorization':{'mode':'BUILD','scope_evidence':m.pair(m.SCOPE),'qa5_review':None,'review':None},'attempt_started_utc':None,'voided_utc':None,'void_reason':None,'receipt':None}]
    l=copy.deepcopy(u);a=l['scenes'][3]['v1_attempts'][0]['authorization']
    for role,key,v in (('qa5','qa5_review','2027-01-01T00:01:00Z'),('root','review','2027-01-01T00:02:00Z')):a[key]={'reviewer':role,'role':role,'decision':'PASS','utc':v,'basis_sha256':'a'*64,'notes':'synthetic only'}
    return old,d,u,l

class Test(unittest.TestCase):
    def setUp(self):self.c=C();self.old,self.d,self.u,self.l=fixtures()
    def check(self,l,mode='prerequisites'):return m.verify_draft_or_pending(self.c,l,self.d,self.old,mode)
    def test_exact_draft_and_pending(self):self.assertEqual(self.check(self.d)['id'],'SCENE04');self.assertEqual(self.check(self.l,'start-scene')['id'],'SCENE04')
    def test_old_approved_scene_mutated(self):
        x=copy.deepcopy(self.d);x['scenes'][2]['v1']['status']='FAIL'
        with self.assertRaises(ValueError):self.check(x)
    def test_global_source_mutated(self):
        for k in ('base','source'):
            x=copy.deepcopy(self.d);x[k]={}
            with self.assertRaises((ValueError,KeyError)):self.check(x)
    def test_other_old_shot_mutated(self):
        x=copy.deepcopy(self.d);x['shots'][0]['intent']='not original'
        with self.assertRaises(ValueError):self.check(x)
    def test_wrong_current_partition_or_spec(self):
        for k,v in (('first',m.FIRST+1),('intent_sheet',{'path':'bad.json','sha256':'f'*64})):
            x=copy.deepcopy(self.d);x['scenes'][3][k]=v
            with self.assertRaises(ValueError):self.check(x)
    def test_current_native_or_proof_not_allowed(self):
        x=copy.deepcopy(self.d);x['scenes'][3]['v1']={'status':'PASS'}
        with self.assertRaises(ValueError):self.check(x)
    def test_prereq_cannot_accept_pending(self):
        with self.assertRaises(ValueError):self.check(self.l)
    def test_started_or_wrong_scope_blocked(self):
        for k in ('attempt_started_utc','voided_utc','receipt'):
            x=copy.deepcopy(self.l);x['scenes'][3]['v1_attempts'][0][k]='fake'
            with self.assertRaises(ValueError):self.check(x,'start-scene')
        x=copy.deepcopy(self.l);x['scenes'][3]['v1_attempts'][0]['authorization']['scope_evidence']['sha256']='f'*64
        with self.assertRaises(ValueError):self.check(x,'start-scene')
    def test_two_review_only_merge(self):
        reviews=m.compare_pending_signatures(self.u,self.l);self.assertEqual(set(reviews),{'qa5','root'})
        x=copy.deepcopy(self.l);x['base']['unchanged']=False
        with self.assertRaises(ValueError):m.compare_pending_signatures(self.u,x)
        x=copy.deepcopy(self.l);x['scenes'][3]['v1_attempts'][0]['authorization']['review']['decision']='FAIL'
        with self.assertRaises(ValueError):m.compare_pending_signatures(self.u,x)
    def test_own_scope_review_wrong_binding_rejected(self):
        a=self.l['scenes'][3]['v1_attempts'][0]['authorization'];rv=a['qa5_review'];auth='a'*64;un='b'*64;log='c'*64
        own={'reviewer':'qa5','role':'qa5','decision':'PASS','actual_utc':rv['utc'],'review':rv,'actual_unsigned_authorization_ledger_sha256':un,'actual_scope_sha256':m.SCOPE[1],'actual_scope_authorization_basis_sha256':auth,'actual_current_scene_spec_basis_sha256':m.SPEC,'actual_prerequisite_stdout_sha256':log,'actual_previous_official_scene03_frozen_release_sha256':m.RELEASE,'no_start_or_scene_pass':True}
        m.verify_own_review(self.c,own,'qa5',rv,{'qa5':'qa5'},auth,un,log)
        for k,v in (('actual_scope_sha256','f'*64),('actual_previous_official_scene03_frozen_release_sha256','f'*64),('actual_prerequisite_stdout_sha256','f'*64),('no_start_or_scene_pass',False)):
            x=copy.deepcopy(own);x[k]=v
            with self.assertRaises(ValueError):m.verify_own_review(self.c,x,'qa5',rv,{'qa5':'qa5'},auth,un,log)
    def test_source_only_receipt_actual_output_identity(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'prior.log';cur={'preflight':{},'previous_scene':{},'previous_inbound_boundary':{}};ref={'path':'prior.json','sha256':m.RELEASE};p.write_text(json.dumps(m.source_result(cur,ref)));a=SimpleNamespace(prior=SimpleNamespace(file_ref=lambda r,v:p))
            rec={'status':m.PREREQ_STATUS,'actual_exit_code':0,'actual_checker_sha256':m.sha(Path(m.__file__)),'actual_current_source_only_ledger_sha256':m.DRAFT[1],'actual_current_scene_spec_basis_sha256':m.SPEC,'actual_scope_sha256':m.SCOPE[1],'actual_previous_official_scene03_frozen_release_sha256':m.RELEASE,'actual_source_only_prerequisite_not_START_or_scene_PASS':True,'actual_log':{'path':'prior.log','sha256':m.sha(p)}}
            self.assertEqual(m.verify_prereq_execution(a,Path(d),rec,cur,ref),m.sha(p))
            x=copy.deepcopy(rec);x['actual_exit_code']=2
            with self.assertRaises(ValueError):m.verify_prereq_execution(a,Path(d),x,cur,ref)
            p.write_text('{}')
            with self.assertRaises(ValueError):m.verify_prereq_execution(a,Path(d),rec,cur,ref)

if __name__=='__main__':unittest.main()

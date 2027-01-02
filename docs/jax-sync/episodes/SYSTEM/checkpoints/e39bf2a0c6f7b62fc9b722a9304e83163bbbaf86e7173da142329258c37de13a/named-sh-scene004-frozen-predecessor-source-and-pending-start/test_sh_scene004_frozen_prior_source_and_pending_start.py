"""Synthetic fail-closed tests only; no actual source/native/gate or START."""
import copy,json,tempfile,unittest
from pathlib import Path
import check_sh_scene004_frozen_prior_source_and_pending_start as m

class C:
    def basis(self,x):return 'f'*64

def pending():
    d={'scenes':[{} for _ in range(3)]+[{'v1_attempts':[]}]}
    u=copy.deepcopy(d)
    h={'mode':'BUILD','prior_receipt_sha256':None,'retained_from':None,'scene_spec_basis_sha256':m.SPEC,'scope_evidence':{'path':'current_scope.json','sha256':'a'*64},'qa5_review':None,'review':None}
    u['scenes'][3]['v1_attempts']=[{'authorization':h,'attempt_started_utc':None,'voided_utc':None,'void_reason':None,'receipt':None}]
    signed=copy.deepcopy(u);a=signed['scenes'][3]['v1_attempts'][0]['authorization']
    q={'reviewer':'independent QA','role':'qa5','decision':'PASS','basis_sha256':'f'*64}
    r={'reviewer':'independent root','role':'root','decision':'PASS','basis_sha256':'f'*64}
    a['qa5_review']=q;a['review']=r
    return d,u,signed,q,r

class Tests(unittest.TestCase):
    def setUp(self):self.d,self.u,self.s,self.q,self.r=pending()
    def valid(self,s=None,u=None,q=None,r=None):
        return m.verify_pending_delta(C(),self.d,u or self.u,s or self.s,q or self.q,r or self.r)
    def test_exact_pending(self):
        self.assertEqual(self.valid()['mode'],'BUILD')
    def test_no_forged_actual_start(self):
        for key in ('attempt_started_utc','voided_utc','void_reason','receipt'):
            s=copy.deepcopy(self.s);s['scenes'][3]['v1_attempts'][0][key]='not pending'
            with self.assertRaises(ValueError):self.valid(s)
    def test_wrong_mode_or_prior_retention(self):
        for key,v in (('mode','RERENDER'),('prior_receipt_sha256','0'*64),('retained_from',{}),('scene_spec_basis_sha256','b'*64)):
            s=copy.deepcopy(self.s);s['scenes'][3]['v1_attempts'][0]['authorization'][key]=v
            with self.assertRaises(ValueError):self.valid(s)
    def test_independent_role_decision_and_basis(self):
        for key,v in (('role','root'),('reviewer','independent root'),('decision','FAIL'),('basis_sha256','0'*64)):
            s=copy.deepcopy(self.s);q=s['scenes'][3]['v1_attempts'][0]['authorization']['qa5_review'];q[key]=v
            with self.assertRaises(ValueError):self.valid(s,q=q)
    def test_signed_only_two_fields(self):
        s=copy.deepcopy(self.s);s['scenes'][0]['old_scene']='changed'
        with self.assertRaises(ValueError):self.valid(s)
    def test_unsigned_cannot_alter_source(self):
        u=copy.deepcopy(self.u);s=copy.deepcopy(self.s)
        u['scenes'][1]['old_scene']='changed';s['scenes'][1]['old_scene']='changed'
        with self.assertRaises(ValueError):self.valid(s,u)
    def test_scope_reference_in_signature(self):
        s=copy.deepcopy(self.s);s['scenes'][3]['v1_attempts'][0]['authorization']['scope_evidence']['sha256']='0'*64
        with self.assertRaises(ValueError):self.valid(s)
    def test_exact_real_prereq_output_identity_only(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);f=root/'prior.log';cur={'preflight':{},'previous_scene':{},'previous_inbound_boundary':{}}
            f.write_text(json.dumps(m.source_result(cur)))
            r={'status':m.PREREQ_STATUS,'actual_exit_code':0,'actual_checked_ledger_sha256':m.DRAFT[1],'actual_companion_sha256':m.sha(Path(m.__file__)),'actual_result_is_source_prerequisite_only':True,'actual_BUILD_START_or_native_or_scene_PASS':False,'actual_log':{'path':'prior.log','sha256':m.sha(f)}}
            m.verify_source_execution(root,r,cur)
            r['actual_exit_code']=2
            with self.assertRaises(ValueError):m.verify_source_execution(root,r,cur)
            r['actual_exit_code']=0;f.write_text('{}');r['actual_log']['sha256']=m.sha(f)
            with self.assertRaises(ValueError):m.verify_source_execution(root,r,cur)
    def test_wrong_file_digest_or_escape(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);p=root/'a';p.write_bytes(b'test')
            self.assertEqual(m.file_ref(root,{'path':'a','sha256':m.sha(p)}),p)
            for ref in ({'path':'a','sha256':'0'*64},{'path':'../outside','sha256':'0'*64}):
                with self.assertRaises(ValueError):m.file_ref(root,ref)
    def test_current_native_and_global_unchanged_guard(self):
        # Premature proof or global changes are rejected before any filesystem/actual source verification.
        def sc(i): return {'v1':None,'v2':None,'v1_attempts':[],'v2_attempts':[],'id':'old','first':0,'last':1,'shot_ids':[],'lead_in':None,'payoff':None,'intent_sheet':None}
        o={'episode':m.EP,'source':{'video':{'sha256':m.SOURCE}},'base':{'same':True},'scenes':[sc(i) for i in range(5)],'shots':[{} for i in range(27)]}
        l=copy.deepcopy(o);l['base']['same']=False
        with self.assertRaises(ValueError):m.verify_current(C(),Path('/nonexistent'),l,o)
        l=copy.deepcopy(o);l['scenes'][2]['v1']={'status':'PASS'}
        with self.assertRaises(ValueError):m.verify_current(C(),Path('/nonexistent'),l,o)
if __name__=='__main__':unittest.main()

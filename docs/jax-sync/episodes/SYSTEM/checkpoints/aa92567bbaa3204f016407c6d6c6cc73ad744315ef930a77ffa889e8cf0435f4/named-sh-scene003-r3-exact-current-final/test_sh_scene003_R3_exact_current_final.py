"""Synthetic structural negatives only. No real scene/START/render or genuine reviewer."""
import copy,unittest
from types import SimpleNamespace
from datetime import datetime
from unittest.mock import patch
import check_sh_scene003_R3_exact_current_final as m
source=SimpleNamespace(SC='SUPERHERO-SCENE003',WHOLE='c9922521f845310a0b2146ba3635416003aab6e9970b0fe67cd91ad93fa9f438')
class C:
    def basis(self,x):return x
    def scene_record(self,l,s,v):return m.WHOLE
    def boundary_record(self,l,b):return m.INBOUND
    def stamp_utc(self,s,label):return datetime.fromisoformat(s.replace('Z','+00:00'))

def fixture():
    def sc(i):return {'id':f'SUPERHERO-SCENE{i:03d}','v1':{'status':'PASS','qa5_review':None,'review':None}}
    w={'authority':{'qa5':'qa5','root':'root'},'scenes':[sc(i) for i in (1,2,3,4)],'scene_boundaries':[{'left_scene':'old','right_scene':'prior','qa5_review':{'old':True},'review':{'old':True}}],'other':'unchanged'}
    u=copy.deepcopy(w)
    def review(role,basis,t):return {'reviewer':role,'role':role,'decision':'PASS','utc':'2027-01-01T00:0'+str(t)+':00Z','basis_sha256':basis,'notes':'synthetic only'}
    u['scenes'][2]['v1']['qa5_review']=review('qa5',m.WHOLE,1);u['scenes'][2]['v1']['review']=review('root',m.WHOLE,2)
    b={'left_scene':'SUPERHERO-SCENE002','right_scene':source.SC,'left_shot':m.CURRENT_EDGE[0],'right_shot':m.CURRENT_EDGE[1],'version':'V1','proof':{'path':'cut.json','sha256':m.INBOUND_PROOF},'left_scene_basis_sha256':source.WHOLE,'right_scene_basis_sha256':m.WHOLE,'before':list(range(246,250)),'after':list(range(250,254)),'qa5_review':None,'review':None};u['scene_boundaries'].append(b)
    l=copy.deepcopy(u);l['scene_boundaries'][-1]['qa5_review']=review('qa5',m.INBOUND,3);l['scene_boundaries'][-1]['review']=review('root',m.INBOUND,4)
    return w,u,l

class Test(unittest.TestCase):
    def setUp(self):self.c=C();self.w,self.u,self.l=fixture()
    def check(self,w=None,u=None,l=None):return m.compare_final(source,self.c,w or self.w,u or self.u,l or self.l)
    def test_exact_whole_and_one_boundary(self):
        s,b=self.check();self.assertEqual(s['id'],source.SC);self.assertEqual(b['before'],list(range(246,250)))
    def test_older_record_change_rejected(self):
        u=copy.deepcopy(self.u);l=copy.deepcopy(self.l);u['scenes'][1]['v1']['status']='FAIL';l['scenes'][1]['v1']['status']='FAIL'
        with self.assertRaises(ValueError):self.check(u=u,l=l)
    def test_prior_boundary_change_rejected(self):
        u=copy.deepcopy(self.u);l=copy.deepcopy(self.l);u['scene_boundaries'][0]['review']={};l['scene_boundaries'][0]['review']={}
        with self.assertRaises(ValueError):self.check(u=u,l=l)
    def test_extra_boundary_rejected(self):
        u=copy.deepcopy(self.u);u['scene_boundaries'].append(copy.deepcopy(u['scene_boundaries'][-1]))
        with self.assertRaises(ValueError):self.check(u=u)
    def test_wrong_actual_cut_ordinals_rejected(self):
        u=copy.deepcopy(self.u);u['scene_boundaries'][-1]['before']=[245,246,247,248]
        with self.assertRaises(ValueError):self.check(u=u)
    def test_wrong_prior_basis_rejected(self):
        u=copy.deepcopy(self.u);u['scene_boundaries'][-1]['left_scene_basis_sha256']='f'*64
        with self.assertRaises(ValueError):self.check(u=u)
    def test_wrong_current_cut_proof_rejected(self):
        u=copy.deepcopy(self.u);u['scene_boundaries'][-1]['proof']['sha256']='f'*64
        with self.assertRaises(ValueError):self.check(u=u)
    def test_final_changes_whole_review_rejected(self):
        l=copy.deepcopy(self.l);l['scenes'][2]['v1']['review']['notes']='different review'
        with self.assertRaises(ValueError):self.check(l=l)
    def test_final_changes_unrelated_rejected(self):
        l=copy.deepcopy(self.l);l['other']='changed'
        with self.assertRaises(ValueError):self.check(l=l)
    def test_inbound_unsigned_cannot_claim_reviewed(self):
        u=copy.deepcopy(self.u);u['scene_boundaries'][-1]['qa5_review']={'not':'genuine'}
        with self.assertRaises(ValueError):self.check(u=u)
    def test_four_manifest_wrong_final_basis_blocked(self):
        manifest={'actual_signed_ledger':m.pair(m.FINAL_SIGNED),'actual_unsigned_whole_ledger':m.pair(m.WHOLE_UNSIGNED),'actual_inbound_unsigned_ledger':m.pair(m.INBOUND_UNSIGNED),'actual_current_whole_basis_sha256':m.WHOLE,'actual_current_inbound_basis_sha256':'0'*64}
        with self.assertRaises(ValueError):m.verify_four_reviews(self.c,None,None,manifest,self.w,self.u,self.l,None,m.pair(m.FINAL_SIGNED))
if __name__=='__main__':unittest.main()

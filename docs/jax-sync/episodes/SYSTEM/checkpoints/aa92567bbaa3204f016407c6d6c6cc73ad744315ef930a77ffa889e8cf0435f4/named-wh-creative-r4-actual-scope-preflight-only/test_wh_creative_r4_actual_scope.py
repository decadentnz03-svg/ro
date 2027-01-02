#!/usr/bin/env python3
"""Read-only exact WH actual authority/plan contract regressions; no media/Blender."""
import copy,sys,unittest
from pathlib import Path
from check_wh_creative_r4_actual_scope import load_base,load,verify_profile
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root,common,profile,supplement,normalize=map(Path,sys.argv[1:6]);cls.m=load_base(common);cls.values=(load(profile),load(supplement),load(normalize))
    def test_actual_prior_chain_and_plan(self):self.assertEqual(verify_profile(self.m,self.root,*self.values)['actual_current_frames'],453)
    def reject(self,mutate):
        q=copy.deepcopy(self.values);mutate(q)
        with self.assertRaises((ValueError,KeyError,TypeError)):verify_profile(self.m,self.root,*q)
    def test_wrong_source(self):self.reject(lambda q:q[0].update({'actual_original_source_sha256':'0'*64}))
    def test_old_approval_reused(self):self.reject(lambda q:q[0]['actual_authorized_attempts_in_original_order'][3].update({'actual_START':q[0]['actual_authorized_attempts_in_original_order'][2]['actual_START']}))
    def test_revision_reordered(self):self.reject(lambda q:q[1]['actual_genuine_original_authority_chain'].reverse())
    def test_changed_original_review(self):self.reject(lambda q:q[1]['actual_genuine_original_authority_chain'][2]['actual_QA5'].update({'decision':'FAIL'}))
    def test_wrong_current_native(self):self.reject(lambda q:q[0]['actual_final_current_native'].update({'sha256':'0'*64}))
    def test_missing_actual_world_row(self):self.reject(lambda q:q[1]['actual_all453_creative_native_clock_current'].pop())
    def test_fake_cold_pass(self):self.reject(lambda q:q[0].update({'actual_genuine_context_free_cold_review':{'decision':'PASS'}}))
    def test_unreviewed_normalization_cannot_stamp(self):self.reject(lambda q:q[2].update({'actual_normalization_QA5_acknowledgment':'PASS'}))
if __name__=='__main__':unittest.main(argv=[sys.argv[0]])

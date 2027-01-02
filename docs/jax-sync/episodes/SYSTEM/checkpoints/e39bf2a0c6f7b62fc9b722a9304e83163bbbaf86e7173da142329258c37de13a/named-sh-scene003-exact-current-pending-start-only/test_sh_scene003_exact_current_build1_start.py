#!/usr/bin/env python3
"""Read-only tests: verify genuine pending authorization metadata and fail closed on edits."""
import copy,sys,unittest
from pathlib import Path
from check_sh_scene003_exact_current_build1_start import inputs,load_source,verify_pending,SIGNED
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root,canonical,prior,sourcepath=map(Path,sys.argv[1:5]);cls.source=load_source(sourcepath);cls.a,cls.c=cls.source.load_prior(prior,canonical);cls.values=inputs(cls.source,cls.a,cls.c,cls.root,cls.root/SIGNED[0])
    def check(self,*values):return verify_pending(self.source,self.a,self.c,self.root,*values)
    def reject(self,fn):
        x=copy.deepcopy(self.values);fn(x)
        with self.assertRaises((ValueError,KeyError,TypeError)):self.check(*x)
    def test_actual_signed_only(self):self.assertEqual(self.check(*self.values),self.values[2])
    def test_wrong_prior(self):self.reject(lambda x:x[0]['scenes'][1].update({'intent':'different'}))
    def test_native_already_started(self):self.reject(lambda x:x[0]['scenes'][2]['v1_attempts'][0].update({'attempt_started_utc':'2027-01-01T01:00:00Z'}))
    def test_other_attempt(self):self.reject(lambda x:x[0]['scenes'][2]['v1_attempts'].append(copy.deepcopy(x[0]['scenes'][2]['v1_attempts'][0])))
    def test_unsigned_nonreview(self):self.reject(lambda x:x[0]['scenes'][2]['v1_attempts'][0]['authorization'].update({'mode':'RERENDER'}))
    def test_wrong_qa(self):self.reject(lambda x:x[3].update({'decision':'FAIL'}))
    def test_wrong_log(self):self.reject(lambda x:x[7].update({'actual_current_source_only_draft_sha256':'0'*64}))
    def test_failed_prereq(self):self.reject(lambda x:x[6].update({'actual_exit_code':2}))
    def test_changed_scope(self):self.reject(lambda x:x[5].update({'scene_last':394}))
if __name__=='__main__':unittest.main(argv=[sys.argv[0]])

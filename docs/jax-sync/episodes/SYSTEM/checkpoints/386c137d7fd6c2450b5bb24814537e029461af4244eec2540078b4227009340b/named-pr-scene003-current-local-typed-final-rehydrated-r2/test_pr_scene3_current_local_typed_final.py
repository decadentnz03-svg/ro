#!/usr/bin/env python3
"""Synthetic fail-closed static contract tests; no real final gate or fake actual signatures."""
import copy,unittest
from pr_scene3_current_local_typed_final import exact_path_marker,merge_signature_only

def fixture():
    row={'qa5_review':None,'review':None,'other':'fixed'}
    u={'scenes':[{'v1':None},{'v1':{'approved':True}},{'v1':copy.deepcopy(row)}],'scene_boundaries':[{'earlier':'frozen'},copy.deepcopy(row)],'source':'unchanged'}
    s=copy.deepcopy(u)
    for d in (s['scenes'][2]['v1'],s['scene_boundaries'][-1]):d.update(qa5_review={'decision':'PASS','synthetic_test_only':True},review={'decision':'PASS','synthetic_test_only':True})
    return u,s
class Tests(unittest.TestCase):
    def test_exact_relative_saved_path(self):self.assertTrue(exact_path_marker('production/SCENE03/raw/f0275.png',"Saved: '/example/private/project/production/SCENE03/raw/f0275.png'",'Saved: '))
    def test_same_basename_wrong_path(self):self.assertFalse(exact_path_marker('production/SCENE03/raw/f0275.png',"Saved: '/example/private/project/production/SCENE02/raw/f0275.png'",'Saved: '))
    def test_not_saved_line(self):self.assertFalse(exact_path_marker('production/SCENE03/raw/f0275.png',"Other: '/a/production/SCENE03/raw/f0275.png'",'Saved: '))
    def test_relative_saved_line_rejected(self):self.assertFalse(exact_path_marker('production/SCENE03/raw/f0275.png',"Saved: 'production/SCENE03/raw/f0275.png'",'Saved: '))
    def test_only_four_synthetic_reviewer_fields(self):u,s=fixture();self.assertEqual(len(merge_signature_only(u,s)),4)
    def test_old_scene_changed_rejected(self):u,s=fixture();s['scenes'][1]['v1']['approved']=False;self.assertRaises(ValueError,merge_signature_only,u,s)
    def test_current_native_or_source_changed_rejected(self):u,s=fixture();s['scenes'][2]['v1']['other']='changed';self.assertRaises(ValueError,merge_signature_only,u,s)
    def test_missing_formal_review_rejected(self):u,s=fixture();s['scene_boundaries'][-1]['review']=None;self.assertRaises(ValueError,merge_signature_only,u,s)
    def test_negative_review_rejected(self):u,s=fixture();s['scene_boundaries'][-1]['review']['decision']='FAIL';self.assertRaises(ValueError,merge_signature_only,u,s)
if __name__=='__main__':unittest.main()

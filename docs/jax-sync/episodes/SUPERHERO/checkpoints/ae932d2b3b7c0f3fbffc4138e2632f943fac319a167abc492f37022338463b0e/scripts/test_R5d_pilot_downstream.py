"""Synthetic structural tests; no current native render, actual GH job or real signature."""
import copy,json,tempfile,unittest
from pathlib import Path
from check_remote_native import Blocked,digest,sha
from scene_matrix_recipe import (R5D_PROFILE,R5D_SOURCE,R5D_ACTORS,R5D_OFFICIAL,R5D_ANCHOR_SHA,
    validate_r5d_scope,r5d_approved_input,r5d_downloaded_native,r5d_merged_world_check,r5d_auth_check,r5d_numeric_from_world)

class R5dChecks(unittest.TestCase):
    def setUp(self):
        self.approved_file=Path(__file__).resolve().parent.parent/'matrix-approved-cloud-numeric-anchors.json'
        self.approved={a['ordinal']:a for a in json.loads(self.approved_file.read_text())['anchors']}
        self.world={i:(digest({'synthetic_rgb_only_fixture':i}),digest({'synthetic_world_only_fixture':i})) for i in range(102)}
        aggregate=digest([{'ordinal':n,'source_pts':n*512,'world_sha256':self.world[n][1]} for n in range(102)])
        self.s={'pilot_profile':R5D_PROFILE,'source_sha256':R5D_SOURCE,'first':0,'last':101,'source_first_pts':0,
                'source_time_base':'1/15360','fps':'30','width':540,'height':960,'actor_ids':R5D_ACTORS,'shard_labels':['LEFT','RIGHT'],
                'actual_full_normalized_current_world_sha256':aggregate,'approved_cloud_numeric_subset_sha256':R5D_ANCHOR_SHA,**R5D_OFFICIAL}
        self.p={'scope':self.s,'source_pts_step':512,'shards':[{},{}],'halo':3,'common_anchors':[77,90,93]}
        # Synthetic normalized representation assembled directly from ordinary
        # approved numeric fixture to exercise downloaded subsection verification.
        # It is NOT actual hosted native evidence or a valid full world record.
        def normalized(e):
            actor={}
            for role,v in e['actor_samples'].items():
                actor[role]={'root_world_matrix':v['root_world_matrix'],'misc_id':int(v['misc'].split(' Misc ')[1]),
                  'native_rig_verified':v['rig_equivalent'],'left_hand':{'distal_endpoint_world_xyz':v['left_distal']},
                  'right_hand':{'distal_endpoint_world_xyz':v['right_distal']},
                  'left_foot':{'evaluated_sole_xyz':v['left_sole']},'right_foot':{'evaluated_sole_xyz':v['right_sole']}}
            cash={'source_mesh_vertices':e['cash_mesh_vertices']}
            if 'cash_actual_triangular_underside_support' in e:cash['actual_triangular_underside_support']=e['cash_actual_triangular_underside_support']
            w={'camera':{'world_matrix':e['camera_world_matrix'],'lens_mm':e['camera_lens_mm']},'actors':actor,
               'props':{'cash':{'world_matrix':e['cash_world_matrix'],'visible':e['cash_visible']}},'lighting':{'global_shadows':e['global_shadows']},
               'physical_state':{'actual_contact_witness':{'piano':{'root_world_xyz':e['piano_root_world_xyz'],'physical_clearance_hero_y':e['piano_physical_clearance_hero_y']},'actual_existing_cash':cash}}}
            return {'ordinal':e['ordinal'],'source_pts':e['source_pts'],'evaluated_world':w}
        rows=[normalized(e) for e in self.approved.values()]
        self.n={'actual_full_native_clean_reopen_world_count':102,'actual_full_native_clean_reopen_world_digest':aggregate,
                'actual_all16_original_rig_fingerprint_equal':True,'actual_approved_cloud_numeric_anchor_sha256':sha(self.approved_file),
                'rows':rows,'actual_approved_current_source_numeric_anchor_checks':[
                    {'ordinal':f,'expected_approved_numeric_subset_sha256':R5D_ANCHOR_SHA[str(f)],
                     'actual_numeric_subset_sha256':digest(r5d_numeric_from_world(row,self.approved[f])),
                     'approved_source_numeric_comparison_within_tolerance':True} for f,row in zip(self.approved,rows)]}
        self.auth={'pilot_profile':R5D_PROFILE,'approved_cloud_numeric_subset_sha256':R5D_ANCHOR_SHA,
                   'matrix_shards':2,'halo':3,'common_anchors':[77,90,93],**R5D_OFFICIAL}
    def test_exact_pinned_profile(self):validate_r5d_scope(self.s)
    def test_missing_profile_rejected(self):
        s=dict(self.s);del s['pilot_profile']
        with self.assertRaises(Blocked):validate_r5d_scope(s)
    def test_wrong_official_release_or_basis_rejected(self):
        for k in ('official_cloud_release_receipt_sha256','approved_cloud_scene_basis_sha256','official_cloud_current_native_sha256'):
            with self.subTest(k=k):
                s=dict(self.s);s[k]='a'*64
                with self.assertRaisesRegex(Blocked,'official cloud release'):validate_r5d_scope(s)
    def test_exact_approved_public_numeric_file(self):
        got=r5d_approved_input({'approved_cloud_numeric_anchors':{'path':self.approved_file.name,'sha256':sha(self.approved_file)}},self.approved_file.parent,self.s)
        self.assertEqual(got,self.approved)
    def test_changed_expected_file_even_if_hashed_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'changed.json';p.write_text(self.approved_file.read_text()+' ')
            with self.assertRaisesRegex(Blocked,'approved numeric anchor file differs'):
                r5d_approved_input({'approved_cloud_numeric_anchors':{'path':p.name,'sha256':sha(p)}},p.parent,self.s)
    def test_downloaded_anchors_exact(self):r5d_downloaded_native(self.n,self.s,self.approved)
    def test_downloaded_missing_or_wrong_full_count_digest_rejected(self):
        for k,b in [('actual_full_native_clean_reopen_world_count',101),('actual_full_native_clean_reopen_world_digest','a'*64)]:
            n=copy.deepcopy(self.n);n[k]=b
            with self.assertRaisesRegex(Blocked,'downloaded native full'):r5d_downloaded_native(n,self.s,self.approved)
    def test_downloaded_false_expected_numeric_hash_rejected(self):
        n=copy.deepcopy(self.n);n['actual_approved_current_source_numeric_anchor_checks'][1]['expected_approved_numeric_subset_sha256']='a'*64
        with self.assertRaisesRegex(Blocked,'expected approved source anchor hash'):r5d_downloaded_native(n,self.s,self.approved)
    def test_forged_numeric_pass_even_with_correct_self_hash_rejected(self):
        n=copy.deepcopy(self.n);row=n['rows'][0];row['evaluated_world']['actors']['Hero']['left_hand']['distal_endpoint_world_xyz'][0]+=.05
        n['actual_approved_current_source_numeric_anchor_checks'][0]['actual_numeric_subset_sha256']=digest(r5d_numeric_from_world(row,self.approved[77]))
        with self.assertRaisesRegex(Blocked,'actual source numeric anchor'):r5d_downloaded_native(n,self.s,self.approved)
    def test_actual_digest_claim_must_equal_recomputed_normalized_subset(self):
        n=copy.deepcopy(self.n);n['actual_approved_current_source_numeric_anchor_checks'][2]['actual_numeric_subset_sha256']='a'*64
        with self.assertRaisesRegex(Blocked,'actual source numeric anchor'):r5d_downloaded_native(n,self.s,self.approved)
    def test_merged_world_exact(self):self.assertEqual(r5d_merged_world_check(self.p,self.world),self.s['actual_full_normalized_current_world_sha256'])
    def test_nonoverlap_world_change_rejected_before_stitch(self):
        w=dict(self.world);w[20]=(w[20][0],digest({'synthetic_changed_non_overlap':20}))
        with self.assertRaisesRegex(Blocked,'merged actual all102'):r5d_merged_world_check(self.p,w)
    def test_auth_exact_official_receipt_basis_and_plan(self):r5d_auth_check(self.auth,self.s,self.p)
    def test_auth_wrong_basis_or_receipt_rejected(self):
        for k in ('official_cloud_release_receipt_sha256','approved_cloud_scene_basis_sha256'):
            a=dict(self.auth);a[k]='b'*64
            with self.assertRaisesRegex(Blocked,'actual independent root authorization'):r5d_auth_check(a,self.s,self.p)
    def test_auth_changed_cores_or_anchors_rejected(self):
        a=dict(self.auth);a['common_anchors']=[77,90]
        with self.assertRaisesRegex(Blocked,'actual independent root authorization'):r5d_auth_check(a,self.s,self.p)
if __name__=='__main__':unittest.main()

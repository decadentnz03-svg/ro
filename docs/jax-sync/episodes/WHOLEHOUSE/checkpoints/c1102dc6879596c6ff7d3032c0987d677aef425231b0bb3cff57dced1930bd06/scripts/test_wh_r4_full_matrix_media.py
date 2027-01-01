"""Pure/synthetic generated test only. No native render/real runner identity or actual release."""
import hashlib,tempfile,unittest,copy,symtable,json
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import wh_r4_full_matrix_media as m
class MatrixTests(unittest.TestCase):
    def test_outer_digest_callable_not_shadowed_by_local_asset_loop(self):
        src=Path(__file__).with_name("github_runner_WHOLEHOUSE_Creative_R4_full_matrix_shard.py").read_text()
        main=next(x for x in symtable.symtable(src,"outer","exec").get_children() if x.get_name()=="main")
        self.assertTrue(main.lookup("digest").is_global())
        self.assertFalse(main.lookup("digest").is_local())
    def test_every_typed_physical_expected_scope_and_negative(self):
        # Synthetic proof-shaped fixture derived solely from public expected values, NOT actual native measurements.
        folder=Path(__file__).parent.parent/"creative-full453-numeric"
        manifest=json.loads((folder/"manifest.json").read_text());payload=b"".join((folder/r["file"]).read_bytes() for r in manifest["parts"])
        self.assertEqual(hashlib.sha256(payload).hexdigest(),m.EXPECTED)
        ee=json.loads(payload)["actual_current_native_expected_rows_453"]
        examples={}
        for n,e in enumerate(ee):
            q={"ordinal":n,"creative_pts":n*1000}
            if "actual_opening_existing_F7_native_direct_numeric_physical" in e:
                w=e["actual_opening_existing_F7_native_direct_numeric_physical"]
                q["actual_opening"]={"actual_existing_original_native_opening_root_sole_held_prop_and_true_side_clamp_matches_current_source_numeric":True,"actual_checked_native_roles":sorted(w),"actual_complete_verified_numeric_by_role":w,"actual_direct_numeric":{k:{"actual_root":r["actual_native_root_world"],"actual_left_foot":r["left_foot"],"actual_right_foot":r["right_foot"],"actual_distal_left":r["left_actual_native_distal_endpoint_world"],"actual_distal_right":r["right_actual_native_distal_endpoint_world"]} for k,r in w.items()}}
            if "actual_expected_named_feet" in e:
                q["actual_native_feet"]={role:{side:{"actual_named_reference_surface":x["actual_ground_surface"],"actual_direct_lowest_gap_m":x["actual_direct_lowest_true_gap_m"],"actual_world_lowest_vertex_id":x["actual_current_lowest_vertex_id"],"actual_world_patch":x["actual_persistent_patch_world"],"actual_plant_reference_drift_m":x["actual_named_or_patch_anchor_drift_m"] if x["phase"]=="PLANTED" else None,"actual_named_true_gap_m":x["actual_named_true_gap_m"] if x["phase"]=="PLANTED" else None,"actual_phase":x["phase"]} for side,x in feet.items()} for role,feet in e["actual_expected_named_feet"].items()}
                if n==423:q["only_exact_prior_n423_named_residual"]=True
            if "actual_expected_dense_brace" in e:
                q["actual_dense_brace"]={"actual_both_dense_brace":{k:{"actual_named_target":x["actual_named_target"],"actual_dense_gap_m":x["actual_dense_true_mesh_gap_m"],"actual_native_triangle_pairs":x["actual_intended_hand_mesh_triangle_pairs"]} for k,x in e["actual_expected_dense_brace"].items()},"actual_named_hand_only_mesh_pairs":e["actual_expected_named_brace_hand_house_objects"],"actual_no_nonhand_hero_overlap":True}
            if "actual_expected_both_palms" in e:q["actual_foundation_palms"]={k:{"actual_current_foundation_ray_hit":x["actual_native_foundation_ray_hit"],"actual_current_gap_m":x["actual_signed_gap_m"]} for k,x in e["actual_expected_both_palms"].items()}
            if "actual_expected_fixed_indoor_Mom_local_root" in e:q["actual_fixed_room_Mom"]={"actual_same_fixed_room_local_root":e["actual_expected_fixed_indoor_Mom_local_root"],"actual_zero_room_or_nonowner_prop_body_intersection":True}
            if e.get("actual_expected_seated_support"):q["actual_current_seated_support"]={k:{"actual_seat_surface":x[1],"actual_contact_gap_m":x[0]} for k,x in e["actual_expected_seated_support"].items()}
            if "actual_expected_pan" in e:
                x=e["actual_expected_pan"];q["actual_current_pan_contact"]={"actual_native_handle_overlap_triangle_count":x["expected_contact_triangle_pair_count"],"actual_native_dense_handle_gap_m":x["expected_dense_gap_m"],"actual_no_nonowner_pan_body_collision":True,"actual_zero_nonadjacent_owner_arm_body_pairs":True,"actual_stove_support_ray_hit":True,"actual_stove_gap_m":x["expected_stove_gap_m"]}
            m.validate_physical(n,q,e)
            if n in (0,265,380,423):examples[n]=q
        q=copy.deepcopy(examples[265]);q.pop("actual_foundation_palms")
        with self.assertRaises(ValueError):m.validate_physical(265,q,ee[265])
        q=copy.deepcopy(examples[380]);q["actual_current_pan_contact"]["actual_zero_nonadjacent_owner_arm_body_pairs"]=False
        with self.assertRaises(ValueError):m.validate_physical(380,q,ee[380])
        q=copy.deepcopy(examples[0]);q["actual_opening"]["actual_complete_verified_numeric_by_role"].pop("W-JAX")
        with self.assertRaises(ValueError):m.validate_physical(0,q,ee[0])
        q=copy.deepcopy(examples[423]);q.pop("only_exact_prior_n423_named_residual")
        with self.assertRaises(ValueError):m.validate_physical(423,q,ee[423])
    def test_plan(self):
        p={l:m.plan(l) for l in m.CORES}
        self.assertEqual(sorted(sum((v["core"] for v in p.values()),[])),list(range(453)))
        for left,right in (("LEFT","MIDDLE"),("MIDDLE","RIGHT"),("LEFT","RIGHT")):
            self.assertTrue(set(m.COMMON)<=set(p[left]["actual_requested_ordinals"])&set(p[right]["actual_requested_ordinals"]))
        self.assertTrue(set(range(146,156))<=set(p["LEFT"]["actual_requested_ordinals"])&set(p["MIDDLE"]["actual_requested_ordinals"]))
        self.assertTrue(set(range(297,307))<=set(p["MIDDLE"]["actual_requested_ordinals"])&set(p["RIGHT"]["actual_requested_ordinals"]))
        for v in p.values():
            self.assertEqual(sorted(sum(v["batches"],[])),v["actual_requested_ordinals"])
            self.assertTrue(all(len(b)<=12 for b in v["batches"]))
    def test_actual_generated_absolute_core_and_local_witness_clock(self):
        with tempfile.TemporaryDirectory(prefix="WH-MATRIX-SYNTHETIC-ONLY-") as td:
            d=Path(td);raw=d/"generated";raw.mkdir()
            for label,ords,core in [("CORE0",list(range(4)),True),("CORE151",list(range(151,155)),True),("CORE302",list(range(302,306)),True),("WITNESS",[0,20,265,452],False)]:
                for n in ords:
                    f=raw/f"f{n:04}.png"
                    if not f.exists():Image.new("RGB",(360,640),(n%255,71,23)).save(f)
                out=d/(label+".mp4");clock,hashes=m.encode_clip(raw,out,ords,core)
                self.assertEqual(hashes,[hashlib.sha256(m.decoded_rgb(raw/f"f{n:04}.png",360,640)).hexdigest() for n in ords])
                self.assertEqual(clock["actual_pts"],[n*1000 for n in ords] if core else [i*1000 for i in range(4)])
                if core and ords[0]!=0:
                    with self.assertRaises(ValueError):m.media_clock(out,ords,False)
                if not core:
                    with self.assertRaises(ValueError):m.media_clock(out,ords,True)
    def fixtures(self):
        # Explicit synthetic hashes/data to exercise comparison only, not actual receipts.
        d={}
        for label in m.CORES:
            p=m.plan(label);rows=[{"ordinal":n,"actual_decoded_RGB_sha256":m.digest(["synthetic",n]),"actual_normalized_world_sha256":m.digest(["world",n]),"actual_normalized_physical_sha256":m.digest(["phys",n]),"actual_current_active_Misc":{"synthetic":n}} for n in p["actual_requested_ordinals"]]
            d[label]=({"actual_github":{"synthetic":True},"actual_root_hash_only_pin_sha256":"synthetic","actual_runtime_identity":{"synthetic":"same"},"actual_rows":rows},{"actual_normalized_static_semantics":{"synthetic":"same"},"actual_normalized_static_semantics_sha256":"synthetic-static","actual_normalized_world_rows":[{"synthetic":"same"}],"actual_normalized_world_rows_sha256":"synthetic-world"},None)
        return d
    def run_compare(self,fixtures):
        with patch.object(m,"verify",side_effect=lambda path,expected,auth,label,workflow:fixtures[label]):
            return m.compare_actual_shards({k:k for k in m.CORES},None,None,None)
    def test_exact_comparison_fixture(self):
        _,h=self.run_compare(self.fixtures());self.assertEqual(len(h),453)
    def test_different_runtime_blocks(self):
        f=self.fixtures();f["MIDDLE"][0]["actual_runtime_identity"]={"different":True}
        with self.assertRaises(ValueError):self.run_compare(f)
    def test_different_static_blocks(self):
        f=self.fixtures();f["MIDDLE"][1]["actual_normalized_static_semantics"]={"different":True}
        with self.assertRaises(ValueError):self.run_compare(f)
    def test_different_full_world_blocks(self):
        f=self.fixtures();f["MIDDLE"][1]["actual_normalized_world_rows"]=[{"different":True}]
        with self.assertRaises(ValueError):self.run_compare(f)
    def test_different_common_rgb_blocks(self):
        f=self.fixtures();r=next(x for x in f["RIGHT"][0]["actual_rows"] if x["ordinal"]==20);r["actual_decoded_RGB_sha256"]="0"*64
        with self.assertRaises(ValueError):self.run_compare(f)
    def test_different_boundary_world_blocks(self):
        f=self.fixtures();r=next(x for x in f["MIDDLE"][0]["actual_rows"] if x["ordinal"]==146);r["actual_normalized_physical_sha256"]="0"*64
        with self.assertRaises(ValueError):self.run_compare(f)
    def test_missing_core_blocks(self):
        f=self.fixtures();f["MIDDLE"][0]["actual_rows"]=[x for x in f["MIDDLE"][0]["actual_rows"] if x["ordinal"]!=250]
        with self.assertRaises(ValueError):self.run_compare(f)
if __name__=="__main__":unittest.main()

"""Read-only actual scope tests only, not actual canonical prerequisites/BUILD/START."""
import copy,sys,unittest
from pathlib import Path
import check_sh_scene003_frozen_prior_conditioned_prerequisite as v
ROOT=Path(sys.argv.pop(1)).resolve();PRIOR=Path(sys.argv.pop(1))
class ScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a,cls.c=v.load_prior(PRIOR,ROOT/"qa-scene-v2")
        cls.old=v.load(ROOT/v.OLD[0]);cls.inter=v.load(ROOT/v.INTERMEDIATE[0]);cls.new=v.load(ROOT/v.DRAFT[0])
    def test_genuine_prior_and_new_scope(self):
        m,o=v.verify_prior_and_new(self.a,self.c,ROOT,self.new)
        self.assertEqual(m["actual_current_native"]["sha256"],self.a.NATIVE)
    def assert_wrong(self,l):
        with self.assertRaises(ValueError):v.verify_ledger_change(self.a,self.c,self.old,self.inter,l)
    def test_global_partition_changed(self):
        l=copy.deepcopy(self.new);l["scenes"][2]["intent"]+=" changed";self.assert_wrong(l)
    def test_prior_scene_changed(self):
        l=copy.deepcopy(self.new);l["scenes"][1]["v1"]["status"]="FAIL";self.assert_wrong(l)
    def test_old_asset_ref_changed(self):
        l=copy.deepcopy(self.new);l["assets"][6]["download_or_model"]["sha256"]="0"*64;self.assert_wrong(l)
    def test_current_reuse_replaced_historical_old_alias(self):
        l=copy.deepcopy(self.new)
        for sh in l["shots"]:
            if sh["id"]=="SUPERHERO-S019":sh["asset_ids"]=[("SH2-BANK" if k=="SH3-REUSE-BANK" else k) for k in sh["asset_ids"]]
        self.assert_wrong(l)
    def test_current_unapproved_start(self):
        l=copy.deepcopy(self.new);l["scenes"][2]["v1_attempts"]=[{"fake":"not allowed in draft"}];self.assert_wrong(l)
    def test_source_sheet_changed(self):
        l=copy.deepcopy(self.new);l["scenes"][2]["intent_sheet"]["sha256"]="0"*64;self.assert_wrong(l)
    def test_old_inbound_changed(self):
        l=copy.deepcopy(self.new);l["scene_boundaries"][0]["left_scene_basis_sha256"]="0"*64;self.assert_wrong(l)
if __name__=="__main__":unittest.main()

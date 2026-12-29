import sys,pathlib,unittest
ROOT=pathlib.Path(__file__).parents[1];sys.path.insert(0,str(ROOT/'06_qa'/'cinematic'))
from gate import load
from audit_legacy import audit
class ActualLegacy(unittest.TestCase):
 def test_public_actual_ep2_structure_fails(self):
  x=load(ROOT/'tests/fixtures/ep2-actual-legacy.json');r=audit(x);c={q['code'] for q in r.errors}
  self.assertEqual((r.metrics['shots'],r.metrics['frames']),(59,3879))
  self.assertAlmostEqual(r.metrics['median_shot_sec'],2.5833,places=3)
  self.assertGreater(r.metrics['physical_set_time_share']['station'],.45)
  self.assertTrue({'LEGACY_MISSING_ROUTES','LEGACY_REPEATED_SETUP','LEGACY_DOMINANT_SET','LEGACY_NO_FULL_ANIMATIC_RECEIPT'}<=c)
 def test_public_actual_ep3_structure_fails(self):
  x=load(ROOT/'tests/fixtures/ep3-actual-legacy.json');r=audit(x);c={q['code'] for q in r.errors}
  self.assertEqual((r.metrics['shots'],r.metrics['frames'],r.metrics['camera_ids']),(46,3405,46));self.assertEqual(r.metrics['view_presets']['side'],11)
  self.assertAlmostEqual(r.metrics['market_actual_source_time_share'],.529,places=2)
  self.assertTrue({'LEGACY_PRESET_ONLY','LEGACY_MISSING_ROUTES','LEGACY_DOMINANT_SET','LEGACY_CADENCE','LEGACY_NO_FULL_ANIMATIC_RECEIPT'}<=c)
if __name__=='__main__':unittest.main()

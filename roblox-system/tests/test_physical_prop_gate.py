import copy,unittest,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'06_qa'/'cinematic'))
from gate import *
from prop_policy import *
from cinematic_fixture import fixture
def codes(r):return {e['code'] for e in r.errors}
class PhysicalProps(unittest.TestCase):
 def setUp(self):self.m,self.w,self.t=fixture();self.inv=self.m['prop_provenance'];self.obj=next(x for x in self.inv['objects'] if x['class']=='small_prop');self.src=self.inv['sources'][0]
 def plan(self):return check_prop_plan(self.m,Report())
 def test_missing_inventory(self):
  del self.m['prop_provenance'];self.assertIn('PROP_INVENTORY',codes(validate_plan(self.m,self.w)))
 def test_unclassed_layout_object(self):
  self.inv['objects'].pop(0);self.assertIn('PROP_LAYOUT_UNCLASSIFIED',codes(self.plan()))
 def test_source_is_texture_not_model(self):
  self.src['model_file']=self.src['download_file']='texture.png';self.assertIn('PROP_SOURCE_FIELDS',codes(self.plan()))
 def test_source_url_secret_rejected(self):
  self.src['download_url']+='?token=FAKE_TEST_PLACEHOLDER';self.assertIn('PROP_SOURCE_FIELDS',codes(self.plan()))
 def test_source_no_license_or_hash(self):
  self.src['license']='Unknown';self.src['download_sha256']='unknown';self.assertIn('PROP_SOURCE_FIELDS',codes(self.plan()))
 def test_rejected_project_candidates(self):
  for needle in ('https://kenney.nl/assets/city-kit-suburban','https://sketchfab.com/3d-models/test-1972fef4805f454385c196637bdcdb5f','https://sketchfab.com/3d-models/test-c7e3a158515c4e9da31ae52c30403cef','https://sketchfab.com/3d-models/test-0fef82e56bdf4220b430f1de7380d92e'):
   self.src['source_url']=needle;self.assertIn('PROJECT_ASSET_REJECTED',codes(self.plan()))
 def test_ordinary_sofa_cannot_be_authored_structure(self):
  self.inv['objects'].append({'object':'Handmade sofa','class':'structure','semantic':'wall_shell','physical_item':'sofa','purpose':'room seating'})
  self.assertIn('HANDMADE_PHYSICAL_PROP',codes(self.plan()))
 def test_authorized_toy_but_not_ordinary_furniture(self):
  self.obj.update({'class':'authored_toy','semantic':'toy','toy_reason':'owner explicitly authorizes original toy story object'});self.obj.pop('source_id');self.obj.pop('source_object')
  self.assertFalse(self.plan().errors,self.plan().obj())
  self.obj['physical_item']='sofa';self.assertIn('AUTHORED_TOY_SCOPE',codes(self.plan()))
 def test_authored_tree_needs_download_inspiration(self):
  self.inv['objects'].append({'object':'tree canopy variant','class':'authored_tree','semantic':'tree_canopy','physical_item':'original tree','purpose':'forest background','modeling_decision':'original sharp conical layering'})
  self.assertIn('AUTHORED_TREE_SOURCE',codes(self.plan()))
 def test_night_window_needs_actual_schedule(self):
  self.m['world_look']['night_ranges']=[[1,480]]
  self.inv['objects'].append({'object':'warm house glass','class':'structure','semantic':'glazing_surface','physical_item':'house glass','purpose':'fixed shell glass'})
  self.assertIn('LIGHT_BIND',codes(self.plan()))
 def test_unexplained_middle_night_gap(self):
  self.m['world_look']={'night_ranges':[[1,480]],'lighting':[{'object':'warm house glass','kind':'window_glow','active_ranges':[[1,2],[479,480]],'why':'warm house window'}]}
  self.inv['objects'].append({'object':'warm house glass','class':'structure','semantic':'glazing_surface','physical_item':'house glass','purpose':'fixed shell glass'})
  self.assertIn('LIGHT_DARK_REASON',codes(self.plan()))
 def test_missing_actual_receipt(self):
  self.assertIn('PROP_PROOF_MISSING',codes(verify_prop_evidence(self.m,None,'animatic',range(1,481),Report())))
 def test_unknown_visible_mesh(self):
  p=self.t['prop_proof'];p['scans']['1'].append('unexpected prop')
  self.assertIn('PROP_UNCLASSIFIED',codes(verify_prop_evidence(self.m,p,'animatic',range(1,481),Report(),True)))
 def test_fingerprint_mismatch(self):
  p=self.t['prop_proof'];p['objects'][self.obj['object']]['geometry']=['c'*64]
  self.assertIn('PROP_MESH_MISMATCH',codes(verify_prop_evidence(self.m,p,'animatic',range(1,481),Report(),True)))
 def test_no_scan_frame(self):
  p=self.t['prop_proof'];del p['scans']['2']
  self.assertIn('PROP_FRAME_COVERAGE',codes(verify_prop_evidence(self.m,p,'animatic',range(1,481),Report(),True)))
 def test_blanket_metadata_proof_fail(self):
  p=self.t['prop_proof'];p['producer']='claimed-verified'
  self.assertIn('PROP_PROOF_MISSING',codes(verify_prop_evidence(self.m,p,'animatic',range(1,481),Report(),True)))
if __name__=='__main__':unittest.main()

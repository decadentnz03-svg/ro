import json,unittest,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class TestReferenceStyle(unittest.TestCase):
 def test_license_manifest(self):
  data=json.loads((ROOT/'04_blender/assets-manifest.json').read_text())
  ref=data['reference_environment']
  self.assertEqual(len(ref),7)
  self.assertTrue(all(r['license'] in ['CC BY','CC0'] and r.get('author') and r.get('url','').startswith('https://') for r in ref))
  self.assertEqual(len([r for r in ref if r['license']=='CC BY']),3)
  self.assertTrue({382538059,382537702,398635081}<={r['id'] for r in data['clothing']})
 def test_private_reference_and_original_assets(self):
  for p in ['local/reference/video.mp4','04_blender/assets/sketchfab/model.gltf','04_blender/assets/roblox/382538059.png','04_blender/reference-v3.blend','05_output/reference-style/reference-v3.png','sketchfab_token.txt']:
   self.assertEqual(subprocess.run(['git','check-ignore','-q',p],cwd=ROOT).returncode,0,p)
 def test_no_reference_input_in_builder(self):
  text=(ROOT/'04_blender/scripts/reference_sample.py').read_text()
  self.assertNotIn('.mp4',text);self.assertNotIn('YTSave',text);self.assertNotIn('ref-analysis',text)
  self.assertIn('reference_world',text);self.assertIn('render_settings',text)
if __name__=='__main__':unittest.main()

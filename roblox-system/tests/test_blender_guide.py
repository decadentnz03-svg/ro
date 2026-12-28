"""Unit tests for Blender guide workflow (no ASR network; fixtures explicitly synthetic)."""
import importlib.util,json,unittest,sys,subprocess,csv,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
align=load('03_audio/align_words.py','align');plan=load('02_script/resolve_plan.py','plan')
class TestGuide(unittest.TestCase):
 def setUp(self):
  self.script=(ROOT/'02_script/script_v1.md').read_text(encoding='utf8')
  self.fixture=json.loads((ROOT/'tests/fixtures/transcript_fixture.json').read_text())
  with (ROOT/'02_script/shotlist.csv').open(encoding='utf8') as f:self.shots=list(csv.DictReader(f))
 def test_script_exact(self):
  words=align.align(self.script,self.fixture)
  self.assertEqual([x['word'] for x in words],align.tokens(self.script));self.assertEqual(len(words),16)
 def test_no_synthetic_on_unmatched(self):
  with self.assertRaises(ValueError):align.align(self.script,self.fixture[:8])
 def test_wordclock(self):
  p=plan.resolve(align.align(self.script,self.fixture),self.shots)
  self.assertEqual(p['fps'],24);self.assertEqual(p['shots'][0]['frame_in'],1);self.assertEqual(p['shots'][1]['frame_in'],56);self.assertEqual(p['shots'][0]['frame_out'],55);self.assertEqual(p['shots'][0]['last_pose_frame'],54);self.assertEqual(len(p['captions']),16)
 def test_wrong_anchor(self):
  self.shots[1]['cut_on_word']='never spoken'
  with self.assertRaises(ValueError):plan.resolve(align.align(self.script,self.fixture),self.shots)
 def test_srt_time(self):
  self.assertEqual(plan.srt_timestamp(65.123),'00:01:05,123')
 def test_source_policy(self):
  m=json.loads((ROOT/'04_blender/assets-manifest.json').read_text())
  self.assertEqual(len(m['environment']),4)
  self.assertTrue(all(r['license'] in ['CC BY','CC0'] and r['url'].startswith('https://') for r in m['environment']))
  for p in ['04_blender/assets/sketchfab/file.zip','04_blender/assets/roblox/607785314.png','04_blender/fixture-qa.blend','03_audio/narration.mp3','sketchfab_token.txt']:
   self.assertEqual(0,subprocess.run(['git','check-ignore','-q',p],cwd=ROOT).returncode)
 def test_fk_contract(self):
  source=(ROOT/'04_blender/scripts/rigs.py').read_text()
  import ast
  n=next(x for x in ast.parse(source).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FK' for t in x.targets));fk=ast.literal_eval(n.value)
  self.assertEqual(len(fk),13);self.assertEqual(len(set(fk)),13)
if __name__=='__main__':unittest.main()

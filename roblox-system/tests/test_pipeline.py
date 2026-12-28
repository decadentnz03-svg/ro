"""python -m unittest discover -s tests -v (không cần cài package)."""
import hashlib, json, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
import xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from import_assets import unpack
class TestPipeline(unittest.TestCase):
 def test_originals_are_ignored(self):
  for n in ['local/import/manifest.json','output/test.blend','sketchfab_token.txt','samples.zip']:
   self.assertEqual(0,subprocess.run(['git','check-ignore','-q',n],cwd=ROOT).returncode)
 def test_unsafe_member_rejected(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'source.zip'
   with zipfile.ZipFile(p,'w') as z:z.writestr('../oops.md','x')
   with self.assertRaises(ValueError):unpack(p,Path(t)/'out')
 def test_private_secrets_skipped(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'source.zip'
   with zipfile.ZipFile(p,'w') as z:z.writestr('sketchfab_token.txt','dummy');z.writestr('README.md','ok')
   self.assertEqual([x['path'] for x in unpack(p,Path(t)/'out')],['README.md'])
 def test_maps(self):
  sources=[ROOT/'configs/stage.json']
  if (ROOT/'town/ben-gio.json').exists():sources.append(ROOT/'town/ben-gio.json')
  for f in sources:
   with self.subTest(f=f.name), tempfile.TemporaryDirectory() as t:
    subprocess.run([sys.executable,ROOT/'studio.py','check','--scene',f],check=True)
    target=Path(t)/'demo.rbxlx';subprocess.run([sys.executable,ROOT/'scripts/place.py',f,target],check=True)
    root=E.parse(target).getroot();d=json.loads(f.read_text());nodes=root.findall('.//Item')
    self.assertFalse(any(n.get('class') in {'Script','LocalScript','ModuleScript','Sound','RemoteEvent'} for n in nodes))
    parts=[n for n in nodes if n.get('class')=='Part']
    self.assertEqual(len(parts),len(d['pieces'])+len(d.get('labels',[]))+len(d['anchors']))
    self.assertTrue(all(n.find("./Properties/bool[@name='Anchored']").text=='true' for n in parts))
    self.assertTrue(all(n.find("./Properties/Color3uint8[@name='Color3uint8']") is not None for n in parts))
    camera=root.find(".//Item[@class='Camera']");self.assertIsNotNone(camera)
if __name__=='__main__':unittest.main()

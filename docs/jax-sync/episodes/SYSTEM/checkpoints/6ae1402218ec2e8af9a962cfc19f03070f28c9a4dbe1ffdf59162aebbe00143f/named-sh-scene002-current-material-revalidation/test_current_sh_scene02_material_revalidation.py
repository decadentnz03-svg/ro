"""Read-only exact-private tests; no render/scene release gate; pass authorized project root as argv."""
import copy,json,sys,unittest
from pathlib import Path
import check_current_sh_scene02_material_revalidation as a
ROOT=Path(sys.argv.pop(1)).resolve()
class ScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=a.load_canonical(ROOT/"qa-scene-v2")
        cls.l=json.loads((ROOT/a.START_LEDGER[0]).read_text())
        cls.m,cls.original=a.current_material(cls.c,ROOT,cls.l)
        cls.assets={x["id"]:x for x in cls.l["assets"]}
        cls.scene=cls.l["scenes"][1]
        cls.sheet=json.loads((ROOT/cls.scene["intent_sheet"]["path"]).read_text())
    def test_exact_private_scope(self):
        self.assertEqual(len(list(a.byte_refs(self.m))),144)
        for ident in a.COUNTS:
            old=copy.deepcopy(self.assets[ident])
            new=a.evidence_asset(old,self.assets,a.SCENE,self.m)
            self.assertEqual(new["download_or_model"]["sha256"],a.CATALOG)
            self.assertEqual(old,self.assets[ident])
            self.assertEqual({k:v for k,v in new.items() if k!="download_or_model"},
                             {k:v for k,v in old.items() if k!="download_or_model"})
        new=a.evidence_context(self.scene,self.sheet,self.sheet,self.m)
        self.assertEqual(new["source_context"]["frames"]["sha256"],a.FRESH_MANIFEST)
        self.assertEqual(self.sheet["source_context"]["frames"],a.ref(a.OLD_MANIFEST))
        for k,v in self.sheet["source_context"].items():
            if k!="frames": self.assertEqual(new["source_context"][k],v)
    def test_wrong_scene_no_substitution(self):
        self.assertIsNone(a.evidence_asset(self.assets["SH2-BANK"],self.assets,"OTHER",self.m))
        self.assertIsNone(a.evidence_context(self.l["scenes"][0],self.sheet,self.sheet,self.m))
        for ident in self.assets:
            if ident not in a.COUNTS: self.assertIsNone(a.evidence_asset(self.assets[ident],self.assets,a.SCENE,self.m))
    def test_wrong_source(self):
        l=copy.deepcopy(self.l);l["source"]["video"]["sha256"]="0"*64
        with self.assertRaises(ValueError):a.bind_scope(self.c,l,self.original)
    def test_prior_change(self):
        l=copy.deepcopy(self.l);l["scenes"][0]["intent"]+="!"
        with self.assertRaises(ValueError):a.bind_scope(self.c,l,self.original)
    def test_current_source_change(self):
        l=copy.deepcopy(self.l);l["scenes"][1]["intent"]+="!"
        with self.assertRaises(ValueError):a.bind_scope(self.c,l,self.original)
    def test_start_change(self):
        l=copy.deepcopy(self.l);l["scenes"][1]["v1_attempts"][0]["attempt_started_utc"]="2027-01-01T00:00:00Z"
        with self.assertRaises(ValueError):a.bind_scope(self.c,l,self.original)
    def test_asset_change(self):
        x=copy.deepcopy(self.assets["SH2-BANK"]);x["download_or_model"]["sha256"]="0"*64
        with self.assertRaises(ValueError):a.evidence_asset(x,self.assets,a.SCENE,self.m)
    def test_wrong_fresh(self):
        m=copy.deepcopy(self.m);m["fresh_current_canonical_source_manifest"]["sha256"]="0"*64
        with self.assertRaises(ValueError):a.evidence_context(self.scene,self.sheet,self.sheet,m)
    def test_old_context_changed(self):
        s=copy.deepcopy(self.sheet);s["source_context"]["frames"]["sha256"]="0"*64
        with self.assertRaises(ValueError):a.evidence_context(self.scene,s,self.sheet,self.m)
    def test_no_final_without_actual_reviews(self):
        with self.assertRaises(ValueError):a.bind_final_media(ROOT,self.l,self.m)
    def test_exact_actual_media_identity_guard(self):
        media=json.loads((ROOT/a.MEDIA[0]).read_text())
        # This local test deliberately supplies only exact actual media references, NOT a final proof;
        # it exercises the added provenance guard only. Canonical scene approval never runs.
        l=copy.deepcopy(self.l);l["scenes"][1]["v1"]={k:media[k] for k in (
            "native_scene","scene_pairs","full_scene_render","normal_silent_comparison","slow_comparison")}
        a.bind_final_media(ROOT,l,self.m)
        original=l["scenes"][1]["v1"]["native_scene"]
        l["scenes"][1]["v1"]["native_scene"]={"path":original["path"],"sha256":"0"*64}
        with self.assertRaises(ValueError):a.bind_final_media(ROOT,l,self.m)
        l["scenes"][1]["v1"]["native_scene"]=original
        l["scenes"][1]["v1"]["scene_pairs"]={"path":"wrong","sha256":"0"*64}
        with self.assertRaises(ValueError):a.bind_final_media(ROOT,l,self.m)

if __name__=="__main__":unittest.main()

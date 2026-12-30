"""Unit tests with synthetic metadata only; no project source/credentials."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from checkpoint_sync import Blocked,inspect_bytes,prepare,audit

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);self.stage=self.root/"stage";self.stage.mkdir()
        body=b"# Synthetic documentation test only\n";(self.stage/"README.md").write_bytes(body)
        (self.stage/"manifest.json").write_text(json.dumps({"files":{"README.md":{"sha256":hashlib.sha256(body).hexdigest(),"bytes":len(body)}}}))
    def test_prepare_dry_run_actual_audit_and_tamper(self):
        out=self.root/"out"
        rec=prepare(self.stage,"PRINCIPAL");self.assertFalse(out.exists())
        ready=prepare(self.stage,"PRINCIPAL",out);self.assertEqual(rec["checkpoint_id"],ready["checkpoint_id"])
        self.assertEqual(audit(out),2)
        p=out/"episodes/PRINCIPAL/checkpoints"/rec["checkpoint_id"]/"README.md";p.write_text("changed bytes")
        with self.assertRaisesRegex(Blocked,"manifest/hash mismatch"):audit(out)
    def test_no_raw_file_outside_checkpoint(self):
        out=self.root/"out";prepare(self.stage,"PRINCIPAL",out)
        bad=out/"episodes/PRINCIPAL/extra.mp4";bad.write_text("synthetic invalid file")
        with self.assertRaisesRegex(Blocked,"outside immutable episode checkpoints"):audit(out)
        bad.unlink();(out/"extra.blend").write_text("synthetic invalid file")
        with self.assertRaisesRegex(Blocked,"outside docs checkpoints"):audit(out)
    def test_manifest_wrong_or_extra_file(self):
        (self.stage/"README.md").write_text("changed after manifest")
        with self.assertRaisesRegex(Blocked,"manifest payload changed"):prepare(self.stage,"PRINCIPAL")
        (self.stage/"other.md").write_text("not in manifest")
        with self.assertRaisesRegex(Blocked,"enumerate exactly"):prepare(self.stage,"PRINCIPAL")
    def test_unsafe_are_rejected(self):
        values=[("secret.md",("ghp_"+"X"*30).encode()),("path.md",("/work"+"space/private/test").encode()),
                ("link.md",b"https://drive.google.com/example"),("id.md",("libfile_"+"x"*24).encode()),
                ("embedded.md",b"data:image/png;base64,AAAA"),("clip.mp4",b"test"),("bad.md",b"\x00")]
        for rel,data in values:
            with self.subTest(rel=rel),self.assertRaises(Blocked):inspect_bytes(rel,data)
        with self.assertRaises(Blocked):inspect_bytes("../escape.md",b"test")
    def test_exact_reviewed_asset_creator_domain(self):
        inspect_bytes("license.md",b"https://kenney-assets.itch.io/food-kit")
        inspect_bytes("billing.md",b"https://docs.github.com/en/billing/concepts/product-billing/github-actions")
        inspect_bytes("asset.md",b"https://static.poly.pizza/example.glb")
        inspect_bytes("asset.md",b"https://dl.polyhaven.org/file/ph-assets/Models/")
        with self.assertRaises(Blocked):inspect_bytes("license.md",b"https://unknown-creator.itch.io/asset")
    def test_symlink_rejected(self):
        (self.stage/"symlink.md").symlink_to(self.stage/"README.md")
        with self.assertRaisesRegex(Blocked,"symlink rejected"):prepare(self.stage,"PRINCIPAL")
if __name__=="__main__":unittest.main()

"""Synthetic PNG fixtures only; no native project/reference frames and no real Blender render."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

RUNNER = Path(__file__).with_name("chunk_runner.py")
MOCK = """#!/usr/bin/env python3
import json, sys
from pathlib import Path
from PIL import Image
r=json.loads(Path(sys.argv[-1]).read_text())
rows=r["frames"]
out=Path(r["output"])
s=r["settings"]
partial=MODE=="partial" and rows[0]["ordinal"]==0
if MODE=="mutate":
    p=Path(sys.argv[sys.argv.index("-b")+1]);p.write_bytes(b"changed native fixture")
for x in (rows[:1] if partial else rows):
    v=x["ordinal"]
    Image.new("RGBA" if MODE=="wrong-mode" else "RGB",(s["width"],s["height"]),(v,42,85)).save(out / ("frame-%07d.png"%v))
if partial:sys.exit(137)
"""


class TestRunner(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.out = self.root / "runs"
        self.lock = self.root / "common.lock"
        self.conf = self.root / "config.json"
        self.config = {
            "schema": "jax-chunks/1",
            "settings": {
                "scene": "synthetic", "engine": "BLENDER_EEVEE_NEXT", "width": 8, "height": 8,
                "samples": 1, "threads": 2, "fps_num": 60, "fps_den": 1,
                "first_native_frame": 1, "first_source_ordinal": 0, "frame_count": 3,
                "runtime_tag": "SYNTHETIC ONLY",
            },
            "extra_inputs": {},
        }
        for role in ("native", "driver", "authorization", "source_timing"):
            f = self.root / role
            f.write_text("synthetic test " + role)
            self.config[role] = self.pin(f)
        self.renderer("clean")
        self.save()

    def pin(self, p):
        return {"path": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}

    def renderer(self, mode):
        p = self.root / "fake_renderer"
        p.write_text(MOCK.replace("MODE", repr(mode)))
        p.chmod(0o700)
        self.config["renderer"] = self.pin(p)

    def save(self):
        self.conf.write_text(json.dumps(self.config))

    def call(self, cmd="run", *extras):
        return subprocess.run([sys.executable, "-B", str(RUNNER), cmd, "--config", str(self.conf),
                               "--out", str(self.out), "--lock", str(self.lock),
                               "--chunk-size", "2", *extras], text=True, capture_output=True)

    def raw_count(self):
        return len(list(self.out.glob("*/frames/*.png")))

    def test_dry_run_no_writes_and_exact_resume(self):
        p = self.call("plan")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertFalse(self.out.exists())
        p = self.call()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.raw_count(), 2)
        self.assertEqual(json.loads(p.stdout.splitlines()[-1])["remaining"], 1)
        p = self.call()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.raw_count(), 3)
        p = self.call()
        self.assertEqual(len(p.stdout.splitlines()), 1)  # no render on matching receipts
        self.assertEqual(json.loads(p.stdout)["verified"], 3)

    def test_partial_nonzero_keeps_only_actual_verified_frames(self):
        self.renderer("partial")
        self.save()
        p = self.call()
        self.assertEqual(p.returncode, 2, p.stderr)
        self.assertEqual(self.raw_count(), 1)
        data = json.loads(p.stdout.splitlines()[-1])
        self.assertEqual(data["process_returncode"], 137)
        self.assertEqual(data["actual_new_frames"], 1)
        p = self.call()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.raw_count(), 3)

    def test_tampered_image_or_receipt_never_skipped(self):
        self.assertEqual(self.call().returncode, 0)
        f = next(self.out.glob("*/frames/*.png"))
        Image.new("RGB", (8, 8), (255, 255, 255)).save(f)
        p = self.call("plan")
        self.assertEqual(p.returncode, 2)
        self.assertIn("receipt/image mismatch", p.stderr)

    def test_attempt_mutation_cannot_change_committed_frame(self):
        self.assertEqual(self.call().returncode, 0)
        attempt = next(self.out.glob("*/attempts/*/output/*.png"))
        committed = next(self.out.glob("*/frames/" + attempt.name))
        before = committed.read_bytes()
        Image.new("RGB", (8, 8), (255, 255, 255)).save(attempt)
        self.assertEqual(committed.read_bytes(), before)
        self.assertEqual(self.call("plan").returncode, 0)

    def test_changed_config_is_distinct_run(self):
        self.assertEqual(self.call().returncode, 0)
        self.config["settings"]["width"] = 10
        self.save()
        p = self.call("plan")
        self.assertEqual(p.returncode, 0)
        self.assertEqual(json.loads(p.stdout)["verified"], 0)
        self.assertEqual(self.call().returncode, 0)
        self.assertEqual(len(list(self.out.glob("*/RUN.json"))), 2)

    def test_mid_render_native_mutation_rejects_all_output(self):
        self.renderer("mutate")
        self.save()
        p = self.call()
        self.assertEqual(p.returncode, 2)
        self.assertIn("input SHA changed", p.stderr)
        self.assertEqual(self.raw_count(), 0)

    def test_wrong_rgb_mode_not_committed(self):
        self.renderer("wrong-mode")
        self.save()
        p = self.call()
        self.assertEqual(p.returncode, 2)
        self.assertEqual(self.raw_count(), 0)

    def test_missing_or_changed_pin_blocks_before_run(self):
        (self.root / "source_timing").write_text("wrong identity")
        p = self.call()
        self.assertEqual(p.returncode, 2)
        self.assertIn("input SHA changed", p.stderr)
        self.assertFalse(self.out.exists())

    def test_orphan_not_reused_or_overwritten(self):
        self.assertEqual(self.call().returncode, 0)
        next(self.out.glob("*/receipts/*.json")).unlink()
        p = self.call()
        self.assertEqual(p.returncode, 2)
        self.assertIn("orphan", p.stderr)
        self.assertEqual(self.raw_count(), 2)


if __name__ == "__main__":
    unittest.main()

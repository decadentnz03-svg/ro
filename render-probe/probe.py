"""Render one frame of the already-public immutable T1. Capability check only."""
import bpy
import hashlib
import json
import os
from pathlib import Path
import sys
import time

assert bpy.app.version[:3] == (4, 3, 2), bpy.app.version
source = Path(bpy.data.filepath)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source) == "67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19"
scene = bpy.context.scene
camera = scene.objects.get("T1 S04-aerial-houses")
assert camera and camera.type == "CAMERA"
scene.camera = camera
scene.frame_set(1)
assert scene.render.engine == "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 270
scene.render.resolution_y = 480
scene.render.resolution_percentage = 100
scene.render.threads_mode = "FIXED"
scene.render.threads = 2
scene.eevee.taa_render_samples = 2
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
out = Path(sys.argv[sys.argv.index("--")+1])
image = out / "t1-probe.png"
scene.render.filepath = str(image)
t = time.monotonic()
bpy.ops.render.render(write_still=True, scene=scene.name)
elapsed = time.monotonic() - t
decoded = bpy.data.images.load(str(image), check_existing=False)
assert tuple(decoded.size) == (270,480) and image.stat().st_size > 0
assert sha(source) == "67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19"
rec = {
  "scope": "PUBLIC T1 ONLY; not JAX, not a scene pass",
  "run_id": os.environ["GITHUB_RUN_ID"],
  "head_sha": os.environ["GITHUB_SHA"],
  "native_sha256": sha(source),
  "blender_version": bpy.app.version_string,
  "camera": camera.name,
  "frame": 1, "dimensions": list(decoded.size), "threads": 2,
  "samples": 2, "image_bytes": image.stat().st_size,
  "image_sha256": sha(image), "render_seconds": round(elapsed,3),
}
(out / "receipt.json").write_text(json.dumps(rec,indent=2)+"\n")
print("ACTUAL_GITHUB_T1_FRAME",json.dumps(rec),flush=True)

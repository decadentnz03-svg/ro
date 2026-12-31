"""Default Blender driver; use only after confirming native camera/stepped animation behavior.
Pinned custom drivers can implement the same request for episode-specific state; never invent frames.
"""
import json
from pathlib import Path
import sys
import bpy

req = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text())
assert req["schema"] == "jax-chunks/1"
s = req["settings"]
scene = bpy.data.scenes.get(s["scene"])
assert scene is not None, "native scene missing"
assert scene.render.engine == s["engine"], "native engine mismatches pinned setting"
scene.render.resolution_x = s["width"]
scene.render.resolution_y = s["height"]
scene.render.resolution_percentage = 100
scene.render.fps = s["fps_num"]
scene.render.fps_base = s["fps_den"]
scene.render.threads_mode = "FIXED"
scene.render.threads = s["threads"]
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.use_file_extension = True
if s["engine"] == "BLENDER_EEVEE_NEXT":
    scene.eevee.taa_render_samples = s["samples"]
else:
    scene.cycles.samples = s["samples"]
assert (scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage) == (s["width"], s["height"], 100)
assert abs(scene.render.fps / scene.render.fps_base - s["fps_num"] / s["fps_den"]) < 1e-6
assert 1 <= len(req["frames"]) <= 16
out = Path(req["output"])
assert out.is_dir() and not any(out.iterdir())
for row in req["frames"]:
    i = row["ordinal"]
    f = row["native_frame"]
    assert f == s["first_native_frame"] + i - s["first_source_ordinal"]
    scene.frame_set(f)
    assert scene.camera is not None, "native active camera missing"
    scene.render.filepath = str(out / f"frame-{i:07d}.png")
    bpy.ops.render.render(write_still=True, scene=scene.name)
    print("ACTUAL_NATIVE_FRAME", i, f, flush=True)

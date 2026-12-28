"""Pack the unapproved proof environment (CC-BY/CC0 only), no rig/face/Roblox asset."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import ROOT,OUT,camera
from reference_world import build_reference_world
from reference_sample import daylight
from build_full import render_settings
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;marks=build_reference_world();daylight()
s.camera=camera('Street • review',(-4.7,-1.80,2.62),(.75,.73,1.72),31);render_settings(s,True);s.render.filepath='//preview/f_'
notes=bpy.data.texts.new('CREDITS - CC BY, CC0');notes.write((ROOT/'CREDITS.md').read_text(encoding='utf8'))
bpy.ops.file.pack_all();assert not bpy.data.armatures;assert not any(t.name.endswith('.py') for t in bpy.data.texts)
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_perspective='CAMERA'
p=OUT/'Ben-Gio-Street-Reference.blend';bpy.context.preferences.filepaths.save_version=0
if p.exists():raise FileExistsError(p)
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
print('WORLD_ONLY',p,len(bpy.data.objects),len(bpy.data.images))

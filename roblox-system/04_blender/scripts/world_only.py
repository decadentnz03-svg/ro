"""Portable sample-place .blend with only licensed environment, no modified rig or paid asset."""
import sys,bpy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import ROOT,OUT,camera
from world import build_world
from lighting import look
from build_full import render_settings
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;marks,props=build_world();look('natural')
c=camera('PREVIEW • Option B (chưa duyệt)',(.0,-8.3,3.55),(0,.8,1.7),26);s.camera=c;render_settings(s,True)
s.render.filepath='//preview/f_'
notes=bpy.data.texts.new('CREDITS - CC BY, CC0');notes.write((ROOT/'CREDITS.md').read_text(encoding='utf8'))
bpy.ops.file.pack_all()
assert not bpy.data.armatures
assert not any(t.name.endswith('.py') for t in bpy.data.texts)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
out=OUT/'In-This-Town-Mau-pho.blend';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('WORLD_ONLY',out,len(bpy.data.objects),len(bpy.data.images))

"""One hero at a time (no driver-driven hidden heads). Render full body and portrait."""
import sys,time,bpy
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_full import render_settings,CASTS,OUTFITS,HAIRS
from common import ROOT,OUT,camera,collection
from rigs import import_rig,idle
from clothing import apply as dress
from hair import attach_hair
from lighting import look,actor_lights
from world import build_world
from selections import render
def main():
 out=OUT/'selection'/'hero-round-04';out.mkdir(exist_ok=False,parents=True)
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;marks,props=build_world()
 focus=Vector(marks['hero'])+Vector((0,0,1.03));full=camera('CHOICE_FULL',focus+Vector((0,-3.65,.35)),focus,42);portrait=camera('CHOICE_PORTRAIT',focus+Vector((0,-2.25,.52)),focus+Vector((0,0,.36)),52)
 render_settings(s,True);s.render.resolution_percentage=35
 for i in range(3):
  before=set(bpy.data.objects)
  arm,face,co=import_rig(where=marks['hero'],heading=180,**CASTS[i]);dress(arm,co,CASTS[i]['skin'],*OUTFITS[i]);attach_hair(arm,co,HAIRS[i]);idle(arm,1,35,0);s.frame_set(1)
  look('natural');actor_lights(co,full.location,focus,'natural')
  s.camera=full;render(f'hero-{i+1}-full',s,out)
  s.camera=portrait;render(f'hero-{i+1}-portrait',s,out)
  # remove every appended character object. Original imported source files remain untouched.
  for o in list(bpy.data.objects):
   if o not in before and o.type!='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
  bpy.context.view_layer.update()
 print('HERO_SHEET_COMPLETE')
if __name__=='__main__':main()

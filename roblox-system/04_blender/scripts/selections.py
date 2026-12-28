"""Render the same street corner / same hero in three looks, then three hero options."""
import sys,json,time,bpy
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_full import build_full,render_settings,CASTS,OUTFITS
from common import ROOT,OUT,collection,camera,bbox
from rigs import import_rig,idle
from clothing import apply as dress
from hair import attach_hair
from lighting import look,actor_lights
HAIRS=[1103003368,2956239660,376548738]
def render(name,s,out):
 s.render.filepath=str(out/(name+'.png'))
 if Path(s.render.filepath).exists():raise FileExistsError(s.render.filepath+'; phiên duyệt không bị ghi đè.')
 start=time.monotonic();bpy.ops.render.render(write_still=True);print('RENDER',name,round(time.monotonic()-start,1),'s',flush=True)
def hide_collection(c,value):
 for o in c.all_objects:o.hide_render=value if not (not value and (o.name.startswith('Woman Head') or o.name.startswith('Man Head') or o.type=='MESH' and ('Cube' in o.name or 'Circle' in o.name or 'Plane' in o.name or 'Gear' in o.name))) else True
def main():
 out=OUT/'selection'/'round-02';out.mkdir(parents=True,exist_ok=True)
 s,marks,actors,cams=build_full('natural',0,'style')
 # Only one hero for colour comparisons; use hero_sheet.py for hero choices.
 s.timeline_markers.clear()
 render_settings(s,True);s.frame_set(1);s.camera=cams[0];s.render.resolution_percentage=40
 s.render.filepath='//final_frames/f_';base=ROOT/'04_blender/selection-round-02.blend'
 if base.exists():raise FileExistsError('Đổi tên phiên local nếu đã lưu .blend.')
 bpy.ops.wm.save_as_mainfile(filepath=str(base),compress=True)
 target=Vector(marks['hero'])+Vector((0,0,1.05))
 for st in ('bright','natural','film'):
  look(st);actor_lights(actors[0][2],cams[0].location,target,st);s.camera=cams[0];render('look-'+st,s,out)
 print('SELECTION_COMPLETE',flush=True)
if __name__=='__main__':main()

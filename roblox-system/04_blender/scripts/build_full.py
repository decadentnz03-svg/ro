"""Entry point: real downloaded assets, repeatable Blender scene; no Studio/MCP dependency."""
import argparse,json,math,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from common import ROOT,OUT,collection,camera,camera_clear,ground,cube,material
from rigs import import_rig,pose,idle,FK,attach_prop
from world import build_world
from clothing import apply as dress
from hair import attach_hair
HAIRS=[1103003368,2956239660,376548738]
from lighting import LOOKS,look,actor_lights
OUTFITS=[(607785314,398633812),(398634295,144076760),(398633584,382537569)]
CASTS=[
 {'name':'AN','shirt':'#c75427','pants':'#344f65','skin':'#dead7c','face':'Cheerful Grin.png','height':1.78},
 {'name':'MÂY','shirt':'#347e71','pants':'#304555','skin':'#d29972','face':'Chill.png','height':1.70},
 {'name':'MINH','shirt':'#dca834','pants':'#3d4359','skin':'#b97c51','face':'Concerned.png','height':1.80}]
def render_settings(s,draft=True):
 s.render.engine='BLENDER_EEVEE_NEXT';s.render.fps=24;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=25 if draft else 100;s.render.image_settings.file_format='PNG';s.render.use_overwrite=False;s.render.use_placeholder=True
 if hasattr(s,'eevee'):
  e=s.eevee
  for prop,value in [('taa_render_samples',2 if draft else 16),('use_raytracing',not draft),('volumetric_tile_size','4' if draft else '8'),('volumetric_samples',16 if draft else 64)]:
   if hasattr(e,prop):setattr(e,prop,value)
 if hasattr(s.render,'use_motion_blur'):s.render.use_motion_blur=not draft
 if hasattr(s.render,'motion_blur_position'):s.render.motion_blur_position='START'
 if hasattr(s.render,'use_lock_interface'):s.render.use_lock_interface=True
def build_full(style='natural',hero=0,scene_kind='style'):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.frame_start=1;s.frame_end=72
 marks,props=build_world();look(style);actors=[]
 for i,k in enumerate(['hero','friend','vendor','wait','street_far']):
  option=dict(CASTS[hero if i==0 else (i+hero)%len(CASTS)])
  if i:option['name']+=' NPC'+str(i)
  arm,face,coll=import_rig(where=marks[k],heading=180 if i<3 else 145,**option);actors.append((arm,face,coll));shirt_id,pants_id=OUTFITS[hero if i==0 else (i+hero)%len(CASTS)];dress(arm,coll,option['skin'],shirt_id,pants_id);attach_hair(arm,coll,HAIRS[hero if i==0 else (i+hero)%3])
  idle(arm,1,35,phase=i*.4);idle(arm,36,71,phase=i*.7)
 # Story draft; not an accepted episode. Each scene keeps assets reusable.
 A=Vector(marks['hero']);focus=A+Vector((0,0,1.03))
 # camera in the street, elevated third-person wide angle.
 eye=focus+Vector((.3,-5.65,2.1));target=focus+Vector((.35,2.2,.3))
 c1=camera('CAM_SH01',eye,target,26)
 eye2=focus+Vector((0,-2.95,.4));c2=camera('CAM_SH02',eye2,focus,37)
 c3=camera('CAM_HERO',focus+Vector((0,-3.45,.40)),focus,56)
 active=c3 if scene_kind=='hero' else c1 if scene_kind=='style' else c1
 s.camera=active;actor_lights(actors[0][2],active.location,focus,style)
 for f,cam in [(1,c1),(37,c2)]:
  marker=s.timeline_markers.new(cam.name,frame=f);marker.camera=cam
 for cam in [c1,c2,c3]:cam['clear_line_to_hero']=camera_clear(cam,focus,tuple(c.name for _,_,c in actors))
 # An original handheld note, linked to the right hand; no copied external images.
 arm,fo,co=actors[0];paper=cube('Tờ thông báo 07:17',(.16,.015,.22),(A.x+.30,A.y-.03,A.z+.9),material('Giấy','#e8dcbc'),co.name);attach_prop(arm,paper)
 return s,marks,actors,(c1,c2,c3)
def main():
 p=argparse.ArgumentParser();p.add_argument('--style',choices=LOOKS,default='natural');p.add_argument('--hero',type=int,choices=[0,1,2],default=0);p.add_argument('--kind',choices=['style','hero','shot','scout'],default='style');p.add_argument('--draft',action='store_true');p.add_argument('--frame',type=int,default=1);p.add_argument('--save',action='store_true');p.add_argument('--inspect-only',action='store_true')
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);start=time.monotonic();s,marks,acts,cams=build_full(a.style,a.hero,a.kind)
 render_settings(s,draft=a.draft)
 if a.kind=='scout':
  c=camera('CAM_SCOUT',(11,-16,17),(0,0,1.6),40);s.camera=c;s.render.resolution_x=1200;s.render.resolution_y=800;s.render.resolution_percentage=55
 elif a.kind=='hero':
  s.camera=cams[2];s.render.resolution_percentage=40 if a.draft else 100
 elif a.kind=='style':s.camera=cams[0];s.render.resolution_percentage=45 if a.draft else 100
 elif a.kind=='shot':s.camera=cams[0] if a.frame<=36 else cams[1]
 s.frame_set(a.frame)
 if a.kind in ('hero','style','scout'):
  # Timeline marker evaluation may reset active camera; set the chosen preview camera after frame_set.
  s.camera=cams[2] if a.kind=='hero' else cams[0] if a.kind=='style' else c
 report={'style':a.style,'hero':CASTS[a.hero]['name'],'anchors':marks,'camera_checks':{c.name:bool(c.get('clear_line_to_hero')) for c in cams},'actors':[{'name':actor.name,'fk_curves':len(actor.animation_data.action.fcurves),'bones':list(FK)} for actor,_,_ in acts],'elapsed_build_s':round(time.monotonic()-start,2)}
 print('REPORT',json.dumps(report,ensure_ascii=False),flush=True)
 if a.inspect_only:return
 output=OUT/'selection';output.mkdir(parents=True,exist_ok=True);tag=f'{a.kind}-{a.style}-{a.hero}-{a.frame:04d}';s.render.filepath=str(output/(tag+'.png'))
 if a.save:
  s.render.filepath='//final_frames/f_';bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'04_blender'/(tag+'.blend')),compress=True);s.render.filepath=str(output/(tag+'.png'))
 # In background CLI, render in a separate non-interactive process, no sleeps; Blender UI/MCP version uses INVOKE_DEFAULT.
 bpy.ops.render.render(write_still=True)
 report['elapsed_total_s']=round(time.monotonic()-start,2);(output/(tag+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print('IMAGE',s.render.filepath,flush=True)
if __name__=='__main__':main()

"""Reference-style Blender proof frame. Original composition, no frame/audio content copied from user video."""
import argparse,math,json,sys,time,bpy
from mathutils import Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import ROOT,AS,OUT,camera,camera_clear,collection,material,cube,ground
from reference_world import build_reference_world
from rigs import import_rig,pose,FK,attach_prop
from clothing import apply as dress
from hair import attach_hair
from build_full import render_settings
def daylight(grade='game'):
 s=bpy.context.scene;w=bpy.data.worlds.new('CC0 Kloofendal 48d');w.use_nodes=True;s.world=w;t=w.node_tree;n=t.nodes;l=t.links;n.clear()
 env=n.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(str(AS/'polyhaven/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky.hdr'),check_existing=True)
 bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.58;l.new(env.outputs[0],bg.inputs['Color']);o=n.new('ShaderNodeOutputWorld');l.new(bg.outputs[0],o.inputs[0])
 sun=bpy.data.lights.new('Bright game sun','SUN');sun.energy=4.35;sun.angle=math.radians(.35);sun.color=(1,.92,.8);so=bpy.data.objects.new(sun.name,sun);collection('Lighting').objects.link(so)
 # direction sheds hard shadow across pavement behind the lead. Original staging, no source shot clone.
 so.rotation_euler=tuple(map(math.radians,(29,-38,-32)))
 if grade=='game':s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=-.20
 else:s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.38
def make_actor(name,at,heading,skin,shirt,pants,hair,face,pose_values,height=1.8):
 arm,mask,col=import_rig(name,at,heading=heading,skin=skin,face=face,height=height)
 dress(arm,col,skin,shirt,pants);attach_hair(arm,col,hair)
 # Preserve rig, reduce limb subdivision to classic square block silhouette. Head kept smoothly cylindrical/rounded.
 for ob in list(col.all_objects):
  if ob is None or ob.type!='MESH' or ob.hide_render:continue
  if 'Torso' in ob.name or 'Arm' in ob.name or 'Leg' in ob.name:
   for mod in ob.modifiers:
    if mod.type=='SUBSURF':mod.show_render=False;mod.show_viewport=False
 pose(arm,1,pose_values)
 return arm,mask,col
def build_reference_scene(grade='game',hero_choice=0):
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
 marks=build_reference_world();daylight(grade)
 options=[(382538059,398633812,376548738,'Look At My Nose.png'),(398635081,382537569,1103003368,'Cheerful Grin.png'),(398633584,144076760,2956239660,'Surprise!.png')]
 shirt,pants,hair,face=options[hero_choice]
 hero=make_actor('KHA • sample',marks['hero'],111,'#ebc56f',shirt,pants,hair,face,
 {'Head':(4,-16,-5),'Upperarm.L':(20,0,33),'Upperarm.R':(6,0,-7)},1.85)
 friend=make_actor('NGOC • sample',marks['friend'],104,'#b77b45',398635081,382537569,1103003368,'Cheerful Grin.png',
 {'Head':(-4,10,2),'Upperarm.L':(15,0,9),'Upperarm.R':(-13,0,-6),'Upperleg.L':(10,0,0),'Upperleg.R':(-10,0,0)},1.76)
 other=make_actor('NGUOI DAN',marks['passerby'],175,'#e0ad73',398633584,144076760,2956239660,'Nervous.png',
 {'Head':(1,9,3),'Upperarm.L':(-14,0,5),'Upperarm.R':(19,0,-8),'Upperleg.L':(-14,0,0),'Upperleg.R':(14,0,0)},1.73)
 # Hero points at original transit sign; no use of original newspaper/character.
 s.frame_set(1);bpy.context.view_layer.update()
 cam=camera('CAM_SH01',(-4.7,-1.80,2.62),(.75,.73,1.72),31)
 detail=camera('CAM_SH02',(-3.55,-1.25,2.18),(-.40,.75,1.17),34)
 s.camera=cam
 # Key/fill at game-like contrast; let hard sun and sky shape most lighting. No fake cinematic fog.
 from lighting import actor_lights
 actor_lights(hero[2],cam.location,Vector(marks['hero'])+Vector((0,0,1.2)),'bright')
 return s,marks,[hero,friend,other],(cam,detail)
def main():
 p=argparse.ArgumentParser();p.add_argument('--quality',choices=['test','preview','full'],default='preview');p.add_argument('--label',default='reference-v1');p.add_argument('--save',action='store_true');p.add_argument('--grade',choices=['game','agx'],default='game');p.add_argument('--hero',type=int,choices=[0,1,2],default=0);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 s,marks,actors,cams=build_reference_scene(a.grade,a.hero);hero,friend,other=actors;cam=cams[0];s.camera=cam
 render_settings(s,a.quality=='test')
 s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage={'test':42,'preview':67,'full':100}[a.quality]
 s.eevee.taa_render_samples={'test':6,'preview':16,'full':16}[a.quality]
 # Preview keeps EEVEE, raytrace only final per Kreelux, no motion blur in still.
 if hasattr(s.eevee,'use_raytracing'):s.eevee.use_raytracing=a.quality=='full'
 if hasattr(s.render,'use_motion_blur'):s.render.use_motion_blur=False
 out=OUT/'reference-style';out.mkdir(parents=True,exist_ok=True);path=out/(a.label+'.png')
 if path.exists():raise FileExistsError('Phiên ảnh đã có; không ghi đè.')
 s.render.filepath=str(path)
 if a.save:
  s.render.filepath='//reference-style/'+a.label
  bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'04_blender'/(a.label+'.blend')),compress=True)
  s.render.filepath=str(path)
 clear=camera_clear(cam,Vector(marks['hero'])+Vector((0,0,1.25)),tuple(x[2].name for x in [hero,friend,other]))
 print('REF_QA',json.dumps({'marks':marks,'clear_hero':clear,'render_samples':s.eevee.taa_render_samples,'fps':s.render.fps,'size':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'actors':3},ensure_ascii=False),flush=True)
 bpy.ops.render.render(write_still=True);print('IMAGE',path,flush=True)
if __name__=='__main__':main()

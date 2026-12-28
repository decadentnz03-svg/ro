"""EP02 corrected place review: measured human eye-height, walkable rail platform, no miniature camera."""
import argparse,json,math,sys,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parent;sys.path.insert(0,str(BASE))
from station import *
from bpy_extras.object_utils import world_to_camera_view
from rigs import attach_prop
def brace(n,A,B,width,ma):
 a=Vector(A);b=Vector(B);o=block(n,(width,width,(b-a).length),(a+b)/2,ma,bev=.013);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def scaled_station():
 m=station();move_to(m,(1.25,14.0,.35),10.30)
 # Camera-ray measured face from original photo model plane, y=9.004 old scale → 9.420 new.
 cream=mat('Railway letter ivory','#eee3c4');nav=mat('Railway bottle blue','#285b60');patina=mat('Iron oxide teal','#345d5f');soffit=mat('Light honey underside','#bda17c');ridge=mat('Standing seam graphite','#384b50');brass=mat('Ochre metal','#bd985f')
 block('Physical original plaque cover',(3.12,.042,.81),(-.012,9.393,4.90),nav,bev=.024);flat('GA ĐÈO MÂY',(-.012,9.365,4.92),.352,cream)
 # Continuous platform eaves and individual scale-readable structural bays, not toy-like repeated display objects.
 block('Canopy painted soffit',(17.3,2.24,.125),(.10,7.99,3.93),soffit);roof=block('Station standing seam roof',(17.64,2.49,.112),(.10,8.05,4.025),ridge);roof.rotation_euler.x=RAD(4)
 for y in (6.82,8.98):block('Eaves fascia',(17.73,.12,.235),(.10,y,3.86),patina,bev=.015)
 for x in (-8.0,-4.64,-.98,2.70,6.38,8.3):
  block('Canopy foot',(.31,.29,.16),(x,6.79,.43),mat('Stone feet','#aa9d87'),bev=.024);block('Station iron column',(.119,.131,3.32),(x,6.79,2.12),patina,bev=.017);block('Column collar',(.195,.18,.085),(x,6.79,.93),brass)
  for dd in (-.51,.51):brace('Structural eave knee',(x,6.79,3.22),(x+dd,6.79,3.80),.085,patina)
  brace('Awning cross brace',(x,6.79,3.27),(x,7.48,3.85),.076,patina)
 for i in range(13):block('Roof batten',(.045,2.40,.049),(-8.35+i*1.38,8.02,4.091),ridge)
 # Narrow true-scale cast iron light bulbs, signage, real operational infrastructure.
 for x in (-2.72,4.50):
  cyl('Pendant stem',.028,.29,(x,7.31,3.70),patina);ob=sphere('Opal canopy globe',(x,7.31,3.44),(.146,.146,.165),cream)
 for x in (-13.8,12,20.7,32.4):
  block('Line pole',(.18,.19,5.35),(x,.15,2.62),mat('Telegraph timber','#735d49'));block('Crossbar',( .22,1.68,.10),(x,.15,4.91),patina)
 for y in (-.40,.65):brace('Recursing telegraph line',(-13.8,y,4.99),(32.4,y,4.99),.021,mat('Cable','#4d5350'))
 return m
def wardrobe(arm):
 # Original outfit/hair details attached to the same FK rig (no private face/hair asset).
 canvas=mat('Messenger dark canvas','#665744');navy=mat('Indigo topstitch','#3f4b52');iv=mat('Cream printed pocket','#d3b58e');black=mat('Brow ink','#483837')
 def add(n,sz,pos,m,angle=0,bone=None):
  # supplied positions are rig-local; convert to static initial world then bone-parent.
  ob=block(n,sz,arm.matrix_world@Vector(pos),m,bev=.007);ob.rotation_euler.z=arm.rotation_euler.z;ob.rotation_euler.y=angle;bpy.context.view_layer.update();w=ob.matrix_world.copy()
  if bone:attach_prop(arm,ob,bone)
  else:ob.parent=arm;bpy.context.view_layer.update();ob.matrix_world=w
  return ob
 add('Canvas satchel on hip',(.18,.14,.24),(-.28,-.14,.87),canvas)
 add('Waistband',(.565,.341,.052),(0,0,.776),navy)
 add('Chest pocket',(.133,.023,.11),(.155,.172,1.12),mat('Pocket warm umber','#9c562e'))
 add('Pocket seam',(.13,.017,.013),(.155,.187,1.154),iv)
 for x in (-.105,.104):
  add('Expressive original brows',(.076,.013,.014),(x,.215,1.604),black,bone='Head')
 for x,h in [(-.178,.11),(-.061,.146),(.065,.135),(.163,.09)]:
  ob=add('Individual tousled fringe',(.125,.081,h),(x,.185,1.675),mat('Warm ink hair','#443634'),bone='Head')
def child_rig(n):
 # Horizontal direction +X along platform, glancing at the real building to the left.
 x0=-3.69;y0=4.77;floor=ground(x0,y0,z_start=.9,collection_name=G);arm=actor('MINH',(x0,y0,floor),'#a95331',-61);bpy.context.view_layer.update();wardrobe(arm)
 fr=sorted(set([1,n]+[round(1+(n-1)*i/7) for i in range(1,7)]))
 for i,f in enumerate(fr):
  t=(f-1)/max(1,n-1);cycle=math.sin(t*math.pi*3.2);x=x0+t*1.03;y=y0+.08*t;floor=ground(x,y,z_start=.9,collection_name=G)
  pose(arm,f,{'Upperleg.R':(12*cycle,0,0),'Upperleg.L':(-12*cycle,0,0),'Lowerleg.R':(max(0,7*cycle),0,0),'Lowerleg.L':(max(0,-7*cycle),0,0),'Head':(-3-2*t,7+23*t,-2),'Upperarm.L':(5+10*cycle,0,4),'Upperarm.R':(2-11*cycle,0,-4)},(x,y,floor))
 feet=[o for o in bpy.data.collections['Actor • MINH'].objects if o.type=='MESH' and 'sneaker' in o.name]
 # Compensate swing-foot travel against the real platform. Measure every image frame, not just an ideal rest height.
 for f in range(1,n+1):
  bpy.context.scene.frame_set(f);bpy.context.view_layer.update();base=ground(arm.location.x,arm.location.y,z_start=.9,collection_name=G);foot_low=bbox(feet)[0].z
  arm.location.z+=base-foot_low;arm.keyframe_insert('location',index=2,frame=f,group='Contact with the real platform')
 return arm
def auditcam(scene,cam,rig,ground_z,f):
 scene.frame_set(f);scene.camera=cam;bpy.context.view_layer.update();meshes=[o for o in bpy.data.collections['Actor • MINH'].objects if o.type=='MESH' and not o.hide_render];coords=[world_to_camera_view(scene,cam,o.matrix_world@Vector(c)) for o in meshes for c in o.bound_box];minx=min(q.x for q in coords);maxx=max(q.x for q in coords);miny=min(q.y for q in coords);maxy=max(q.y for q in coords)
 lo,hi=bbox(meshes);target_vec=cam.matrix_world.to_quaternion()@Vector((0,0,-1));pitch=math.degrees(math.asin(target_vec.z));height=cam.location.z-ground_z;vfov=math.degrees(2*math.atan(36/(2*cam.data.lens)));return {'frame':f,'camera':cam.name,'eye_above_walk_surface_m':round(height,3),'focal_mm':cam.data.lens,'vertical_perspective_FOV_deg':round(vfov,2),'pitch_up_deg':round(pitch,2),'dof':cam.data.dof.use_dof,'perspective':cam.data.type,'hero_height_m':round(hi.z-lo.z,3),'hero_box_uv':[round(v,3) for v in (minx,miny,maxx,maxy)],'hero_visible_height_fraction':round(max(0,min(1,maxy)-max(0,miny)),3),'feet_gap_m':round(lo.z-ground_z,4)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=['check','stills','motion'],required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--sky',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(exist_ok=True,parents=True)
 assert hashlib.sha256(a.sky.read_bytes()).hexdigest()=='fd94c84997b8a3c353b62c2125a9b44e19509956986a126e472684432a02d798'
 bpy.ops.wm.read_factory_settings(use_empty=True);M.clear();s=bpy.context.scene;render_settings(s,True);s.render.use_overwrite=True;s.render.use_placeholder=False
 cue=json.loads((BASE/'cue/scale-cue.json').read_text());n=cue['frames'];sta=scaled_station();look('bright')
 # The real blue HDRI changes the sky, but the structural shadows continue to read from the same direction.
 world=s.world.node_tree;en=next(nd for nd in world.nodes if nd.type=='TEX_ENVIRONMENT');en.image=bpy.data.images.load(str(a.sky),check_existing=True);mapping=next(nd for nd in world.nodes if nd.type=='MAPPING');mapping.inputs['Rotation'].default_value[2]=RAD(-106)
 sun=next(x for x in bpy.data.objects if x.type=='LIGHT' and x.data.type=='SUN');sun.rotation_euler=Vector((10,20,-28)).to_track_quat('-Z','Y').to_euler();sun.data.energy=4.3;sun.data.color=(1,.86,.73);s.view_settings.exposure=.25
 for o in sta:
  for mt in o.data.materials:
   if mt and mt.use_nodes:
    grade=mt.node_tree.nodes.get('Guide Look Saturation')
    if grade:grade.inputs['Value'].default_value=1.20;grade.inputs['Saturation'].default_value=1.15
 arm=child_rig(n)
 # Surveyed platform surface .35m; main lens 26mm, equivalent vertical field 69.4°, eye at 1.54m. Horizon never tilted downward.
 z=ground(-6.31,4.14,z_start=1,collection_name=G);eye0=(-6.36,4.09,z+1.54);tar0=(6.30,5.60,2.14);eye1=(-5.35,4.13,z+1.54);tar1=(7.4,5.67,2.24)
 main=camera('EP02_eye_level_long_platform',eye0,tar0,26);main.data.dof.use_dof=False;camera_path(main,[(1,eye0,tar0),(n,eye1,tar1)])
 # Opposite and 3/4 sights remain physical perspective lenses at identical eye elevation.
 reverse=camera('EP02_eye_level_return',(.20,4.06,z+1.50),(-3.2,5.04,1.76),28)
 cross=camera('EP02_eye_level_threequarter',(-5.04,3.76,z+1.54),(-2.14,6.20,2.30),27)
 for cam in (reverse,cross):cam.data.dof.use_dof=False
 mark_shots(s,{'frames':n,'fps':24,'shots':[{'shot':'GA_BO_HOANG','frame_in':1,'camera':main.name}]});s.camera=main
 vals=[auditcam(s,main,arm,z,f) for f in (1,(n+1)//2,n)];others=[auditcam(s,reverse,arm,z,(n+1)//2),auditcam(s,cross,arm,z,n)]
 assert all(q['perspective']=='PERSP' and not q['dof'] and 1.47<=q['eye_above_walk_surface_m']<=1.61 and abs(q['pitch_up_deg'])<7 and .33<=q['hero_visible_height_fraction']<=.87 and abs(q['feet_gap_m'])<.013 for q in vals),vals
 p={'commit':os.getenv('GITHUB_SHA'),'run':os.getenv('GITHUB_RUN_ID'),'source_first_stage':'approved Vietnamese script clauses 12–13; pure source assets shared e2 cache. Compare old run 52363557837','settings':'Blender 4.3.2 / EEVEE / 24fps / normal perspective / true separate camera objects','cue':cue,'platform_m':z,'station_dimensions_m':[round(x,2) for x in (bbox(sta)[1]-bbox(sta)[0])],'foreground_person':vals,'other_sights':others,'station_nameplate':'measured by camera-ray against source mesh, new flat Vietnamese enamel fitted over original plaque','reference_comparison':'Privately examined uploaded video at 4/9/33/54s; 4s person approximately half height with full-scale cropping, 9s strong street vanishing lines. No reference image/audio used here.'}
 (a.out/'scale-audit.json').write_text(json.dumps(p,indent=2,ensure_ascii=False));print('ACTUAL_SCALE_QA',json.dumps(p,ensure_ascii=False),flush=True)
 if a.mode=='check':return
 if a.mode=='stills':
  s.timeline_markers.clear();s.render.resolution_percentage=50
  for name,cam,f in [('01-mat-nguoi',main,1),('02-giua-san-ga',main,(n+1)//2),('03-di-doc-duong-ray',main,n),('04-ngoai-lai',reverse,(n+1)//2),('05-ben-mai-hien',cross,n)]:
   s.frame_set(f);s.camera=cam;s.render.filepath=str(a.out/(name+'.png'));bpy.ops.render.render(write_still=True)
 else:
  s.render.resolution_percentage=25;s.camera=main;s.render.filepath=str(a.out/'f_');bpy.ops.render.render(animation=True)
if __name__=='__main__':main()

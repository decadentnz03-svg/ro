"""Entrée Blender/EEVEE tập 3, sử dụng renderer/camera/13 FK/ground của roblox-system."""
import os,sys,math,json,hashlib,argparse,random
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;sys.path[:0]=[str(ROOT/'04_blender/scripts'),str(HERE)]
import bpy
from mathutils import Vector
from common import camera,camera_clear,ground,collection
from animation import camera_path,mark_shots
from rigs import FK
from build_full import render_settings
import scene_parts as st
from scene_parts import block,line,ico,station,textflat,R,real
from actors import build,play
PLAN=json.loads((HERE/'data/plan.json').read_text())
def k(o,prop,keys):
 for f,val in keys:setattr(o,prop,val);o.keyframe_insert(prop,frame=f)
def fx(s,sh,fr,en):
 a=sh['act'];q=lambda t:round(fr+(en-fr)*t);white='#ecece7';gray='#778492'
 if a in ('draw_white','draw_gray','gray','mark','grow','split','crack','open','wash','lookline','garden','flowers','room','door','push','joke','joke_end','call','escape','offer','guide','gesture','lost','crowd','run','wait','cross','empty','newsign'):
  if a not in ('empty','newsign'):
   o=block('Vệt phấn trắng',(3.8,.065,.017),(0,.58,.017),'#f7f5dd',.012)
   if a in ('draw_white','mark'):
    if a=='draw_white':
     k(o,'scale',[(fr,(.001,1,1)),(q(.70),(.27,1,1))]);k(o,'location',[(fr,(-.45,.43,.017)),(q(.70),(.06,.43,.017))])
    else:k(o,'scale',[(fr,(.001,1,1)),(q(.8),(1,1,1))])
  if a in ('draw_gray','gray','crack','open','lookline'):
   o=block('Vệt phấn xám',(.10,1.31,.018),(.22,.5,.028),gray,.007)
   if a!='lookline':k(o,'scale',[(fr,(1,.001,1)),(q(.67),(1,1,1))])
  if a in ('grow','split','crack','open','wash','garden','flowers','room','door','push','joke','joke_end','call','escape','offer','guide','gesture','lost','crowd','wait','cross','empty'):
   gap=.0 if a not in ('door','escape','guide','gesture','empty','joke_end') else 1.22
   for side in (-1,1):
    width=2.02-gap/2;x=side*(gap/2+width/2)
    w=block('Tường phấn hai mét',(width,.18,2),(x,.7,1.024),white,.026)
    if a in ('grow','split','garden','flowers','room','wash'):
     rising=a!='wash';arr=[(fr,.01 if rising else 1),(q(.23),.02 if rising else .96),(q(.83),1 if rising else .002),(en,1 if rising else .002)]
     k(w,'scale',[(f,(1,1,h)) for f,h in arr]);k(w,'location',[(f,(x,.7,.025+h)) for f,h in arr])
    if a in ('open','crack'):
     # Tường co từ mép trong, chân tường cố định; khe 0.13m rồi 1.42m.
     g0=0 if a=='crack' else .13;g1=.13 if a=='crack' else 1.42
     arr=[(fr,g0),(q(.26),g0),(q(.78),g1),(en,g1)]
     k(w,'scale',[(f,((2.02-g/2)/width,1,1)) for f,g in arr]);k(w,'location',[(f,(side*(1.01+g/4),.7,1.024)) for f,g in arr])
   if a in ('room','joke','joke_end','door'):
    for x in (-2.01,2.01):block('Hai vách phòng',(.16,2.15,2),(x,1.68,1),white,.025)
 if a in ('draw_white','draw_gray','gray'):
  # Insert bàn tay là cận cảnh/insert vật lý riêng, không để avatar đứng mà phấn vẫn chạm đất.
  graytool=a!='draw_white';root=bpy.data.objects.new('Cụm bàn tay cận phấn',None);s.collection.objects.link(root)
  for o in [block('Bàn tay cầm phấn',(.24,.28,.17),(-.12,.19,.18),'#e4ae85',.044),block('Ống tay xanh',(.24,.41,.23),(-.14,.42,.25),'#33798a',.022),block('Viên phấn',(.052,.059,.23),(-.04,.10,.115),gray if graytool else '#fff6d9',.01)]:o.parent=root
  k(root,'location',[(fr,(-.45,.16,0)),(q(.7),(.51,.52,0)),(en,(.57,.57,.055))])
 if a=='wash':
  for i in range(36):
   x=(i*1.17)%6-3;y=(i*.37)%3-.6;z=(i*.73)%3
   o=line('Mưa',[(x,y,z+1),(x+.055,y,z+.72)],.008,'#b8dcf0');k(o,'location',[(fr,(0,0,.45)),(en,(.21,0,-1.3))])
 if a in ('wind','smoke'):
  tarp=block('Tấm bạt bay',(2.02,1.07,.055),(.6,3.3,2.36),'#e3a634',.019);k(tarp,'location',[(fr,(.6,3.3,2.36)),(en,(2.5,3.1,4.5))]);k(tarp,'rotation_euler',[(fr,(0,.06,0)),(en,(.79,-.88,1.2))])
  for i in range(9):
   x=-.62+.23*math.sin(i*1.21);y=3.25+i*.024;z=1.9+i*.19
   o=ico('Vệt khói bếp',(x,y,z),(.3,.32,.36),['#a7adb0','#98a4ac','#c4c8c5'][i%3]);k(o,'location',[(fr,(x,y,z)),(en,(x+.37+i*.063,y,z+.64))]);k(o,'scale',[(fr,(.15+i*.024,)*3),(en,(.34+i*.03,)*3)])
 if a in ('sky','kite'):
  me=bpy.data.meshes.new('Diều');me.from_pydata([(-.6,0,0),(0,0,.72),(.6,0,0),(0,0,-.8)],[],[(0,1,2),(0,2,3)]);me.materials.append(st.mat('#e96743'));me.materials.append(st.mat('#fac141'));me.polygons[1].material_index=1;o=bpy.data.objects.new('Diều cuối phố',me);s.collection.objects.link(o);k(o,'location',[(fr,(1,9,7.75)),(en,(1.5,9.2,8.05))]);line('Dây diều',[(1,9,7.15),(.72,8.25,6.26),(-1,7.2,4.4)],.014,'#526d74')
def buildshot(i,draft):
 sh=PLAN['shots'][i-1];a=sh['act'];v=sh['view'];fr=sh['frame_in'];en=sh['last_pose_frame']
 bpy.ops.wm.read_factory_settings(use_empty=True);st.reset();s=bpy.context.scene;render_settings(s,draft);s.render.use_placeholder=False;s.render.use_overwrite=True
 if draft:s.eevee.taa_render_samples=8
 station(sh['place'],a);fx(s,sh,fr,en)
 hero=(-.88,-.42) if v not in ('detail','insert') else (-.83,-.61)
 if v=='rise':hero=(.10,-.25)
 heading=167 if a not in ('escape','guide','run') else 146
 tool='cotton' if a in ('cotton','treat','cotton_end','wait') else 'box' if a in ('box','offer','give') else 'gray' if a in ('open','gray','draw_gray','crack') else 'white' if a in ('draw_white','mark','grow','split') else None
 actor=build(sh['actor'],hero,.82 if sh['actor']=='MI' else (1.08 if sh['actor'] in ('BA','BÁC','CHÚ') else 1),heading,'alert' if a in ('lost','smoke','call','wait') else 'neutral',tool)
 travel=(1.15,-.43) if a in ('run','escape','guide','cross','cotton_end') else (0,0)
 play(actor,fr,en,a,travel)
 others=[]
 if a in ('give','box','flowers','split','joke','offer','guide','gesture','escape','cotton','treat','wait','joke_end','room','crowd','lost','fair','open','door','wind','smoke'):
  for j,(nm,x,y) in enumerate([('LINH' if sh['actor']!='LINH' else 'BA',1.4,-.25),('MI' if sh['actor']!='MI' else 'TÙNG',2.55,1.7)]):
   ar=build(nm,(x,y),.81 if nm=='MI' else 1,160+j*24,tool='cotton' if nm=='MI' else None);play(ar,fr,en,'hello' if j==0 else 'none',(.42,-.2) if a in ('crowd','escape') else (0,0),j+.7);others.append(ar)
 if a in ('crowd','escape','guide','lost','fair'):
  for j,(nm,x,y) in enumerate([('BÁC',-2.03,1.03),('MẸ',1.73,2.4),('TÙNG',-2.9,2.35),('CÔ',3.2,3.15)]):
   ar=build(nm,(x,y),.88+j*.035,140+j*11);play(ar,fr,en,'gesture' if j==2 else 'none',(.45,-.24) if a in ('escape','guide') else (0,0),.65+j*.7);others.append(ar)
 # shot-specific editorial framing in world metres; action stays inside protected area above the captions.
 views={'insert':((1.21,-1.46,.79),(.01,.44,.18),(1.10,-1.35,.69),(.16,.52,.15),40),
 'detail':((1.55,-2.25,1.04),(.13,.62,.62),(1.29,-2.04,.91),(.14,.64,.55),36),
 'medium':((.9,-3.78,1.63),(-.73,-.4,1.29),(.6,-3.41,1.63),(-.71,-.40,1.31),37),
 'low':((2.3,-4.8,1.22),(-.33,.43,1.02),(1.86,-4.58,1.28),(-.28,.45,1.18),32),
 'side':((3.30,-5.20,1.85),(-.22,.46,1.21),(2.87,-4.90,1.78),(-.15,.49,1.22),31),
 'rise':((1.67,-3.21,1.38),(.10,.56,.80),(2.03,-4.35,1.93),(-.01,.65,1.26),28),
 'wide':((1.98,-6.1,1.93),(-.26,2.08,1.47),(1.61,-5.56,1.86),(-.19,2.30,1.48),27),
 'sky':((0,-4.4,1.78),(.8,8.8,6.63),(.34,-4.05,2.04),(1.1,8.8,7.24),34),
 'sign':((1.4,-4.9,1.86),(-2.1,3.05,2.63),(.81,-4.51,1.90),(-2.10,3.05,2.78),34),
 'street':((3.05,-6.09,1.93),(-.43,1.01,1.43),(2.73,-5.5,1.82),(-.12,1.21,1.42),30)}
 e,t,e2,t2,lens=views[v];lens=min(34,lens);cam=camera(sh['camera'],e,t,lens);cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.dof.use_dof=False;camera_path(cam,[(fr,e,t),(en,e2,t2)]);s.camera=cam
 plan={'fps':24,'frames':PLAN['frames'],'shots':[sh]};mark_shots(s,plan);s.frame_start=fr;s.frame_end=sh['frame_out'];s.frame_set(fr)
 # 3D placement proof calculated on rendered scene, and real 13 FK / material / camera constraints.
 support=ground(*hero,3,'Sàn');assert abs(actor.location.z-support)<.035
 assert s.camera is cam and all(actor.pose.bones.get(n) for n in FK)
 assert all(o.data.extrude==0 and o.data.bevel_depth==0 for o in s.objects if o.type=='FONT')
 assert s.render.resolution_x==1080 and s.render.resolution_y==1920 and s.render.fps==24
 qa=dict(shot=sh['shot'],action=a,place=sh['place'],camera=cam.name,lens_mm=lens,foot_ground_error_m=round(abs(actor.location.z-support),5),bones=list(FK),source_assets=[st.UID[k] for k in st.P],hero=sh['actor'],engine=s.render.engine,actual_resolution_pct=s.render.resolution_percentage,frames=[fr,sh['frame_out']])
 # Vérifier le volume devant l’objectif et la trajectoire, pas une image factice.
 from bpy_extras.object_utils import world_to_camera_view
 tests=[]
 for frame in (fr,(fr+en)//2,en):
  s.frame_set(frame);deps=bpy.context.evaluated_depsgraph_get();axis=cam.rotation_euler.to_matrix()@Vector((0,0,-1));hit,xyz,_,_,obj,_=s.ray_cast(deps,cam.location,axis,distance=40)
  firsthit=(xyz-cam.location).length if hit else None
  if hit and firsthit<.1:raise ValueError(f'Objectif obstrué {sh["shot"]} '+obj.name)
  uv=world_to_camera_view(s,cam,actor.location+Vector((0,0,1.25)))
  foot=ground(actor.location.x,actor.location.y,3,'Sàn')
  if abs(actor.location.z-foot)>.036:raise ValueError('Pied hors sol')
  pts=[world_to_camera_view(s,cam,ob.evaluated_get(deps).matrix_world@Vector(c)) for ob in s.objects if ob.parent==actor and ob.type in ('MESH','CURVE') for c in ob.bound_box]
  limits=[round(min(p.x for p in pts),3),round(max(p.x for p in pts),3),round(min(p.y for p in pts),3),round(max(p.y for p in pts),3)] if pts else []
  if v in ('rise','wide') and limits and (limits[0]<-.02 or limits[1]>1.02):raise ValueError(f'{sh["shot"]} biên ngang nhân vật cần chỉnh: {limits}')
  tests.append(dict(frame=frame,hero_bounds_xy=limits,ray_front_m=round(firsthit,3) if hit else None,ray_object=obj.name if hit else None,torso_uv=[round(uv.x,3),round(uv.y,3)],feet_m=round(abs(actor.location.z-foot),5)))
 qa['camera_ground_samples']=tests;qa['cam_eye_z_range_m']=[e[2],e2[2]];qa['fov_vertical_degrees']=round(math.degrees(2*math.atan(36/(2*lens))),2);qa['dof']=cam.data.dof.use_dof
 if v in ('wide','street','side','rise') and (max(e[2],e2[2])>2.01 or qa['dof'] or not 55<=qa['fov_vertical_degrees']<=75):raise ValueError('Camera phố không được thành phố tí hon')
 qa['visual_review']='required: ray checks do not establish artistic approval';s.frame_set(fr)
 return s,sh,qa
def main():
 p=argparse.ArgumentParser();p.add_argument('--shots',required=True);p.add_argument('--mode',choices=['stills','hero','hook','final'],required=True);p.add_argument('--out',required=True);p.add_argument('--frame-limit',type=int,default=0);args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
 for i in map(int,args.shots.split(',')):
  s,sh,audit=buildshot(i,args.mode!='final');a,b=sh['frame_in'],sh['frame_out'];fs=[(a+b)//2] if args.mode=='hero' else [a,(a+b)//2,b] if args.mode=='stills' else list(range(a,min(b,args.frame_limit or b)+1))
  if not fs:continue
  pref=out/(sh['shot'] if args.mode in ('stills','hero') else 'frames');pref.mkdir(exist_ok=True)
  for f in fs:
   s.frame_set(f);s.render.filepath=str(pref/f'{f:06d}.png');bpy.ops.render.render(write_still=True)
  audit['rendered']=fs; audit['hashes']={str(f):hashlib.sha256((pref/f'{f:06d}.png').read_bytes()).hexdigest() for f in fs};(out/(sh['shot']+'-qa.json')).write_text(json.dumps(audit,ensure_ascii=False,indent=2));print('EP03_PASS',sh['shot'],len(fs),flush=True)
if __name__=='__main__':main()

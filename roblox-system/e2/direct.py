"""Resolve a measured episode clause to a real Blender set, camera and deliberate acting.
Frame indices are locally rebased for shot batches but carry their original global span."""
import argparse,json,math,sys,os
from pathlib import Path
import hashlib
BASE=Path(__file__).resolve().parent;sys.path.insert(0,str(BASE))
from places import *
from direction import apply_direction
from bpy_extras.object_utils import world_to_camera_view
from rigs import attach_prop
def addprop(arm,kind):
 at=arm.matrix_world@arm.pose.bones['Hand.R'].tail;ma=mat('Real brass patina','#d1a653',.27,.65)
 if kind=='knob':
  ob=sphere('Held brass knob',at,(.079,.068,.079),ma);attach_prop(arm,ob);return ob
 elif kind=='phone':
  ob=block('Handheld radio',(.104,.031,.195),at,mat('Dark radio','#383e45'),bev=.018);attach_prop(arm,ob);return ob
 elif kind=='pastries':
  for side in ('R','L'):
   pos=arm.matrix_world@arm.pose.bones['Hand.'+side].tail;pos.z-=.13
   ob=block('Kraft bakery bag',(.23,.17,.31),pos,mat('Kraft bag','#ba8c61'),bev=.012);attach_prop(arm,ob,'Hand.'+side)
   for i in [-1,1]:
    ob=sphere('Baked rolls',pos+Vector((i*.053,0,.17)),(.046,.054,.085),mat('Golden bread','#bf793c'));attach_prop(arm,ob,'Hand.'+side)
def cast(name,x,y,yaw,color,n=60,gesture='listen',walk=None,up=.6,scale=1):
 z=ground(x,y,z_start=up,collection_name=G);rig=actor(name,(x,y,z),color,yaw);rig.scale=(scale,)*3
 points=[1,max(2,n//3),max(3,2*n//3),n];location=Vector((x,y,z))
 for i,fr in enumerate(sorted(set(points))):
  vals={'Head':(-2+3*math.sin(i),(-8 if i<2 else 5),-1),'Upperarm.R':(5+2*math.sin(i),0,-6),'Upperarm.L':(4-3*math.sin(i),0,5)}
  if gesture=='point':vals.update({'Upperarm.R':(60+8*math.sin(i),-2,1),'Lowerarm.R':(12,0,0)})
  if gesture=='offer':vals.update({'Upperarm.R':(47+5*math.sin(i),0,-3),'Lowerarm.R':(22,0,0),'Upperarm.L':(23,0,4)})
  if gesture=='phone':vals.update({'Upperarm.R':(48,-15,-8),'Lowerarm.R':(79,0,-9)})
  if gesture=='carry':vals.update({'Upperarm.R':(18,0,-7),'Upperarm.L':(18,0,7)})
  if gesture=='think':vals.update({'Upperarm.R':(34,0,1),'Lowerarm.R':(69,-8,-2),'Head':(8,9,0)})
  if walk:
   frac=(fr-1)/max(1,n-1);xx=x+walk[0]*frac;yy=y+walk[1]*frac;zz=ground(xx,yy,z_start=up,collection_name=G)
   vals.update({'Upperleg.R':(18*math.sin(i*2.3),0,0),'Upperleg.L':(-18*math.sin(i*2.3),0,0),'Upperarm.R':(-12*math.sin(i*2.3),0,-3),'Upperarm.L':(12*math.sin(i*2.3),0,3)});loc=(xx,yy,zz)
  else:loc=location
  pose(rig,fr,vals,loc)
 return rig
def pick_cam(shot,focus,eye,n,lens):
 target=Vector(focus);eye=Vector(eye)
 # The human-scale revision applies to *every* place. First change height, not merely focal length.
 # A real person can look up at a tall clock or down at a knob; the camera itself must not hover.
 try:standing=ground(eye.x,eye.y,z_start=6.0,collection_name=G)
 except ValueError:standing=0.0
 eye.z=standing+1.54;lens=max(25,min(35,lens))
 d=(target-eye).normalized();right=d.cross(Vector((0,0,1))).normalized();dist=(target-eye).length
 amount={'push':.12,'pull':-.10,'track':.04,'truck':.05,'arc':.04,'dolly':.14,'reveal':.05,'rack':.03,'match':0}.get(shot['move'],.04);side={'arc':.085,'track':.065,'truck':.105,'reveal':.11}.get(shot['move'],.018)
 cam=camera('EP2_CAM_'+shot['shot'],eye,target,lens);cam.data.dof.use_dof=False;last=eye+d*amount*dist+right*side*dist
 try:last.z=ground(last.x,last.y,z_start=6,collection_name=G)+1.54
 except ValueError:last.z=eye.z
 camera_path(cam,[(1,eye,target),(max(2,n),last,target+right*.02*dist)]);return cam
def bgfloor():surface('Main room floor',(0,-1.9,.32),18,14,mat('Hall plank','#ae845b'),2,G)
def stage(sh,n):
 loc=sh['stage'];k=sh['setup'];part=int(json.loads((BASE/'cue/segments.json').read_text())['segments'][int(sh['sentence'][1:])-1]['paragraph']);actors=[];focus=(0,1,1.3);eye=(-2,-3,1.8);lens=32;s=bpy.context.scene
 def person(*args,**kw):
  r=cast(*args,n=n,**kw);actors.append(r);return r
 if loc=='station' or loc=='home':
  from human_scale import scaled_station
  st=scaled_station()
  if os.getenv('EP02_PRODUCTION')=='1':
   import golden_station as gold
   sky=Path(os.environ['EP02_GOLDEN_SKY']);assert hashlib.sha256(sky.read_bytes()).hexdigest()=='fd94c84997b8a3c353b62c2125a9b44e19509956986a126e472684432a02d798'
   gold.illum(s,st,sky);wood=gold.details(Path(os.environ['EP02_WORK_TEXTURES']));gold.correction(wood)
   # Latest direction: local original enamel contrast, never a uniform post-grade. Wood/photo brick retain their source texture.
   for ob in bpy.data.objects:
    if ob.name.startswith('Platform number mount'):ob.data.materials[0]=mat('Oat enamel number badge','#ddbc77',.56,.07)
    elif ob.name.startswith('Folded drip edge'):ob.data.materials[0]=mat('Deep desaturated mineral eave','#526963',.61,.24)
  else:settinglight(s,loc)
  door=doorway();station_additions(k,part)
  if loc=='home':
   minh=person('MINH',.85,-5.56,0,'#c96837',gesture='offer' if k!='gift' else 'listen')
   if k=='gift':
    mom=person('MẸ',-.61,-5.45,-72,'#528a77',gesture='offer',scale=1.04);addprop(mom,'knob')
    focus=(-.06,-5.4,1.46);eye=(-.7,-7.9,1.98);lens=36
   elif k=='visit':
    binh=person('BÌNH',-.65,-5.45,-66,'#587b99',gesture='carry');addprop(binh,'pastries');focus=(-.3,-5.5,1.38);eye=(-1.0,-8.65,1.93)
   else:
    focus=(.30,-4.9,1.55);eye=(-.63,-7.69,1.83);lens=34
    for f,ang in [(1,0),(max(2,n//3),0),(n,96 if k not in ('both','reverse') else 48)]:door.rotation_euler.z=RAD(ang);door.keyframe_insert('rotation_euler',frame=f)
   return focus,eye,lens,actors
  if k in ('openwide','queue','last','unhook','warehouse'):
   origin,knob=portal_station(n,k);px,py,z=origin
   if k in ('last','queue','openwide'):
    for j in range(3 if k=='queue' else 2):person(['MINH','BÌNH','LỚP 1A'][j],px+1.04+j*.68,py+.19+(j%2)*.23,155-j*13,['#c96837','#537fa4','#d5a246'][j],walk=(.65,-.21),scale=1 if j<2 else .8)
   else:
    boy=person('MINH',px-.82,py-.59,-45,'#c96837',gesture='offer')
    if k=='unhook':addprop(boy,'knob')
   focus=(px,py,1.58);eye=(px-1.32,py-3.06,1.85);lens=35
  elif k in ('arrival','rails','light-snow','spring','amber'):
   focus=(.40,7.25,3.40);eye=(5.9,-.4,2.25);lens=31
   if k=='arrival':
    eye=(-5.96,3.64,1.89);focus=(5.67,9.57,2.20);lens=26
    if os.getenv('EP02_PRODUCTION')!='1':person('MINH',-3.69,4.77,-61,'#a95331',walk=(.55,.04))
   if k=='rails':
    person('MINH',-3.14,4.81,-61,'#a95331',walk=(.48,.04));eye=(-5.76,4.11,1.89);focus=(6.92,5.64,2.21);lens=26
  elif k in ('clock','clockwork'):
   focus=((-2.20,5.45,2.90) if os.getenv('EP02_PRODUCTION')=='1' else (-2.05,5.423,2.88));eye=(-2.9,3.55,2.89);lens=46
   if k=='clockwork':
    hand=[x for x in bpy.data.objects if x.name.startswith('Stopped at 4:20')][-1];pivot=empty('Clock works again',(-2.05,5.48,2.90));bpy.context.view_layer.update();parent(hand,pivot);pivot.rotation_euler.y=0;pivot.keyframe_insert('rotation_euler',frame=1);pivot.rotation_euler.y=RAD(12);pivot.keyframe_insert('rotation_euler',frame=n)
  elif k=='sign':
   focus=((1.313,6.105,2.03) if os.getenv('EP02_PRODUCTION')=='1' else (1.40,5.78,2.02));eye=(.62,3.16,2.13);lens=31
  elif k in ('grandpa','timetable','route','closed','call','help'):
   if k=='timetable':focus=(-3.70,6.67,2.10);eye=(-4.0,3.77,2.16);lens=39
   elif k in ('route','help','call'):focus=(5.70,5.87,1.80);eye=(3.85,2.20,2.21)
   else:focus=(-3.62,5.18,1.49);eye=(-5.76,2.48,1.97);lens=32
   if k=='grandpa':
    person('ÔNG',-3.75,5.18,150,'#5c8276',gesture='point',walk=(.5,.10));person('MINH NHỎ',-2.95,5.13,143,'#c96837',walk=(.5,.10),scale=.83)
   elif k=='call':
    guard=person('BẢO VỆ',5.72,5.02,153,'#626e76',gesture='phone');addprop(guard,'phone')
   elif k=='help':
    person('BÌNH',5.15,5.33,154,'#537fa4',gesture='offer');person('BÉ',5.72,4.91,171,'#d9a74a',scale=.76)
  elif k in ('pastries','binh','teacher','question','answer'):
   p=person('MINH',-.12,5.19,155,'#c96837',gesture='point' if k=='answer' else 'listen')
   if k in ('pastries','binh'):
    b=person('BÌNH',.74,5.28,157,'#537fa4',gesture='carry');addprop(b,'pastries')
   else:person('CÔ',.83,5.28,-136,'#578a78',gesture='offer',scale=1.07)
   focus=(.32,5.24,1.74);eye=(-1.16,2.76,1.92);lens=39
  elif k=='rescue':focus=(-6.7,5.3,1.40);eye=(-9.8,.00,2.62);lens=32
  else:
   # Class-to-platform transition/farewell. Groups staggered in depth with real foot contact.
   for j in range(4 if k in ('queue','openwide') else 2):
    person(['MINH','BÌNH','LỚP 1A','LỚP 1B'][j],-1.05+.77*j,4.5+.23*(j%2),130+j*10,['#c96837','#537fa4','#d5a246','#608e73'][j],walk=(.55,.38) if k in ('queue','openwide','last') else None,scale=1 if j<2 else .81)
   focus=(.27,4.95,1.55);eye=(-1.82,2.25,2.02);lens=33
 elif loc=='school':
  seats,gate=school(k=='snowdesks');settinglight(s,'school-cold' if part>=12 else 'school')
  if os.getenv('EP02_REPAIR_SCHOOL')=='1':
   from school_repair import apply as fix_source_shell
   fix_source_shell()
   if k=='snowdesks' and os.getenv('EP02_REPAIR_SNOW')=='1':
    from snow_contact import apply as fix_table_snow
    fix_table_snow()
  if k in ('portal','click','knob'):
   a=person('MINH',-.12,-2.47,168,'#c96837',gesture='offer');addprop(a,'knob');focus=(-.37,-3.54,1.07);eye=(.96,-1.33,1.63);lens=38
   if k=='portal':
    for f,ang in [(1,0),(n//2,0),(n,-63)]:gate.rotation_euler.z=RAD(ang);gate.keyframe_insert('rotation_euler',frame=f)
  elif k=='snowdesks':focus=(3.70,3.56,1.35);eye=(-1.45,-2.39,2.52);lens=29
  else:
   pos=[(4.22,-2.31,4,'#578a78','CÔ'),(2.12,-.75,-157,'#c96837','MINH'),(5.63,-.57,157,'#537fa4','BÌNH')]
   if k in ('classmates','cold','crowd'):pos.extend([(1.64,1.67,132,'#c8a64b','AN'),(4.60,2.63,-150,'#9994aa','LINH')])
   for i,(x,y,a,c,name) in enumerate(pos):person(name,x,y,a,c,gesture='point' if k in ('teacher','classmates','heater') and i==0 else 'think' if k in ('cold','minh') and i==1 else 'listen',scale=1.05 if i==0 else 1)
   if k=='teacher':focus=(4.22,-2.31,1.43);eye=(2.19,.63,1.95)
   elif k in ('minh','binh'):focus=(2.12,-.75,1.35) if k=='minh' else (5.63,-.57,1.35);eye=(focus[0]-.68,focus[1]-2.30,1.68);lens=41
   else:focus=(3.70,-.55,1.40);eye=(.56,3.35,2.82);lens=29
 elif loc=='mountain':
  if k=='valley':valley();focus=(.2,7.5,2.4);eye=(-7.4,-8.8,7.8);lens=29
  else:
   fl=mountain();fl.keyframe_insert('location',frame=1);fl.location=(.28,.08,-.86);fl.keyframe_insert('location',frame=n)
   if k=='bus':focus=(.4,4.5,1.35);eye=(-3.9,-1.31,2.07);lens=31
   elif k=='avalanche':focus=(1.23,11.77,1.31);eye=(5.5,4.2,3.59);lens=33
   else:focus=(-1.1,11.0,1.9);eye=(-7.30,-3.40,4.10);lens=29
  settinglight(s,'mountain')
 elif loc=='bakery':
  if os.getenv('EP02_REPAIR_BAKERY')=='1':
   from bakery_repair import newstage
   return newstage(n,person)
  obs=bakery();settinglight(s,loc);focus=(0,2.45,1.8);eye=(-3.8,-3.6,2.55);lens=31
 elif loc=='golf':
  golf();settinglight(s,loc);person('ÔNG HÀNG XÓM',.72,2.01,166,'#598272',gesture='point');focus=(.30,2.6,1.24);eye=(-2.07,-1.65,1.73);lens=32
 elif loc=='game':
  gaming_room();settinglight(s,loc)
  if k!='contrast':person('BÌNH',.46,1.05,-41,'#537fa4',gesture='offer')
  focus=(-.23,1.96,1.38);eye=(-1.62,-.92,1.74);lens=36
 elif loc=='icecream':
  icecream();settinglight(s,'icecream');focus=(0,1.61,1.21);eye=(-1.44,-1.46,1.79);lens=35
 elif loc=='snowhome':
  valley();settinglight(s,'snowhome');focus=(-1.4,4.0,2.0);eye=(-4.64,-.82,2.29);lens=35
 else:raise ValueError(loc)
 return focus,eye,lens,actors

def do(args):
 master=json.loads((BASE/'cue/plan.json').read_text());directed=apply_direction(master);sh=directed[args.shot-1];n=sh['frame_out']-sh['frame_in']+1;assert 1<=args.shot<=59
 if args.mode=='final' and not args.approval:raise ValueError('User approval of the hero/voice/place and passing still QA is required; e2 approval record missing.')
 bpy.ops.wm.read_factory_settings(use_empty=True);M.clear();s=bpy.context.scene;render_settings(s,args.mode!='final');s.render.use_overwrite=False;s.render.use_placeholder=False
 if args.mode=='final' and os.getenv('EP02_PRODUCTION')=='1':
  # Real native pixels, 24 real Blender frames/sec. The golden already passed at 2 samples without SSR; use 4 samples native.
  s.eevee.taa_render_samples=4;s.eevee.use_raytracing=False;s.render.use_motion_blur=False
 focus,eye,lens,actors=stage(sh,n)
 if sh['setup']=='arrival' and os.getenv('EP02_PRODUCTION')=='1':
  cam=camera('EP02 GOLDEN same station',eye,focus,26);cam.data.dof.use_dof=False;camera_path(cam,[(1,eye,focus),(n,(-5.64,3.65,1.89),(5.98,9.58,2.20))])
 else:cam=pick_cam(sh,focus,eye,n,lens)
 s.camera=cam;plan={'fps':24,'frames':n,'shots':[{'shot':sh['shot'],'camera':cam.name,'frame_in':1}]};mark_shots(s,plan);args.out.mkdir(parents=True,exist_ok=True)
 qa={'shot':sh,'global_frame_in':sh['frame_in'],'global_frame_out':sh['frame_out'],'frame_count':n,'focus':list(focus),'eye_at_first':list(cam.location),'focal_mm':cam.data.lens,'optics':'human standing footprint plus 1.54m, perspective, no DOF or tilt-shift','blender':bpy.app.version_string,'engine':s.render.engine,'actors':[a.name for a in actors],'samples':[]};skips=tuple(c.name for c in bpy.data.collections if c.name.startswith('Actor • '))
 for f in sorted(set((1,max(1,n//2),n))):
  s.frame_set(f);v=world_to_camera_view(s,cam,Vector(focus));vis=camera_clear(cam,Vector(focus),skips)
  di=Vector(focus)-cam.location;hit=s.ray_cast(bpy.context.evaluated_depsgraph_get(),cam.location,di.normalized(),distance=di.length);first=hit[4].name if hit[0] else None
  intended={'arrival':('Platform clock post','Clock','Station enamel','Functional station','Station iron','EP02 • Nieborowice'),'clock':('Clock','Stopped at','Hour mark','Platform clock'), 'clockwork':('Clock','Stopped at','Hour mark','Platform clock'), 'sign':('Functional station board','Station enamel','Printed cream border','ĐỘ CAO','GA ĐÈO'), 'warehouse':('Swinging warehouse door','Warehouse panel',),'valley':('EP2 • Valley house',),'bus':('EP02 • School bus',),'snowroad':('Snow drifts',),'avalanche':('Snow drifts',),'darkcase':('Gelato crest',),'window':('EP2 • Valley house 0',),'rescue':('EP02 • Rescue car',)}
  surface_seen=bool(first and any(first.startswith(k) for k in intended.get(sh['setup'],())))
  qa['samples'].append({'f':f,'center_uv':[round(v.x,3),round(v.y,3)],'visibility_ray_to_center':vis,'first_surface':first,'expected_subject_surface':surface_seen,'camera_path_clear_to_subject':bool(vis or surface_seen)})
  if args.mode=='stills':
   s.render.filepath=str(args.out/(sh['shot']+'-'+str(f).zfill(4)+'.png'));bpy.ops.render.render(write_still=True)
 (args.out/(sh['shot']+'.json')).write_text(json.dumps(qa,ensure_ascii=False,indent=2))
 if args.mode in ('motion','final'):
  first=getattr(args,'first',None) or 1;last=getattr(args,'last',None) or n
  if not 1<=first<=last<=n:raise ValueError('Frame chunk outside the approved shot')
  s.frame_start=first;s.frame_end=last;s.render.filepath=str(args.out/(sh['shot']+'-f_'));bpy.ops.render.render(animation=True)
 print('EP02_STAGED',sh['shot'],sh['setup'],n,qa['samples'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--shot',type=int,required=True);p.add_argument('--mode',choices=['check','stills','motion','final'],default='check');p.add_argument('--out',type=Path,required=True);p.add_argument('--first',type=int);p.add_argument('--last',type=int);p.add_argument('--approval',action='store_true',help='Only after actual approval, logged per episode');do(p.parse_args(sys.argv[sys.argv.index('--')+1:]))

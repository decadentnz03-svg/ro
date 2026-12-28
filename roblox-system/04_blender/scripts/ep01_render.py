"""Render independent EP01 frame function, word clock, QA, preview and shard output."""
import argparse,bisect,bpy,json,math,random,sys,time,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ep01_world as W
import ep01_production as PROD
from ep01_plan import CAM,A
from common import ROOT,camera_clear,material,collection,ground
from public_r6 import set_actor
from build_full import render_settings
PLAN=None;SHOTS=[];STARTS=[];RAIN=None;RAIN_DEF=[]
def ease(t):return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def progress(f,aa,bb):return max(0.,min(1.,(f-aa)/max(1,bb-aa)))
def shotframe(key):return next(s['frame_in'] for s in SHOTS if s['shot']==key)
def getshot(f):return SHOTS[max(0,bisect.bisect_right(STARTS,f)-1)]
def orient(loc,target):
 d=Vector(target)-Vector(loc);return math.degrees(math.atan2(-d.x,d.y))
def move_group(name,delta,visible=True):
 for o,m in W.DYNAMIC[name]:
  o.matrix_world=Matrix.Translation(Vector(delta))@m;o.hide_render=not visible
def pose(action,phase,role):
 s=math.sin(phase*2*math.pi)
 if action in ('walk','giantwalk'):
  return {'Upperleg.L':(26*s,0,0),'Upperleg.R':(-26*s,0,0),'Upperarm.L':(-21*s,0,4),'Upperarm.R':(21*s,0,-4),'Lowerleg.L':(7*max(0,s),0,0),'Lowerleg.R':(7*max(0,-s),0,0),'Head':(1.5*s,0,0)}
 if action=='sit':return {'Upperleg.L':(-82,0,0),'Upperleg.R':(-82,0,0),'Lowerleg.L':(82,0,0),'Lowerleg.R':(82,0,0),'Upperarm.L':(4,0,4),'Upperarm.R':(4,0,-4),'Head':(2*s,2*s,0)}
 if action=='giantcrouch':return {'Upperleg.L':(-53,0,0),'Upperleg.R':(-53,0,0),'Lowerleg.L':(68,0,0),'Lowerleg.R':(68,0,0),'Upperarm.L':(-20,0,24),'Upperarm.R':(-20,0,-24),'Lowerarm.L':(-23,0,8),'Lowerarm.R':(-23,0,-8),'Head':(12,0,0)}
 if action=='lift':return {'Upperarm.L':(-52,0,24),'Upperarm.R':(-52,0,-24),'Lowerarm.L':(-42,0,8),'Lowerarm.R':(-42,0,-8),'Head':(8,0,0),'Upperleg.L':(8*s,0,0),'Upperleg.R':(-8*s,0,0)}
 if action=='repair':return {'Head':(12,-8,0),'Upperarm.R':(-38+7*s,0,-22),'Lowerarm.R':(-45,0,0),'Upperarm.L':(-25,0,16)}
 if action=='gesture':return {'Upperarm.L':(-28+9*s,0,18),'Lowerarm.L':(-26,0,0),'Head':(2*s,6*s,0),'Upperarm.R':(-5,0,-4)}
 if action=='lookdown':return {'Head':(24,0,0),'Upperarm.R':(-18,0,-6)}
 if action=='nod':return {'Head':(10*s,0,0),'Upperarm.L':(0,0,5)}
 return {'Head':(1.8*s,3*s,0),'Upperarm.L':(2*s,0,3),'Upperarm.R':(-2*s,0,-3)}
def init_rain():
 global RAIN,RAIN_DEF
 m=material('Soft rain','#b9d0de',.48);m.surface_render_method='DITHERED';m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.38
 rng=random.Random(501);RAIN_DEF=[(rng.uniform(-7,7),rng.uniform(1,14),rng.uniform(0,9),rng.uniform(.12,.33)) for _ in range(150)]
 v=[(0,0,0)]*(len(RAIN_DEF)*4);faces=[(i*4,i*4+1,i*4+2,i*4+3) for i in range(len(RAIN_DEF))]
 me=bpy.data.meshes.new('Rain streaks mesh');me.from_pydata(v,[],faces);me.update();RAIN=bpy.data.objects.new('Original gentle rain streaks',me);collection('Effects').objects.link(RAIN);me.materials.append(m)
def rain_frame(f,eye,target,on):
 RAIN.hide_render=not on
 if not on:return
 eye=Vector(eye);fw=(Vector(target)-eye).normalized();side=fw.cross(Vector((0,0,1))).normalized()
 for i,(x,y,z,le) in enumerate(RAIN_DEF):
  p=eye+side*x+fw*y+Vector((0,0,((z-f*.21)%9)-3))
  for j,delta in enumerate([side*(-.008),side*.008,side*.023+Vector((0,0,le)),side*.007+Vector((0,0,le))]):RAIN.data.vertices[i*4+j].co=p+delta
 RAIN.data.update()
def gym_delta(f):
 t0=shotframe('L050');t1=shotframe('L051');t2=shotframe('L052');t3=shotframe('L053');t4=shotframe('L054')
 end=W.GYM_SAFE-W.GYM_BASE
 if f<t0:return Vector((0,0,0))
 if f<t1:return Vector((.027*math.sin(f*1.3),.023*math.cos(f*1.2),.014*math.sin(f*2.6)))
 if f<t2:return Vector((0,0,8.3*ease(progress(f,t1,t2))))
 if f<t3:
  t=ease(progress(f,t2,t3));return Vector((end.x*t,end.y*t*.82,8.3+1.1*t))
 if f<t4:
  t=ease(progress(f,t3,t4));return Vector((end.x,end.y*(.82+.18*t),lerp(9.4,end.z,t)))
 return end
def water_height(f):
 pts=[('L001',-.60),('L018',-.6),('L022',.68),('L025',.72),('L029',.94),('L043',1.08),('L047',1.28),('L054',1.79)]
 for (s,a),(t,b) in zip(pts,pts[1:]):
  fa,fb=shotframe(s),shotframe(t)
  if f<fb:return lerp(a,b,progress(f,fa,fb))
 return pts[-1][1]
def apply_frame(s,cam,f,update=True):
 sh=getshot(f);key=sh['shot'];n=int(key[1:]);t=progress(f,sh['frame_in'],sh['frame_out']);mood=sh['mood'];eye,target,lens,relative=CAM[sh['camera_key']]
 eye=Vector(eye);target=Vector(target);delta=gym_delta(f)
 # Ease player-camera glide instead of arbitrary lens zoom.
 side=(target-eye).normalized().cross(Vector((0,0,1))).normalized()
 if sh['frame_out']-sh['frame_in']>16:eye+=side*((ease(t)-.5)*.36)
 if relative:eye+=delta;target+=delta
 if key=='L051':target+=delta*.67;eye+=Vector((0,delta.y*.24,delta.z*.26))
 if key=='L052':target+=Vector((0,delta.y*.50,delta.z*.32));eye+=Vector((0,delta.y*.37,delta.z*.24))
 cam.location=eye;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.camera=cam
 # Exact same geometry reused by cut, not copied still/AI background.
 W.DYNAMIC['water'].location.z=water_height(f)
 hide=n>=9;move_group('cinema_low',(0,0,0),not hide);move_group('cinema_high',(0,0,0),hide)
 if n<3:demo=Vector((0,0,0))
 elif n<=4:
  a=progress(f,shotframe('L003'),shotframe('L005'));demo=Vector((0,20*ease(a),6.8*ease(a)))
 else:demo=Vector((0,0,0))
 move_group('demo_house',demo,n<=4)
 move_group('gym',delta,True)
 W.DYNAMIC['gym_window_wall'].hide_render=sh['camera_key'] in ('balcony','viewhill','giantwindow')
 clock=W.DYNAMIC['clock'];val='09:40' if n<29 else '09:55' if n<47 else '10:00'
 if clock.data.body!=val:clock.data.body=val
 W.set_lighting(mood,eye,target,n>=47 and n<54,flash=.9 if n==33 and t<.22 else 0)
 if n==46:
  lights=sorted((o for o,e in W.LIGHTS.values() if o.name.startswith('Gym')),key=lambda o:o.name)
  for i,o in enumerate(lights):
   if i<len(lights)*t:o.data.energy=0
  gm=bpy.data.materials.get('Gym golden window interior')
  if gm:gm.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=1.3*(1-t)
 rain_frame(f,eye,target,n>=22 and n<54 and mood=='storm')
 # Visibility and pose reset each frame. All actors use the 13 named FK bones, with actual raycast anchors.
 visible={a[0] for a in sh['cast']}
 for role,actor in W.ACTORS.items():
  if role not in visible:
   for o in actor[2].all_objects:
    if o is not None:o.hide_render=True
 for role,anchor,expression,action in sh['cast']:
  a=W.ACTORS[role];p=W.MARKS[anchor].copy()
  if anchor.startswith('gym_'):p+=delta
  if role=='GIANT':
   if n<=2:p=Vector((-48+8*t,-8.8,.13))
   elif n<=4:p=Vector((-43,-15+demo.y*.72,.15))
   elif 48<=n<=50:p=Vector((13,-16.7,-2.15))+PROD.GYM_D
   elif n>=51:p=W.GYM_BASE+Vector((-2.0,8+delta.y,delta.z*.55)) ;p.z=max(.15, W.hill(p.x,p.y))
  if action=='walk':
   p.y-=.9*ease(t);p.z=ground(p.x,p.y,z_start=p.z+1.5,collection_name=W.GROUND)+.012
  if action=='sit':p.z-=.32
  he=orient(p,eye)
  if action=='walk':he=180 if n==23 else he
  if action=='sit':he=he+52 if int(role[1:])%2 else he-30
  if role=='GIANT' and n<=2:he=-90
  elif role=='GIANT' and 48<=n<=50:he=180
  pv=pose(action,f/22+(sum(ord(c) for c in role)%7)*.16,role)
  set_actor(a,p,he,expression,pv,True)
 # Backpacks and rescue light remain fixed real props; crowd on ridge visible only in wide final.
 if n in (55,56,57,58,59):
  for i in range(8):
   role='C%d'%i
   if role in visible:continue
   p=W.MARKS['ridge_crowd%d'%i];set_actor(W.ACTORS[role],p,orient(p,eye),'smile',pose('idle',f/40+i*.1,role),True)
 if update:bpy.context.view_layer.update()
 return sh
def actor_box(scene,cam,role):
 arm,face,col=W.ACTORS[role];pts=[]
 for o in col.all_objects:
  if o is None or o.type!='MESH' or o.hide_render:continue
  for p in o.bound_box:pts.append(world_to_camera_view(scene,cam,o.matrix_world@Vector(p)))
 if not pts:return {}
 lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)]
 area=(hi[0]-lo[0])*(hi[1]-lo[1]);visible=max(0,min(1,hi[0])-max(0,lo[0]))*max(0,min(1,hi[1])-max(0,lo[1]))/max(1e-9,area)
 return {'bbox':[round(x,4) for x in lo[:2]+hi[:2]],'visible_fraction':round(visible,4),'front':hi[2]>0}
def visible_los(s,cam,target,skip):
 deps=bpy.context.evaluated_depsgraph_get();pos=cam.location.copy();d=Vector(target)-pos;u=d.normalized()
 for _ in range(100):
  hit,loc,_,_,ob,_=s.ray_cast(deps,pos,u,distance=(Vector(target)-pos).length)
  if not hit:return True
  if (Vector(target)-loc).length<.05:return True
  if ob.hide_render or any(c.name in skip for c in ob.users_collection):pos=loc+u*.04;continue
  return False
 return False
def qa_frame(s,cam,f):
 sh=apply_frame(s,cam,f);role=sh.get('qa_target');warnings=[];box=None;clear=None
 if role:
  arm=W.ACTORS[role][0];target=arm.location+Vector((0,0,.60*max(1.5,arm.scale.z*1.8)));clear=visible_los(s,cam,target,tuple(a[2].name for a in W.ACTORS.values()))
  box=actor_box(s,cam,role)
  if not clear:warnings.append('Actor sightline occluded')
  if not box or box['visible_fraction']<.94 or not box['front']:warnings.append('Actor clipped/behind')
 return {'frame':f,'shot':sh['shot'],'camera':sh['camera_key'],'role':role,'clear':clear,'box':box,'warnings':warnings,'mood':sh['mood'],'purpose':sh['action']}
def main():
 global PLAN,SHOTS,STARTS
 p=argparse.ArgumentParser();p.add_argument('--plan',type=Path,default=ROOT/'episode01/cache/plan.json');p.add_argument('--out',type=Path,required=True);p.add_argument('--mode',choices=['check','stills','motion','shard'],required=True);p.add_argument('--start',type=int,default=1);p.add_argument('--end',type=int,default=1);p.add_argument('--quality',choices=['draft','review','final','production'],default='draft');p.add_argument('--quick-check',action='store_true');p.add_argument('--batch',action='store_true',help='Native Blender animation render; benchmark before final use.');p.add_argument('--sample-shots',nargs='*',default=['L005','L011','L024','L034','L055']);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 PLAN=json.loads(a.plan.read_text());SHOTS=PLAN['shots'];STARTS=[x['frame_in'] for x in SHOTS]
 s,cam=W.build();production=PROD.apply(s,cam,CAM);print('EP01_BUILT',len(bpy.data.objects),len(W.ACTORS),len(W.MARKS),flush=True);init_rain();render_settings(s,a.quality!='final');s.frame_start=1;s.frame_end=PLAN['frames'];s.render.fps=PLAN['fps']
 s.render.resolution_percentage={'draft':25,'review':60,'final':100,'production':100}[a.quality];s.eevee.taa_render_samples={'draft':2,'review':8,'final':16,'production':8}[a.quality];s.eevee.use_raytracing=a.quality=='final';s.render.use_persistent_data=True;s.render.use_placeholder=False
 s.render.use_motion_blur=a.quality=='final';s.render.film_transparent=False
 out=a.out
 if out.exists():raise FileExistsError(out)
 out.mkdir(parents=True);qa=[];render_t0=time.monotonic()
 selected=[sh for sh in SHOTS if sh['shot'] in a.sample_shots]
 frames=[(x['frame_in']+x['frame_out'])//2 for x in selected]
 if a.mode=='check':
  for sh in (selected if a.quick_check else SHOTS):
   for f in sorted(set([sh['frame_in'],(sh['frame_in']+sh['frame_out'])//2,sh['frame_out']])):qa.append(qa_frame(s,cam,f))
 elif a.mode=='stills':
  for f in frames:
   q=qa_frame(s,cam,f);qa.append(q);path=out/(q['shot']+'.png');s.render.filepath=str(path);bpy.ops.render.render(write_still=True);q['sha256']=hashlib.sha256(path.read_bytes()).hexdigest();print('STILL',json.dumps(q),flush=True)
 else:
  if a.start<1 or a.end>PLAN['frames'] or a.end<a.start:raise ValueError('Incorrect shard frame range')
  if a.batch:
   # Pure frame state via native Blender animation. Same renderer/settings, no switch.
   s.frame_start=a.start;s.frame_end=a.end;s.render.filepath=str(out/'f_######')
   def frame_handler(scene,*_):
    apply_frame(scene,cam,scene.frame_current,update=False)
   bpy.app.handlers.frame_change_pre.append(frame_handler)
   try:
    s.frame_set(a.start);bpy.ops.render.render(animation=True)
   finally:bpy.app.handlers.frame_change_pre.remove(frame_handler)
   missing=[f for f in range(a.start,a.end+1) if not (out/('f_%06d.png'%f)).is_file() or (out/('f_%06d.png'%f)).stat().st_size<32]
   if missing:raise RuntimeError('Native animation missing/placeholder frames: '+str(missing[:12]))
  else:
   for f in range(a.start,a.end+1):
    sh=apply_frame(s,cam,f);s.render.filepath=str(out/('f_%06d.png'%f));bpy.ops.render.render(write_still=True)
    if f in (a.start,a.end) or f%24==0:print('FRAME',f,sh['shot'],flush=True)
  for f in sorted(set([a.start,(a.start+a.end)//2,a.end])):qa.append(qa_frame(s,cam,f))
 report={'engine':s.render.engine,'fps':s.render.fps,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'samples':s.eevee.taa_render_samples,'raytrace':s.eevee.use_raytracing,'frames_total':PLAN['frames'],'shot_count':len(SHOTS),'mode':a.mode,'production':production,'objects':len(bpy.data.objects),'meshes':len(bpy.data.meshes),'anchors':{k:list(v) for k,v in W.MARKS.items()},'checks':qa,'warnings':sum(len(r['warnings']) for r in qa),'elapsed_after_build_sec':time.monotonic()-render_t0,'quality':a.quality}
 (out/'qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('EP01_QA',json.dumps({k:v for k,v in report.items() if k not in ('anchors','checks')}),flush=True)
if __name__=='__main__':main()

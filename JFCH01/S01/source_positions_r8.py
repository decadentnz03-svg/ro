"""Owner-directed source relative actor placements and expression/pose camera review; no render."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
p=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene;O=bpy.data.objects
src=Path(bpy.data.filepath);brother_only='--brother-only' in sys.argv;assert hashlib.sha256(src.read_bytes()).hexdigest()==('a5263c47fafd95968b3199cf871d79750eacbb616f2c79b01f43edd7fea150bb' if brother_only else '0fdf38a09ca18d888157b07bd57ee43ca756b05d02c2751b0f3f6026f8b500dd')
# Source f158-199 explicitly has younger boy's back foreground while Mom hands to Uncle.
# Source hard cut changes view from reaction row to the handoff; same already-authenticated Brother role.
B=O['Brother'];Bhead=O['Brother Head']
for f in range(79,101):
 s.frame_set(f);u=(f-79)/21
 B.location=(-1.08,-1.58,2.04);B.rotation_euler=(0,0,pi-.12);B.keyframe_insert('location',frame=f);B.keyframe_insert('rotation_euler',frame=f)
 for q in [B,*B.children_recursive]:
  q.hide_render=False;q.keyframe_insert('hide_render',frame=f)
 for pp in ('Left Arm','Right Arm','Left Leg','Right Leg','Torso','Head'):
  o=O['Brother '+pp];o.rotation_euler=(0,0,0)
  if pp=='Head':o.rotation_euler=(.04*sin(pi*u),0,-.20+.36*sin(pi*u))
  if pp=='Right Arm':o.rotation_euler=(-.12*sin(pi*u),0,0)
  o.keyframe_insert('rotation_euler',frame=f)
for o in [B,*B.children_recursive]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for kp in fc.keyframe_points:
    if fc.data_path=='hide_render':kp.interpolation='CONSTANT'
    elif 79<=kp.co.x<=100:kp.interpolation='LINEAR'
# Existing real native roles and visible surfaces.
roles={'G':'FR01.Grandma','J':'Redhead','N':'FR01.Neighbor','M':'Mom','B':'Brother','U':'FR01.Uncle','D':'DAD | R6'}
head={'G':'Grandma | Head','J':'Redhead | Head','N':'Neighbor | Head','M':'Mom | Head','B':'Brother | Head','U':'Uncle | Head','D':'R6 | Head'}
desc={k:{o.name for o in [O[r],*O[r].children_recursive]} for k,r in roles.items()}
face={k:{n for n in v if any(x in n.lower() for x in ('head','hair','curl','crown','crop','remy','showoff','fine','nope','brain freeze','system crash'))} for k,v in desc.items()}
gifts={o.name for o in [O['Paket / Bezug'],*O['Paket / Bezug'].children_recursive]}
gift='Früchtekuchen / Karton';actor_or_prop=set().union(*desc.values(),gifts)
def bbox(o,d):
 e=o.evaluated_get(d);return [e.matrix_world@Vector(v) for v in e.bound_box],e
def ray(pos,dr,d,dist):
 q=pos.copy()
 for it in range(30):
  ok,pt,_,_,o,_=s.ray_cast(d,q,dr,distance=max(0.,dist-(q-pos).length))
  if not ok:return None
  if not o.hide_render:return o.name
  q=pt+dr*.025
 return None
def sample(k,d):
 o=O[head[k] if k!='gift' else gift];bb,e=bbox(o,d);mid=sum(bb,Vector((0,0,0)))/8
 front=e.matrix_world.to_quaternion()@Vector((0,-1,0))
 return bb,[mid,*[mid.lerp(v,.62) for v in bb]],mid,front
def proj(bb,pos,rot,L):
 q=rot.inverted()
 v=[q@(x-pos) for x in bb]
 xy=[(.5+x.x/max(.001,-x.z)*L/36,.5+x.y/max(.001,-x.z)*L/36*1080/1920,-x.z) for x in v]
 return [min(x[0] for x in xy),min(x[1] for x in xy),max(x[0] for x in xy),max(x[1] for x in xy),min(x[2] for x in xy)]
# exact source visible left/right relation. GJ shots source J left / Grandma right; source U/N neighbor left foreground Uncle right.
shots=[(26,51,'JG',[132,144,156,168,180,192,204,216,228],1,True), (79,100,'MBU',[-15,0,15,25,35],1,False), (101,130,'NU',[188,200,212,224,236,248],1,True),(189,214,'JG',[144,156,168,180,192,204,216],2,True)]
report=[]
if brother_only:
 shots=[x for x in shots if x[0]==79]
 report=[x for x in json.loads((p/'R8-position-initial.json').read_text())['owner_source_character_position_correction'] if x['native_frames'][0]!=79]
for a,b,rr,angles,minart,reverse in shots:
 keys=list(rr)+['gift'];fs=sorted(set([a,b,(a+b)//2,a+(b-a)//4,a+3*(b-a)//4,a+(b-a+1)//2]))
 data={}
 for f in fs:
  s.frame_set(f);d=bpy.context.evaluated_depsgraph_get();data[f]={k:sample(k,d) for k in keys}
 s.frame_set((a+b)//2);cam=s.camera
 center=data[(a+b)//2];main=[center[k][2] for k in keys if k not in ('B','gift')];cx=sum(v.x for v in main)/len(main);cy=sum(v.y for v in main)/len(main)
 options=[]
 for ang in angles:
  r=math.radians(ang)
  for zt in (2.75,3.03,3.28):
   for dx in (-.45,0,.45):
    t=Vector((cx+dx,cy-.25,zt))
    for dis in ((3.0,3.7,4.4,5.1,5.9) if reverse else (4.0,4.9,5.8,6.8,7.9)):
     for z in (3.45,3.95,4.45):
      pos=t+Vector((sin(r)*dis,-cos(r)*dis,z-zt))
      if abs(pos.x)>8.1 or (reverse and pos.y>5.27):continue
      rot=(t-pos).to_track_quat('-Z','Y')
      for L in ((16.,20.,24.,28.,32.) if reverse else (28.,32.,36.,40.,44.)):
       sc=0.;valid=True
       for f,ob in data.items():
        boxes={k:proj(v[0],pos,rot,L) for k,v in ob.items()}
        for k,q in boxes.items():
         if k=='B':
          # Source context child = foreground back, source-framed body may partly crop, keep head on screen.
          if q[4]<.25 or q[0]<.015 or q[2]>.985 or q[1]<.04 or q[3]>.94:valid=False;break
         elif q[4]<.25 or q[0]<.018 or q[2]>.982 or q[1]<.04 or q[3]>.945:valid=False;break
        if not valid:break
        axis=lambda k:(boxes[k][0]+boxes[k][2])*.5
        if rr=='MBU':
         if not axis('M')<axis('U') or not axis('B')<axis('U') or boxes['B'][4]>=min(boxes['M'][4],boxes['U'][4]):valid=False;break
         sc+=.03*(.55-abs(axis('B')-.32))
        elif axis(rr[0])>=axis(rr[1])-.03:valid=False;break
        for k,q in boxes.items():sc+=(q[3]-q[1])*(1. if k in ('gift','B') else 1.3)
       if valid:options.append((sc/len(fs)/len(keys),pos,rot,L,ang,t))
 options.sort(key=lambda v:-v[0]);short=[]
 for ang in angles:short.extend([v for v in options if v[4]==ang][:12])
 print(a,'source order framing valid',len(options),'short',len(short),flush=True)
 if not short:raise ValueError('No role placement candidate '+str(a))
 met=[{'q':q,'vis':{k:9 for k in keys},'depth':0,'rows':[]} for q in short]
 for f in fs:
  s.frame_set(f);d=bpy.context.evaluated_depsgraph_get()
  for e in met:
   sc,pos,rot,L,ang,t=e['q'];z={}
   for k,v in data[f].items():
    hits=[ray(pos,(pt-pos).normalized(),d,(pt-pos).length+.016) for pt in v[1]]
    n=sum(n in (gifts if k=='gift' else face[k]) for n in hits);e['vis'][k]=min(e['vis'][k],n);z[k]=n
   if f==a+(b-a+1)//2:
    ar=set()
    for u,v in ((0,0),(1,1),(-1,1),(1,-1),(-1,-1)):
     dr=rot@Vector((u*.30*36/L,v*.30*36/L*1920/1080,-1));nm=ray(pos,dr.normalized(),d,120)
     if nm and (nm not in actor_or_prop or nm in gifts):ar.add(nm)
    e['depth']=len(ar)
   e['rows'].append([f,z])
 def score(e):
  v=e['vis'];q=e['q'];sc,pos,rot,L,a2,t=q
  if any(x<(6 if k in ('gift','B') else 4) for k,x in v.items()) or e['depth']<minart:return -9999
  # Source Uncle visible back / Neighbor front; not just head bbox.
  extra=0
  if rr=='NU':
   md=data[(a+b)//2];extra=.02*((pos-md['N'][2]).normalized().dot(md['N'][3])-(pos-md['U'][2]).normalized().dot(md['U'][3]))
  return sc+.006*sum(v.values())+.006*e['depth']+extra
 met.sort(key=lambda x:-score(x));best=met[0]
 print(a,'selected',score(best),'rays',best['vis'],'depth',best['depth'],'angle',best['q'][4],flush=True)
 if score(best)<-100:
  print('Top visibility',[(x['vis'],x['depth'],x['q'][4],x['q'][0]) for x in sorted(met,key=lambda x:-sum(x['vis'].values()))[:8]],flush=True);raise ValueError('source order but insufficient actual visibility / depth '+str(a))
 sc,pos,rot,L,ang,t=best['q'];cam.animation_data_clear();cam.rotation_mode='XYZ';cam.data.lens=L
 for f,dp in [(a,0),(b,.09)]:
  cam.location=pos+(t-pos).normalized()*dp;cam.rotation_euler=rot.to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 for fc in cam.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 report.append({'native_frames':[a,b],'camera':cam.name,'actual_source_screen_role_order':rr,'source_evidence':'Exact source ordered frame observations f76,160–194,210–258,380–420. Character roles and transfer ownership remain source-backed; real reverse view or contextual child reblocking rather than flipped pixels.','actual_camera':{'position':list(pos),'target':list(t),'lens':L,'azimuth_deg':ang},'evaluated_sample_rays':best['rows'],'min_actual_role_gift_rays':best['vis'],'actual_different_art_hits':best['depth']})
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
out=p/('JFCH01_S01_R9_candidate.blend' if brother_only else 'JFCH01_S01_R8_candidate.blend');bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
(p/('R9-source-position-delta.json' if brother_only else 'R8-source-position-delta.json')).write_text(json.dumps({'previous_native_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'owner_source_character_position_correction':report,'context_brother':'Actual source back facing observer at native f79–100 only. Corrected actual foreground clearance y=-1.58 on plain oak floor z=0 (rather than rug z=.04) to remove prior Mom arm intrusion. Stationary grounded original actor, source-motivated turn/observation; no extra source role or gift handoff, no altered other contact. No source picture copied.','no_new_art_or_vfx':True,'visual_approval':'Actual role/position look panels and producer+A5+Kay still needed.'},indent=2,ensure_ascii=False)+'\n')

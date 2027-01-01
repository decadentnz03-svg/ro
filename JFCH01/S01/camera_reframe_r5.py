"""Actual native camera framing correction, evaluated geometric sampling only, no pixel render."""
import bpy,sys,math,json,hashlib
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
p=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene;O=bpy.data.objects
# Source father contextual cameo outside Mom/sofa envelope. Evaluated native strong identity unchanged.
def bbox(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [e.matrix_world@Vector(v) for v in e.bound_box]
if '--history-only' not in sys.argv:
 D=O['DAD | R6'];s.frame_set(235);D.rotation_euler=(0,0,-.25);D.location=(4.25,3.72,0.)
 bpy.context.view_layer.update()
 def bbox(o):
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [e.matrix_world@Vector(v) for v in e.bound_box]
 legs=[o for o in D.children_recursive if o.type=='MESH' and 'leg | sculpt' in o.name.lower()]
 D.location.z-=min(v.z for o in legs for v in bbox(o));active=tuple(D.location)
 for f in (235,271):
  s.frame_set(f);D.rotation_euler=(0,0,-.25);D.location=active;D.keyframe_insert('location',frame=f);D.keyframe_insert('rotation_euler',frame=f)
 for fc in D.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
 # The historical same room has its couch in the left background rather than present right side.
 # At source cut only, place actual existing assembly away from contextual father; no motion during cuts.
 for o in [o for o in s.objects if o.name.startswith('sofa ')]:
  s.frame_set(234); old=tuple(o.location)
  for f in (1,234,235,271):
   o.location=(old[0]-8.25,old[1],old[2]) if f>=235 else old
   o.keyframe_insert('location',frame=f)
  for fc in o.animation_data.action.fcurves:
   for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
else:
 D=O['DAD | R6'];s.frame_set(235);active=tuple(D.location)
roles={'G':'FR01.Grandma','J':'Redhead','N':'FR01.Neighbor','M':'Mom','B':'Brother','U':'FR01.Uncle','D':'DAD | R6'}
head={'G':'Grandma | Head','J':'Redhead | Head','N':'Neighbor | Head','M':'Mom | Head','B':'Brother | Head','U':'Uncle | Head','D':'R6 | Head'}
gift='Früchtekuchen / Karton';desc={k:{o.name for o in [O[root],*O[root].children_recursive]} for k,root in roles.items()}
face={k:{n for n in ds if any(x in n.lower() for x in ('head','hair','curl','crown','showoff','fine','nope','brain freeze','system crash'))} for k,ds in desc.items()}
gifts={o.name for o in [O['Paket / Bezug'],*O['Paket / Bezug'].children_recursive]}
actor_or_prop=set().union(*desc.values(),gifts)
def ray(org,dr,dg,dist):
 q=org.copy()
 for iteration in range(30):
  hit,pt,_,_,o,_=s.ray_cast(dg,q,dr,distance=max(0.,dist-(q-org).length))
  if not hit:return None
  if not o.hide_render:return o.name
  q=pt+dr*.025
 return None
def samples(k):
 ob=O[head[k] if k!='gift' else gift];bb=bbox(ob);mid=sum(bb,Vector((0,0,0)))/8
 return bb,[mid,*[mid.lerp(x,.66) for x in bb]]
def projection(points,pos,inv,L):
 d=[inv@(v-pos) for v in points]
 xy=[(.5+x.x/(-x.z)*L/36,.5+x.y/(-x.z)*L/36*1080/1920,-x.z) for x in d]
 return (min(x[0] for x in xy),min(x[1] for x in xy),max(x[0] for x in xy),max(x[1] for x in xy),min(x[2] for x in xy))
def tight_score(c,data,essentials,dad=False):
 pos,rot,L,ang,tar=c
 Q=rot.inverted();scores=[]
 for f,ds in data.items():
  for k,(bb,rays) in ds.items():
   x,y,X,Y,depth=projection(bb,pos,Q,L)
   if depth<=.20:return None
   if k=='D':
    # Context can be source-motivated partial edge crop, but must show actual head/torso in-frame.
    if X<.10 or x>.95 or Y<.15 or y>.95:return None
    # Avoid context dominating the exchange or fully hidden actor.
    scores.append(.15*min(Y-y,.20))
   else:
    if x<.02 or X>.98 or y<.045 or Y>.94:return None
    scores.append((Y-y)*(1.0 if k=='gift' else 1.4))
 return sum(scores)/len(scores)
# Affected source witness cuts plus contiguous exterior carry and deliberately echoed Christmas return.
# Sign positive camera azimuth = behind receiver, showing giver face; no source pixel copying.
shots=[
 (26,51,'GJ', [18,26,34,42,50,58],1,False),
 (131,167,'NG',[24,32,40,48,56,64],2,False),
 (168,188,'G',[-18,-28,-38,15,25,35,45],2,False),
 (189,214,'GJ',[-18,-26,-34,-42,-50,-58,18,30],2,False),
 (235,271,'GMD',[14,18,22,26,30,34,38,42,48],2,True),
]
records=[];made=[]
if '--history-only' in sys.argv:
 shots=[(235,271,'GMD',[26,30,34,38,42,48],2,True)]
 records=json.loads((p/'R5-camera-initial.json').read_text())['rows'][:-1]
for a,b,rr,angles,minimum,hist in shots:
 essentials=list(rr)+['gift']; fs=sorted(set([a,b,(a+b)//2,a+(b-a)//4,a+3*(b-a)//4,a+(b-a+1)//2]))
 data={}
 for f in fs:
  s.frame_set(f);data[f]={k:samples(k) for k in essentials}
 s.frame_set((a+b)//2); cam=s.camera
 mid=data[(a+b)//2];targetkeys=[k for k in essentials if k!='D']
 centers=[sum(mid[k][0],Vector((0,0,0)))/8 for k in targetkeys]
 # Midpoint of head/gift horizontal world extent; intentionally target below heads for leg floor context.
 cx=(min(x.x for x in centers)+max(x.x for x in centers))/2;cy=(min(x.y for x in centers)+max(x.y for x in centers))/2
 options=[]
 for ang in angles:
  q=math.radians(ang)
  for zt in ([2.65,2.9,3.15,3.40] if hist else [2.45,2.75,3.05]):
   for delta_x in ([-.40,0.,.50,1.0,1.45] if hist else [-.25,0.,.25]):
    t=Vector((cx+delta_x,cy,zt))
    for d in (4.8,5.6,6.4,7.3,8.4,9.6):
     for z in (3.35,3.85,4.4):
      origin=t+Vector((sin(q)*d,-cos(q)*d,z-zt))
      if abs(origin.x)>8.3:continue
      rotation=(t-origin).to_track_quat('-Z','Y')
      for L in (32.,36.,40.,44.,48.,54.):
       c=(origin,rotation,L,ang,t);sc=tight_score(c,data,essentials,hist)
       if sc is not None:
        # Increase story-important face/gift scale, favor clear oblique view (not straight-on) but not seeing back exclusively.
        options.append((sc+abs(ang)*.00012,c))
 options.sort(key=lambda x:-x[0]);short=[]
 # Diverse high-utility candidate groups, not 40 copies of one azimuth.
 for ang in angles:
  short.extend([(v,c) for v,c in options if c[3]==ang][:9])
 print('shot',a,b,'framing compatible',len(options),'shortlist',len(short),flush=True)
 if not short:raise ValueError('no framing candidate '+str(a))
 # Real evaluated head/hair/gift visibility and stock midpoint depth.
 met=[{'score':v,'c':c,'vis':{k:9 for k in essentials},'depth':0,'samples':[]} for v,c in short]
 for f in fs:
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
  for row in met:
   pos,rot,L,ang,tar=row['c'];hh={}
   for k,(bb,pts) in data[f].items():
    names=gifts if k=='gift' else face[k]
    hits=[ray(pos,(pt-pos).normalized(),dg,(pt-pos).length+.02) for pt in pts]
    own=sum(x in names for x in hits);row['vis'][k]=min(row['vis'][k],own);hh[k]=own
   if f==a+(b-a+1)//2:
    art=set()
    for u,v in ((0,0),(1,1),(-1,1),(1,-1),(-1,-1)):
     dr=rot@Vector((u*.30*36/L,v*.30*36/L*1920/1080,-1));o=ray(pos,dr.normalized(),dg,120)
     if o and (o not in actor_or_prop or o in gifts):art.add(o)
    row['depth']=len(art)
   row['samples'].append([f,hh])
 def quality(row):
  v=row['vis']
  # source receiver may be partially behind their own profile, no severe target face/gift occlusion permitted.
  if v['gift']<6 or any(n<4 for k,n in v.items() if k not in ('D','gift')) or ('D' in v and v['D']<3) or row['depth']<minimum:return -1e5
  return row['score']+.009*v['gift']+.006*sum(n for k,n in v.items() if k!='gift')+.01*row['depth']
 met.sort(key=lambda row:-quality(row));best=met[0]
 print('shot',a,'chosen',quality(best),best['vis'],'depth',best['depth'],'angle',best['c'][3],flush=True)
 if quality(best)<-1e4:
  print('best fail',[(q['vis'],q['depth'],q['c'][3],q['score']) for q in sorted(met,key=lambda r:-sum(r['vis'].values()))[:8]],flush=True)
  raise ValueError('actual visibility or source depth threshold not achieved at '+str(a))
 pos,rot,L,ang,tar=best['c'];cam.animation_data_clear();cam.rotation_mode='XYZ';cam.data.lens=L;cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36.
 for n,t in [(a,0.),(b,.105)]:
  cam.location=pos+(tar-pos).normalized()*t;cam.rotation_euler=rot.to_euler();cam.keyframe_insert('location',frame=n);cam.keyframe_insert('rotation_euler',frame=n)
 for fc in cam.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 records.append({'frame_range':[a,b],'camera':cam.name,'pos':list(pos),'target':list(tar),'lens':L,'azimuth_deg':ang,'actual_sampled_min_visible_rays':best['vis'],'midpoint_art_hits':best['depth'],'tested_samples':best['samples'],'basis':'Native evaluated actual source actor/gift bounding and real BVH rays; all source-role first beats retained; verified full timeline follow-up required.'})
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'JFCH01_S01_R5_candidate.blend'),compress=True)
(p/'R5-camera-framing.json').write_text(json.dumps({'candidate_sha256':hashlib.sha256((p/'JFCH01_S01_R5_candidate.blend').read_bytes()).hexdigest(),'rows':records,'dad_context_root':active,'scope':'Actual native camera and source contextual actor only; numerical sample precheck no render, no approval.'},ensure_ascii=False,indent=1)+'\n')

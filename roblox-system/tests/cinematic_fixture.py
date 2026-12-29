"""Synthetic *test-only* complete plan. No user story, media or real asset copied."""
import math,copy
from gate import *
from prop_policy import PROP_VERSION,METHOD
def fixture():
 n=480;P=['place-a','place-b','place-c'];A=['actor-one','actor-two'];PROP='prop-box'
 places=[];layouts={}
 for i,p in enumerate(P):
  roles=['terrain','path','horizon','vegetation','building']
  ls=[dict(object=f'{p}-mesh-{j}',asset_key=f'fixture-asset-{i}-{j}',source_url='https://example.invalid/test-only',license='test-only',author='fixture',role=role) for j,role in enumerate(roles)]
  a=i*100
  places.append(dict(id=p,family='family-'+p,mood='daylight',life='two actors and a prop',zones=[dict(id='zone-main',purpose='meaningful stage',anchor_object=p+'-anchor'),dict(id='zone-back',purpose='connected second zone',anchor_object=p+'-anchor-back')],layout=ls,ground_objects=[p+'-ground'],environment=dict(kind='outdoor',biome='test valley',terrain_reason='nonflat test terrain',water_reason='dry synthetic fixture',required_features=['terrain','path','horizon','vegetation'],connections=[{'from':'zone-main','to':'zone-back','object':ls[1]['object']}],panoramas=[])))
  # Explicitly test-only mock precedents. Production cannot authorize synthetic producer.
  places[-1]['environment']['precedents']=[dict(id='precedent-test',title='synthetic test reference',url='https://example.invalid/synthetic-only',observed_on='2026-12-29',kind='map',decisions=[
   dict(id='observed-route',observation='test path follows local terrain',design='connected path reaches both zone anchors',objects=[ls[1]['object'],ls[0]['object']],zones=['zone-main','zone-back'],connections=[{'from':'zone-main','to':'zone-back'}]),
   dict(id='observed-skyline',observation='test valley horizon includes tree layers',design='distant canopy and terrain surround place',objects=[ls[2]['object'],ls[3]['object']],zones=['zone-back'],connections=[])])]
  layouts[p]=[dict(object=q['object'],asset_key=q['asset_key'],lo=[a+j*3,0,0] if j!=1 else [a-1,-3,0],hi=[a+j*3+2,2,2+i+j] if j!=1 else [a+12,4,.2]) for j,q in enumerate(ls)]
 entities=[dict(id=e,kind='actor',root_object=e+'-root',projection_object=e+'-body',head_object=e+'-head',pose_object=e+'-arm',face_object=e+'-face',source='synthetic test fixture',places=P) for e in A]
 entities.append(dict(id=PROP,kind='prop',root_object='prop-root',projection_object='prop-mesh',source='synthetic test fixture',places=P))
 specs=[(0,'wide',48,A[0]),(0,'medium',48,A[1]),(0,'cu',24,A[0]),(0,'full',48,A[1]),(1,'wide',48,A[0]),(1,'medium',48,A[1]),(1,'insert',48,PROP),(1,'full',48,A[0]),(2,'wide',48,A[1]),(2,'medium',48,A[0]),(2,'cu',24,A[1])]
 shots=[];beats=[];routes=[];words=[];fr=1;station_by_shot={}
 for i,(pi,size,dur,eid) in enumerate(specs):
  p=P[pi];sid=f'shot-{i+1:02d}';rid=f'route-{i+1:02d}';a=fr;b=fr+dur-1;word=len(words)
  desc='opening' if i==0 else ('place' if specs[i-1][0]!=pi else ('read_object' if size=='insert' else 'reaction'))
  if size=='insert':kind='insert'
  elif size=='cu':kind='reaction'
  else:kind='action'
  shot=dict(id=sid,start=a,end=b,place=p,zone='zone-main',route=rid,subject=eid,kind=kind,why='visible story action',transition=dict(reason=desc,why='new story cue on the word',word=word))
  if size=='insert':shot['read_words']=2
  shots.append(shot)
  x0=pi*100+(2 if eid==A[1] else (1 if eid==PROP else 0));goal=[x0,0,4 if eid!=PROP else 1.2]
  theta=math.radians(-60+i*13);player=size not in ('cu','insert')
  eye=[x0+10*math.sin(theta),-10*math.cos(theta),8] if player else [x0+4*math.sin(theta),-4*math.cos(theta),4.8 if size=='cu' else 3.0]
  fov=62 if player else 36
  split=[(a,a+23),(a+24,b)] if i==0 else [(a,b)]
  stations=[]
  for j,(aa,bb) in enumerate(split):
   wi=len(words);bid=f'beat-{i+1:02d}-{j+1}';words.append({'w':'test','s':(aa-1)/24,'e':min((bb)/24,(aa-1)/24+.25)})
   beats.append(dict(id=bid,start=aa,end=bb,word_first=wi,word_last=wi,place=p,zone='zone-main',route=rid,subject=eid,sentence='fixture sentence',visual_verb='actual test motion',why='story action',state_id='place-state',required_visible=[eid],events=[]))
   cp=eye.copy()
   k=(aa-a)/(b-a);cp[0]+=2.4*k*k*(3-2*k)
   st=dict(frame=aa,beat=bid,subject=eid,side='left',size=size,move='start' if j==0 else 'glide',why='actual timed camera station',camera=cp,target=goal,fov=fov,camera_style='player' if player else 'special')
   if not player:st['special_reason']='deliberate isolated insert/reaction'
   if j:st['ease_frames']=8
   stations.append(st)
  endst=copy.deepcopy(stations[-1]);endst['frame']=b;endst['camera']=[eye[0]+2.4,eye[1],eye[2]];endst['move']='glide';endst['ease_frames']=8;stations.append(endst)
  routes.append(dict(id=rid,place=p,stations=stations));station_by_shot[sid]=(eye,goal,fov,size)
  fr=b+1
 for i,p in enumerate(places):
  f=next(s['start'] for s in shots if s['place']==p['id']);a=i*100
  for j in range(4):
   yaw=math.pi*j/2;eye=[a+5,0,8];target=[eye[0]+10*math.cos(yaw),10*math.sin(yaw),3]
   p['environment']['panoramas'].append(dict(id=f'pano-{j+1}',zone='zone-main' if j%2==0 else 'zone-back',frame=f,eye=eye,target=target,fov=63,why='four actual landscape directions')) 
 m={'version':VERSION,'episode':'positive fixture only','profile':'BAO','fps':24,'frames':n,'resolution':[1080,1920],'avatar_height_units':5.,'places':places,'entities':entities,'shots':shots,'beats':beats,'routes':routes,'events':[],'exceptions':[],'adapter':'fixture_adapter.py','source_files':['fixture_adapter.py']}
 # Explicit synthetic provenance only. Real production independently hashes actual downloads;
 # this fixture is never usable as a source catalog or native authorization.
 src=dict(id='fixture-source-model',title='Synthetic fixture model (test only)',author='fixture',license='CC0-1.0',license_url='https://creativecommons.org/publicdomain/zero/1.0/',source_url='https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/ToyCar',download_url='https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/ToyCar/glTF-Binary/ToyCar.glb',download_file='fixture.glb',model_file='fixture.glb',download_sha256='a'*64,model_sha256='a'*64)
 inventory=[]
 for p in places:
  for x in p['layout']:
   role=x['role'];cl,sem={'terrain':('terrain','terrain_surface'),'path':('path','path_surface'),'horizon':('terrain','hill'),'building':('structure','wall_shell'),'vegetation':('imported_environment','tree_canopy')}[role]
   o=dict(object=x['object'],physical_item=x['object'],purpose='test stage geometry',class_=cl,semantic=sem)
   o['class']=o.pop('class_')
   if cl=='imported_environment':
    o.update(source_id=src['id'],source_object='Tree fixture geometry')
    x.update(source_url=src['source_url'],author=src['author'],license=src['license'])
   inventory.append(o)
 inventory.append({'object':'prop-mesh','class':'small_prop','semantic':'toy','physical_item':'test toy box','purpose':'test story item','source_id':src['id'],'source_object':'Toy geometry'})
 m['prop_provenance']={'version':PROP_VERSION,'sources':[src],'objects':inventory}
 m['world_look']={'night_ranges':[],'lighting':[]}
 samples=[]
 for f in required_frames(m):
  s=at(shots,f);p=s['place'];pi=P.index(p);eid=s['subject'];eye,goal,fov,size=station_by_shot[s['id']];eye=eye.copy()
  t=min(1,max(0,(f-s['start'])/(s['end']-s['start'])));ease=t*t*(3-2*t);eye[0]+=2.4*ease
  d=sub(goal,eye);forward=[v/norm(d) for v in d]
  states={}
  for ex in entities:
   e=ex['id'];actor=ex['kind']=='actor';pos=[pi*100+(2 if e==A[1] else (1 if e==PROP else 0)),0.,0.]
   visible=(e==eid or (size in ('wide','full') and actor))
   share={'wide':.045,'full':.08,'medium':.14,'cu':.32,'insert':.05}[size];hb=[.42,.29,.55,.29+share] if actor and visible else None
   if e==A[1] and actor and visible:hb=[.63,.29,.75,.29+share]
   bb=[.38,.2,.65,.7] if visible else None
   states[e]={'instance':e+'-instance','pos':pos,'quat':[1.,0.,0.,0.],'active':True,'visible':visible,'head_visible':bool(actor and visible),'head_bbox':hb,'bbox':bb,'parent':'','pose_sig':'pose-a' if f<25 or s!=shots[0] else 'pose-b','face_sig':'face-smile'}
  samples.append({'frame':f,'place':p,'scene_token':'one-persistent-scene','camera_collision':False,'camera_collision_detail':{'method':COLLISION_METHOD,'blocked':False,'reason':'clear','clearance_studs':1.2,'context_required':s['kind'] not in ('insert','reaction') and size in ('wide','full','medium','drone'),'evaluated_candidates':0},'camera':{'pos':eye,'forward':forward,'height':eye[2],'fov':fov,'perspective':True,'dof':False},'entities':states,'visible_layout':[x['object'] for x in layouts[p]][:2],'context':context_rows(places[pi])})
 t={'producer':'synthetic-unit-test','manifest_digest':digest(m),'source_commit':'fixture-only','samples':samples,'layouts':layouts,'prop_proof':prop_fixture(m,'animatic',range(1,n+1))}
 return m,words,t

def prop_fixture(m,scope,frames):
 inv=m['prop_provenance'];names=[o['object'] for o in inv['objects']];src=inv['sources'][0]
 return {'method':METHOD,'producer':'synthetic-unit-test','scope':scope,'manifest_digest':digest(m),
 'catalog':{src['id']:{'download_sha256':src['download_sha256'],'model_sha256':src['model_sha256'],'geometry':{'Tree fixture geometry':['b'*64],'Toy geometry':['b'*64]}}},
 'objects':{o['object']:{**{k:o.get(k) for k in ('class','semantic','physical_item','source_id','source_object','inspiration_source_id','inspiration_object')},'geometry':['b'*64],**({'tree_shape':{'flat_fraction':1.0,'sphere_components':0}} if o['semantic']=='tree_canopy' else {})} for o in inv['objects']},
 'scans':{str(f):names for f in frames},'lighting':{str(f):{} for f in frames}}

def context_rows(p):
 boxes=[[0,.55,1,1],[.1,.58,.8,.93],[0,.13,1,.51],[.02,.15,.32,.65],[.30,.22,.78,.78]]
 return [dict(object=o['object'],role=o['role'],visible=True,depth_studs=d,bbox=bb) for o,d,bb in zip(p['layout'],[3,6,35,24,12],boxes)]
def world_fixture(m,t):
 rows=[];layouts={}
 for i,p in enumerate(m['places']):
  layouts[p['id']]=dict(objects=t['layouts'][p['id']],zone_positions={'zone-main':[i*100,0,0],'zone-back':[i*100+10,0,0]})
  for q in p['environment']['panoramas']:
   d=sub(q['target'],q['eye']);rows.append(dict(id=q['id'],place=p['id'],zone=q['zone'],frame=q['frame'],actor_count=0,scene_token='one-persistent-scene',camera_collision=False,camera_collision_detail=dict(method=COLLISION_METHOD,blocked=False,reason='clear',clearance_studs=1.2,context_required=True,evaluated_candidates=0),camera=dict(pos=q['eye'],forward=[x/norm(d) for x in d],fov=q['fov']),context=context_rows(p),image='synthetic.png',sha256='test-only'))
 return dict(producer='synthetic-unit-test',manifest_digest=digest(m),panoramas=rows,layouts=layouts,prop_proof=prop_fixture(m,'world',[p['id']+':'+q['id'] for p in m['places'] for q in p['environment']['panoramas']]))

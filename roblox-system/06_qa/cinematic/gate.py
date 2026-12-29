"""Fail-closed plan/evaluated scene validator and hash-bound production authorization.
Pure stdlib; media measurement is recomputed by media.py, never read from a claimed PASS JSON.
"""
from __future__ import annotations
import argparse,hashlib,json,math,os,pathlib,statistics,sys,subprocess
from collections import Counter,defaultdict
from policy import *
def sha(path): return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
def canonical(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def digest(o):return hashlib.sha256(canonical(o)).hexdigest()
def load(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
def write(p,o):pathlib.Path(p).parent.mkdir(parents=True,exist_ok=True);pathlib.Path(p).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
def distance(a,b):return math.sqrt(sum((float(x)-float(y))**2 for x,y in zip(a,b)))
def sub(a,b):return [x-y for x,y in zip(a,b)]
def norm(a):return math.sqrt(sum(x*x for x in a))
def angle(a,b):
 n=norm(a)*norm(b)
 return math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(a,b))/n)))) if n>1e-12 else None
def ratio(a,b):return max(a,b)/min(a,b) if min(a,b)>0 else 0
def vec(x,n):return isinstance(x,list) and len(x)==n and all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in x)
def text(x):return isinstance(x,str) and len(x.strip())>=3
def finite(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def at(arr,frame):return next((x for x in arr if x['start']<=frame<=x['end']),None)
def idx(items,key='id'):return {o[key]:o for o in items}
def frame_word(words,i,fps):return int(math.floor(float(words[i].get('s',words[i].get('start')))*fps+1e-9))+1
def valid_collision_detail(detail,blocked,require_context):
 if not isinstance(detail,dict):return False
 reasons={'clear','mesh_sphere_clearance','inside_watertight_solid','near_closed_outward_hull','near_frustum_obstruction'}
 return (detail.get('method')==COLLISION_METHOD and isinstance(blocked,bool) and detail.get('blocked') is blocked
         and detail.get('context_required') is bool(require_context) and detail.get('clearance_studs')==1.2
         and isinstance(detail.get('evaluated_candidates'),int) and detail['evaluated_candidates']>=0
         and detail.get('reason') in reasons and ((detail['reason']=='clear')==(not blocked))
         and (detail['reason']!='near_frustum_obstruction' or require_context))
def role_share(box):
 return max(0,min(1,box[3])-max(0,box[1])) if box and vec(box,4) else 0
def box_visible(box):return bool(box and vec(box,4) and min(1,box[2])>max(0,box[0]) and min(1,box[3])>max(0,box[1]))
MOVES={'glide','push','pull','orbit','truck','reveal','hold','drone','whip','crash_zoom','shake'}
CUT_CODES={'opening','place','time','punchline','reveal','reaction','read_object','unreachable','dialogue','state_event'}
SCOPED={'composition_ratio','player_default','long_shot','family_share','repeat_composition','low_motion','cadence','quiet_opening','shot_size','black_frame','flash','audio_level'}
class Report:
 def __init__(self):self.errors=[];self.metrics={};self.exceptions=[]
 def bad(self,code,where,msg):self.errors.append({'code':code,'where':str(where),'message':msg})
 def require(self,cond,code,where,msg):
  if not cond:self.bad(code,where,msg)
  return bool(cond)
 def obj(self):return {'pass':not self.errors,'errors':self.errors,'metrics':self.metrics,'used_reviewed_exceptions':self.exceptions}
 def exc(self,m,rule,scope):
  # Exceptions only for advice/style rules; never waive missing data, routes, collisions, hash, coverage.
  if rule not in SCOPED:return False
  for e in m.get('exceptions',[]):
   if e.get('rule')==rule and e.get('scope')==scope and text(e.get('reason')) and e.get('evidence_frames'):
    self.exceptions.append({'rule':rule,'scope':scope,'id':e.get('id')});return True
  return False
def interval_check(rows,frames,r,kind):
 if not isinstance(rows,list) or not rows:r.bad('MISSING',kind,'nonempty ordered list required');return False
 last=0;seen=set()
 for x in rows:
  if not isinstance(x,dict):r.bad('TYPE',kind,'object required');return False
  k=x.get('id');a=x.get('start');b=x.get('end')
  if not isinstance(k,str) or k in seen:r.bad('ID',kind,'unique id required')
  seen.add(k)
  if not isinstance(a,int) or not isinstance(b,int) or a!=last+1 or b<a:r.bad('COVERAGE',k,'ordered, gap-free inclusive frames');return False
  last=b
 if last!=frames:r.bad('COVERAGE',kind,'must cover complete narration frame count')
 return last==frames
def words_check(words,frames,r):
 if not isinstance(words,list) or not words:r.bad('WORDS','words','actual word clock missing');return False
 prev=-1.;good=True
 for i,w in enumerate(words):
  s=w.get('s',w.get('start'));e=w.get('e',w.get('end'));word=w.get('w',w.get('word'))
  if not (isinstance(word,str) and word.strip() and finite(s) and finite(e) and 0<=s<e and s>=prev-.001):
   r.bad('WORDS',i,'ordered actual nonempty word timestamps required');good=False;continue
  prev=e
 if good and prev>(frames/FPS+.05):r.bad('WORDS','duration','word clock extends beyond animation');good=False
 return good
def validate_plan(m,words,r=None):
 r=r or Report()
 req=['version','episode','profile','fps','frames','resolution','avatar_height_units','places','entities','beats','shots','routes','events','exceptions','adapter','source_files']
 missing=[k for k in req if k not in m]
 if missing:r.bad('MISSING','manifest',', '.join(missing));return r
 if not r.require(m['version']==VERSION and m['profile'] in SOURCE_RANGES,'VERSION','manifest','supported version and measured reference profile required'):return r
 n=m['frames'];h=m['avatar_height_units']
 if not r.require(m['fps']==FPS and m['resolution']==[1080,1920] and isinstance(n,int) and n>0 and finite(h) and h>0,'FORMAT','manifest','24 fps, native 1080x1920, positive avatar calibration'):return r
 if not words_check(words,n,r):return r
 for key in ['places','entities','routes','events','exceptions','source_files']:
  if not isinstance(m[key],list):r.bad('TYPE',key,'must be list');return r
 if not m['places'] or not m['entities'] or not m['routes'] or not m['source_files'] or not text(m['adapter']):r.bad('MISSING','manifest','place, entity, route, source and actual adapter required');return r
 if not (interval_check(m['shots'],n,r,'shots') and interval_check(m['beats'],n,r,'beats')):return r
 for kind in ('places','entities','routes','events','exceptions'):
  if any(not isinstance(x,dict) or not text(x.get('id','')) for x in m[kind]) or len({x['id'] for x in m[kind]})!=len(m[kind]):
   r.bad('ID',kind,'unique typed IDs required');return r
 places=idx(m['places']);entities=idx(m['entities']);routes=idx(m['routes']);events=idx(m['events']);beats=idx(m['beats'])
 zones={}
 for pid,p in places.items():
  if not (text(p.get('family')) and text(p.get('mood')) and text(p.get('life')) and isinstance(p.get('zones'),list) and p['zones'] and isinstance(p.get('layout'),list) and len(p['layout'])>=3 and isinstance(p.get('ground_objects'),list) and p['ground_objects']):
   r.bad('PLACE_FIELDS',pid,'family/mood/life, actual scene layout & ground bindings, multiple meaningful zones');continue
  zones[pid]={z.get('id') for z in p['zones'] if isinstance(z,dict) and text(z.get('id')) and text(z.get('purpose')) and text(z.get('anchor_object'))}
  if len(zones[pid])!=len(p['zones']):r.bad('ZONE',pid,'each zone needs unique physical anchor and purpose')
  for ob in p['layout']:
   if not all(text(ob.get(k)) for k in ('object','asset_key','source_url','license','author')):r.bad('LAYOUT_LICENSE',pid,'actual layout object and online/authored provenance required')
 for eid,e in entities.items():
  if e.get('kind') not in ('actor','prop') or not text(e.get('root_object')) or not text(e.get('projection_object')) or not text(e.get('source')) or not e.get('places') or not set(e['places'])<=set(places):
   r.bad('ENTITY_FIELDS',eid,'persistent root/projection, source, and valid owning places required')
  if e.get('kind')=='actor' and not (text(e.get('head_object')) and text(e.get('pose_object')) and text(e.get('face_object'))):r.bad('ACTOR_FIELDS',eid,'actual head, pose, face object bindings required')
 for ev in events.values():
  if not (ev.get('entity') in entities and ev.get('kind') in ('enter','leave','teleport','attach','detach','reveal','hide','state','fast_move','turn','flash','black') and isinstance(ev.get('word'),int) and 0<=ev['word']<len(words) and isinstance(ev.get('frame'),int) and 1<=ev['frame']<=n and abs(ev['frame']-frame_word(words,ev['word'],FPS))<=3 and text(ev.get('why'))):
   r.bad('EVENT',ev.get('id'),'actual entity/action event at resolved word with reason required')
 for e in m['exceptions']:
  if e.get('rule') not in SCOPED or not text(e.get('scope')) or not text(e.get('reason')) or not isinstance(e.get('evidence_frames'),list) or not e['evidence_frames'] or any(not isinstance(f,int) or not 1<=f<=n for f in e['evidence_frames']):
   r.bad('EXCEPTION',e['id'],'scoped narrative exception with actual frame evidence; no blanket waiver')
 prev_word=-1
 for b in m['beats']:
  bid=b['id'];p=b.get('place');z=b.get('zone');w1=b.get('word_first');w2=b.get('word_last')
  if not (p in places and z in zones.get(p,set()) and b.get('route') in routes and b.get('subject') in entities and all(text(b.get(k)) for k in ('sentence','visual_verb','why','state_id')) and isinstance(b.get('required_visible'),list) and b['required_visible'] and set(b['required_visible'])<=set(entities) and isinstance(b.get('events'),list) and set(b['events'])<=set(events)):
   r.bad('BEAT_FIELDS',bid,'sentence/visual verb/why/state/camera route/physical subject/visible required entities/events missing')
  for eid,win in b.get('visibility_windows',{}).items():
   if eid not in b.get('required_visible',[]) or not isinstance(win,list) or len(win)!=2 or not all(isinstance(q,int) for q in win) or not b['start']<=win[0]<=win[1]<=b['end']:r.bad('VISIBILITY_WINDOW',bid,'explicit required visibility window must be inside beat')
  if not (isinstance(w1,int) and isinstance(w2,int) and 0<=w1<=w2<len(words) and w1==prev_word+1):
   r.bad('BEAT_WORDS',bid,'every timed word must be used once, in order')
  else:
   if not b['start']<=frame_word(words,w1,FPS)<=b['start']+3:r.bad('BEAT_SYNC',bid,'beat starts on first named word, 0–3 frames early')
   if frame_word(words,w2,FPS)>b['end']:r.bad('BEAT_SYNC',bid,'last named word outside beat')
   prev_word=w2
 if prev_word!=len(words)-1:r.bad('BEAT_WORDS','beats','every recorded word must be covered')
 for route in m['routes']:
  rid=route['id'];p=route.get('place');st=route.get('stations')
  if p not in places or not isinstance(st,list) or len(st)<1:r.bad('ROUTE_FIELDS',rid,'place-owned physical route with stations required');continue
  prior=-1
  for k,q in enumerate(st):
   fr=q.get('frame');bid=q.get('beat');mode=q.get('move');size=q.get('size')
   if not (isinstance(fr,int) and 1<=fr<=n and fr>prior and bid in beats and beats[bid].get('place')==p and q.get('subject') in entities and q.get('side') in ('left','right','axis','insert') and size in ('wide','full','medium','mcu','cu','insert','drone') and mode in MOVES|{'start'} and text(q.get('why')) and vec(q.get('camera'),3) and vec(q.get('target'),3) and finite(q.get('fov')) and q.get('camera_style') in ('player','special') and (q['camera_style']=='player' or text(q.get('special_reason')))):
    r.bad('STATION_FIELDS',rid,'actual timed camera/target/subject/side/size/move/reason/FOV/film style')
   if k and mode not in ('hold','whip','crash_zoom','shake') and (not isinstance(q.get('ease_frames'),int) or q['ease_frames']<8):
    r.bad('EASE',rid,'travel move must ease >=8 frames')
   if isinstance(fr,int):prior=fr
 for i,s in enumerate(m['shots']):
  sid=s['id'];p=s.get('place');rid=s.get('route');tr=s.get('transition')
  if not (p in places and s.get('zone') in zones.get(p,set()) and rid in routes and routes[rid].get('place')==p and s.get('subject') in entities and text(s.get('why')) and isinstance(tr,dict) and tr.get('reason') in CUT_CODES and text(tr.get('why')) and isinstance(tr.get('word'),int) and 0<=tr['word']<len(words) and s.get('kind') in ('action','dialogue','insert','reaction','establish','reveal','hold')):
   r.bad('SHOT_FIELDS',sid,'timed place/zone/route/subject/kind/why/cut reason/word required');continue
  if s['kind']=='dialogue' and not (isinstance(s.get('line_entities'),list) and len(s['line_entities'])==2 and len(set(s['line_entities']))==2 and set(s['line_entities'])<=set(entities)):r.bad('DIALOGUE_LINE',sid,'dialogue staging must name actual two-subject 180-degree line')
  if not s['start']<=frame_word(words,tr['word'],FPS)<=s['start']+3:r.bad('CUT_SYNC',sid,'cut must land 0–3 frames before named word')
  if (i==0)!=(tr['reason']=='opening'):r.bad('CUT_REASON',sid,'opening only for first shot')
  if tr['reason']=='read_object' and (not isinstance(s.get('read_words'),int) or s['read_words']<0 or (s['end']-s['start']+1)/FPS<.5+.25*s['read_words']):r.bad('INSERT_READ_TIME',sid,'actual insert needs 0.5s + 0.25s per word read on object')
  if i and tr['reason']=='place' and m['shots'][i-1].get('place')==p:r.bad('CUT_REASON',sid,'fake place change inside same place')
  st=routes[rid].get('stations',[])
  if st:
   if st[0].get('frame')!=s['start'] or st[-1].get('frame',0)>s['end']:r.bad('ROUTE_COVERAGE',sid,'route starts at shot start/stays inside shot')
   own=[b for b in m['beats'] if b.get('route')==rid]
   for b in own:
    if b['start']<s['start'] or b['end']>s['end'] or not any(q.get('beat')==b['id'] and abs(q.get('frame',-100)-frame_word(words,b['word_first'],FPS))<=3 for q in st):r.bad('ROUTE_CUE',b['id'],'every sentence has word-timed station in same physical shot')
   if s['end']-s['start']+1>3*FPS and (len(st)<2 or not any(q.get('move') not in ('hold','start') for q in st[1:])) and not r.exc(m,'long_shot',sid):r.bad('STATIC_ROUTE',sid,'>3s requires multiple purposeful moving stations, not one static picture')
  if s.get('callback_of'):
   earlier={q['id'] for q in m['shots'][:i]}
   if s['callback_of'] not in earlier or not text(s.get('callback_why')):r.bad('CALLBACK',sid,'repeat must reference earlier shot & narrative rationale')
 used_routes=Counter(s.get('route') for s in m['shots'])
 if any(v!=1 for v in used_routes.values()) or set(used_routes)!=set(routes):r.bad('ROUTE_OWNERSHIP','routes','one persistent route per physical shot; don’t reset camera per sentence')
 for b in m['beats']:
  owner=at(m['shots'],b['start'])
  if not owner or owner.get('route')!=b.get('route') or owner.get('place')!=b.get('place'):r.bad('BEAT_OWNER',b['id'],'beat belongs to physical shot route/place')
 from world_gate import check_world_plan
 check_world_plan(m,r)
 return r
def required_frames(m):
 n=m['frames'];f={1,n}
 f.update(range(1,n+1,FPS//2));f.update(q['frame'] for p in m['places'] for q in p.get('environment',{}).get('panoramas',[]));f.update(range(1,min(n,3*FPS)+1,FPS//4))
 for row in m['shots']+m['beats']:
  a,b=row['start'],row['end'];f.update([a,(a+b)//2,b])
 for e in m['exceptions']:f.update(e['evidence_frames'])
 for e in m['events']:
  k=e['frame'];f.update(x for x in (k-1,k,k+1) if 1<=x<=n)
 for rt in m['routes']:
  for st in rt['stations']:
   k=st['frame'];f.update(x for x in range(k-8,k+9) if 1<=x<=n)
 return sorted(f)
def layout_sig(elements):
 # Actual mesh bounds normalized by common translation+scale, object names ignored.
 # Pure same-family scaled copies hash identically (coarse quantization guards float noise).
 if len(elements)<3:raise ValueError('layout needs >=3 evaluated meshes')
 for e in elements:
  if not text(e.get('asset_key')) or not vec(e.get('lo'),3) or not vec(e.get('hi'),3):raise ValueError('layout evaluated bounds/asset_key missing')
 mins=[min(e['lo'][d] for e in elements) for d in range(3)];maxs=[max(e['hi'][d] for e in elements) for d in range(3)]
 span=max(b-a for a,b in zip(mins,maxs))
 if span<=1e-8:raise ValueError('degenerate layout')
 def q(v,d):return round((v-mins[d])/span*50)
 return digest(sorted((e['asset_key'],tuple(q(x,d) for d,x in enumerate(e['lo'])),tuple(q(x,d) for d,x in enumerate(e['hi']))) for e in elements))
def sample_size(s,subject,kind):
 e=s['entities'][subject]
 return role_share(e.get('head_bbox') if kind=='actor' else e.get('bbox'))
def actual_group(s,entities,shot):
 if shot['kind']=='insert':return 'insert'
 heads=[role_share(e.get('head_bbox')) for i,e in s['entities'].items() if entities[i]['kind']=='actor' and e.get('head_visible')]
 largest=max(heads,default=0)
 return 'close' if largest>=.18 else 'medium' if largest>=.10 else 'wide_full'
def validate_telemetry(m,words,t,r=None,allow_fixture=False):
 r=r or validate_plan(m,words)
 if r.errors:return r
 if not r.require(t.get('producer')=='blender-evaluated-v1' or (allow_fixture and t.get('producer')=='synthetic-unit-test'),'TELEMETRY_PRODUCER','telemetry','actual Blender evaluated capture required'):return r
 if not r.require(t.get('manifest_digest')==digest(m) and isinstance(t.get('samples'),list) and isinstance(t.get('layouts'),dict),'TELEMETRY_BIND','telemetry','actual samples & layouts must bind exact plan'):return r
 from prop_policy import verify_prop_evidence
 verify_prop_evidence(m,t.get('prop_proof'),'animatic',range(1,m['frames']+1),r,allow_fixture=allow_fixture)
 n=m['frames'];stud=m['avatar_height_units']/5;places=idx(m['places']);ents=idx(m['entities']);routes=idx(m['routes']);evs=idx(m['events'])
 samples={};layout={}
 for p in places:
  try:
   x=t['layouts'][p];layout[p]=layout_sig(x)
   declared={z['object']:z['asset_key'] for z in places[p]['layout']}
   observed={z.get('object'):z.get('asset_key') for z in x}
   if declared!=observed:raise ValueError('layout object/source binding differs')
  except (ValueError,KeyError,TypeError) as e:r.bad('LAYOUT_EVIDENCE',p,str(e))
 for a,b in [(a,b) for a in layout for b in layout if a<b]:
  if layout[a]==layout[b] and not (places[a].get('shared_layout_with')==b or places[b].get('shared_layout_with')==a):
   r.bad('DUPLICATE_LAYOUT',a+'/'+b,'renamed or scaled copy is not a distinct location; explicit legitimate revisit needed')
 for s in t['samples']:
  fr=s.get('frame');p=s.get('place');cam=s.get('camera',{});es=s.get('entities')
  if fr in samples or fr not in range(1,n+1):r.bad('SAMPLE_FRAME',fr,'unique frame inside complete timeline');continue
  shot=at(m['shots'],fr)
  if not (p==shot['place'] and text(s.get('scene_token')) and isinstance(es,dict) and set(es)==set(ents) and all(vec(cam.get(k),3) for k in ('pos','forward')) and finite(cam.get('fov')) and finite(cam.get('height')) and norm(cam['forward'])>.5 and cam.get('perspective') is True and cam.get('dof') is False and isinstance(s.get('visible_layout'),list) and isinstance(s.get('context'),list)):
   r.bad('SAMPLE_FIELDS',fr,'evaluated place, scene, all entity bindings, real perspective camera, physical height, visibility required');continue
  for eid,e in es.items():
   if not (vec(e.get('pos'),3) and vec(e.get('quat'),4) and text(e.get('instance')) and isinstance(e.get('active'),bool) and isinstance(e.get('visible'),bool) and isinstance(e.get('head_visible'),bool) and (e.get('bbox') is None or vec(e['bbox'],4)) and (e.get('head_bbox') is None or vec(e['head_bbox'],4)) and text(e.get('pose_sig')) and text(e.get('face_sig')) and isinstance(e.get('parent'),str)):
    r.bad('ENTITY_SAMPLE',str(fr)+':'+eid,'evaluated transform, visibility, projection, pose/face, parent required')
   elif e['head_visible'] and (not e['visible'] or not box_visible(e['head_bbox'])):r.bad('PROJECTION',str(fr)+':'+eid,'visible head lacks real in-frame projection')
   elif e['active'] and p not in ents[eid]['places']:r.bad('PLACE_STATE',str(fr)+':'+eid,'entity present outside owned place')
  samples[fr]=s
 missing=set(required_frames(m))-set(samples)
 if missing:r.bad('SAMPLE_COVERAGE','telemetry',f'{len(missing)} missing required frames: {sorted(missing)[:16]}')
 if r.errors:return r
 # Validate actual field binding, composition, visible story subjects, scene persistence.
 weighted=Counter();family=Counter();place_zones=defaultdict(set);layout_pos=defaultdict(set);player=0;noninsert=0
 seq=sorted(samples);scene_by_place={};inst_by_place={}
 for i,fr in enumerate(seq):
  v=samples[fr];shot=at(m['shots'],fr);beat=at(m['beats'],fr);p=v['place'];es=v['entities'];cam=v['camera'];wt=(seq[i+1]-fr if i+1<len(seq) else 1)
  for eid in ents:
   if (p,eid) in inst_by_place and inst_by_place[(p,eid)]!=es[eid]['instance']:r.bad('STATE_REBUILT',f'{fr}:{eid}','entity recreated inside place instead of persistent state')
   inst_by_place[p,eid]=es[eid]['instance']
  if p in scene_by_place and scene_by_place[p]!=v['scene_token']:r.bad('PLACE_REBUILT',fr,'physical place rebuilt between shots')
  scene_by_place[p]=v['scene_token']
  actual=actual_group(v,ents,shot);weighted[actual]+=wt
  people=sum(e['head_visible'] for eid,e in es.items() if ents[eid]['kind']=='actor');weighted['people_2plus']+=wt*(people>=2)
  family[places[p]['family']]+=wt;place_zones[p].add(beat['zone'])
  wanted=beat['required_visible']
  for eid in wanted:
   e=es[eid];visible=e['head_visible'] if ents[eid]['kind']=='actor' else (e['visible'] and box_visible(e['bbox']))
   window=beat.get('visibility_windows',{}).get(eid,[beat['start'],beat['end']]);required_now=window[0]<=fr<=window[1]
   if required_now and not visible:r.bad('STORY_VISIBILITY',f'{fr}:{eid}','required physical subject/event hidden or off screen')
   bb=e['head_bbox'] if ents[eid]['kind']=='actor' else e['bbox']
   if required_now and visible and (bb is None or role_share(bb)<.018 or (min(1,bb[2])-max(0,bb[0]))<.015):r.bad('TINY_SUBJECT',f'{fr}:{eid}','critical framed object/head is too clipped/small to read')
   if required_now and visible and bb and (beat.get('critical') or shot['kind'] in ('insert','reaction','reveal')) and eid==shot['subject']:
    cx=(bb[0]+bb[2])/2;cy=(bb[1]+bb[3])/2
    if not (.111<=cx<=.833 and .125<=cy<=.656) or role_share(bb)<.045:r.bad('KEY_SAFE_BOX',f'{fr}:{eid}','important face/object must be legible in guide safe region, not cropped by captions/UI')
  if not v['visible_layout'] and shot['kind']!='insert':r.bad('EMPTY_SET',fr,'non-insert needs an actually visible environment object')
  if v.get('camera_collision') is not False:r.bad('CAMERA_COLLISION',fr,'actual camera blocked: '+str(v.get('camera_collision_detail',{}).get('reason','missing physical result')))
  # A station owns framing until next station. Validate actual, calibrated height and distance.
  stations=routes[shot['route']]['stations'];st=max((q for q in stations if q['frame']<=fr),key=lambda q:q['frame'],default=stations[0])
  need_context=shot['kind'] not in ('insert','reaction') and st['size'] in ('wide','full','medium','drone')
  if not valid_collision_detail(v.get('camera_collision_detail'),v.get('camera_collision'),need_context):r.bad('COLLISION_PROOF_VERSION',fr,'current physical volume/sphere and context-frustum evaluated evidence required; short-ray boolean insufficient')

  if shot['kind']!='insert':
   noninsert+=wt
   if st['camera_style']=='player':
    player+=wt;target=es[st['subject']]['pos'];d=distance(cam['pos'],target)/stud;pitch=math.degrees(math.asin(max(-1,min(1,cam['forward'][2]/norm(cam['forward'])))));ht=cam['height']/stud
    if not (PLAYER['fov'][0]-2<=cam['fov']<=PLAYER['fov'][1]+2 and 6.75<=ht<=13.25 and -32<=pitch<=-13 and 8.5<=d<=16.5):
     r.bad('PLAYER_CAMERA',f'{fr}:{shot["id"]}',f'actual FOV={cam["fov"]:.1f}, height={ht:.1f}stud, pitch={pitch:.1f}, distance={d:.1f}stud')
  # Actual camera compared at planned stations (not just labels).
  for q in stations:
   if q['frame']==fr and (distance(q['camera'],cam['pos'])/stud>.5 or abs(q['fov']-cam['fov'])>2 or (angle(sub(q['target'],cam['pos']),cam['forward']) or 0)>8):
    r.bad('STATION_NOT_IMPLEMENTED',f'{fr}:{q["beat"]}','actual camera differs from route station; no metadata-only fulfillment')
 # Aggregate frame-weighted share rather than number of shots.
 for k,(lo,hi) in COMPOSITION.items():
  v=weighted[k]/n;r.metrics[k]=round(v,4)
  if not lo-RATIO_TOL<=v<=hi+RATIO_TOL and not r.exc(m,'composition_ratio',k):r.bad('COMPOSITION_RATIO',k,f'{v:.1%} out of default {lo:.0%}–{hi:.0%}')
 if noninsert and player/noninsert<MIN_PLAYER and not r.exc(m,'player_default','episode'):r.bad('PLAYER_SHARE','episode',f'player-camera intended share {player/noninsert:.1%}, minimum {MIN_PLAYER:.0%}')
 r.metrics['player_share']=round(player/max(1,noninsert),4);r.metrics['family_time_share']={k:round(v/n,4) for k,v in family.items()};r.metrics['layout_signatures']=layout
 for fam,num in family.items():
  if num/n>MAX_FAMILY_SHARE:
   # Same boardroom can be legitimate: needs actual diverse zones and reviewed exception, not a quota.
   if not r.exc(m,'family_share',fam) or len(set().union(*(place_zones[p] for p in places if places[p]['family']==fam)))<3:
    r.bad('DOMINANT_FAMILY',fam,f'{num/n:.1%} time one physical family; scoped why + >=3 used physical zones needed')
 # Actual story-camera wide/moving coverage is separate from no-actor panoramas.
 from world_gate import context_summary
 for pid,pdef in places.items():
  if pdef['environment']['kind']!='outdoor':continue
  eligible=[(f,context_summary(s['context'])) for f,s in samples.items() if s['place']==pid and actual_group(s,ents,at(m['shots'],f))=='wide_full' and at(m['shots'],f)['kind']!='insert']
  if not eligible or not any(c['non_ground_coverage']>=.12 and c['far_context_coverage']>=.04 and c['depth_span_studs']>=6 for f,c in eligible):
   r.bad('WORLD_STORY_WIDE_EMPTY',pid,'actual story wide camera has no meaningful deep environment beyond props/isolated block')
 # New place geography before 2s. Do not count renamed place as new set.
 for shot in m['shots']:
  pos=m['shots'].index(shot)
  if pos==0 or m['shots'][pos-1]['place']!=shot['place']:
   found=any(s['place']==shot['place'] and actual_group(s,ents,at(m['shots'],f))=='wide_full' and len(s['visible_layout'])>=2 for f,s in samples.items() if shot['start']<=f<=min(n,shot['start']+2*FPS-1))
   if not found:r.bad('ESTABLISH',shot['id'],'new place needs actual wide/full with environmental context within 2s')
 # Evidence for each word-timed visual cue. Must see a different physical composition/new pose/event, not a descriptive string.
 for b in m['beats']:
  a=samples[b['start']];z=samples[b['end']];mid=samples[(b['start']+b['end'])//2];prior=samples.get(b['start']-1,a);shot=at(m['shots'],b['start'])
  motion=max(distance(a['camera']['pos'],z['camera']['pos']),distance(a['camera']['pos'],mid['camera']['pos']))/stud
  turn=max(angle(a['camera']['forward'],z['camera']['forward']) or 0,angle(a['camera']['forward'],mid['camera']['forward']) or 0)
  changed=False
  for eid in b['required_visible']:
   x=a['entities'][eid];y=z['entities'][eid];k=mid['entities'][eid]
   if (distance(x['pos'],y['pos'])/stud>.25 or distance(x['pos'],k['pos'])/stud>.25 or x['pose_sig']!=y['pose_sig'] or x['face_sig']!=y['face_sig'] or x['active']!=y['active'] or x['parent']!=y['parent'] or prior['entities'][eid]['pose_sig']!=x['pose_sig'] or prior['entities'][eid]['face_sig']!=x['face_sig']):changed=True
  if b['start']!=shot['start'] and motion<.25 and turn<5 and not changed and not b['events'] and not r.exc(m,'long_shot',b['id']):
   r.bad('NO_VISUAL_CUE',b['id'],'sentence has no cut, real move, new pose, prop or visible change')
 for ev in m['events']:
  f=ev['frame'];a=samples[max(1,f-1)]['entities'][ev['entity']];z=samples[min(n,f+1)]['entities'][ev['entity']];kind=ev['kind'];ok=True
  if kind=='enter':ok=not a['active'] and z['active']
  elif kind=='reveal':ok=(not a['visible'] and z['visible']) or (not a['active'] and z['active'])
  elif kind in ('leave','hide'):ok=a['active'] and not z['active']
  elif kind=='attach':ok=a['parent']!=z['parent'] and bool(z['parent'])
  elif kind=='detach':ok=bool(a['parent']) and not z['parent']
  elif kind in ('teleport','fast_move'):ok=distance(a['pos'],z['pos'])/stud>.30
  elif kind=='turn':ok=distance(a['quat'],z['quat'])>.03
  elif kind=='state':ok=(a['pose_sig']!=z['pose_sig'] or a['face_sig']!=z['face_sig'] or a['active']!=z['active'] or distance(a['pos'],z['pos'])/stud>.10)
  if not ok:r.bad('EVENT_NOT_IMPLEMENTED',ev['id'],'actual entity state around timed event does not match intended action')
 # Physical cuts and continuity. Compute geometric direction and projected size from evaluated scene.
 previous=None;close_prev=False;signatures=[]
 for shot in m['shots']:
  sid=shot['id'];s0=samples[shot['start']];sm=samples[(shot['start']+shot['end'])//2];s1=samples[shot['end']];subj=shot['subject'];kind=ents[subj]['kind'];tr=shot['transition'];mid_group=actual_group(sm,ents,shot)
  actual_cu=kind=='actor' and sample_size(sm,subj,kind)>=.30
  if close_prev and actual_cu:r.bad('CONSECUTIVE_CLOSE',sid,'two actual close-ups in sequence')
  close_prev=actual_cu
  if kind=='actor' and sample_size(sm,subj,kind)>=.30 and (shot['end']-shot['start']+1)/FPS>1.5 and not r.exc(m,'shot_size',sid):r.bad('LONG_CLOSE',sid,'close-ups are emphasis, <=1.5s by default')
  if previous:
   prev,p0=previous;reason=tr['reason'];same=prev['place']==shot['place'];same_subject=prev['subject']==subj
   a=p0['entities'][prev['subject']]['pos'];b=s0['entities'][subj]['pos'];td=distance(a,b)/stud
   ca=p0['camera']['pos'];cb=s0['camera']['pos'];ang=angle(sub(ca,a),sub(cb,b));sz0=sample_size(p0,prev['subject'],ents[prev['subject']]['kind']);sz1=sample_size(s0,subj,kind);sc=ratio(sz0,sz1)
   if same and reason=='time' and not text(tr.get('time_change')):r.bad('CUT_REASON',sid,'same-place time cut requires explicit diegetic time change')
   if same and td<SAME_PLACE_DISTANCE:
    if reason not in ('time','punchline','reveal','reaction','read_object','unreachable','dialogue','state_event'):r.bad('UNREASONED_CUT',sid,'same-place nearby targets default to continuous route')
    if reason in ('reaction','dialogue') and same_subject:r.bad('FALSE_REACTION_CUT',sid,'reaction/dialogue must switch to actual different subject')
    if reason=='unreachable' and not ((ang is not None and ang>90) or sc>3):r.bad('FALSE_UNREACHABLE',sid,'actual angle/scale did not need unreachable cut')
    if reason in ('punchline','reveal') and not tr.get('stressed_word'):r.bad('STRESS_WORD',sid,'punchline/reveal needs actual stressed word')
    if reason=='read_object' and (kind!='prop' or shot['kind']!='insert'):r.bad('INSERT_REASON',sid,'read_object must show actual prop insert')
    if reason=='state_event' and not any(e['frame'] in range(shot['start']-1,shot['start']+2) for e in m['events']):r.bad('STATE_CUT',sid,'state-event cut has no actual word-anchored event')
   if same and same_subject and not ((ang or 0)>=CUT_MIN_ANGLE or sc>=(PUNCH_MIN_SCALE if reason=='punchline' and (ang or 0)<CUT_MIN_ANGLE else CUT_MIN_SCALE)):
    r.bad('JUMP_CUT',sid,f'same subject direction={ang}, scale={sc:.2f}; needs 30 degrees or 1.5x (same-axis punch 1.6x)')
   if same and prev.get('line_entities') and set(prev['line_entities'])==set(shot.get('line_entities',[])) and prev['kind']!='insert' and shot['kind']!='insert':
    ids=sorted(prev['line_entities'])
    def side(s):
     x=s['entities'][ids[0]]['pos'];y=s['entities'][ids[1]]['pos'];c=s['camera']['pos'];d=sub(y,x);v=sub(c,x);return d[0]*v[1]-d[1]*v[0]
    sa,sb=side(p0),side(s0)
    if abs(sa)>stud*stud*.1 and abs(sb)>stud*stud*.1 and sa*sb<0:r.bad('AXIS_CROSS',sid,'actual 180-degree dialogue line crossed on hard cut; use continuous move/on-line/inserts')
   if same and reason!='time':
    for eid in ents:
     a0=p0['entities'][eid];a1=s0['entities'][eid];events=[e for e in m['events'] if e['entity']==eid and abs(e['frame']-shot['start'])<=1]
     if (a0['active']!=a1['active'] or a0['parent']!=a1['parent']) and not events:r.bad('STATE_POP',sid+':'+eid,'visibility/attachment changed without diegetic event')
     if a0['active'] and a1['active'] and distance(a0['pos'],a1['pos'])/stud>(.65 if ents[eid]['kind']=='actor' else .35) and not events:r.bad('STATE_TELEPORT',sid+':'+eid,'same-place adjacent actual transforms jumped; not a persistent route')
  previous=(shot,s1)
  # Camera signature ignores rig name, captures same physical framing even if subject label changed.
  c=sm['camera'];target=sm['entities'][subj]['pos'];sig=(layout[shot['place']],tuple(round(x/stud,1) for x in c['pos']),tuple(round(x,2) for x in c['forward']),round(c['fov'],1),round(sample_size(sm,subj,kind),2))
  signatures.append((shot,sig))
 repeated=0
 for i,(s,sg) in enumerate(signatures):
  def near(v):
   return v[0]==sg[0] and distance(v[1],sg[1])<=.65 and (angle(v[2],sg[2]) or 0)<=8 and abs(v[3]-sg[3])<=3 and (ratio(v[4],sg[4])<=1.20 or abs(v[4]-sg[4])<.01)
  match=next((p for p,v in signatures[:i] if v==sg or near(v)),None)
  if match and s.get('callback_of')!=match['id']:repeated+=1;r.bad('DUPLICATE_CAMERA',s['id'],f'identical evaluated physical framing as {match["id"]}, no valid callback')
 r.metrics['duplicate_camera_count']=repeated
 # Measure move type at consecutive actual timed route stations.
 movement=0;interval_total=0
 for i,fr in enumerate(seq[:-1]):
  nxt=seq[i+1];a=samples[fr];b=samples[nxt];sh=at(m['shots'],fr)
  if at(m['shots'],nxt)!=sh:continue
  dt=(nxt-fr)/FPS;interval_total+=dt
  d=distance(a['camera']['pos'],b['camera']['pos'])/stud;rot=angle(a['camera']['forward'],b['camera']['forward']) or 0
  if d/max(dt,1e-5)>.12 or rot/max(dt,1e-5)>2:movement+=dt
 for rt in m['routes']:
  st=rt['stations']
  for a,b in zip(st,st[1:]):
   x=samples[a['frame']];y=samples[b['frame']];mode=b['move'];sec=(b['frame']-a['frame'])/FPS
   d=distance(x['camera']['pos'],y['camera']['pos'])/stud;subj=b['subject'];u=x['entities'][subj]['pos'];v=y['entities'][subj]['pos']
   d0=distance(x['camera']['pos'],u);d1=distance(y['camera']['pos'],v);sc=ratio(sample_size(x,subj,ents[subj]['kind']),sample_size(y,subj,ents[subj]['kind']));ang=angle(sub(x['camera']['pos'],u),sub(y['camera']['pos'],v)) or 0
   if mode in ('glide','truck','drone','reveal') and d<1.0:r.bad('FAKE_MOVE',rt['id'],f'{mode} only {d:.2f} studs of actual travel')
   if mode=='push' and not (.17<=1-d1/max(d0,1e-6)<=.40 and 1.5<=sec<=4.5):r.bad('FAKE_PUSH',rt['id'],'real move must reduce subject distance by about 20–35% over 2–4s')
   if mode=='pull' and not (1.8<=sc<=4.3 and d1>d0 and 1.2<=sec<=3.5):r.bad('FAKE_PULL',rt['id'],'actual reveal pullback should change apparent scale 2–4x')
   if mode=='orbit' and not (20<=ang<=60 and 1.7<=sec<=4.3):r.bad('FAKE_ORBIT',rt['id'],f'actual orbit {ang:.1f}° over {sec:.2f}s')
   if mode not in ('crash_zoom','whip') and abs(x['camera']['fov']-y['camera']['fov'])>2:r.bad('ZOOM_NOT_MOVE',rt['id'],'physical camera travel, FOV zoom only deliberate crash')
   if mode=='hold' and sec>3 and not r.exc(m,'long_shot',rt['id']):r.bad('STATIC_HOLD',rt['id'],'static >3s requires intentional stillness evidence')
 # Actual route start/end speeds; if not a deliberate cut-on-motion, acceleration cannot be a linear jump.
 for rt in m['routes']:
  st=rt['stations']
  if len(st)<2:continue
  def speed(f):
   if f+1 not in samples or f not in samples:return 0.
   a=samples[f]['camera'];b=samples[f+1]['camera']
   return distance(a['pos'],b['pos'])/stud+(angle(a['forward'],b['forward']) or 0)/20
  a=st[0]['frame'];b=st[-1]['frame']
  if st[1]['move'] not in ('hold','whip','crash_zoom','shake'):
   speeds=[speed(f) for f in range(a,min(a+8,b))]
   if len(speeds)>=6 and max(speeds)>1e-4 and speeds[0]>.85*max(speeds) and not st[0].get('cut_on_motion'):
    r.bad('EASE_ACTUAL',rt['id'],'actual first 8 frames do not ease; linear jump into camera travel')
  for q in st[1:-1]:
   if q['move'] not in ('hold','whip','crash_zoom','shake') and speed(q['frame']-1)<1e-5 and speed(q['frame'])<1e-5:
    r.bad('ROUTE_STOP',rt['id'],'camera stalls at internal station rather than continuous travel')
 r.metrics['camera_moving_share']=round(movement/max(interval_total,1e-6),4)
 if r.metrics['camera_moving_share']<.60 and not r.exc(m,'low_motion','camera'):r.bad('CAMERA_MOTION_SHARE','episode','actual moving share %.1f%%; source 68–96%%, project lower gate 60%%'%(r.metrics['camera_moving_share']*100))
 dur=[(s['end']-s['start']+1)/FPS for s in m['shots']]
 r.metrics['median_physical_shot_sec']=statistics.median(dur);r.metrics['long_shot_time_share']=sum(x for x in dur if x>=3)/(n/FPS)
 if statistics.median(dur)>MAX_MEDIAN_SEGMENT and not r.exc(m,'cadence','episode'):r.bad('CADENCE', 'episode','median physical shot >2.6s; actual cue-driven route exceptions required')
 return r

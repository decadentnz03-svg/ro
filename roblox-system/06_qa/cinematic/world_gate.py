"""Place-owned world geography, actual environment-only panorama proofs and coverage.
Standalone proof passes only environment QA; never authorizes a full episode.
"""
import math,pathlib,argparse,sys,re
from urllib.parse import urlsplit
from gate import *
ROLES={'terrain','horizon','vegetation','path','water','bridge','building','landmark','prop','interior','floor','exit','foreground'}
OUTDOOR={'terrain','horizon','vegetation','path'}
INDOOR={'interior','floor','path'}
def check_world_plan(m,r):
 from prop_policy import check_prop_plan
 check_prop_plan(m,r)
 pmap=idx(m['places'])
 for p in m['places']:
  pid=p['id'];env=p.get('environment')
  if not isinstance(env,dict) or env.get('kind') not in ('outdoor','indoor') or not text(env.get('biome')) or not text(env.get('terrain_reason')) or not isinstance(env.get('required_features'),list) or not isinstance(env.get('connections'),list) or not isinstance(env.get('panoramas'),list):
   r.bad('WORLD_PLAN',pid,'place geography kind/biome/terrain rationale/features/connected route/panorama plan required');continue
  outdoor=env['kind']=='outdoor';req=set(env['required_features']);needed=OUTDOOR if outdoor else INDOOR
  if not needed<=req or not req<=ROLES:r.bad('WORLD_FEATURES',pid,f'expected {sorted(needed)} and story-specific features')
  if outdoor and 'water' not in req and not text(env.get('water_reason')):r.bad('WORLD_WATER',pid,'water required if story uses it; otherwise explicit biome/script rationale')
  layout=p.get('layout',[]);roles={o.get('role') for o in layout}
  if not req<=roles or not roles<=ROLES:r.bad('WORLD_GEOMETRY_BIND',pid,'all declared features require actual licensed mesh role bindings')
  if outdoor and not ({'building','landmark','bridge'}&roles):r.bad('WORLD_MIDGROUND',pid,'actual settlement/meaningful landmark/bridge for story place required')
  zones=idx(p['zones']);adj={k:set() for k in zones};layout_names={o['object']:o['role'] for o in layout}
  if outdoor and len(zones)<2:r.bad('WORLD_ZONES',pid,'outdoor place must have at least two meaningful connected zones, not isolated asset')
  for e in env['connections']:
   if e.get('from') not in zones or e.get('to') not in zones or e['from']==e['to'] or layout_names.get(e.get('object')) not in ('path','floor','bridge','exit'):
    r.bad('WORLD_PATH',pid,'connection requires actual path/bridge/floor mesh and two real anchors');continue
   adj[e['from']].add(e['to']);adj[e['to']].add(e['from'])
  visited=set();todo=[next(iter(adj))] if adj else []
  while todo:
   q=todo.pop()
   if q in visited:continue
   visited.add(q);todo.extend(adj[q]-visited)
  if set(adj)!=visited:r.bad('WORLD_DISCONNECTED',pid,'named actual zones must connect through mapped path network')
  # Real-world design precedents, not a named style/link with no geometry decision.
  refs=env.get('precedents');mapped=[];route_linked=False
  if not isinstance(refs,list) or not refs:r.bad('REAL_WORLD_PRECEDENT',pid,'read and cite actual outside-world design/terrain sources and map observed rules to built geometry');refs=[]
  for ref in refs:
   u=urlsplit(str(ref.get('url','')))
   if not (text(ref.get('id')) and text(ref.get('title')) and u.scheme=='https' and u.netloc and re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(ref.get('observed_on',''))) and ref.get('kind') in ('map','planning','architecture','terrain','observational') and isinstance(ref.get('decisions'),list) and ref['decisions']):
    r.bad('PRECEDENT_SOURCE',pid,'explicit checked real-world title/link/date/type and observations required');continue
   for d in ref['decisions']:
    if not (text(d.get('id')) and text(d.get('observation')) and len(d['observation'])>=12 and text(d.get('design')) and len(d['design'])>=12 and isinstance(d.get('objects'),list) and d['objects'] and set(d['objects'])<=set(layout_names) and isinstance(d.get('zones'),list) and d['zones'] and set(d['zones'])<=set(zones) and isinstance(d.get('connections'),list)):
     r.bad('PRECEDENT_MAPPING',pid,'each observed urban/terrain rule maps to actual mesh object IDs, zones and specific design decision');continue
    actual_edges={(e['from'],e['to']) for e in env['connections'] if 'from' in e and 'to' in e}
    for edge in d['connections']:
     pair=(edge.get('from'),edge.get('to'))
     if pair not in actual_edges and tuple(reversed(pair)) not in actual_edges:r.bad('PRECEDENT_ROUTE',d['id'],'mapped route must be actual connected path')
     else:route_linked=True
    mapped.append(d)
  if len(mapped)<2 or (outdoor and not route_linked):r.bad('PRECEDENT_DECISIONS',pid,'>=2 meaningful real-world geometry choices; outdoor maps at least one connected route')
  pans=env['panoramas'];ids=set();pzones=set()
  if len(pans)<(4 if outdoor else 3):r.bad('WORLD_PANOS',pid,'outdoor requires >=4 direction tests; indoor >=3 actual angles')
  for q in pans:
   if not (text(q.get('id')) and q['id'] not in ids and q.get('zone') in zones and isinstance(q.get('frame'),int) and 1<=q['frame']<=m['frames'] and vec(q.get('eye'),3) and vec(q.get('target'),3) and finite(q.get('fov')) and 40<=q['fov']<=85 and text(q.get('why'))):
    r.bad('WORLD_PANO_FIELDS',pid,'unique actual panorama camera at timed place, zone, physical eye/target/FOV and purpose')
   else:
    ids.add(q['id']);pzones.add(q['zone'])
    if m.get('shots') and at(m['shots'],q['frame'])['place']!=pid:r.bad('PANO_PLACE',q['id'],'panorama must pose its own actual place')
  if set(zones)-pzones and outdoor:r.bad('WORLD_ZONE_COVERAGE',pid,'every declared outdoor zone needs panorama evidence')
 return r
def coverage(boxes,w=40,h=70):
 # Conservative geometric proxy: projected bounding rectangles, no pixel segmentation claim.
 cells=set()
 for bb in boxes:
  if not vec(bb,4):continue
  xa=max(0,int(math.floor(bb[0]*w)));xb=min(w,int(math.ceil(bb[2]*w)));ya=max(0,int(math.floor(bb[1]*h)));yb=min(h,int(math.ceil(bb[3]*h)))
  cells.update((x,y) for x in range(xa,xb) for y in range(ya,yb))
 return len(cells)/(w*h)
def context_summary(rows):
 rows=[v for v in rows if v.get('visible') is True and box_visible(v.get('bbox')) and finite(v.get('depth_studs')) and v['depth_studs']>0]
 depth=[q['depth_studs'] for q in rows];far=[q for q in rows if q['role'] in ('horizon','vegetation','building','landmark','water') and q['depth_studs']>=12]
 meaningful=[q for q in rows if q['role'] not in ('terrain','floor','path')]
 return {'visible_roles':sorted({q['role'] for q in rows}),'non_ground_coverage':round(coverage([q['bbox'] for q in meaningful]),4),'far_context_coverage':round(coverage([q['bbox'] for q in far]),4),'depth_span_studs':round(max(depth)-min(depth),3) if depth else 0,'far_objects':len(far)}
def verify_world(m,world,root,r,verify_images=True,allow_fixture=False):
 """Validate actual camera geometry/panorama bytes; no PASS from declared model counts."""
 check_world_plan(m,r)
 if r.errors:return r
 if world.get('producer')!='blender-environment-v1' and not (allow_fixture and world.get('producer')=='synthetic-unit-test'):
  r.bad('WORLD_PRODUCER','world','actual no-actor Blender panorama rendering required');return r
 if world.get('manifest_digest')!=digest(m):r.bad('WORLD_BIND','world','must bind same manifest');return r
 from prop_policy import verify_prop_evidence
 verify_prop_evidence(m,world.get('prop_proof'),'world',[p['id']+':'+q['id'] for p in m['places'] for q in p['environment']['panoramas']],r,allow_fixture=allow_fixture,require_all=False)
 pmap=idx(m['places']);rows=world.get('panoramas');layouts=world.get('layouts')
 if world.get('producer')=='blender-environment-v1':
  for p in m['places']:
   for ref in p['environment']['precedents']:
    host=(urlsplit(ref['url']).hostname or '').lower()
    if host in ('example.com','example.invalid','example.org','localhost') or host.endswith('.invalid'):r.bad('PRECEDENT_PLACEHOLDER',p['id'],'actual proof cannot cite a mock/test source link')

 if not isinstance(rows,list) or not isinstance(layouts,dict):r.bad('WORLD_EVIDENCE','world','actual panoramas and world mesh layouts missing');return r
 want={(p['id'],q['id']):q for p in m['places'] for q in p['environment']['panoramas']};seen={};summaries=defaultdict(list)
 for e in rows:
  key=(e.get('place'),e.get('id'));q=want.get(key)
  if not q or key in seen:r.bad('WORLD_PANO_ID',key,'unique planned panorama required');continue
  seen[key]=e;pid=key[0];p=pmap[pid];cam=e.get('camera',{});ctx=e.get('context');expected={o['object']:o['role'] for o in p['layout']}
  if not valid_collision_detail(e.get('camera_collision_detail'),e.get('camera_collision'),True):
   r.bad('WORLD_COLLISION_PROOF',key,'current evaluated volume/sphere and near context frustum proof required; old short-center-ray boolean insufficient')
  elif e['camera_collision']:
   r.bad('WORLD_CAMERA_BLOCKED',key,str(e['camera_collision_detail'].get('reason')))

  if not (e.get('frame')==q['frame'] and e.get('zone')==q['zone'] and e.get('actor_count')==0 and text(e.get('scene_token')) and e.get('camera_collision') is False and vec(cam.get('pos'),3) and vec(cam.get('forward'),3) and norm(cam['forward'])>.5 and finite(cam.get('fov')) and isinstance(ctx,list) and set(x.get('object') for x in ctx)==set(expected)):
   r.bad('WORLD_PANO_EVAL',key,'actual zero-actor camera, all evaluated context meshes and collision evidence required');continue
  stud=m['avatar_height_units']/5
  if distance(cam['pos'],q['eye'])/stud>.5 or (angle(cam['forward'],sub(q['target'],cam['pos'])) or 0)>5 or abs(cam['fov']-q['fov'])>2:r.bad('WORLD_PANO_CAMERA',key,'actual panorama did not use planned physical camera')
  if any(x.get('role')!=expected.get(x['object']) or not isinstance(x.get('visible'),bool) or not finite(x.get('depth_studs')) or (x.get('bbox') is not None and not vec(x['bbox'],4)) for x in ctx):r.bad('WORLD_CONTEXT',key,'each evaluated mesh needs role/visibility/depth/projection');continue
  c=context_summary(ctx);summaries[pid].append((e,c))
  if p['environment']['kind']=='outdoor':
   if c['non_ground_coverage']<.16 or c['far_context_coverage']<.055 or c['depth_span_studs']<8 or not ({'terrain','path','water','bridge'}&set(c['visible_roles'])) or not ({'horizon','vegetation','building','landmark'}&set(c['visible_roles'])):
    r.bad('WORLD_EMPTY_BACKGROUND',key,f'only isolated block/blank background or missing meaningful depth: {c}')
  elif c['non_ground_coverage']<.23 or not ({'interior','building'}&set(c['visible_roles'])):r.bad('WORLD_EMPTY_INTERIOR',key,'actual room enclosure/function missing')
  if verify_images:
   file=(pathlib.Path(root)/e.get('image','')).resolve();base=pathlib.Path(root).resolve()
   try:
    if base not in file.parents or not file.is_file() or sha(file)!=e['sha256']:raise ValueError('missing/stale actual PNG bytes')
    from PIL import Image
    with Image.open(file) as im:
     if im.size!=(270,480):raise ValueError('panorama must be actual 270×480 render')
   except (OSError,KeyError,ValueError) as ex:r.bad('WORLD_PANO_BYTES',key,str(ex))
 if set(seen)!=set(want):r.bad('WORLD_PANO_COVERAGE','world','missing actual environment-only panoramas')
 for pid,p in pmap.items():
  z=layouts.get(pid,{});objs=z.get('objects',[]);actual={o.get('object'):o for o in objs}
  if set(actual)!={o['object'] for o in p['layout']} or any(not vec(o.get('lo'),3) or not vec(o.get('hi'),3) for o in objs):r.bad('WORLD_LAYOUT_BOUNDS',pid,'actual world mesh bounds incomplete');continue
  for q in p['layout']:
   if q.get('material_variant') and not text(actual[q['object']].get('material_sig')):
    r.bad('MATERIAL_VARIANT_EVIDENCE',pid+':'+q['object'],'claimed local recolor requires actual evaluated shader/material signature')
  zone_pos=z.get('zone_positions',{});zones=idx(p['zones'])
  if set(zone_pos)!=set(zones) or any(not vec(v,3) for v in zone_pos.values()):r.bad('WORLD_ANCHORS',pid,'actual zone anchors missing');continue
  for e in p['environment']['connections']:
   o=actual[e['object']];tol=(m['avatar_height_units']/5)*1.5
   if any(not all(o['lo'][i]-tol<=zone_pos[zid][i]<=o['hi'][i]+tol for i in (0,1)) for zid in (e['from'],e['to'])):r.bad('WORLD_PATH_GEOMETRY',pid+':'+e['object'],'actual path mesh does not reach both zone anchors')
  data=summaries.get(pid,[]);roles=set().union(*(set(c['visible_roles']) for _,c in data)) if data else set()
  if not set(p['environment']['required_features'])<=roles:r.bad('WORLD_FEATURE_VISIBLE',pid,'declared terrain/water/paths/vegetation not evidenced in actual cameras')
  displayed={q['object'] for e,c in data for q in e['context'] if q.get('visible') and box_visible(q.get('bbox'))}
  for ref in p['environment']['precedents']:
   for decision in ref['decisions']:
    if not set(decision['objects'])&displayed:r.bad('PRECEDENT_NOT_VISIBLE',pid+':'+decision['id'],'documented real-world design decision never evidenced in actual panorama')

  if data and len({e['scene_token'] for e,c in data})!=1:r.bad('WORLD_SCENE_RESET',pid,'panoramas not evaluated in same persistent scene')
  yaws=sorted({round(math.degrees(math.atan2(e['camera']['forward'][1],e['camera']['forward'][0]))%360,1) for e,c in data})
  if p['environment']['kind']=='outdoor':
   # Greedy distinct azimuths and circular coverage are geometric, not matching a template image.
   distinct=[]
   for y in yaws:
    if not any(min(abs(y-x),360-abs(y-x))<30 for x in distinct):distinct.append(y)
   gaps=[b-a for a,b in zip(yaws,yaws[1:])]+([360+yaws[0]-yaws[-1]] if yaws else [360])
   if len(distinct)<4 or max(gaps)>180:r.bad('WORLD_SWEEP',pid,'outdoor proof needs >=4 different actual yaw directions; no one-sided backdrop')
  elif len(yaws)<3:r.bad('WORLD_SWEEP',pid,'three actual distinct indoor perspectives required')
  r.metrics.setdefault('world_places',{})[pid]={'panoramas':len(data),'visible_features':sorted(roles),'azimuths':yaws,'views':[dict(id=e['id'],**c) for e,c in data]}
 # Same source model with different declared colour variant must really have a different evaluated material.
 variants=defaultdict(dict)
 for p in m['places']:
  actual={x.get('object'):x for x in layouts.get(p['id'],{}).get('objects',[])}
  for q in p['layout']:
   vid=q.get('material_variant')
   if not vid:continue
   sig=actual.get(q['object'],{}).get('material_sig')
   if not sig:continue
   old=variants[q['asset_key']]
   for ov,osig in old.items():
    if ov!=vid and osig==sig:r.bad('RECOLOR_NOT_IMPLEMENTED',q['object'],'declared different local colour variant reuses identical evaluated shader material')
   old[vid]=sig
 return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--manifest',required=True);p.add_argument('--world',required=True);p.add_argument('--root',required=True);p.add_argument('--report',required=True);a=p.parse_args()
 try:
  m=load(a.manifest);x=load(a.world);r=verify_world(m,x,a.root,Report());write(a.report,{'scope':'environment-only, NOT episode authorization',**r.obj()});print(json.dumps(r.obj(),ensure_ascii=False));raise SystemExit(0 if not r.errors else 2)
 except Exception as e:
  write(a.report,{'pass':False,'scope':'environment-only','error':str(e)});raise SystemExit(2)

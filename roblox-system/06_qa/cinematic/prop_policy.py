"""Strict physical-prop provenance: authored geography/shell != online sourced objects.
No network credentials or private filenames in receipts. The Blender collector independently
imports immutable model bytes and compares geometry; this pure validator binds its evidence.
"""
import pathlib,re,unicodedata
from urllib.parse import urlsplit,parse_qsl
from gate import Report,digest,text

PROP_VERSION='physical-props/1'
METHOD='independent-model-import-geometry-v1'
# Project-specific negative selections, NOT a global ban on an artist/provider.
BLACKLIST={
 'kenney-suburban':{'needles':['city-kit-suburban','city kit suburban','kenney-suburban'],'reason':'User rejected Kenney City Kit Suburban'},
 'A':{'needles':['1972fef4805f454385c196637bdcdb5f','22da287c0688203406d1705e83e8375f59a4d7502ace178435ba39fd28dc8d1b','stylized low poly town environment - city scene'],'reason':'User rejected candidate A'},
 'C':{'needles':['c7e3a158515c4e9da31ae52c30403cef','0de605fcc3bfa54e3b62811a794e279b4fe578ee143f685be66265c993b79146','low poly city game-ready'],'reason':'User rejected candidate C'},
 'E':{'needles':['0fef82e56bdf4220b430f1de7380d92e','2115b932f95547b90f184bc2c4a834d06816e13ebc4e3b969ea6bba00e828531','low poly village'],'reason':'User rejected candidate E'}
}
AUTHORED={
 'terrain':{'terrain_surface','hill','river_bed','ground'},
 'path':{'road_surface','sidewalk_surface','path_surface','road_marking','curb','bridge_deck','bridge_support'},
 'water':{'water_surface'},
 'structure':{'wall_shell','roof_shell','floor_slab','structural_column','foundation','stair_structure','opening_frame','glazing_surface'},
 'actor':{'body','head','face','hair','clothing','rig_component'},
 'effect':{'story_visual_effect','atmosphere','light_volume','nonphysical_overlay'},
}
IMPORTED={'small_prop','imported_environment'}
PROP_LABELS={'furniture','sofa','chair','desk','table','cabinet','shelf','lamp_fixture','streetlight','decoration','toy','vehicle','appliance','utensil','book','bin','sign','door','window_fixture','fence','bench','clock','food','plant_pot','other_physical_prop'}
ENV_LABELS={'architecture','terrain','vegetation','tree_canopy','tree_trunk','water','road','landmark','bridge','interior_shell'}
TREE_WORD=re.compile(r'(?<![a-z0-9])(?:tree|trees|pine|fir|spruce|oak|maple|birch|cypress|cay thong|cay co thu|tan cay)(?![a-z0-9])')
TOY_FORBIDDEN=re.compile(r'(?<![a-z0-9])(?:sofa|couch|chair|desk|table|cabinet|shelf|shelves|bookcase|lamp|streetlight|streetlamp|bench|bin|trashcan|vase|furniture|clock|fridge|refrigerator|television|ghe|ban ghe|tu do|den duong|den ban)(?![a-z0-9])')
# Names alone cannot prove semantics. Catch common, unambiguous attempted reclassification.
PROP_NAME=re.compile(r'(?<![a-z0-9])(?:sofa|couch|chair|chairs|desk|table|cabinet|shelf|shelves|bookcase|lamp|streetlight|streetlamp|bench|bin|trashcan|toy|toys|car|truck|bus|vehicle|vase|furniture|prop|props|clock|fridge|refrigerator|television|ghe|ban ghe|tu do|den duong|den ban|do choi|vat dung)(?![a-z0-9])')
HEX=re.compile(r'^[0-9a-f]{64}$')
LICENSES={'CC0-1.0':'https://creativecommons.org/publicdomain/zero/1.0/','CC-BY-4.0':'https://creativecommons.org/licenses/by/4.0/','CC-BY-3.0':'https://creativecommons.org/licenses/by/3.0/','MIT':'https://opensource.org/license/mit','Apache-2.0':'https://www.apache.org/licenses/LICENSE-2.0'}
SUPPORTED={'.glb','.blend','.fbx','.obj'}
def normalized(s):
 return unicodedata.normalize('NFKD',str(s).replace('đ','d').replace('Đ','D')).encode('ascii','ignore').decode().lower()
def physical_name(s):
 s=re.sub(r'([a-z])([A-Z])',r'\1 \2',str(s))
 return bool(PROP_NAME.search(normalized(s)))
def safe_rel(s):
 if not isinstance(s,str) or not s or '\\' in s:return False
 p=pathlib.PurePosixPath(s)
 return not p.is_absolute() and '..' not in p.parts and '.' not in p.parts
def good_hash(s):return isinstance(s,str) and bool(HEX.fullmatch(s))
def online_url(s):
 if not isinstance(s,str):return False
 try:u=urlsplit(s)
 except ValueError:return False
 h=(u.hostname or '').lower()
 return u.scheme=='https' and bool(h) and not u.username and not u.password and h not in ('localhost','example.com','example.org','example.net') and not h.endswith(('.invalid','.local')) and '.' in h and not any(re.search(r'token|signature|credential|auth|api.?key|password',k,re.I) for k,v in parse_qsl(u.query))
def blocked_source(*terms):
 alltext=normalized(' '.join(str(x) for x in terms)).replace('_',' ')
 return next((key for key,o in BLACKLIST.items() if any(normalized(n) in alltext for n in o['needles'])),None)
def check_prop_plan(m,r):
 inv=m.get('prop_provenance')
 if not isinstance(inv,dict) or inv.get('version')!=PROP_VERSION or not isinstance(inv.get('sources'),list) or not isinstance(inv.get('objects'),list):
  r.bad('PROP_INVENTORY','manifest','mandatory physical-props/1 sources and every renderable geometry object classification');return r
 sources={};objects={};entities={e.get('id'):e for e in m.get('entities',[]) if isinstance(e,dict)}
 for a in inv['sources']:
  if not isinstance(a,dict):r.bad('PROP_SOURCE_FIELDS','source','source object required');continue
  aid=a.get('id')
  if not text(aid) or aid in sources:r.bad('PROP_SOURCE_ID',aid,'unique source id required');continue
  sources[aid]=a
  if not (all(text(a.get(k)) for k in ('title','author','license','download_file','model_file','download_sha256','model_sha256')) and online_url(a.get('source_url')) and online_url(a.get('download_url')) and online_url(a.get('license_url')) and a.get('license') in LICENSES and good_hash(a.get('download_sha256')) and good_hash(a.get('model_sha256')) and safe_rel(a.get('download_file')) and safe_rel(a.get('model_file')) and pathlib.PurePosixPath(a['model_file']).suffix.lower() in SUPPORTED):
   r.bad('PROP_SOURCE_FIELDS',aid,'real online model page/download URL/author/permissive license and exact raw and model SHA-256; supported GLB/BLEND/FBX/OBJ (no texture/image substitute)');continue
  if a['license_url'].rstrip('/').lower()!=LICENSES[a['license']].rstrip('/').lower() and not (a['license'].startswith('CC') and a['license_url'].rstrip('/').endswith(('/legalcode','/deed.en')) and a['license_url'].startswith(LICENSES[a['license']])):
   r.bad('PROP_LICENSE_LINK',aid,'license URL must identify the declared license')
  if a['download_file']!=a['model_file']:
   if pathlib.PurePosixPath(a['download_file']).suffix.lower()!='.zip' or not safe_rel(a.get('archive_member')) or pathlib.PurePosixPath(a['archive_member']).suffix.lower()!=pathlib.PurePosixPath(a['model_file']).suffix.lower():
    r.bad('PROP_ARCHIVE_MEMBER',aid,'ZIP download must bind exact model entry and extracted byte hash')
  elif a.get('archive_member') or a['download_sha256']!=a['model_sha256']:
   r.bad('PROP_DIRECT_HASH',aid,'direct model download and imported model bytes must match')
  reject=blocked_source(aid,a.get('title'),a.get('source_url'),a.get('download_url'),a.get('download_sha256'),a.get('model_sha256'),a.get('model_file'))
  if reject:r.bad('PROJECT_ASSET_REJECTED',aid,BLACKLIST[reject]['reason'])
 for o in inv['objects']:
  if not isinstance(o,dict):r.bad('PROP_OBJECT_FIELDS','object','object classification required');continue
  name=o.get('object');cl=o.get('class');sem=o.get('semantic')
  if not text(name) or name in objects:r.bad('PROP_OBJECT_ID',name,'exact unique Blender object name required');continue
  objects[name]=o
  if not (text(o.get('physical_item')) and text(o.get('purpose'))):r.bad('PROP_SEMANTICS',name,'specific physical item group and actual function required; generic source claim not sufficient')
  if cl in IMPORTED:
   if o.get('source_id') not in sources or not text(o.get('source_object')) or sem not in (PROP_LABELS if cl=='small_prop' else ENV_LABELS):
    r.bad('PROP_MODEL_BIND',name,'each actual mesh/curve or instance source must bind exact imported model object, source id, and semantic class')
   if cl=='imported_environment' and physical_name(name+' '+str(o.get('source_object'))+' '+str(o.get('physical_item'))):
    r.bad('PROP_CLASSIFICATION',name,'physical furniture/street object cannot hide under imported environment; classify small_prop (same source model allowed)')
   if cl=='imported_environment' and sem=='vegetation' and TREE_WORD.search(normalized(name+' '+str(o.get('physical_item'))+' '+str(o.get('source_object')))):
    r.bad('TREE_CLASSIFICATION',name,'tree geometry cannot hide under generic vegetation: declare tree canopy/trunk explicitly')
  elif cl=='authored_toy':
   # Latest owner approval applies to toys/story-specific toy objects, NOT ordinary furnishings.
   if sem not in ('toy','story_specific_toy') or not text(o.get('toy_reason')) or o.get('source_id') or o.get('source_object') or TOY_FORBIDDEN.search(normalized(name+' '+str(o.get('physical_item'))+' '+str(o.get('purpose')))):
    r.bad('AUTHORED_TOY_SCOPE',name,'authored toy allowed only as deliberate toy/story-toy, never furniture/lights or generic physical prop')
  elif cl=='authored_tree':
   if sem not in ('tree_canopy','tree_trunk') or o.get('source_id') or o.get('source_object') or o.get('inspiration_source_id') not in sources or not text(o.get('inspiration_object')) or not text(o.get('modeling_decision')) or physical_name(name+' '+str(o.get('physical_item'))):
    r.bad('AUTHORED_TREE_SOURCE',name,'original tree variant must cite downloaded reference model and specific source geometry + original modeling decision')
  elif cl in AUTHORED:
   if sem not in AUTHORED[cl] or o.get('source_id') or o.get('source_object'):
    r.bad('PROP_AUTHORED_SCOPE',name,'only narrow authored geography/road/architectural shell/actor/effect purposes permitted')
   if physical_name(name+' '+str(o.get('physical_item'))+' '+str(o.get('purpose'))):
    r.bad('HANDMADE_PHYSICAL_PROP',name,'all physical small objects require actual sourced online model; no primitive/procedural furniture/fixtures or non-exempt props')
   if cl=='actor' and entities.get(o.get('entity'),{}).get('kind')!='actor':r.bad('PROP_ACTOR_SCOPE',name,'authored actor component must bind actual actor entity hierarchy (not its carried prop)')
  else:r.bad('PROP_UNCLASSIFIED',name,'unknown/placeholder geometry classification: fail closed')
 # All layout bindings and story prop projection meshes must be specifically inventoried.
 for p in m.get('places',[]):
  if not isinstance(p,dict):continue
  for x in p.get('layout',[]):
   if not isinstance(x,dict):continue
   name=x.get('object');o=objects.get(name)
   if not o:r.bad('PROP_LAYOUT_UNCLASSIFIED',name,'layout object missing complete geometry inventory')
   elif x.get('role')=='prop' and o.get('class') not in ('small_prop','authored_toy'):r.bad('HANDMADE_PHYSICAL_PROP',name,'prop layout role requires sourced small_prop or explicitly allowed authored toy')
   elif x.get('role')=='vegetation' and o.get('class') not in ('imported_environment','authored_tree'):r.bad('PROP_VEGETATION_SOURCE',name,'tree requires licensed actual online model or original faceted variant referencing actual downloaded model')
   if o and o.get('class') in IMPORTED and o.get('source_id') in sources:
    src=sources[o['source_id']]
    if any(x.get(k)!=src.get(k) for k in ('source_url','author','license')):r.bad('PROP_LAYOUT_SOURCE',name,'layout license/author/model page must match exact source inventory')
   reject=blocked_source(x.get('asset_key'),x.get('source_url'),name)
   if reject:r.bad('PROJECT_ASSET_REJECTED',name,BLACKLIST[reject]['reason'])
 for eid,e in entities.items():
  if e.get('kind')=='prop':
   o=objects.get(e.get('projection_object'),{})
   if o.get('class') not in ('small_prop','authored_toy'):r.bad('HANDMADE_PHYSICAL_PROP',eid,'story prop requires actual sourced model unless deliberate authored toy exception')
 for src in sources:
  if not any(o.get('source_id')==src or o.get('inspiration_source_id')==src for o in objects.values()):r.bad('PROP_UNUSED_SOURCE',src,'source claims must bind at least one specific geometry object')
 # An authored tree group must have an explicit faceted canopy (trunk alone is not proof).
 treegroups={o['physical_item'] for o in objects.values() if (o.get('class')=='authored_tree' or o.get('semantic') in ('tree_canopy','tree_trunk')) and 'physical_item' in o}
 for group in treegroups:
  if not any(o.get('class') in ('authored_tree','imported_environment') and o.get('physical_item')==group and o.get('semantic')=='tree_canopy' for o in objects.values()):
   r.bad('TREE_CANOPY_BIND',group,'tree requires actual named canopy geometry')
 check_lighting_plan(m,objects,r)
 return r

def valid_ranges(rows,n):
 return isinstance(rows,list) and all(isinstance(a,list) and len(a)==2 and all(isinstance(x,int) and not isinstance(x,bool) for x in a) and 1<=a[0]<=a[1]<=n for a in rows)
def inside_ranges(frame,ranges):return any(a<=frame<=b for a,b in ranges)
def check_lighting_plan(m,objects,r):
 n=m.get('frames',1);look=m.get('world_look')
 if not isinstance(look,dict) or not valid_ranges(look.get('night_ranges'),n) or not isinstance(look.get('lighting'),list):
  r.bad('WORLD_LOOK','manifest','explicit day/night ranges and lighting bindings (empty if no night/fixtures) required');return
 night=look['night_ranges'];lights={}
 for q in look['lighting']:
  if not isinstance(q,dict) or q.get('object') not in objects or q.get('object') in lights or q.get('kind') not in ('window_glow','fixture_light') or not valid_ranges(q.get('active_ranges'),n) or not text(q.get('why')):
   r.bad('LIGHT_BIND','world_look','specify exact fixture/window geometry, active frame ranges and reason');continue
  name=q['object'];lights[name]=q
  if q['kind']=='fixture_light' and not text(q.get('light_object')):r.bad('LIGHT_BIND',name,'streetlamp/fixture requires actual Blender light object')
  if not q['active_ranges'] and not text(q.get('dark_reason')):r.bad('LIGHT_BIND',name,'always-unlit fixture requires narrative reason')
  if night and not all(any(a<=f<=b for a,b in q['active_ranges']) for a,b in night for f in range(a,b+1)) and not text(q.get('dark_reason')):
   r.bad('LIGHT_DARK_REASON',name,'why is window/lamp off at night? explicit narrative reason required')
 if night:
  for name,o in objects.items():
   sem=o.get('semantic')
   if sem in ('glazing_surface','window_fixture','streetlight','lamp_fixture'):
    q=lights.get(name,{})
    if q.get('kind')!=('window_glow' if sem in ('glazing_surface','window_fixture') else 'fixture_light'):
     r.bad('LIGHT_BIND',name,'night scene needs actual warm window emission/real fixture illumination with an explicit dark schedule')
 for p in m.get('places',[]):
  if isinstance(p,dict) and re.search(r'(?<![a-z])(?:night|dem|toi)(?![a-z])',normalized(p.get('mood',''))):
   relevant=[q['frame'] for q in p.get('environment',{}).get('panoramas',[]) if isinstance(q.get('frame'),int)]+[s['start'] for s in m.get('shots',[]) if s.get('place')==p.get('id')]
   if relevant and not any(inside_ranges(f,night) for f in relevant):r.bad('NIGHT_RANGE',p.get('id'),'night mood must be explicitly scheduled for actual light audit')

def verify_prop_evidence(m,proof,scope,expected_scans,r,allow_fixture=False,require_all=True):
 inv=m.get('prop_provenance',{})
 if not isinstance(proof,dict) or proof.get('method')!=METHOD or proof.get('scope')!=scope or proof.get('manifest_digest')!=digest(m) or (proof.get('producer')!='blender-independent-import-v1' and not (allow_fixture and proof.get('producer')=='synthetic-unit-test')):
  r.bad('PROP_PROOF_MISSING',scope,'actual Blender independent model import and every rendered frame geometry scan required');return r
 cat=proof.get('catalog');obs=proof.get('objects');scans=proof.get('scans')
 if not isinstance(cat,dict) or not isinstance(obs,dict) or not isinstance(scans,dict):
  r.bad('PROP_PROOF_MISSING',scope,'source catalog/object/scanned frames missing');return r
 if set(scans)!=set(str(x) for x in expected_scans):r.bad('PROP_FRAME_COVERAGE',scope,'every actual render/panorama scan required')
 declared={o['object']:o for o in inv.get('objects',[]) if isinstance(o,dict) and 'object' in o};srcs={s['id']:s for s in inv.get('sources',[]) if isinstance(s,dict) and 'id' in s}
 if set(cat)!=set(srcs):r.bad('PROP_SOURCE_COVERAGE',scope,'actual independent import for all declared source files required')
 for aid,src in srcs.items():
  c=cat.get(aid,{})
  if c.get('download_sha256')!=src['download_sha256'] or c.get('model_sha256')!=src['model_sha256'] or not isinstance(c.get('geometry'),dict) or not c['geometry'] or (proof.get('producer')=='blender-independent-import-v1' and not text(c.get('blender'))):
   r.bad('PROP_SOURCE_HASH',aid,'independent importer must verify original download/model bytes and mesh catalog')
 union=set()
 for fr,record in scans.items():
  if not isinstance(record,list) or len(record)!=len(set(record)) or not record:r.bad('PROP_SCAN_FIELDS',fr,'each scan records all render-visible geometry names');continue
  union.update(record)
 if union!=set(obs):r.bad('PROP_SCAN_BIND',scope,'geometry observations must match complete frame scans')
 if union-set(declared):r.bad('PROP_UNCLASSIFIED',scope,'rendered unknown geometry: '+', '.join(sorted(union-set(declared))[:12]))
 for name,e in obs.items():
  plan=declared.get(name)
  if not plan or not isinstance(e,dict):
   r.bad('PROP_OBSERVATION_BIND',name,'actual observed object record missing/unknown');continue
  if any(e.get(k)!=plan.get(k) for k in ('class','semantic','physical_item','source_id','source_object','inspiration_source_id','inspiration_object')):r.bad('PROP_OBSERVATION_BIND',name,'actual geometry classification/source differs from inventory')
  sigs=e.get('geometry')
  if not isinstance(sigs,list) or not sigs or any(not good_hash(s) for s in sigs):r.bad('PROP_GEOMETRY',name,'actual geometry evidence missing');continue
  if plan['class'] in IMPORTED:
   expect=cat.get(plan.get('source_id'),{}).get('geometry',{}).get(plan.get('source_object'))
   if not isinstance(expect,list) or not expect or any(not good_hash(s) for s in expect) or not set(sigs)<=set(expect):
    r.bad('PROP_MESH_MISMATCH',name,'mesh/topology is not actual declared imported model object (texture or handmade primitive does not qualify)')
  if plan.get('class')=='authored_tree':
   ref=cat.get(plan.get('inspiration_source_id'),{}).get('geometry',{}).get(plan.get('inspiration_object'))
   if not isinstance(ref,list) or not ref or set(sigs)&set(ref):r.bad('TREE_ORIGINALITY',name,'reference geometry must be actually imported; authored variant cannot be copied source mesh')
  if plan.get('semantic')=='tree_canopy':
   shape=e.get('tree_shape',{})
   if not isinstance(shape.get('flat_fraction'),(int,float)) or shape['flat_fraction']<.65 or shape.get('sphere_components')!=0:r.bad('TREE_FACETED_CANOPY',name,'actual faceted polygon canopy needed, no round sphere/icosphere clusters')
 # Recorded actual light checks bind every active geometry/actual frame scan.
 lproof=proof.get('lighting')
 if not isinstance(lproof,dict) or set(lproof)!=set(scans):
  r.bad('LIGHT_EVIDENCE',scope,'actual window emission and lamp light evidence required for every scan')
 else:
  declared_lights={q['object']:q for q in m.get('world_look',{}).get('lighting',[])}
  for label,checks in lproof.items():
   if not isinstance(checks,dict):r.bad('LIGHT_EVIDENCE',label,'actual light checks missing');continue
   try:
    frame=int(label) if scope!='world' else next(q['frame'] for p in m['places'] for q in p['environment']['panoramas'] if p['id']+':'+q['id']==label)
   except (ValueError,StopIteration,KeyError):r.bad('LIGHT_EVIDENCE',label,'unbound light frame');continue
   expected={name for name in scans[label] if name in declared_lights and inside_ranges(frame,declared_lights[name]['active_ranges'])}
   if set(checks)!=expected:r.bad('LIGHT_EVIDENCE',label,'active scheduled lights/window emission not all evaluated')
   for name,e in checks.items():
    if not isinstance(e,dict) or e.get('kind')!=declared_lights.get(name,{}).get('kind') or e.get('warm') is not True or not isinstance(e.get('strength'),(int,float)) or e['strength']<=0:r.bad('LIGHT_NOT_REAL',name,'active light must be actual warm yellow emission or positive energy light node')
 if require_all:
  required={o for o,v in declared.items() if v.get('class') in ('small_prop','authored_toy')}
  if required-union:r.bad('PROP_NOT_OBSERVED',scope,'declared physical props not evidenced in any actual shot/panorama: '+', '.join(sorted(required-union)[:12]))
 r.metrics['physical_prop_provenance_'+scope]={'sources':len(cat),'scans':len(scans),'observed_geometry':len(obs),'verified_physical_prop_meshes':sum(declared.get(k,{}).get('class')=='small_prop' for k in union),'physical_items':len({declared[k]['physical_item'] for k in union&set(declared) if declared[k]['class']=='small_prop'})}
 return r

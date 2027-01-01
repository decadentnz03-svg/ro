"""Stock actual-native inventory and scoped donor region semantics. No rendering."""
import bpy,math,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[sys.argv.index('--')+1])
roots=['Redhead','Brother','Mom','FR01.Grandma','FR01.Uncle','FR01.Neighbor','FR01.Grandpa','FR01.Santa','DAD | R6','animal-golden-retriever']
s=bpy.context.scene;actors={};seen=set();reg=[];support=[]
def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def classify(o,root):
 n=o.name.lower()
 if root=='animal-golden-retriever':return 'accessory' if 'collar' in n else 'skin'
 if root=='DAD | R6':
  if 'hair' in n:return 'hair'
  if 'arm' in n or 'hand' in n or n=='r6 | head':return 'skin'
  if 'leg' in n or 'torso' in n:return 'wardrobe'
  return 'face'
 if n.endswith(' | head'):return 'face'
 if 'hair' in n or 'curl' in n or 'crop' in n or 'silver crown' in n or 'remy geometry' in n or 'moustache' in n or 'beard waves' in n:return 'hair'
 if n.endswith(' | left arm') or n.endswith(' | right arm'):return 'skin'
 if any(n.endswith(' | '+b) for b in ['left leg','right leg','torso']) or 'coat hem' in n:return 'wardrobe'
 return 'accessory'
for name in roots:
 root=bpy.data.objects.get(name)
 if root is None or root.name not in s.objects:continue
 pp=[];area=set()
 objs=[root,*root.children_recursive]
 for o in sorted(objs,key=lambda q:q.name):
  if o.name not in s.objects:continue
  seen.add(o.name);d={'object':o.name,'part_id':'root' if o==root else o.name}
  if o.type=='EMPTY' and (o==root or o.parent==root):
   d['native_joint']=True
   # Binds original six named joint pivot geometry; live location/rotation root tracks not included.
   d['rest_id']='R6-root:'+name if o==root else sha({'native_r6_joint':o.name,'parent':o.parent.name,'bind_location':list(o.location),'parent_inverse':[list(v) for v in o.matrix_parent_inverse]})
  if o.type=='MESH':
   role=classify(o,name);area.add(role);d['material_roles']={str(i):role for i,_ in enumerate(o.material_slots)}
   if not d['material_roles'] and o.data.polygons:raise ValueError('unclassified mesh without material slot: '+o.name)
   if role=='skin' and 'arm' in o.name.lower():reg.append({'actor':name,'object':o.name,'role':'skin','reason':'R6 arm texture contains both garment and visible skin; entire mesh/UV and material/texture byte identity locked as protected skin, no separate wardrobe tint allowed. Torso and legs preserve actual wardrobe material.'})
   if role=='face' and o.name.endswith(' | Head'):reg.append({'actor':name,'object':o.name,'role':'face','reason':'Original face/skin atlas is a single material; protect whole atlas and exact all linked geometry/UV as face (includes underlying skin). Arms independently protected conservative full material.'})
   if name!='DAD | R6' and (' | Left Leg' in o.name or ' | Right Leg' in o.name) and 'animal' not in name:
    support.append({'id':name+'/'+o.name+'/sole-middle','object':o.name,'local_point':[0,0,-1],'distance':8})
  pp.append(d)
 a={'parts':pp}
 if name=='FR01.Neighbor':a['absent_regions']={'hair':'Source bald adult; actual donor intentionally bald, no hair part.'}
 if name=='animal-golden-retriever':
  a['absent_regions']={'hair':'No separable hair mesh; sculpted low-poly golden coat in exact immutable body mesh/vertex material.','face':'No separate face slot; actual face, muzzle and fur share immutable whole-body skin geometry, armature and vertex material.'}
 actors[name]=a
art={};cams=[];prop={}
ledger={
 'house-geometry':{'category':'architecture','method':'self_build','provenance':'Actual new R3 build.py Blender geometry, no ready-made scene/map imported.','fit_note':'Source-required house living room/entry; oak floor and trim, window layout and open entry support the gift handoffs.'},
 'snow-exterior':{'category':'environment','method':'self_build','provenance':'Actual new R3 authored terrain, garden path, own detached house and snow conifers.','fit_note':'Separate neighboring exterior with fixed path support and clear actors, preserves loop from neighbor to Oma.'},
 'living-sofa':{'category':'furniture','method':'self_build','provenance':'Actual new R3 primitive upholstered sofa mesh set, own construction.','fit_note':'Width & depth scaled to original native R6 household scene, no environment relabel.'},
 'christmas-decoration':{'category':'other','method':'self_build','provenance':'R3 seasonal tree, glass balls and small canvas built as scoped simple geometry.','fit_note':'Household seasonal visual clue Christmas; no unrelated asset hunt needed.'},
 'hero-wrapped-present':{'category':'other','method':'self_build','provenance':'R3 purpose-built rigid parcel, ribbon and bow, constant appearance on verified semantic anchor.','fit_note':'Dimensions 1.30 × 1.18 × 1.10 BU; exactly shared repeated gift, supports actual grasp transfers.'}}
for o in s.objects:
 if o.name in seen:continue
 if o.type=='CAMERA':cams.append(o.name);continue
 if o.name=='Paket / Bezug':prop['gift']=o.name;continue
 if o.type=='LIGHT':art[o.name]={'category':'light','collision_check':False};continue
 cols=[c.name for c in o.users_collection];n=o.name.lower()
 if '04 • Schleifenpaket' in cols:a='hero-wrapped-present';cat='prop'
 elif '03 • Nachbarhaus / Gartenweg' in cols:a='snow-exterior';cat='environment'
 elif 'sofa' in n:a='living-sofa';cat='prop'
 elif any(v in n for v in ('seasonal tree','glass bauble','winter landscape','canvas / backing')):a='christmas-decoration';cat='prop'
 else:a='house-geometry';cat='set'
 art[o.name]={'category':cat,'asset_id':a,'collision_check':o.type=='MESH'}
 if o.type=='MESH':art[o.name]['camera_solid']=True
inv={'actors':actors,'art':art,'cameras':sorted(cams),'prop_anchors':prop,'support_probes':support}
assert sum(len(x['parts']) for x in actors.values())+len(art)+len(cams)+len(prop)==len(s.objects)
(p/'inventory.json').write_text(json.dumps(inv,ensure_ascii=False,indent=1)+'\n')
(p/'assets.json').write_text(json.dumps({'schema':1,'assets':ledger},ensure_ascii=False,indent=1)+'\n')
(p/'material-region-evidence.json').write_text(json.dumps({'method':'Conservative whole-material lock, no skin/face bypass; same actual donor and target full pixel/geometry hashed; mixed limb slots protected as skin for all pixels; separate other garment surfaces still locked as wardrobe.', 'regions':reg},ensure_ascii=False,indent=1)+'\n')
print('Actual complete inventory',len(s.objects),len(actors),len(art),len(support),len(prop),len(cams))

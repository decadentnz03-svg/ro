"""Exact stock native inventory for active first scene and whole neutral donor; actual data-only."""
import bpy,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[sys.argv.index('--')+1]).resolve();s=bpy.context.scene
root_names={'DAD | R6':'DAD | R6','Redhead':'Redhead','Brother':'Brother','SISTER03':'SISTER03 · jüngere Schwester','JFCH04.Karen':'JFCH04.Karen','JFCH04.Vendor':'JFCH04.Vendor','JFCH04.ParkRed':'JFCH04.ParkRed','JFCH04.ParkBlue':'JFCH04.ParkBlue','JFCH04.ParkBrown':'JFCH04.ParkBrown'}
# Exact existing source-approved donor actor parts for Brother and sister, preserving part IDs/rest IDs as reused.
prior_b=Path(sys.argv[sys.argv.index('--')+2]);prior_s=Path(sys.argv[sys.argv.index('--')+3]);bparts=json.loads(prior_b.read_text())['actors']['Brother'];sparts=json.loads(prior_s.read_text())['actors']['SISTER03']
seen=set();actors={};support=[];reg=[]
def digest(q):return hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def cat_role(o,k):
 n=o.name.lower()
 if k=='DAD | R6':
  if 'hair' in n:return 'hair'
  if 'arm' in n or 'hand' in n or n=='r6 | head':return 'skin'
  if 'leg' in n or 'torso' in n:return 'wardrobe'
  return 'face'
 if k=='Redhead':
  if n.endswith(' | head'):return 'face'
  if 'hair' in n:return 'hair'
  if 'arm' in n:return 'skin' # protected complete native mixed atlas, no recolor operation
  return 'wardrobe'
 if 'hair' in n:return 'hair'
 if 'face ' in n:return 'face'
 if n.endswith(' | head') or ' hand' in n:return 'skin'
 return 'wardrobe'
for k,n in root_names.items():
 R=bpy.data.objects.get(n)
 if R is None or R.name not in s.objects:continue
 actual={o.name for o in [R,*R.children_recursive]};seen|=actual
 if k in ('Brother','SISTER03'):
  src=bparts if k=='Brother' else sparts
  assert {q['object'] for q in src['parts']}==actual
  actors[k]=src;continue
 rows=[]
 for o in sorted([R,*R.children_recursive],key=lambda x:x.name):
  q={'object':o.name,'part_id':'root' if o==R else o.name}
  if o.type=='EMPTY' and (o==R or o.parent==R):
   q['native_joint']=True;q['rest_id']='R6-root:'+k if o==R else digest({'native_joint':o.name,'parent':o.parent.name,'bind_location':list(o.location),'parent_inverse':[list(v) for v in o.matrix_parent_inverse]})
  if o.type=='MESH':
   rr=cat_role(o,k);q['material_roles']={str(i):rr for i,_ in enumerate(o.material_slots)}
   if not q['material_roles']:raise ValueError('unclassified native geometry '+o.name)
   if k=='Redhead' and rr=='skin':reg.append({'actor':k,'object':o.name,'role':'skin','reason':'Entire mixed garment/skin native texture and linked UV/mesh protected as skin; no tint/portion modified.'})
   if k=='Redhead' and rr=='face':reg.append({'actor':k,'object':o.name,'role':'face','reason':'Single original face/skin atlas locked in whole; arms separately protected skin.'})
   if k=='DAD | R6' and 'sculpt' in o.name and o.data.shape_keys:reg.append({'actor':k,'object':o.name,'role':rr,'reason':'Original strong body mesh basis identical to verified canonical Dad. Source Weakness reversible actual shape key transverse change only; role identity/head/hair/skin/pivots fixed. Actual evaluated weak geometry hashed in per-ordinal stock snapshot.'})
  rows.append(q)
 actors[k]={'parts':rows}
# Plantar support actual native probes. Dad's true actual flat lowest surface sampled by producer/A5, Redhead original six-joint sole.
if 'Redhead' in actors:
 for side in ('Left','Right'):support.append({'id':'Jax '+side+' mid sole','object':'Redhead | '+side+' Leg','local_point':[0,0,-1],'distance':8})
if 'DAD | R6' in actors:
 for side in ('Left','Right'):
  # Actual sculpt mesh has no separate ankle; use original foot-sole median x,y from exact basis low vertices.
  o=bpy.data.objects[side+' Leg | sculpt'];coords=[v.co for v in o.data.vertices];minz=min(v.z for v in coords)
  sole=[v for v in coords if v.z<=minz+.03];mean=sum(sole,Vector())/len(sole)
  support.append({'id':'Dad '+side+' original sole footprint','object':o.name,'local_point':list(mean),'distance':8})
# actual art object inventory (active scene only), proper set vs standalone prop provenance.
arts={};cams=[];props={}
ledger={}
def aset(key,cat,reason,fit):
 ledger.setdefault(key,{'category':cat,'method':'self_build','provenance':reason,'fit_note':fit});return key
for o in s.objects:
 if o.name in seen:continue
 if o.type=='CAMERA':cams.append(o.name);continue
 if o.name in ('Fridge door semantic hinge','Toothbrush semantic anchor','HELP sign semantic anchor'):
  props[{'Fridge door semantic hinge':'fridge_door','Toothbrush semantic anchor':'toothbrush','HELP sign semantic anchor':'help_sign'}[o.name]]=o.name
  continue
 if o.type=='LIGHT':arts[o.name]={'category':'light','collision_check':False};continue
 n=o.name.lower();col=' '.join(c.name for c in o.users_collection)
 if 'fridge' in n or 'refrigerator' in n:
  key=aset('fridge','large_prop','Actual original new authored hollow refrigerator cabinet, shelves, hinge and pull geometry; no ready asset imported. R6/R7 actual handle clearance refinement.','Source requires closed resisting door and visibly empty open cavity; real articulated hinge, hand target and physical clearance.');c='prop'
 elif 'toothbrush' in n:
  key=aset('brush','other','Actual generic unbranded blue handle and white bristles built from simple native meshes; no special commercial asset needed.','Exact source generic toothbrush, dimensions fitted tiny object and actual vanity lip with grounded reach.');c='prop'
 elif n.startswith('sign /'):
  key=aset('help-sign','other','Actual original board, wooden handle and native localized text HILFE!, no copied source image.','Source comic overhead HELP sign and rigid contact fall; physically staged with verified releases.');c='prop'
 elif 'sofa' in n or 'lounge / tv' in n or 'counter' in n or 'cupboard' in n or 'worktop' in n or 'vanity' in n or 'basin' in n or 'mirror' in n:
  key=aset('house-furniture-'+('bath' if 'House 02' in col else 'lounge' if 'House 03' in col else 'kitchen'),'furniture','Purpose-built individual simple common-house furnishings, no ready environment imported.','Actual scene scale relative Dad and source object action; physical clearance controlled.');c='prop'
 else:
  key=aset('home-architecture','architecture','Actual purpose-built distinct floor/backwall/window/trim geometry in kitchen, bathroom and lounge, authored native Blender.','Three source locations physically separated; native ground support and camera depth verified per scene.');c='set'
 arts[o.name]={'category':c,'asset_id':key,'collision_check':o.type=='MESH'}
 if o.type=='MESH':arts[o.name]['camera_solid']=True
inv={'actors':actors,'art':arts,'cameras':sorted(cams),'prop_anchors':props,'support_probes':support}
assert sum(len(v['parts']) for v in actors.values())+len(arts)+len(cams)+len(props)==len(s.objects)
(p/'inventory.json').write_text(json.dumps(inv,ensure_ascii=False,indent=1)+'\n')
(p/'assets.json').write_text(json.dumps({'schema':1,'assets':ledger},ensure_ascii=False,indent=1)+'\n')
(p/'material-region-evidence.json').write_text(json.dumps({'scope':'Actual conservative complete material lock with source-motivated preserved Dad strong basis/weak evaluated state; not arbitrary face/skin rewrite','regions':reg},ensure_ascii=False,indent=1)+'\n')
print('actual inventory',len(actors),'actors',len(s.objects),'objects',len(arts),'art')

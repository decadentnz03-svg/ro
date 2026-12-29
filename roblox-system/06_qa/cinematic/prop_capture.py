"""Required production audit; verify model bytes/import independently, scan renderable geometry
before every actual render, including collection/GN depsgraph instances. Fails closed.
"""
import bpy,hashlib,pathlib,tempfile,subprocess,json,zipfile,struct
from gate import digest,Report
from prop_policy import *
from prop_geometry import GEOMETRY_TYPES,object_geometry,tree_shape
def file_hash(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def local(root,rel):
 p=(root/rel).resolve()
 if root not in p.parents or not p.is_file():raise RuntimeError('Missing allowed model bytes: '+rel)
 return p
def model_bytes(root,a):
 raw=local(root,a['download_file']);model=local(root,a['model_file'])
 if file_hash(raw)!=a['download_sha256'] or file_hash(model)!=a['model_sha256']:raise RuntimeError('PROP_SOURCE_HASH '+a['id'])
 if a['download_file']!=a['model_file']:
  with zipfile.ZipFile(raw) as z:
   matches=[q for q in z.infolist() if q.filename==a['archive_member'] and not q.is_dir()]
   if len(matches)!=1:raise RuntimeError('PROP_ARCHIVE_MEMBER '+a['id'])
   h=hashlib.sha256()
   with z.open(matches[0]) as f:
    for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
   if h.hexdigest()!=a['model_sha256']:raise RuntimeError('PROP_ARCHIVE_HASH '+a['id'])
 if model.suffix.lower()=='.glb':
  # A GLB geometry buffer must be contained in source bytes, not substituted via unpinned file.
  with model.open('rb') as f:
   header=f.read(20)
   if len(header)!=20 or header[:4]!=b'glTF' or struct.unpack_from('<I',header,16)[0]!=0x4E4F534A:raise RuntimeError('Not an actual GLB model: '+a['id'])
   n=struct.unpack_from('<I',header,12)[0]
   if n>64*1024*1024:raise RuntimeError('Unexpected GLB metadata size')
   doc=json.loads(f.read(n))
   if any(x.get('uri') and not x['uri'].startswith('data:') for x in doc.get('buffers',[])):raise RuntimeError('External GLB geometry buffer not pinned')
 return model
def load_catalog(manifest,root):
 root=pathlib.Path(root).resolve();r=check_prop_plan(manifest,Report())
 if r.errors:raise RuntimeError('PROP_PLAN_BLOCKED '+json.dumps(r.obj(),ensure_ascii=False))
 out={}
 for a in manifest['prop_provenance']['sources']:
  model=model_bytes(root,a)
  with tempfile.TemporaryDirectory(prefix='actual-prop-import-') as td:
   result=pathlib.Path(td)/'catalog.json'
   cmd=[bpy.app.binary_path,'-b','--factory-startup','--disable-autoexec','--python-exit-code','3','-t','1','-P',str(pathlib.Path(__file__).with_name('prop_catalog.py')),'--','--model',str(model),'--out',str(result)]
   proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=600)
   if proc.returncode or not result.is_file():raise RuntimeError('PROP_MODEL_IMPORT '+a['id']+' '+proc.stdout[-1600:])
   cat=json.loads(result.read_text());out[a['id']]={'download_sha256':a['download_sha256'],'model_sha256':a['model_sha256'],'blender':cat['blender'],'geometry':cat['geometry']}
   if cat['blender']!=bpy.app.version_string:raise RuntimeError('Independent importer version mismatch')
  print('PROP_SOURCE_VERIFIED',a['id'],len(out[a['id']]['geometry']),'mesh objects',flush=True)
 for o in manifest['prop_provenance']['objects']:
  if o['class'] in IMPORTED and o['source_object'] not in out[o['source_id']]['geometry']:
   raise RuntimeError('PROP_SOURCE_OBJECT_MISSING '+o['object']+' -> '+o['source_object'])
  if o['class']=='authored_tree' and o['inspiration_object'] not in out[o['inspiration_source_id']]['geometry']:
   raise RuntimeError('TREE_REFERENCE_OBJECT_MISSING '+o['object'])
 return out

def warm(c):
 return len(c)>=3 and c[0]>=.9*c[1] and c[1]>.2 and c[2]<=.8*c[1]
def actual_lighting(o,q,scene,deps,collections):
 if q['kind']=='fixture_light':
  lamp=scene.objects.get(q['light_object'])
  if lamp is None or lamp.type!='LIGHT' or not hierarchy_visible(lamp,collections) or lamp.data.energy<=0:return None
  # Source/author may place actual light near a fixture, never credit a distant unrelated sun.
  if lamp.data.type not in ('POINT','SPOT','AREA'):return None
  from mathutils import Vector
  e=o.evaluated_get(deps);p=lamp.matrix_world.translation;pts=[e.matrix_world@Vector(x) for x in e.bound_box]
  lo=[min(x[i] for x in pts) for i in range(3)];hi=[max(x[i] for x in pts) for i in range(3)]
  span=max(b-a for a,b in zip(lo,hi));d=sum(max(a-p[i],0,p[i]-b)**2 for i,(a,b) in enumerate(zip(lo,hi)))**.5
  if d>max(.3,.35*span):return None
  return dict(kind='fixture_light',strength=float(lamp.data.energy),warm=warm(lamp.data.color),light_object=lamp.name)
 # Only evaluate emission nodes connected to active material Surface, not hidden unused nodes.
 evaluated=o.evaluated_get(deps);mats=getattr(evaluated.data,'materials',[])
 used={x.material_index for x in evaluated.data.polygons} if evaluated.type=='MESH' else set(range(len(mats)))
 found=[]
 for mi,mat in enumerate(mats):
  if mi not in used:continue
  if not mat or not mat.use_nodes:continue
  nodes=mat.node_tree.nodes;todo=[]
  for node in nodes:
   if node.type=='OUTPUT_MATERIAL' and node.is_active_output:todo.extend(link.from_node for link in node.inputs['Surface'].links)
  visited=set()
  while todo:
   node=todo.pop()
   if node.as_pointer() in visited:continue
   visited.add(node.as_pointer())
   if node.type in ('BSDF_PRINCIPLED','EMISSION'):
    color=node.inputs.get('Emission Color' if node.type=='BSDF_PRINCIPLED' else 'Color')
    strength=node.inputs.get('Emission Strength' if node.type=='BSDF_PRINCIPLED' else 'Strength')
    if color and strength and not color.is_linked and not strength.is_linked and strength.default_value>0:
     found.append(dict(kind='window_glow',strength=float(strength.default_value),warm=warm(color.default_value),material=mat.name))
   for socket in node.inputs:
    if socket.type=='SHADER':todo.extend(link.from_node for link in socket.links)
 return next((e for e in found if e['warm']),None)

def render_collections(scene):
 visible=set()
 def rec(c):
  if c.hide_render:return
  visible.add(c.as_pointer())
  for child in c.children:rec(child)
 rec(scene.collection)
 return visible
def hierarchy_visible(o,collections,check_collection=True):
 orig=getattr(o,'original',o)
 if orig.hide_render:return False
 if check_collection and orig.users_collection and not any(c.as_pointer() in collections for c in orig.users_collection):return False
 p=orig.parent
 while p:
  if p.hide_render:return False
  p=p.parent
 return True
def ancestor(o,root):
 while o:
  if o==root:return True
  o=o.parent
 return False
class PropAudit:
 def __init__(self,manifest,source_root,catalog=None):
  r=check_prop_plan(manifest,Report())
  if r.errors:raise RuntimeError('PROP_PLAN_BLOCKED '+json.dumps(r.obj(),ensure_ascii=False))
  self.m=manifest;self.catalog=load_catalog(manifest,source_root) if catalog is None else catalog
  self.declared={o['object']:o for o in manifest['prop_provenance']['objects']}
  self.entities={e['id']:e for e in manifest.get('entities',[])}
  self.scans={};self.observed={};self.static_cache={};self.lighting={};self.light_plan={q['object']:q for q in manifest['world_look']['lighting']}
 def proof(self,scope):
  return {'method':METHOD,'producer':'blender-independent-import-v1','manifest_digest':digest(self.m),'scope':scope,'catalog':self.catalog,'scans':self.scans,'lighting':self.lighting,'objects':{k:dict(v,geometry=sorted(v['geometry'])) for k,v in self.observed.items()}}
 def scan(self,scene,label):
  label=str(label)
  if label in self.scans:raise RuntimeError('Duplicate actual prop scan '+label)
  if scene!=bpy.context.scene:raise RuntimeError('Prop scan must use actual render scene')
  bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();collections=render_collections(scene)
  # The source can live in a hidden/unlinked collection instanced in the visible world.
  actual={}
  for o in scene.objects:
   if o.type in GEOMETRY_TYPES and hierarchy_visible(o,collections) and (o.show_instancer_for_render or o.instance_type=='NONE'):
    actual[o.name]=o
  for di in deps.object_instances:
   if not di.is_instance:continue
   o=getattr(di.object,'original',di.object);parent=getattr(di.parent,'original',di.parent)
   if o.type in GEOMETRY_TYPES and hierarchy_visible(o,collections,False) and (parent is None or hierarchy_visible(parent,collections,False)):
    actual[o.name]=o
  if not actual:raise RuntimeError('PROP_EMPTY_FRAME '+label)
  # Invalidate static geometry cache if actual geometry data or evaluated object was edited.
  # Dynamic meshes (modifiers, shape keys, non-mesh) are always re-evaluated.
  dirty=set()
  for update in deps.updates:
   id_=getattr(update.id,'original',update.id)
   if update.is_updated_geometry:dirty.add(id_.as_pointer())
  lights={}
  for name,o in sorted(actual.items()):
   if name not in self.declared:raise RuntimeError('PROP_UNCLASSIFIED '+name+' @ '+label)
   q=self.declared[name];cl=q['class']
   if cl=='actor':
    root=bpy.data.objects.get(self.entities[q['entity']]['root_object'])
    if root is None or not ancestor(o,root):raise RuntimeError('PROP_ACTOR_SCOPE '+name)
   # A mismatched modifier render/viewport branch cannot be audited by viewport depsgraph.
   if (o.hide_viewport and o.modifiers) or any(mod.show_render!=mod.show_viewport for mod in o.modifiers):raise RuntimeError('PROP_RENDER_GEOMETRY_DIVERGENCE '+name+' (render and viewport modifier geometry differ)')
   key=(o.as_pointer(),o.data.as_pointer() if o.data else 0)
   # All imported geometry is re-hashed each frame. Only authored static mesh data may be cached;
   # imported source evidence must not go stale after a builder's own depsgraph refresh.
   static=cl not in IMPORTED and o.type=='MESH' and not o.modifiers and not getattr(o.data,'shape_keys',None)
   if static and key in self.static_cache and not (set(key)&dirty):sig=self.static_cache[key]
   else:
    try:sig=object_geometry(o,deps)
    except (RuntimeError,TypeError,AttributeError) as ex:raise RuntimeError('PROP_GEOMETRY '+name+': '+str(ex)) from ex
    if static:self.static_cache[key]=sig
   if not sig:raise RuntimeError('PROP_GEOMETRY '+name+' has no actual evaluable polygon surface')
   if cl in IMPORTED:
    expected=self.catalog[q['source_id']]['geometry'][q['source_object']]
    if sig not in expected:raise RuntimeError('PROP_MESH_MISMATCH '+name+' @ '+label+'; source='+q['source_object'])
   if cl=='authored_tree' and sig in self.catalog[q['inspiration_source_id']]['geometry'][q['inspiration_object']]:
    raise RuntimeError('TREE_ORIGINALITY '+name+' matches exact reference mesh; classify imported if reusing source')
   e=self.observed.setdefault(name,{k:q.get(k) for k in ('class','semantic','physical_item','source_id','source_object','inspiration_source_id','inspiration_object')})
   if q.get('semantic')=='tree_canopy':
    shape=tree_shape(o,deps)
    if shape['flat_fraction']<.65 or shape['sphere_components']>0:raise RuntimeError('TREE_FACETED_CANOPY '+name+' '+str(shape))
    old=e.get('tree_shape',shape);e['tree_shape']={'flat_fraction':min(old['flat_fraction'],shape['flat_fraction']),'sphere_components':max(old['sphere_components'],shape['sphere_components'])}
   if name in self.light_plan and inside_ranges(scene.frame_current,self.light_plan[name]['active_ranges']):
    result=actual_lighting(o,self.light_plan[name],scene,deps,collections)
    if not result or not result['warm']:raise RuntimeError('LIGHT_NOT_REAL '+name+'; active window/fixture needs evaluated warm emission/positive light')
    lights[name]=result
   e.setdefault('geometry',set()).add(sig)
  self.scans[label]=sorted(actual);self.lighting[label]=lights
 def finish(self,scope,expected,require_all=True):
  p=self.proof(scope);r=verify_prop_evidence(self.m,p,scope,expected,Report(),require_all=require_all)
  if r.errors:raise RuntimeError('PROP_PROOF_BLOCKED '+json.dumps(r.obj(),ensure_ascii=False))
  return p

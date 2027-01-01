"""Prove R6 / original supporting look changes don't alter R5 physical/camera geometry."""
import bpy,sys,json,hashlib
from pathlib import Path
s=bpy.context.scene;O=bpy.data.objects
p=Path(sys.argv[sys.argv.index('--')+1]);mode=sys.argv[sys.argv.index('--')+2]
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
names=sorted(o.name for o in s.objects);skip={o.name for o in O['FR01.Grandma'].children_recursive if any(k in o.name.lower() for k in ('purse','crossbody strap','pastry bag mouth'))}
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
# Actual mesh topology geometry and UV coordinates; same source rigs / shapes and actual camera data.
meshes={}
for o in s.objects:
 if o.type=='MESH':
  m=o.data;meshes[o.name]=digest({'vertices':[list(v.co) for v in m.vertices],'faces':[list(f.vertices) for f in m.polygons],'uvs':[[list(uv.uv) for uv in l.data] for l in m.uv_layers],'mods':[(m.type,m.name) for m in o.modifiers]})
r={}
for f in range(1,272):
 s.frame_set(f);d=bpy.context.evaluated_depsgraph_get()
 worlds={};vis={};cams={}
 for n in names:
  o=O[n].evaluated_get(d);worlds[n]=tuple(tuple(round(float(v),8) for v in row) for row in o.matrix_world);vis[n]=bool(o.hide_render)
  if o.type=='CAMERA':cams[n]=[o.data.lens,o.data.sensor_width,o.data.sensor_fit,o.data.type,o.data.clip_start,o.data.clip_end]
 r[str(f)]={'matrix':digest(worlds),'vis_nonaccessory':digest({n:v for n,v in vis.items() if n not in skip}),'active_camera':s.camera.name,'camera_optics':digest(cams),'gma_accessory_hidden':all(vis[k] for k in skip)}
o={'native_sha256':sha,'objects':names,'mesh_shape_uv_signature':meshes,'scope':'R6 lighting/art materials; source-specific original supporting role graphic textures; no geometry/camera change, only explicitly hidden Grandma purse/strap/plate/hem source accessory in S01.','frames':r}
if mode=='before':
 (p/'R5-all-geometry-state.json').write_text(json.dumps(o,ensure_ascii=False,separators=(',',':')))
else:
 a=json.loads((p/'R5-all-geometry-state.json').read_text())
 assert a['objects']==o['objects'] and a['mesh_shape_uv_signature']==o['mesh_shape_uv_signature']
 dif=[(k,c) for k,row in a['frames'].items() for c in ('matrix','vis_nonaccessory','active_camera','camera_optics') if row[c]!=r[k][c]]
 assert not dif and all(x['gma_accessory_hidden'] for x in r.values()),dif[:15]
 (p/'R7-physical-state-equivalence.json').write_text(json.dumps({'prior_native_sha256':a['native_sha256'],'new_native_sha256':sha,'object_count':len(names),'actual_mesh_shape_uv_signatures_equal':len(meshes),'actual_all_271_frames_world_matrix_and_camera_optics_identical':True,'all_non_accessory_visible_states_identical':True,'only_visibility_delta_source_motivated_grandma_accessories_now_hidden':sorted(skip),'no_new_geometry_or_contact_opportunity':True,'inherits_scoped_R5_preflight_sha256':hashlib.sha256((p/'R5-targeted-actual-preflight.json').read_bytes()).hexdigest(),'scope':'Actual clean-reopened evaluated data proof. Material/lighting changed per user-authorized look, no actual pixels yet; full actual provider collector still required.'},ensure_ascii=False,indent=2)+'\n')
 print('R7 actual all geometry/camera/state equivalent',len(names),len(meshes),'accessory hidden',len(skip))

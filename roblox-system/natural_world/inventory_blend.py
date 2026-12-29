"""Inventory the already-loaded original .blend without a render, foreign Python or geometry rebuilding."""
import bpy,math,json,sys,os
from pathlib import Path
from mathutils import Vector
src=Path(sys.argv[sys.argv.index('--')+1]).resolve()
d=Path(sys.argv[sys.argv.index('--')+2]);d.parent.mkdir(parents=True,exist_ok=True)
print('LAZY_LIBRARY_READ_START',src.name,flush=True)
# Do not activate/evaluate the source scene, or query image pixel sizes.
# Keep the linked scene's native datablocks and relative texture paths.
with bpy.data.libraries.load(str(src),link=True) as (source, target):
 print('NATIVE_DATABLOCK_NAMES',len(source.scenes),len(source.objects),len(source.collections),flush=True)
 target.scenes=source.scenes
native=[s for s in target.scenes if s]
print('NATIVE_SCENE_LINK_LOADED',len(native),flush=True)
assert native,'No original scene datablock'
def vv(v):return [round(float(x),5) for x in v]
def sv(v):
 if v is None or isinstance(v,(bool,int,float,str)):return v
 if isinstance(v,bpy.types.ID):return {'id':v.name,'type':type(v).__name__}
 try:return [sv(x) for x in v]
 except (TypeError,ValueError):return str(type(v).__name__)
def raw_curve(o):
 return [{'type':s.type,'cyclic':s.use_cyclic_u,'points':[vv(p.co) for p in (s.bezier_points if s.type=='BEZIER' else s.points)],'radii':[round(float(p.radius),3) for p in (s.bezier_points if s.type=='BEZIER' else s.points)]} for s in o.data.splines]
def modifier_inputs(m):
 return {'name':m.name,'type':m.type,'group':getattr(getattr(m,'node_group',None),'name',None),'show_viewport':m.show_viewport,'show_render':m.show_render,'properties':{k:sv(m[k]) for k in m.keys()} if m.type=='NODES' else ({'levels':m.levels,'render_levels':m.render_levels} if m.type=='SUBSURF' else {})}
def bnd(o):
 if o.type not in ('MESH','CURVE','SURFACE','FONT','VOLUME','EMPTY'):return None
 vs=[o.matrix_world@Vector(v) for v in o.bound_box] if o.bound_box else []
 if not vs:return None
 return {'lo':vv([min(v[i] for v in vs) for i in range(3)]),'hi':vv([max(v[i] for v in vs) for i in range(3)])}
scenes=[]
for s in native:
 objs=[]
 for o in s.objects:
  info=dict(name=o.name,type=o.type,loc=vv(o.matrix_world.translation),dimensions=vv(o.dimensions),bounds=bnd(o),hide_render=o.hide_render,collections=[c.name for c in o.users_collection],modifiers=[{'type':x.type,'name':x.name,'node_group':getattr(getattr(x,'node_group',None),'name',None)} for x in o.modifiers])
  if o.type=='MESH':info.update(vertices=len(o.data.vertices),faces=len(o.data.polygons),materials=[m.name for m in o.data.materials if m])
  if o.type=='CAMERA':
   fwd=o.matrix_world.to_3x3()@Vector((0,0,-1))
   info.update(forward=vv(fwd),lens=o.data.lens,angle=math.degrees(o.data.angle),clip_start=o.data.clip_start,clip_end=o.data.clip_end,sensor_fit=o.data.sensor_fit)
  if s.name=='main_scene':
   info.update(raw_location=vv(o.location),raw_rotation=vv(o.rotation_euler),raw_scale=vv(o.scale),rotation_mode=o.rotation_mode,parent=o.parent.name if o.parent else None,raw_matrix_basis=[vv(r) for r in o.matrix_basis],raw_hide_viewport=o.hide_viewport,modifier_inputs=[modifier_inputs(m) for m in o.modifiers])
   if o.type=='CURVE':info['native_curve']=raw_curve(o)
  objs.append(info)
 scene=dict(name=s.name,active_camera=s.camera.name if s.camera else None,engine=s.render.engine,unit_system=s.unit_settings.system,unit_scale=s.unit_settings.scale_length,frame_range=[s.frame_start,s.frame_end],resolution=[s.render.resolution_x,s.render.resolution_y],view_transform=s.view_settings.view_transform,look=s.view_settings.look,world=s.world.name if s.world else None,object_count=len(objs),collections=[c.name for c in s.collection.children],objects=objs)
 scenes.append(scene)
groups=[]
for g in bpy.data.node_groups:
 if g.bl_idname!='GeometryNodeTree':continue
 # Authored sockets, explicit value and group inputs, and dependency wiring only. No evaluation.
 interface=[{'name':k.name,'identifier':getattr(k,'identifier',None),'socket_type':getattr(k,'socket_type',None),'in_out':getattr(k,'in_out',None),'default':sv(getattr(k,'default_value',None))} for k in g.interface.items_tree if k.item_type=='SOCKET']
 nodes=[]
 for n in g.nodes:
  if n.type not in ('GROUP','GROUP_INPUT','GROUP_OUTPUT','SWITCH','VALUE','REROUTE','MATH') and not any(key in n.bl_idname for key in ('Distribute','Instance','CollectionInfo','ObjectInfo','InputNamedAttribute','StoreNamedAttribute','MeshToCurve','CurveToMesh','CurveToPoints','GeometryToInstance','RealizeInstances','DeleteGeometry','SetMaterial')):continue
  ins=[{'name':q.name,'id':q.identifier,'default':sv(getattr(q,'default_value',None)),'from':[(lk.from_node.name,lk.from_socket.name) for lk in q.links]} for q in n.inputs]
  nodes.append({'name':n.name,'label':n.label,'type':n.bl_idname,'group':getattr(getattr(n,'node_tree',None),'name',None),'inputs':ins})
 groups.append({'name':g.name,'interface':interface,'nodes':nodes})
images=[]
for i in bpy.data.images:
 try:p=Path(bpy.path.abspath(i.filepath,library=i.library))
 except Exception:p=Path('')
 images.append({'name':i.name,'source':i.source,'packed':bool(i.packed_file) or bool(i.packed_files),'relative_path':i.filepath,'resolved_exists':p.is_file(),'size_not_evaluated':True})
libs=[{'lib':l.name,'path':l.filepath,'exists':Path(bpy.path.abspath(l.filepath)).is_file()} for l in bpy.data.libraries]
result={'blender_runtime':bpy.app.version_string,'file_version':list(getattr(bpy.data,'version',[])),'source_file':src.name,'scene_count':len(scenes),'scenes':scenes,'images':images,'linked_libraries':libs,'embedded_text_names':[t.name for t in bpy.data.texts],'autoexec_failure':bpy.app.autoexec_fail,'geometry_node_groups':groups,'scope':'native scene datablock library link inspection only; no scene activation/render/evaluation'}
d.write_text(json.dumps(result,ensure_ascii=False,indent=2))
print('NATIVE_SOURCE_LOADED',bpy.app.version_string,result['file_version'],result['source_file'],len(scenes),[(q['name'],q['object_count'],q['active_camera']) for q in scenes],'images',len(images),'missing_unpacked',sum(x['source']=='FILE' and not x['packed'] and not x['resolved_exists'] for x in images),flush=True)

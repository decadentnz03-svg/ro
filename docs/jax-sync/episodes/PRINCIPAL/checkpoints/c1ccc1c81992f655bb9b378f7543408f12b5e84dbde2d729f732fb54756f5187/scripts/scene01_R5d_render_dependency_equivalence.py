"""Actual read-only render dependency proof for source hard-turn R5d f73–129.
Ignore ONLY three root-authorized native transform Fcurve representations: Mom root Euler Z,
Mom Left Arm native quaternion, held P-CLIPPER local transforms. Compare all evaluated late
world matrices, actual visibility, geometry, materials, native rig, source Misc and render settings.
No old raw frame reuse unless exact current equivalence plus actual same-source rerender proof.
"""
import bpy as b,json,hashlib,sys,math,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';S=b.context.scene;tag=sys.argv[sys.argv.index('--')+1];base=Path(b.data.filepath);assert tag in ('R4b','R5d-waypoint-clipper') and base.name==f'scene01-native-{tag}.blend'
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest();H=lambda x:hashlib.sha256(x).hexdigest();digest=lambda x:H(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def plain(v):
 if v is None or isinstance(v,(str,bool,int)):return v
 if isinstance(v,float):return v if math.isfinite(v) else str(v)
 if isinstance(v,b.types.ID):return {'ID':v.bl_rna.identifier,'name':v.name}
 try:return [plain(x) for x in v]
 except Exception:return None

def props(o,names):
 z={}
 for k in names:
  if hasattr(o,k):
   try:z[k]=plain(getattr(o,k))
   except Exception:pass
 return z

def allowed_channel(owner,f):
 return (owner=='Mom' and f.data_path=='rotation_euler' and f.array_index==2) or (owner=='Mom Left Arm' and f.data_path=='rotation_quaternion') or (owner=='P-CLIPPER' and f.data_path in ('location','scale','rotation_euler','rotation_quaternion','rotation_axis_angle'))
def action_sig(a,owner=None):
 if a is None:return None
 rr=[]
 for f in sorted(a.fcurves,key=lambda f:(f.data_path,f.array_index)):
  if allowed_channel(owner,f):continue
  q=[{'co':list(k.co),'interp':k.interpolation,'easing':k.easing,'handle_left':list(k.handle_left),'handle_right':list(k.handle_right),'handle_left_type':k.handle_left_type,'handle_right_type':k.handle_right_type} for k in f.keyframe_points]
  rr.append({'path':f.data_path,'array_index':f.array_index,'keys':q,'extrapolation':f.extrapolation,'modifiers':[props(m,('type','mute','influence','cycles_before','cycles_after','mode_before','mode_after','use_restricted_range','frame_start','frame_end')) for m in f.modifiers]})
 return rr or None

def animation_sig(o,owner=None):
 q=getattr(o,'animation_data',None)
 if q is None:return None
 ac=action_sig(q.action,owner);nla=[{'name':t.name,'mute':t.mute,'strips':[{'name':s.name,'action':action_sig(s.action),'frame_start':s.frame_start,'frame_end':s.frame_end,'blend_type':s.blend_type,'influence':s.influence} for s in t.strips]} for t in q.nla_tracks];drivers=[{'path':f.data_path,'index':f.array_index,'expression':f.driver.expression,'variables':[{'name':v.name,'type':v.type,'targets':[props(t,('id','data_path','bone_target','transform_type','transform_space')) for t in v.targets]} for v in f.driver.variables]} for f in q.drivers];return None if not (ac or nla or drivers) else {'active_action':ac,'nla_tracks':nla,'drivers':drivers}

def image_sig(i):
 pack=i.packed_file;return {'name':i.name,'size':list(i.size),'source':i.source,'colorspace':i.colorspace_settings.name,'alpha_mode':i.alpha_mode,'packed_bytes_sha256':H(bytes(pack.data)) if pack else None,'file_path_when_not_packed':i.filepath if not pack else None}
img={i.name:image_sig(i) for i in b.data.images}

def mesh_sig(m):
 v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);parts=[v.tobytes()];df={'vertices':len(m.vertices),'polygons':len(m.polygons),'polygons_info':[(list(p.vertices),p.material_index,p.use_smooth) for p in m.polygons],'materials':[x.name if x else None for x in m.materials],'uv_layers':{}}
 for u in m.uv_layers:
  x=np.empty(len(u.data)*2,dtype=np.float32);u.data.foreach_get('uv',x);df['uv_layers'][u.name]=H(x.tobytes())
 df['coords_sha256']=H(b''.join(parts));return digest(df)
meshes={m.name:mesh_sig(m) for m in b.data.meshes}

def sockets(seq):
 return [{'name':s.name,'identifier':s.identifier,'type':s.type,'linked':s.is_linked,'default':plain(getattr(s,'default_value',None))} for s in seq]
def node_tree(nt,vis=None):
 if nt is None:return None
 vis=set() if vis is None else vis
 if nt.name in vis:return {'recursive':nt.name}
 vv=vis|{nt.name};nn=[]
 for n in sorted(nt.nodes,key=lambda n:n.name):
  x={'name':n.name,'type':n.bl_idname,'mute':n.mute,'inputs':sockets(n.inputs),'outputs':sockets(n.outputs),'node_props':props(n,('operation','blend_type','data_type','use_clamp','use_clamp_result','clamp_type','interpolation','projection','projection_blend','extension','attribute_name','uv_map','distribution','subsurface_method','target','is_active_output','vector_type','space','invert'))}
  if hasattr(n,'image'):x['image']=n.image.name if n.image else None
  if hasattr(n,'color_ramp'):x['color_ramp']={'interpolation':n.color_ramp.interpolation,'color_mode':n.color_ramp.color_mode,'elements':[(e.position,list(e.color)) for e in n.color_ramp.elements]}
  if hasattr(n,'node_tree') and n.node_tree:x['group']=node_tree(n.node_tree,vv)
  nn.append(x)
 return {'name':nt.name,'nodes':nn,'links':sorted([(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in nt.links]),'animation':animation_sig(nt)}
def material_sig(m):return digest({'props':props(m,('diffuse_color','metallic','roughness','use_nodes','surface_render_method','use_transparency_overlap','use_backface_culling','use_screen_refraction','blend_method','shadow_method','alpha_threshold')),'nodes':node_tree(m.node_tree),'animation':animation_sig(m)})
def data_signature(d,typ):
 if d is None:return None
 if typ=='MESH':return {'name':d.name,'mesh':meshes[d.name]}
 if typ=='CURVE':return {'name':d.name,'props':props(d,('dimensions','resolution_u','bevel_depth','bevel_resolution','fill_mode','use_fill_caps','twist_mode','extrude','offset')),'splines':[{'type':s.type,'points':[(plain(p.co),p.radius,p.tilt) for p in s.points],'bezier_points':[(plain(p.co),plain(p.handle_left),plain(p.handle_right),p.radius,p.tilt) for p in s.bezier_points],'cyclic':s.use_cyclic_u} for s in d.splines],'materials':[m.name if m else None for m in d.materials]}
 if typ=='FONT':return {'name':d.name,'props':props(d,('body','size','align_x','align_y','space_character','space_word','space_line','extrude','offset','bevel_depth','fill_mode','shear','font','font_bold','font_italic','font_bold_italic')),'materials':[m.name if m else None for m in d.materials]}
 if typ=='LIGHT':return {'name':d.name,'props':props(d,('type','energy','color','shape','size','size_y','shadow_soft_size','use_shadow','spot_size','spot_blend','use_custom_distance','cutoff_distance','diffuse_factor','specular_factor','volume_factor','use_nodes')),'nodes':node_tree(d.node_tree) if getattr(d,'use_nodes',False) else None}
 if typ=='CAMERA':return {'name':d.name,'props':props(d,('type','lens','lens_unit','sensor_fit','sensor_width','sensor_height','shift_x','shift_y','clip_start','clip_end','ortho_scale','panorama_type')),'dof':props(d.dof,('use_dof','focus_object','focus_distance','aperture_fstop','aperture_blades','aperture_ratio','aperture_rotation'))}
 return {'name':d.name,'type':typ}
objects=sorted(S.objects,key=lambda o:o.name);assert objects
# All original object/data animation signatures and actual static geometry, except explicitly
# root-authorized three native transform channel families. Exact whole late evaluation then binds that changed dependency.
static={}
for o in objects:
 static[o.name]={'type':o.type,'parent':o.parent.name if o.parent else None,'parent_type':o.parent_type,'parent_bone':o.parent_bone,'matrix_parent_inverse':plain(o.matrix_parent_inverse),'data_name':o.data.name if o.data else None,'material_slots':[(s.link,s.material.name if s.material else None) for s in o.material_slots],'animation':animation_sig(o,o.name),'data_animation':animation_sig(o.data) if o.data else None,'modifiers':[props(m,('name','type','show_render','show_viewport','show_in_editmode','object','target','width','segments','limit_method','affect','angle_limit','levels','render_levels','strength','factor','operation','solver','node_group','use_apply_on_spline')) for m in o.modifiers],'constraints':[props(c,('name','type','target','subtarget','owner_space','target_space','mute','inverse_matrix','use_location_x','use_location_y','use_location_z','use_rotation_x','use_rotation_y','use_rotation_z','use_scale_x','use_scale_y','use_scale_z')) for c in o.constraints]}
# Material animation signatures: evaluate animated node outputs each frame; static material values
# cached only if neither material nor node tree dynamic. Source Misc value selector dynamic.
material_static={};material_dynamic=[]
def ndynamic(nt):return bool(nt and (nt.animation_data or any(ndynamic(n.node_tree) for n in nt.nodes if hasattr(n,'node_tree') and n.node_tree)))
S.frame_set(73);S.camera=b.data.objects['Scene01 P02 native camera'];b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
for m in b.data.materials:
 if m.animation_data or ndynamic(m.node_tree):material_dynamic.append(m)
 else:material_static[m.name]=material_sig(m)
# Actual evaluated local meshes for all static objects; reevaluate any with world/target-dependent
# modifier, shape key or animated mesh data every frame. Objects retain full evaluated world matrix.
eval_static={};dyn_mesh=[]
for o in objects:
 if o.type!='MESH':continue
 if o.data.shape_keys or o.data.animation_data or any(m.type not in ('BEVEL','WEIGHTED_NORMAL','EDGE_SPLIT','TRIANGULATE','SOLIDIFY','SUBSURF') for m in o.modifiers):dyn_mesh.append(o)
 else:
  e=o.evaluated_get(dg);m=e.to_mesh();eval_static[o.name]=mesh_sig(m);e.to_mesh_clear()
world=S.world;render_settings={'render':props(S.render,('engine','resolution_x','resolution_y','resolution_percentage','fps','fps_base','film_transparent','pixel_aspect_x','pixel_aspect_y','use_motion_blur','use_compositing','use_sequencer')),'image':props(S.render.image_settings,('file_format','color_mode','color_depth','compression')),'eevee':props(S.eevee,('taa_render_samples','use_shadows','use_raytracing','use_gtao','use_bloom','use_volumetric_shadows','shadow_pool_size','use_shadow_jitter')),'view':props(S.view_settings,('view_transform','look','exposure','gamma','use_curve_mapping')),'world':{'props':props(world,('color','use_nodes')),'nodes':node_tree(world.node_tree)} if world else None,'collections':{c.name:props(c,('hide_render','hide_viewport')) for c in b.data.collections}}
static_digest=digest({'object_static':static,'original_mesh_data':meshes,'actual_evaluated_static_geometry':eval_static,'render_settings':render_settings,'static_materials':material_static,'packed_image_digests':img,'scene_objects_count':len(objects)})
frames=[]
for f in range(73,130):
 S.frame_set(f);S.camera=b.data.objects['Scene01 P02 native camera'];b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();st={}
 for o in objects:
  eo=o.evaluated_get(d);st[o.name]={'matrix_world':plain(eo.matrix_world),'hide_render':eo.hide_render,'hide_viewport':eo.hide_viewport,'visible_flags':props(eo,('visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow')),'constraints':[props(c,('name','type','influence','mute')) for c in eo.constraints],'data':data_signature(eo.data,o.type) if o.type!='MESH' else None,'actual_custom_misc_id':o.get('Misc ID') if 'Misc ID' in o else None}
 for o in dyn_mesh:
  eo=o.evaluated_get(d);m=eo.to_mesh();st[o.name]['actual_dynamic_evaluated_mesh']=mesh_sig(m);eo.to_mesh_clear()
 dynamic={m.name:material_sig(m) for m in material_dynamic};fd=digest({'ordinal':f,'source_pts':f*256,'camera':S.camera.name,'objects_evaluated_world_visibility_render_data':st,'current_dynamic_material_nodes':dynamic});frames.append({'ordinal':f,'source_pts':f*256,'actual_render_dependency_sha256':fd,'object_world_digests':{k:digest(v) for k,v in st.items()},'dynamic_material_digests':dynamic})
 if f in (73,100,129):print('ACTUAL_LATE_DEPENDENCY',tag,f,fd,flush=True)
q=O/(tag+'-actual-R5d-f73plus-dependency-digests.json');assert not q.exists();q.write_text(json.dumps({'native_sha256':sha(base),'scope':'actual f73–129 read-only evaluated scene signature; only authorized Mom root Euler Z, Mom native Left Arm quaternions and same held P-CLIPPER local transform fcurves excluded from otherwise exact static action registry. Each changed dependency bound by late actual evaluated world/visibility/geometry at every exact source time. Actual late world, visibility, material nodes, curve/font/light/camera, evaluated geometry, packed image hashes and settings bound. No render or source approval.','static_sha256':static_digest,'actual_static_registry':{'objects':len(objects),'original_meshes':len(meshes),'static_evaluated_meshes':len(eval_static),'dynamic_meshes':[o.name for o in dyn_mesh],'material_nodes':len(material_static)+len(material_dynamic),'dynamic_material_names':[m.name for m in material_dynamic],'images':len(img)},'rows':frames,'not_formal_PASS':True},indent=2)+'\n');print('ACTUAL_LATE_EQUIVALENCE_PROOF',tag,static_digest,sha(q),flush=True)

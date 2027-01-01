"""Future full hosted shard only: canonical actual normalized scene/mesh/UV/material/image content and original rig plus real renderer/CPU/runtime identity. No output raw donor/native/texture bytes, paths, host/user identifiers. Compare exact cross-host hashes/runtime and actual common RGB controls; any mismatch blocks stitching."""
import bpy as b, numpy as np,hashlib,json,platform,sys,subprocess,shutil,re
from pathlib import Path
H=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
B=lambda data:hashlib.sha256(data).hexdigest()
def value(v):
 if v is None or isinstance(v,(bool,int,float,str)):return v
 if hasattr(v,'bl_rna'):
  # Node input pointers canonicalized to actual target name only if non-image; actual image content separate.
  return v.name if hasattr(v,'name') else type(v).__name__
 try:return [value(z) for z in v]
 except:raise TypeError('unsupported actual semantic value: '+str(type(v)))
def simple_props(v,names):
 out={}
 for n in names:
  if hasattr(v,n):
   z=getattr(v,n)
   if not callable(z):out[n]=value(z)
 return out
def actual_semantic_static_scene(S):
 meshmemo={};imagememo={};materialmemo={};nodegroups={};object_rows=[];mesh_semantics_registry={};material_semantics_registry={};image_semantics_registry={};node_graph_registry={}
 def img(im):
  if not im:return None
  if im.as_pointer() in imagememo:return imagememo[im.as_pointer()]
  p=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(p);assert len(p)>0 and np.isfinite(p).all() and all(v>0 for v in im.size),im.name
  # Hash exact actual decoded float RGBA plus actual packed bytes if present; not names or raw image data.
  packed=[]
  if hasattr(im,'packed_files'):
   for f in im.packed_files:
    if f.packed_file:packed.append({'bytes':f.packed_file.size,'sha256':B(bytes(f.packed_file.data))})
  elif im.packed_file:packed=[{'bytes':im.packed_file.size,'sha256':B(bytes(im.packed_file.data))}]
  q={'actual_size':list(im.size),'actual_channels':int(im.channels),'actual_decoded_float_RGBA_sha256':B(p.tobytes()),'actual_packed':sorted(packed,key=lambda x:x['sha256']),'actual_colorspace':im.colorspace_settings.name,'actual_alpha_mode':im.alpha_mode,'actual_source_type':im.source,'actual_packed_presence':bool(im.packed_file)}
  imagememo[im.as_pointer()]=q;image_semantics_registry[H(q)]=q;return q
 def graph(nt):
  if not nt:return None
  # Actual node semantics anchored to node traversal order, not ephemeral Blender material/node names.
  if nt.as_pointer() in nodegroups:return nodegroups[nt.as_pointer()]
  ns=list(nt.nodes);idx={n:i for i,n in enumerate(ns)};rows=[]
  for n in ns:
   v={'bl_idname':n.bl_idname,'actual_mute':bool(n.mute)}
   v['specific']=simple_props(n,['operation','blend_type','data_type','factor_mode','clamp_factor','clamp_result','use_clamp','distribution','subsurface_method','target','uv_map','attribute_name','attribute_type','vector_type','convert_from','convert_to','interpolation','extension','projection','projection_blend','space','color_mapping','noise_dimensions','noise_type','normalize','voronoi_dimensions','feature','distance','gradient_type','wave_type','bands_direction','rings_direction','wave_profile','invert','use_alpha','from_instancer','texture_mapping','mapping','direction','clamp','clamp_min','clamp_max','vector_math','input_type','use_pixel_size','sky_type','sun_direction','sun_elevation','sun_rotation','sun_disc','sun_size','sun_intensity','altitude','air_density','dust_density','ozone_density','musgrave_type','voronoi_dimensions','distance_metric','feature','clamp_type','interpolation_type','invert','use_clamp','parametric','volume_space','use_temperature','is_active_output','mapping','subdivision_method'])
   # Some attributes are node-owned pointer structs; retain numeric explicit fields instead of temp repr.
   for k in ('color_mapping','texture_mapping','mapping'):
    if k in v['specific']:
     m=getattr(n,k);v['specific'][k]=simple_props(m,['translation','rotation','scale','min','max','use_min','use_max','vector_type','color_ramp','brightness','contrast','saturation','blend_color','blend_factor','blend_type'])
   if n.type=='TEX_IMAGE':
    v['actual_image_content_sha256']=H(img(n.image)) if n.image else None;v['image_user']=simple_props(n.image_user,['frame_current','frame_start','frame_offset','frame_duration','use_auto_refresh','use_cyclic'])
   if n.type=='TEX_COORD' and n.object:v['actual_coordinate_object_name']=n.object.name
   if n.type=='VALTORGB':v['color_ramp']={'actual_interpolation':n.color_ramp.interpolation,'actual_color_mode':n.color_ramp.color_mode,'actual_hue_interpolation':n.color_ramp.hue_interpolation,'actual_elements':[[float(e.position),list(e.color)] for e in n.color_ramp.elements]}
   if n.type in ('CURVE_RGB','CURVE_VEC','CURVE_FLOAT') and hasattr(n,'mapping'):
    m=n.mapping;v['actual_curve_mapping']={'fields':simple_props(m,['black_level','white_level','clip_min_x','clip_max_x','clip_min_y','clip_max_y','use_clip','extend','tone']), 'curves':[[[list(p.location),p.handle_type] for p in c.points] for c in m.curves]}
   if n.type=='GROUP' and n.node_tree:v['nested_group']=graph(n.node_tree)
   inputs=[]
   for socket in n.inputs:
    q={'id':socket.identifier,'actual_enabled':bool(socket.enabled),'actual_linked':bool(socket.is_linked)}
    if hasattr(socket,'default_value'):
     d=socket.default_value
     # Image data pointers are always content fingerprints, never pointers/file paths.
     if isinstance(d,b.types.Image):q['default_image_content_sha256']=H(img(d))
     else:q['default']=value(d)
    inputs.append(q)
   v['inputs']=inputs
   if n.type in ('RGB','VALUE','COMBXYZ','COMBCOLOR'):
    v['output_defaults']=[[s.identifier,value(s.default_value)] for s in n.outputs if hasattr(s,'default_value')]
   rows.append(v)
  links=sorted((idx[l.from_node],l.from_socket.identifier,idx[l.to_node],l.to_socket.identifier,bool(l.is_valid)) for l in nt.links)
  digest=H([rows,links]);node_graph_registry[digest]={'actual_node_typed_properties_and_input_rows':rows,'actual_named_socket_links':links};z={'actual_node_semantics_sha256':digest,'node_count':len(rows),'link_count':len(links)}
  nodegroups[nt.as_pointer()]=z;return z
 def mat(m):
  if m is None:return None
  if m.as_pointer() in materialmemo:return materialmemo[m.as_pointer()]
  q={'actual_node_tree':graph(m.node_tree) if m.use_nodes else None,'use_nodes':bool(m.use_nodes),'fields':simple_props(m,['diffuse_color','roughness','metallic','surface_render_method','use_transparency_overlap','use_raytrace_refraction','use_backface_culling','use_backface_culling_shadow','use_backface_culling_lightprobe_volume','volume_intersection_method','use_screen_refraction','blend_method','shadow_method','alpha_threshold','displacement_method','surface_render_method'])}
  z=H(q);material_semantics_registry[z]=q;materialmemo[m.as_pointer()]=z;return z
 def msh(m):
  if m.as_pointer() in meshmemo:return meshmemo[m.as_pointer()]
  coords=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',coords)
  assert np.isfinite(coords).all()
  uv=[]
  for layer in m.uv_layers:
   q=np.empty(len(layer.data)*2,np.float32);layer.data.foreach_get('uv',q);assert np.isfinite(q).all()
   uv.append({'name':layer.name,'actual_UV_float32_sha256':B(q.tobytes()),'count':len(layer.data),'actual_active_render':bool(layer.active_render),'actual_active':bool(m.uv_layers.active==layer)})
  verts_groups=[]
  for v in m.vertices:
   verts_groups.append([[int(k.group),float(k.weight)] for k in v.groups])
  norm=None
  if hasattr(m,'corner_normals'):
   nc=np.empty(len(m.corner_normals)*3,np.float32);m.corner_normals.foreach_get('vector',nc);assert np.isfinite(nc).all();norm=B(nc.tobytes())
  # Exact vertex, edge, ordered polygon topology and material indices, separately named UV and normals.
  q={'vertex_count':len(m.vertices),'edge_count':len(m.edges),'polygon_count':len(m.polygons),'geometry_float32_vertices_sha256':B(coords.tobytes()),'ordered_edges_sha256':H([list(e.vertices) for e in m.edges]),'ordered_polygon_winding_material_index_smoothing_sha256':H([[list(p.vertices),int(p.material_index),bool(p.use_smooth)] for p in m.polygons]),'actual_vertex_group_weight_structure_sha256':H(verts_groups),'actual_named_UV_layers':uv,'actual_custom_normals':bool(m.has_custom_normals),'actual_corner_normals_sha256':norm}
  meshmemo[m.as_pointer()]=q;return q
 S.frame_set(1);b.context.view_layer.update()
 for o in sorted(S.objects,key=lambda x:x.name):
  q={'object_name':o.name,'type':o.type,'actual_parent_name':o.parent.name if o.parent else None,'parent_type':o.parent_type,'parent_bone':o.parent_bone,'matrix_parent_inverse':[[round(float(a),8) for a in r] for r in o.matrix_parent_inverse],'material_slots':[[s.link,mat(s.material)] for s in o.material_slots],'actual_matrix_world_at_zero':[[round(float(a),8) for a in r] for r in o.matrix_world],'actual_render_visibility_at_zero':bool(o.hide_render),'actual_vertex_group_names':[x.name for x in o.vertex_groups]}
  if o.type=='MESH':q['actual_mesh_semantics']=msh(o.data)
  if o.type=='ARMATURE':
   q['actual_rest_bones']=H([[z.name,z.parent.name if z.parent else None,[[round(float(a),8) for a in r] for r in z.matrix_local],list(z.head_local),list(z.tail_local),bool(z.use_deform)] for z in o.data.bones])
  if o.type=='CAMERA':
   q['camera_static']=simple_props(o.data,['type','sensor_fit','sensor_width','sensor_height','clip_start','clip_end','shift_x','shift_y','ortho_scale','display_size','panorama_type'])
   q['camera_DOF']=simple_props(o.data.dof,['use_dof','focus_distance','aperture_fstop','aperture_blades','aperture_rotation','aperture_ratio'])
  if o.type=='LIGHT':
   q['light_static']=simple_props(o.data,['type','shape','size','size_y','angle','spread','shadow_soft_size','use_shadow','use_custom_distance','cutoff_distance','shadow_buffer_clip_start','use_shadow_jitter','volume_factor','diffuse_factor','specular_factor','transmission_factor'])
  # Original hidden source captions deliberately excluded from text outputs; their actual render visibility is false. Count and no content export.
  if o.type=='FONT':
   if o.name.startswith('WH source native caption'):
    assert o.hide_render;q['actual_hidden_native_font_not_material_to_output']=True
   else:
    # Pre-existing public map text is rendered as native typography. Never emit body text.
    q['actual_font_body_hash_only']=H(o.data.body);q['actual_font_geometry_static']=simple_props(o.data,['align_x','align_y','size','space_character','space_word','space_line','offset_x','offset_y','extrude','bevel_depth','bevel_resolution','resolution_u','shear','fill_mode'])
    q['actual_font_data_name']=o.data.font.name if o.data.font else None
  modifiers=[]
  for m in o.modifiers:
   mm={'type':m.type,'show_render':bool(m.show_render),'static_fields':simple_props(m,['levels','render_levels','subdivision_type','use_deform_preserve_volume','vertex_group','invert_vertex_group','use_vertex_groups','use_bone_envelopes','strength','mid_level','direction','width','segments','limit_method','angle_limit','operation','solver','use_self','use_hole_tolerant','factor','count','relative_offset_displace','constant_offset_displace','use_relative_offset','use_constant_offset','use_merge_vertices','merge_threshold'])}
   for n in ('object','target','mirror_object','offset_object'):
    if hasattr(m,n) and getattr(m,n):mm[n]=getattr(m,n).name
   modifiers.append(mm)
  q['actual_modifiers']=modifiers;mg=q.get('actual_mesh_semantics');msha=H(mg) if mg is not None else None
  if mg is not None:mesh_semantics_registry[msha]=mg
  object_rows.append({'object_name':o.name,'actual_static_semantic_sha256':H(q),'actual_semantic_mesh_registry_sha256':msha,'actual_material_slots':q['material_slots']})
 world={'world_material_graph':graph(S.world.node_tree) if S.world and S.world.use_nodes else None,'world_color':list(S.world.color) if S.world else None,'render_settings':simple_props(S.render,['engine','resolution_x','resolution_y','resolution_percentage','fps','fps_base','film_transparent','pixel_aspect_x','pixel_aspect_y','threads_mode','threads']),'actual_eevee':simple_props(S.eevee,['taa_render_samples','use_shadows','use_gtao','gtao_distance','use_gtao_bent_normals','use_gtao_bounce','use_raytracing','use_shadow_jitter']),'view_settings':simple_props(S.view_settings,['view_transform','look','exposure','gamma','use_curve_mapping']),'display_settings':simple_props(S.display_settings,['display_device']),'actual_active_camera':S.camera.name}
 # Actual per-object semantic digest and actual normalized static scene digest. Cross-host exact comparison requires all of them.
 return {'actual_normalized_all_objects_static_semantic_sha256':H(object_rows),'actual_named_objects':object_rows,'actual_named_mesh_semantics_registry':mesh_semantics_registry,'actual_named_mesh_semantics_registry_sha256':H(mesh_semantics_registry),'actual_material_semantic_registry':material_semantics_registry,'actual_material_semantic_registry_sha256':H(material_semantics_registry),'actual_image_content_semantic_registry':image_semantics_registry,'actual_image_content_semantic_registry_sha256':H(image_semantics_registry),'actual_node_graph_semantic_registry':node_graph_registry,'actual_node_graph_semantic_registry_sha256':H(node_graph_registry),'actual_world_render_color_settings':world,'actual_world_render_color_settings_sha256':H(world),'actual_mesh_count':len(meshmemo),'actual_material_semantic_count':len(materialmemo),'actual_image_content_count':len(imagememo),'actual_material_semantic_hash_set_sha256':H(sorted(materialmemo.values())),'actual_image_decoded_and_packed_content_semantic_hash_set_sha256':H(sorted(H(v) for v in imagememo.values())),'actual_scene_object_count':len(object_rows),'actual_no_native_mesh_vertex_or_texture_bytes_in_output':True}
def actual_renderer_runtime():
 import gpu
 # Call only after a successful actual GPU/software renderer frame in this native process.
 cpu={}
 try:
  info=Path('/proc/cpuinfo').read_text().split('\n\n')[0]
  for line in info.splitlines():
   if ':' not in line:continue
   k,v=(t.strip() for t in line.split(':',1))
   if k in ['vendor_id','cpu family','model','model name','stepping','microcode','flags']:cpu[k]=v
 except OSError:raise RuntimeError('actual CPU runtime identity unavailable')
 osinfo={}
 for line in Path('/etc/os-release').read_text().splitlines():
  if '=' in line:
   k,v=line.split('=',1)
   if k in ['ID','VERSION_ID','PRETTY_NAME']:osinfo[k]=v
 binary=Path(b.app.binary_path);assert binary.is_file()
 ffmpeg=Path(shutil.which('ffmpeg'));assert ffmpeg.is_file();ffmpeg_version=subprocess.check_output([str(ffmpeg),'-version'],text=True).splitlines()[0]
 # Only real mapped regular shared libraries from current process, not an ldd guess or library install list.
 # Stable basenames, exact bytes, fail closed on missing/unreadable/deleted binaries or a basename collision.
 names={};read_paths={};token=re.compile(r'(^lib(?:GL|EGL|GLX|GLES|glapi|gbm|drm|LLVM|vulkan|nvidia|amd|cuda|OpenImageDenoise|embree|OpenColorIO|OpenEXR|Imath|tbb|png|jpeg|zstd|stdc\+\+|gcc_s|c\.|m\.|pthread|X11|Xext|xcb|wayland|vdpau|avcodec|avformat|avutil|swscale|OpenSubdiv|osd))|(?:_dri\.so|swrast|/dri/|/mesa/)',re.IGNORECASE)
 for line in Path('/proc/self/maps').read_text().splitlines():
  a=line.split(None,5)
  if len(a)!=6 or not a[5].startswith('/'):continue
  p0=a[5];bn=Path(p0.removesuffix(' (deleted)')).name
  if not token.search(bn) and not token.search(p0):continue
  p=Path(p0);assert p.is_file() and not p0.endswith(' (deleted)'),'actual mapped renderer dependency unavailable'
  if p0 not in read_paths:read_paths[p0]=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
  digest=read_paths[p0]
  assert bn not in names or names[bn]==digest,'mapped renderer dependency basename collision'
  names[bn]=digest
 assert names and any(re.search(r'(mesa|dri|LLVM|nvidia|GLX|EGL|vulkan|swrast|libGL)',k,re.I) for k in names),'actual mapped graphics/driver binaries absent'
 vals={'actual_blender_version':b.app.version_string,'actual_blender_build_hash':b.app.build_hash.decode() if isinstance(b.app.build_hash,bytes) else b.app.build_hash,'actual_blender_binary_sha256':hashlib.file_digest(binary.open('rb'),'sha256').hexdigest(),'actual_python_version':sys.version.split()[0],'actual_numpy_version':np.__version__,'actual_CPU_semantics':cpu,'actual_machine_architecture':platform.machine(),'actual_kernel_release':platform.release(),'actual_operating_system':osinfo,'actual_libc':list(platform.libc_ver()),'actual_ffmpeg_version':ffmpeg_version,'actual_ffmpeg_binary_sha256':hashlib.file_digest(ffmpeg.open('rb'),'sha256').hexdigest(),'actual_loaded_mapped_renderer_library_sha256_by_basename':dict(sorted(names.items()))}
 for f in ['vendor_get','renderer_get','version_get','device_type_get','backend_type_get','support_level_get']:
  if hasattr(gpu.platform,f):vals['actual_GPU_'+f]=str(getattr(gpu.platform,f)())
 assert vals.get('actual_GPU_renderer_get') and vals.get('actual_GPU_vendor_get') and vals.get('actual_GPU_version_get') and vals.get('actual_GPU_backend_type_get'),'actual real renderer runtime unavailable'
 text=' '.join(str(vals.get(k,'')) for k in ('actual_GPU_renderer_get','actual_GPU_vendor_get','actual_GPU_device_type_get','actual_GPU_version_get'))
 vals['actual_graphics_execution_mode']='software' if re.search(r'llvmpipe|softpipe|swrast|swiftshader|software',text,re.I) else 'hardware' if re.search(r'NVIDIA|AMD|ATI|Intel|Radeon|GeForce|Apple',text,re.I) else 'unrecognized'
 assert vals['actual_graphics_execution_mode']!='unrecognized','actual renderer execution mode not identifiable'
 return {'actual_runtime_identity':vals,'actual_runtime_identity_sha256':H(vals),'strict_cross_host_runtime_exact_required':True}

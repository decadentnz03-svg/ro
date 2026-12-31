"""PUBLIC SAFE DOCS COPY: actual authorized private project, source and proof inputs must be supplied locally. No native/source/media or credentials included. No signature or formal PASS."""
"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Narrow source action correction: native Hero Head existing yaw only, f59–63.
Source exact source f55–58 frontal, f59 begins turn, f60–62 looks to screen left,
f63 returns toward frontal, f64 frontal. Angles are source-informed 3D fit,
not unsupported claim of recovered exact original camera-space skeletal angles.
No edit to old R5b, native meshes, clothes, camera, face binder or any other motion.
"""
import bpy as b, hashlib, json, math
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
E=Path(__file__).resolve().parents[1];N=E/'scene001';old=N/'SCENE001-recovery-V1-native-R5b.blend';P=N/'native-build-R5b-proof.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();proof=json.loads(P.read_text());assert sha(old)==proof['native_scene_sha256']
lineage=json.loads((E/'cloud-R5c-technical-lineage.json').read_text());assert lineage['type']=='CLOUD_R5C_SOURCE_HEAD_ONLY_TECHNICAL_CANDIDATE' and lineage['scope_range']==[0,101] and lineage['formal_qa_pass'] is False and lineage['old_exact_native_sha256']==sha(old) and lineage['changed_ordinals']==list(range(59,64))
b.ops.wm.open_mainfile(filepath=str(old),use_scripts=False);S=b.context.scene;h=b.data.objects['Hero Head'];hero=b.data.objects['Hero'];mesh=b.data.objects['Hero | Head'];assert h.parent==hero and mesh.parent==h and h.rotation_mode=='XYZ'
head_objects={h.name,*[o.name for o in h.children_recursive]}
assert 'Display | source native Hero Head' not in head_objects and 'Statue | Head' not in head_objects

def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def matrix(o):return [[round(float(x),7) for x in r] for r in o.matrix_world]
def frame_snapshot(f):
 S.frame_set(f+1);b.context.view_layer.update();allstates={}
 for o in sorted(S.objects,key=lambda x:x.name):
  v={'matrix':matrix(o),'hide_render':bool(o.hide_render),'hide_viewport':bool(o.hide_viewport),'type':o.type}
  if o.type=='CAMERA':v['lens']=round(float(o.data.lens),7)
  if o.type=='LIGHT':v.update(energy=round(float(o.data.energy),7),shadow=bool(o.data.use_shadow))
  allstates[o.name]=v
 front=world_to_camera_view(S,S.camera,h.matrix_world@V((0,-.60,.50)))
 return {'ordinal':f,'all_object_evaluated_sha256':digest(allstates),'non_hero_head_objects_sha256':digest({k:v for k,v in allstates.items() if k not in head_objects}),'hero_head_rotation_euler':[float(v) for v in h.rotation_euler],'hero_head_matrix':matrix(h),'projected_native_front_point_x540':float(front.x*540),'camera_matrix':matrix(S.camera),'camera_lens':float(S.camera.data.lens),'same_original_misc':mesh.active_material.node_tree.nodes.active.image.name}
# Additional same-cloud reuse dependency proof: all static source inputs, shaders/meshes/packed pixels and all animation except the permitted existing yaw channel.
from collections.abc import Iterable
def val(x):
 if x is None or isinstance(x,(str,bool,int)):return x
 if isinstance(x,float):return round(x,8)
 if hasattr(x,'name') and not isinstance(x,(list,tuple)):return {'name':x.name,'type':type(x).__name__}
 try:return [val(i) for i in x]
 except TypeError:return type(x).__name__
def nodes(nt):
 if not nt:return None
 R=[]
 for n in sorted(nt.nodes,key=lambda a:a.name):
  q={'name':n.name,'type':n.bl_idname,'inputs':{x.identifier:val(x.default_value) for x in n.inputs if hasattr(x,'default_value')}}
  for attr in ('operation','blend_type','distribution','interpolation','extension','projection','uv_map','attribute_name','noise_dimensions','image'):
   if hasattr(n,attr):q[attr]=val(getattr(n,attr))
  if hasattr(n,'color_ramp'):q['color_ramp']=[(round(e.position,8),val(e.color)) for e in n.color_ramp.elements]
  R.append(q)
 return {'nodes':R,'links':sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in nt.links)}
def static_dependencies():
 S.frame_set(1);b.context.view_layer.update()
 meshids={}
 for m in sorted(b.data.meshes,key=lambda x:x.name):
  q={'vertices':[val(v.co) for v in m.vertices],'polys':[{'verts':list(i.vertices),'mat':i.material_index,'smooth':i.use_smooth} for i in m.polygons],'mats':[x.name if x else None for x in m.materials],'uv':{u.name:[val(v.uv) for v in u.data] for u in m.uv_layers}}
  meshids[m.name]=digest(q)
 imgs={}
 for im in sorted(b.data.images,key=lambda x:x.name):
  imgs[im.name]={'source':im.source,'size':list(im.size),'fake_user':bool(im.use_fake_user),'packed_sha256':hashlib.sha256(bytes(im.packed_file.data)).hexdigest() if im.packed_file else None}
 acts={};permitted=h.animation_data.action
 assert permitted.users==1,'Native head action shared unexpectedly'
 for ac in sorted(b.data.actions,key=lambda x:x.name):
  vals=[]
  for c in ac.fcurves:
   if ac==permitted and c.data_path=='rotation_euler' and c.array_index==2:continue
   vals.append({'path':c.data_path,'index':c.array_index,'keys':[(val(k.co),val(k.handle_left),val(k.handle_right),k.interpolation) for k in c.keyframe_points],'modifiers':[m.type for m in c.modifiers]})
  acts[ac.name]=digest(vals)
 ro={'engine':S.render.engine,'resolution':[S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage],'fps':[S.render.fps,S.render.fps_base],'format':[S.render.image_settings.file_format,S.render.image_settings.color_mode,S.render.image_settings.color_depth],'eevee_samples':S.eevee.taa_render_samples,'global_shadows':S.eevee.use_shadows,'color':[S.view_settings.view_transform,S.view_settings.look,S.view_settings.exposure,S.view_settings.gamma]}
 objects={o.name:{'type':o.type,'data':o.data.name if o.data else None,'parent':o.parent.name if o.parent else None,'materials':[s.material.name if s.material else None for s in o.material_slots],'modifiers':[(m.name,m.type,m.show_render) for m in o.modifiers]} for o in sorted(S.objects,key=lambda x:x.name)}
 return {'mesh_digest':digest(meshids),'packed_images_digest':digest(imgs),'materials_digest':digest({m.name:nodes(m.node_tree) for m in b.data.materials}),'other_action_channels_digest':digest(acts),'world_digest':digest(nodes(S.world.node_tree)),'objects_static_digest':digest(objects),'render_settings':ro}
locked_before=static_dependencies()
# All102 old actual evaluated frames, not historical assumed static data.
before=[frame_snapshot(f) for f in range(102)];base=before[58]['hero_head_rotation_euler'][2];assert all(abs(before[f]['hero_head_rotation_euler'][2]-base)<1e-7 for f in range(54,67))
# Exact visible source phase estimate; old pitch retained. Two guard keys match original
# f58/f64 precisely. Only the existing native Euler Z animation channel changes.
delta={58:0.,59:-3.,60:-17.,61:-22.,62:-20.,63:-8.,64:0.}
for f,deg in delta.items():
 S.frame_set(f+1);h.rotation_euler.z=before[f]['hero_head_rotation_euler'][2]+math.radians(deg);h.keyframe_insert(data_path='rotation_euler',index=2,frame=f+1)
fc=next(x for x in h.animation_data.action.fcurves if x.data_path=='rotation_euler' and x.array_index==2)
for k in fc.keyframe_points:
 if int(round(k.co.x-1)) in delta:k.interpolation='LINEAR'
fc.update()
after=[frame_snapshot(f) for f in range(102)]
changed=[]
for f in range(102):
 assert before[f]['non_hero_head_objects_sha256']==after[f]['non_hero_head_objects_sha256'],('NON_HEAD_CHANGED',f)
 assert before[f]['camera_matrix']==after[f]['camera_matrix'] and before[f]['camera_lens']==after[f]['camera_lens'],('CAMERA_CHANGED',f)
 assert before[f]['same_original_misc']==after[f]['same_original_misc'],('MISC_CHANGED',f)
 if f in range(59,64):
  assert after[f]['all_object_evaluated_sha256']!=before[f]['all_object_evaluated_sha256'],('HEAD_NOT_CHANGED',f)
  assert abs(after[f]['hero_head_rotation_euler'][0]-before[f]['hero_head_rotation_euler'][0])<1e-7 and abs(after[f]['hero_head_rotation_euler'][1]-before[f]['hero_head_rotation_euler'][1])<1e-7
  assert abs(after[f]['hero_head_rotation_euler'][2]-before[f]['hero_head_rotation_euler'][2]-math.radians(delta[f]))<1e-6
  changed.append(f)
 else:assert before[f]['all_object_evaluated_sha256']==after[f]['all_object_evaluated_sha256'],('OUT_OF_SCOPE',f)
# Native face-facing point must actually shift screen-left at peak; return guards exactly unchanged.
assert after[61]['projected_native_front_point_x540']<before[61]['projected_native_front_point_x540']-1.0,(before[61],after[61])
assert changed==list(range(59,64)) and before[77]['all_object_evaluated_sha256']==after[77]['all_object_evaluated_sha256']
locked_after=static_dependencies();assert locked_before==locked_after,('STATIC_DEPENDENCY_CHANGED',locked_before,locked_after)
S.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
for n in ['Hero Misc 130','Hero Misc 16','Hero Misc 139','Statue Misc 139']:assert b.data.images[n].packed_file,n
out=N/'SCENE001-recovery-V1-native-R5c-cloud.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
checks={'actual_changed_ordinals':changed,'source_delta_yaw_degrees':{str(k):v for k,v in delta.items()},'original_native_joint':h.name,'only_euler_z_channel':True,'all_other_objects_transforms_and_visibility_unchanged_all102':True,'all_other_frames_all_objects_unchanged':True,'f77_actual_all_object_before_after_sha256':before[77]['all_object_evaluated_sha256'],'actual_peak_projected_front_point_x_before_after':[before[61]['projected_native_front_point_x540'],after[61]['projected_native_front_point_x540']],'actual_before_after_head_rows':[{'before':before[f],'after':after[f]} for f in range(54,67)],'source_visual_review_pending':True,'same_cloud_static_dependencies_before_after':locked_before,'same_cloud_static_dependencies_equal':locked_before==locked_after}
proof.update(native_scene_sha256=sha(out),native_scene_bytes=out.stat().st_size,prior_native_r5b_sha256=sha(old),source_head_yaw_R5c=checks)
(N/'native-build-R5c-cloud-proof.json').write_text(json.dumps(proof,indent=2));print('ACTUAL R5c original head yaw only, changed source ordinals',changed,'peak projected',checks['actual_peak_projected_front_point_x_before_after'],'f77 unchanged',checks['f77_actual_all_object_before_after_sha256'],flush=True)

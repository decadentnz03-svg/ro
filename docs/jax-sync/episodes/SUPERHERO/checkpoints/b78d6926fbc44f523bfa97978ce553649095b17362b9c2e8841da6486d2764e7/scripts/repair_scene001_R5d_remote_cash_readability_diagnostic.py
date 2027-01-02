"""STAGED HOSTED-ONLY CASH REPAIR. Actual fresh runner native only; no source or cloud binary substitution, no formal QA approval."""
"""Private exact source-local correction: existing licensed cash face readability only.
Actual source before/after must be reviewed independently; never infer approval.
Original mesh, UV, rig, all actor/camera/light/other material state unchanged.
"""
import bpy as b, hashlib, json, math, numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
E=Path(__file__).resolve().parents[1];N=E/'scene001'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda obj:hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
old=N/'SCENE001-recovery-V1-native-R5c.blend'
proof=json.loads((N/'native-build-R5c-proof.json').read_text());assert sha(old)==proof['native_scene_sha256']
lineage=json.loads((E/'runner-technical-lineage.json').read_text());assert lineage['type']=='GITHUB_ACTIONS_TECHNICAL_FULL_SCENE_CANDIDATE' and lineage['formal_production_start'] is False and lineage['formal_qa_pass'] is False and lineage['source_identity_sha256']==proof['source_sha256']
assert proof['source_head_yaw_R5c']['actual_changed_ordinals']==list(range(59,64)) and proof['source_head_yaw_R5c']['only_euler_z_channel']
b.ops.wm.open_mainfile(filepath=str(old),use_scripts=False);S=b.context.scene
cash=b.data.objects['CASH actual CC0 donor single banknote bundle'];hand=b.data.objects['Hero | Left Arm'];cm=cash.active_material
assert cash.rotation_mode=='XYZ' and cash.parent is None and cash.animation_data.action.users==1
assert not [o.name for o in S.objects if o!=cash and cm.name in [m.material.name for m in o.material_slots if m.material]]
assert len(cash.data.vertices)==96
color=next(n for n in cm.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'yellow band color variant' in n.image.name.lower())
original_image=color.image;assert original_image.packed_file
cash_action=cash.animation_data.action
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
diagnostic_static_rows=[]
def base_static(new_image=None):
 S.frame_set(1);b.context.view_layer.update()
 meshes={}
 for m in sorted(b.data.meshes,key=lambda x:x.name):
  q={'vertices':[val(v.co) for v in m.vertices],'polys':[{'verts':list(i.vertices),'mat':i.material_index,'smooth':i.use_smooth} for i in m.polygons],'mats':[x.name if x else None for x in m.materials],'uv':{u.name:[val(v.uv) for v in u.data] for u in m.uv_layers}}
  meshes[m.name]=digest(q)
 imgs={}
 for im in sorted(b.data.images,key=lambda x:x.name):
  if im==new_image:continue
  imgs[im.name]={'source':im.source,'size':list(im.size),'fake_user':bool(im.use_fake_user),'packed_sha256':hashlib.sha256(bytes(im.packed_file.data)).hexdigest() if im.packed_file else None}
 acts={}
 for ac in sorted(b.data.actions,key=lambda x:x.name):
  vals=[]
  for c in ac.fcurves:
   if ac==cash_action and ((c.data_path=='rotation_euler' and c.array_index==0) or (c.data_path=='location' and c.array_index==2)):continue
   vals.append({'path':c.data_path,'index':c.array_index,'keys':[(val(k.co),val(k.handle_left),val(k.handle_right),k.interpolation) for k in c.keyframe_points],'modifiers':[m.type for m in c.modifiers]})
  acts[ac.name]=digest(vals)
 objects={o.name:{'type':o.type,'data':o.data.name if o.data else None,'parent':o.parent.name if o.parent else None,'materials':[s.material.name if s.material else None for s in o.material_slots],'modifiers':[(m.name,m.type,m.show_render) for m in o.modifiers]} for o in sorted(S.objects,key=lambda o:o.name)}
 settings={'engine':S.render.engine,'resolution':[S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage],'fps':[S.render.fps,S.render.fps_base],'format':[S.render.image_settings.file_format,S.render.image_settings.color_mode,S.render.image_settings.color_depth],'eevee_samples':S.eevee.taa_render_samples,'global_shadows':S.eevee.use_shadows,'color':[S.view_settings.view_transform,S.view_settings.look,S.view_settings.exposure,S.view_settings.gamma]}
 result={'all_meshes_and_UV':digest(meshes),'exact_cash_mesh_UV':meshes[cash.data.name],'existing_packed_images':digest(imgs),'noncash_materials':digest({m.name:nodes(m.node_tree) for m in b.data.materials if m!=cm}),'other_action_channels':digest(acts),'world':digest(nodes(S.world.node_tree)),'objects_static':digest(objects),'settings':settings}
 # Diagnostic observation only: exact old lock component records and per-ID hashes.
 # No vertices, texture values/pixels, native binary or packed payload included.
 nm={m.name:nodes(m.node_tree) for m in b.data.materials if m!=cm}
 diagnostic_static_rows.append({'phase':'AFTER_CASH_REPAIR' if new_image else 'BEFORE_CASH_REPAIR',
    'excluded_new_cash_image':new_image.name if new_image else None,'actual_legacy_components':result,
    'actual_legacy_image_rows':imgs,'actual_mesh_UV_id_hashes':meshes,'actual_non_cash_material_id_hashes':{k:digest(v) for k,v in nm.items()},
    'actual_non_cash_material_rows':nm,'actual_objects_static_records':objects,
    'actual_action_channel_hashes':acts,'actual_objects_static_id_hashes':{k:digest(v) for k,v in objects.items()},
    'actual_world_node_hash':digest(nodes(S.world.node_tree))})
 assert digest(nm)==result['noncash_materials']
 return result
def state(f):
 S.frame_set(f+1);b.context.view_layer.update()
 allstates={}
 for o in sorted(S.objects,key=lambda x:x.name):
  v={'matrix':[[round(float(x),7) for x in r] for r in o.matrix_world],'hide_render':bool(o.hide_render),'hide_viewport':bool(o.hide_viewport),'type':o.type}
  if o.type=='CAMERA':v['lens']=round(float(o.data.lens),7)
  if o.type=='LIGHT':v.update(energy=round(float(o.data.energy),7),shadow=bool(o.data.use_shadow))
  allstates[o.name]=v
 return {'ordinal':f,'all':digest(allstates),'noncash':digest({k:v for k,v in allstates.items() if k!=cash.name}),'cash':allstates[cash.name],'cash_rotation':list(cash.rotation_euler),'cash_location':list(cash.location)}
before_static=base_static();before=[state(f) for f in range(102)]
assert all(before[f]['cash']['hide_render'] for f in range(85)) and not any(before[f]['cash']['hide_render'] for f in range(85,102))
old_shader=nodes(cm.node_tree)
# Preserve true donor printed geometry/UV/normal/ORM and original yellow band texels.
w,h=original_image.size;pix=np.empty(w*h*4,np.float32);original_image.pixels.foreach_get(pix);rgba=pix.reshape((-1,4)).copy();rgb=rgba[:,:3]
mask=(rgb[:,1] >= rgb[:,0]*.95)&(rgb[:,1] >= rgb[:,2]*1.10) & (rgb[:,1] > .04)
assert mask.sum()>.60*w*h,('original donor green paper mask',int(mask.sum()),w*h)
l=rgb@np.array([.2126,.7152,.0722],np.float32)
percent=np.percentile(l[mask],[1,20,50,90,99]).tolist()
paper=np.interp(l[mask],percent,[.28,.55,.78,.90,.94])
rgb[mask]=np.stack([paper*.90,paper*.98,paper],axis=1)
new=b.data.images.new('CC0 donor existing print neutral grey-blue paper yellow band R5d',width=w,height=h,alpha=True,float_buffer=False)
new.pixels.foreach_set(rgba.ravel());new.update();new.pack();new.use_fake_user=True;color.image=new
print('ACTUAL existing CC0 paper-only tint/contrast',int(mask.sum()),'of',w*h,'original existing paper percentiles',percent,flush=True)
# Source f89-90 banknote broad face then turns edge towards f92.
# Preserve exact original X/Y/Z positions on all airborne ordinals.
delta={87:0.,88:25.,89:40.,90:44.,91:28.,92:5.,93:9.,94:10.,95:11.,96:13.,97:15.,98:17.,99:19.,100:20.,101:21.}
for f,deg in delta.items():
 S.frame_set(f+1);cash.rotation_euler.x=before[f]['cash_rotation'][0]+math.radians(deg);cash.keyframe_insert(data_path='rotation_euler',index=0,frame=f+1)
def mesh_world(o,dg):
 ev=o.evaluated_get(dg);m=ev.to_mesh()
 try:return [ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]
 finally:ev.to_mesh_clear()
def contact_probe():
 dg=b.context.evaluated_depsgraph_get();cv,cp=mesh_world(cash,dg);hv,hp=mesh_world(hand,dg)
 cash_tree=BVHTree.FromPolygons(cv,cp,all_triangles=False);hand_tree=BVHTree.FromPolygons(hv,hp,all_triangles=False)
 x0=max(min(v.x for v in cv),min(v.x for v in hv));x1=min(max(v.x for v in cv),max(v.x for v in hv))
 y0=max(min(v.y for v in cv),min(v.y for v in hv));y1=min(max(v.y for v in cv),max(v.y for v in hv))
 rows=[]
 if x1<=x0 or y1<=y0:return rows
 # sample including actual overlapping support edge (inside physical surface by 0.0001).
 for i in range(31):
  x=x0+.0001+(x1-x0-.0002)*i/30
  for j in range(31):
   y=y0+.0001+(y1-y0-.0002)*j/30
   a,an,ai,ad=cash_tree.ray_cast(V((x,y,1)),V((0,0,1)),12)
   q,qn,qi,qd=hand_tree.ray_cast(V((x,y,10)),V((0,0,-1)),12)
   if a is not None and q is not None:
    rows.append({'xy':[x,y],'cash_actual_lower_surface_world_xyz':list(a),'native_hand_upper_surface_world_xyz':list(q),'cash_mesh_polygon':int(ai),'native_hand_mesh_polygon':int(qi),'actual_surface_gap':float(a.z-q.z)})
 return rows
support=[]
for f in range(93,102):
 S.frame_set(f+1);cash.location.z=before[f]['cash_location'][2];b.context.view_layer.update()
 rows=contact_probe();assert len(rows)>50,(f,len(rows))
 mind=min(p['actual_surface_gap'] for p in rows)
 cash.location.z += .0015-mind;cash.keyframe_insert(data_path='location',index=2,frame=f+1);b.context.view_layer.update()
 rows=contact_probe();assert rows
 closest=min(rows,key=lambda p:p['actual_surface_gap'])
 good=[p for p in rows if -.002<=p['actual_surface_gap']<=.025]
 assert closest['actual_surface_gap']>=0.0005 and closest['actual_surface_gap']<.004 and len(good)>=3,(f,closest,len(good))
 support.append({'ordinal':f,'actual_contact_type':'EXISTING_NATIVE_PALM_UPPER_SURFACE_TO_TILTED_REAL_DONOR_LOWER_SURFACE','pitch_deg':math.degrees(cash.rotation_euler.x),'cash_location':list(cash.location),'raw_test_count':len(rows),'actual_close_underside_support_samples':len(good),'actual_min_surface_gap':closest['actual_surface_gap'],'closest_sample':closest,'support_witnesses':good[:30],'actual_cash_name':cash.name,'actual_native_hand_name':hand.name})
 print('ACTUAL tilted lower-face native-palm support',f,'count',len(good),'min gap',closest['actual_surface_gap'],'cash z',cash.location.z,flush=True)
# Guard previous source coordinates and exact keyed samples. Only altered permitted channels.
for fc in cash_action.fcurves:
 if (fc.data_path=='rotation_euler' and fc.array_index==0) or (fc.data_path=='location' and fc.array_index==2):
  for k in fc.keyframe_points:
   if int(round(k.co.x-1)) in (delta if fc.data_path=='rotation_euler' else range(93,102)):k.interpolation='LINEAR'
  fc.update()
after=[state(f) for f in range(102)]
for f in range(102):
 assert before[f]['noncash']==after[f]['noncash'],('NONCASH_CHANGE',f)
 assert before[f]['cash']['hide_render']==after[f]['cash']['hide_render'],('SOURCE_TIME_CHANGE',f)
 if f<85:assert before[f]['all']==after[f]['all'],('OUTSIDE_CASH_WORLD_SCOPE',f)
 if 85<=f<88:assert np.allclose(before[f]['cash']['matrix'],after[f]['cash']['matrix'],rtol=0,atol=2e-6),('EARLY_SOURCE_CASH_POSE_CHANGED',f)
 if f<93:assert np.allclose(before[f]['cash_location'],after[f]['cash_location'],rtol=0,atol=3e-6),('AIRBORNE_LOCATION_CHANGED',f)
 else:assert np.allclose(before[f]['cash_location'][:2],after[f]['cash_location'][:2],rtol=0,atol=1e-7),('HOLD_XY_CHANGED',f)
 assert np.allclose(before[f]['cash_rotation'][1:],after[f]['cash_rotation'][1:],rtol=0,atol=1e-7)
 # source f88–92 should remain above native palm, no pre-contact
 if 88<=f<=92:
  S.frame_set(f+1);b.context.view_layer.update()
  verts,_=mesh_world(cash,b.context.evaluated_depsgraph_get());arm,_=mesh_world(hand,b.context.evaluated_depsgraph_get())
  assert min(v.z for v in verts)>max(v.z for v in arm)+.03,('EARLY_CONTACT',f)
for f in range(93,102):
 S.frame_set(f+1);b.context.view_layer.update();rp=contact_probe();g=min(x['actual_surface_gap'] for x in rp);assert .0005<=g<.004,(f,g)
after_static=base_static(new);assert before_static==after_static,('UNINTENDED_DEPENDENCY_CHANGE',before_static,after_static)
# Ensure the original material graph was untouched except its one exact color image pointer.
now_shader=nodes(cm.node_tree);q=next(x for x in now_shader['nodes'] if x['name']==color.name);oldq=next(x for x in old_shader['nodes'] if x['name']==color.name);q['image']=oldq['image'];assert now_shader==old_shader
S.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
for imname in ['Hero Misc 16','Hero Misc 130','Hero Misc 139','Statue Misc 139']:assert b.data.images[imname].packed_file
out=N/'SCENE001-recovery-V1-native-R5d.blend';assert not out.exists();b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
check={'status':'ACTUAL_CASH_ONLY_NATIVE_SAVE_NOT_VISUAL_APPROVAL','source_sha256':proof['source_sha256'],'prior_native_sha256':sha(old),'current_native_sha256':sha(out),'outside_scope_raw_retention_pending_actual_runtime_witness':True,'actual_changed_visible_asset_scope':list(range(85,102)),'actual_changed_cash_pose_ordinals':list(range(88,102)),'cash_geometry_and_uv_actual_sha256':before_static['exact_cash_mesh_UV'],'actual_all_non_cash_and_f0_84_state_unchanged':True,'all_source_causal_visibility_same':True,'actual_static_non_cash_lock_before':before_static,'actual_static_non_cash_lock_after':after_static,'actual_before_after_object_state_rows':[{'before':a,'after':q} for a,q in zip(before,after)],'cash_texture':{'old_original_existing_yellow_band_image':original_image.name,'old_packed_sha256':hashlib.sha256(bytes(original_image.packed_file.data)).hexdigest(),'current_existing_donor_print_variant':new.name,'current_packed_sha256':hashlib.sha256(bytes(new.packed_file.data)).hexdigest(),'original_cc0_compatible_glb_sha256':'63e4c7882d4a280424d7b8bdea7853579de428837e7eafed28c7bbd6bcd4c277','paper_only_texel_count':int(mask.sum()),'preserved_nonpaper_texels_count':int(w*h-mask.sum()),'old_actual_paper_luma_percentiles':percent,'source_local_tonal_adaptation_only_no_new_print_or_geometry':True},'actual_support_rays':support,'source_actual_landing_ordinal':93,'original_native_hero_rig_untouched':True,'source_causal_review_pending':True}
(N/'actual-R5d-cash-only-native-save-proof.json').write_text(json.dumps(check,indent=2));proof.update(native_scene_sha256=sha(out),native_scene_bytes=out.stat().st_size,prior_native_R5c_runner_sha256=sha(old),actual_R5d_cash_only_native_proof_sha256=sha(N/'actual-R5d-cash-only-native-save-proof.json'));(N/'native-build-R5d-proof.json').write_text(json.dumps(proof,indent=2))
print('ACTUAL CASH-ONLY NATIVE R5d SAVED',sha(out),out.stat().st_size,'proof',sha(N/'actual-R5d-cash-only-native-save-proof.json'),flush=True)

assert len(diagnostic_static_rows)==2 and diagnostic_static_rows[0]['actual_legacy_components']==before_static and diagnostic_static_rows[1]['actual_legacy_components']==after_static
diag=N/'actual-R5d-diagnostic-static-component-rows.json'
diag.write_text(json.dumps({'status':'ACTUAL_FRESH_NATIVE_DIAGNOSTIC_STATIC_COMPONENTS_NO_RENDER_NO_SOURCE_QA','fresh_native_sha256':sha(out),'rows':diagnostic_static_rows},indent=2))
print('ACTUAL DIAGNOSTIC STATIC SUBCOMPONENTS',sha(diag),flush=True)

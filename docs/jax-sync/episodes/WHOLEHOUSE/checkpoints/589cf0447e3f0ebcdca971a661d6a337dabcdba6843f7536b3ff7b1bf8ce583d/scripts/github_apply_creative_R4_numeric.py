"""PENDING future exact technical scope. Apply numerical key rows to independently rebuilt transient public F7 base. No source video/image/script text, donor/native export or formal scene approval. Current private draft, do not dispatch."""
import bpy as b,hashlib,json,sys,numpy as np
from pathlib import Path
from mathutils import Matrix as M
R=Path(b.data.filepath).parent;h=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest();L=json.load((R/'runner-technical-lineage.json').open());f=Path(b.data.filepath)
assert L['type']=='GITHUB_ACTIONS_CREATIVE_V2_R4_TECHNICAL_ANCHORS_ONLY' and not L['formal_production_start'] and not L['formal_qa_pass'] and L['no_private_reference_input']
baseproof=json.load((R/'actual-f7-fresh-native-build-proof.json').open());assert baseproof['actual_new_transient_native_sha256']==h(f)==baseproof['actual_clean_reopened_native_sha256']
p=R/'public-creative-R4-numeric.json';assert h(p)==L['actual_current_creative_numeric_sha256'];N=json.load(p.open());assert N['schema']=='WH-creative-R4-numeric-reconstruction-v1' and N['actual_current_creative_native_checkpoint_sha256']=='608b52b5f82250800c89b9d0e22a9aec073f3f96dbb2922e997278c91d629067'
S=b.context.scene;rows=N['numeric_additive_objects'];assert len(rows)==592 and N['authored_independent_mesh_count']==5
known={x['name'] for x in rows};before=set(S.objects);BASE={o for o in before if o.name not in known};assert len(BASE)==5751
def fingerprint(base):
 cache={};tab=[]
 for o in sorted(base,key=lambda q:q.name):
  g=None
  if o.type=='MESH':
   m=o.data
   if m.name not in cache:cache[m.name]=hashlib.sha256(str([tuple(round(float(v),6) for v in a.co) for a in m.vertices]).encode()).hexdigest()
   g=cache[m.name]
  tab.append([o.name,o.type,[[round(float(x),7) for x in t] for t in o.matrix_world],g,[x.material.name if x.material else None for x in o.material_slots],o.hide_render])
 return hashlib.sha256(json.dumps(tab,sort_keys=True).encode()).hexdigest()
S.frame_set(1);b.context.view_layer.update();basefp=fingerprint(BASE);assert basefp==N['retained_original_T1_fingerprint']
def actual_native_rig_rest_and_topology():
 # Re-evaluate actual original donor structure, never export any native vectors or vertices.
 expect=json.load((R/'public-original-rig-fingerprints.json').open());f7=json.load((R/'public-numeric-reconstruction.json').open());base_rows={x['name']:x for x in f7['numeric_additive_objects']};current_rows={x['name']:x for x in N['numeric_additive_objects']};dad=b.data.objects['DAD | R6'];assert len(dad.data.bones)==9
 rows=[]
 for x in expect['dad_original_native_rest_and_body']['bones']:
  n=dad.data.bones[x['name']];r=[[round(float(v),8) for v in w] for w in n.matrix_local];assert x['parent']==(n.parent.name if n.parent else None) and x['matrix_local']==r
  rows.append(['Dad bone',x['name'],x['parent'],hashlib.sha256(json.dumps(r,separators=(',',':')).encode()).hexdigest()])
 for x in expect['dad_original_native_rest_and_body']['bone_bound_body']:
  o=b.data.objects[x['name']];assert o.parent==dad and o.parent_bone==x['parent_bone'] and len(o.data.vertices)==x['vertices']
  g=hashlib.sha256(str([[round(float(q),7) for q in v.co] for v in o.data.vertices]).encode()).hexdigest();assert g==x['sha256']
  topo=hashlib.sha256(json.dumps([list(p.vertices) for p in o.data.polygons],separators=(',',':')).encode()).hexdigest();rows.append(['Dad body',o.name,x['parent_bone'],len(o.data.vertices),g,topo])
 for role,parts in expect['other_actual_native_body_fingerprints'].items():
  for x in parts:
   j=b.data.objects[role+' '+x['joint']];o=b.data.objects[role+' | '+x['joint']];assert j.parent==b.data.objects[role] and o.parent==j and len(o.data.vertices)==x['verts']
   g=hashlib.sha256(json.dumps([[round(float(q),7) for q in v.co] for v in o.data.vertices],sort_keys=True,separators=(',',':')).encode()).hexdigest();assert g==x['mesh_digest']
   # Pivots/rest geometry are static native joint translation/scale (animated local orientation intentionally excluded).
   loc=[round(float(v),7) for v in j.location];scale=[round(float(v),7) for v in j.scale];br=base_rows[j.name];cr=current_rows[j.name];assert all(br[k]==cr[k] for k in ('location','scale','matrix_parent_inverse')),j.name;assert max(abs(a-b) for a,b in zip(loc,br['location']))<.00008 and max(abs(a-b) for a,b in zip(scale,br['scale']))<.00008 and float(np.max(np.abs(np.asarray(j.matrix_parent_inverse)-np.asarray(br['matrix_parent_inverse']))))<.00008,(role,x['joint'])
   pivot=hashlib.sha256(json.dumps([loc,scale,[[round(float(a),7) for a in w] for w in j.matrix_parent_inverse]],separators=(',',':')).encode()).hexdigest();topo=hashlib.sha256(json.dumps([list(p.vertices) for p in o.data.polygons],separators=(',',':')).encode()).hexdigest();rows.append([role,x['joint'],len(o.data.vertices),g,topo,pivot])
 return {'actual_original_Dad_bone_count':len(dad.data.bones),'actual_original_native_checked_item_count':len(rows),'actual_original_native_rest_topology_and_pivot_digest':hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'actual_native_original_rig_metadata_matches_verified_public_baseline':True}
actual_rig_before=actual_native_rig_rest_and_topology()
# Only two generic locally authored materials. No asset texture pixels or native original body data serialized or changed.
def srgb(c):return tuple((x/255/12.92 if x/255<.04045 else ((x/255+.055)/1.055)**2.4) for x in c)
wood=b.data.materials['Hero brown red timber'].copy();wood.name='WH V2 actual richer orange timber native surface'
for node in wood.node_tree.nodes:
 if node.type=='VALTORGB':
  for e,c in zip(node.color_ramp.elements,[(157,67,15),(205,107,35)]):e.color=(*srgb(c),1)
glass=b.data.materials.new('WH V2 actual warm-tinted rear glazing (transparent)');glass.use_nodes=True;nt=glass.node_tree;NN=nt.nodes;LL=nt.links;bs=NN.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*srgb((234,199,110)),1);bs.inputs['Roughness'].default_value=.25
bs.inputs['Emission Color'].default_value=(1,1,1,1);bs.inputs['Emission Strength'].default_value=0
tr=NN.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.97,.94,.82,1);mix=NN.new('ShaderNodeMixShader');mix.inputs[0].default_value=.82;LL.new(bs.outputs[0],mix.inputs[1]);LL.new(tr.outputs[0],mix.inputs[2]);LL.new(mix.outputs[0],NN.get('Material Output').inputs['Surface'])
# Known public F7 scene has all original donor bodies/props; only seven authored objects added, five wall/frame generic mesh records including one own wall replacement. No untracked object.
for row in rows:
 n=row['name'];o=b.data.objects.get(n)
 g=row.get('independently_authored_simple_wall_or_frame_geometry')
 if g:
  assert n=='Interior integrated Cream back wall' or n.startswith(('WH V2 genuine aligned inner window dark upright','WH V2 genuine aligned inner window dark lintel'))
  mesh=b.data.meshes.new(g['name']);mesh.from_pydata(g['vertices'],[],g['faces']);mesh.update();mesh.materials.append(b.data.materials[g['material']])
  if o is None:o=b.data.objects.new(n,mesh)
  else:assert n=='Interior integrated Cream back wall' and o.type=='MESH' and o not in BASE;o.data=mesh
 elif o is None:
  a=row['data']
  if row['type']=='CAMERA' and n=='WH V2 creative actual camera':
   data=b.data.objects['WH source semantic camera'].data.copy();data.name=a['name'];data.animation_data_clear();o=b.data.objects.new(n,data)
  elif row['type']=='LIGHT' and n in ('WH V2 actual warm living room soft key','WH V2 actual kitchen face soft key'):
   data=b.data.lights.new(a['name'],a['type']);o=b.data.objects.new(n,data)
  else:raise RuntimeError(('untracked new native object',row['name']))
 for c in row['collections']:
  col=b.data.collections[c]
  if o.name not in col.objects:col.objects.link(o)
 assert o.name==n and o.type==row['type'] and o not in BASE
def replay(obj,ks):
 obj.animation_data_clear()
 if not ks:return
 ac=b.data.actions.new('Creative V2 numeric only '+obj.name);obj.animation_data_create();obj.animation_data.action=ac
 for q in ks:
  fc=ac.fcurves.new(data_path=q['path'],index=q['index']);fc.keyframe_points.add(len(q['keys']));fc.keyframe_points.foreach_set('co',[c for k in q['keys'] for c in k[:2]])
  for k,v in zip(fc.keyframe_points,q['keys']):k.interpolation=v[2]
  fc.update()
for row in rows:
 o=b.data.objects[row['name']];o.parent=b.data.objects[row['parent']] if row['parent'] else None;o.parent_type=row['parent_type'];o.parent_bone=row['parent_bone'];o.matrix_parent_inverse=M(row['matrix_parent_inverse']);o.location=row['location'];o.rotation_mode=row['rotation_mode'];o.rotation_quaternion=row['quaternion'];o.rotation_euler=row['euler'];o.scale=row['scale'];o.hide_render=row['hide_render'];o.hide_viewport=row['hide_viewport']
 if o.type=='ARMATURE':
  for p0,m in row['native_bone_pose_rotation_mode'].items():o.pose.bones[p0].rotation_mode=m
 if o.type=='FONT':assert o.hide_render and o.hide_viewport # Do not export/modify original hidden caption text.
 if o.type=='CAMERA':
  a=row['data'];o.data.lens=a['lens'];o.data.clip_start=a['clip_start'];o.data.clip_end=a['clip_end'];o.data.sensor_fit=a['sensor_fit'];o.data.sensor_height=a['sensor_height'];replay(o.data,a['animation'])
 if o.type=='LIGHT':
  a=row['data'];o.data.energy=a['energy'];o.data.color=a['color']
  if a['shape']:o.data.shape=a['shape'];o.data.size=a['size']
  if a['angle'] is not None:o.data.angle=a['angle']
  replay(o.data,a['animation'])
 for k,ma in row.get('generic_authored_material_reassignments',[]):assert ma in (wood.name,glass.name);o.data.materials[k]=b.data.materials[ma]
 replay(o,row['animation'])
S.camera=b.data.objects['WH V2 creative actual camera'];S.frame_start=1;S.frame_end=453;S.render.fps=60;S.render.fps_base=1;S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=8;S.render.resolution_x=360;S.render.resolution_y=640;S.render.resolution_percentage=100;S.render.threads_mode='FIXED';S.render.threads=2
S['WH_V2_creative_native_misc_tracks']=json.dumps(N['current_existing_Misc_track_map'])
# Rig fingerprints and all original packed actual decoded face arrays from previous transient public F7 clean build; verify after new save/reopen.
def prove():
 base={o for o in S.objects if o.name not in known};S.frame_set(1);b.context.view_layer.update();assert len(base)==5751 and fingerprint(base)==basefp
 for name,e in baseproof['actual_clean_reopened_Misc'].items():
  im=b.data.images[name];v=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(v);assert im.packed_file and im.use_fake_user and im.packed_file.size==e['packed_size'] and hashlib.sha256(v.tobytes()).hexdigest()==e['actual_decoded_float32_RGBA_sha256']
 w=[]
 for q in N['actual_native_numeric_anchor_witnesses']:
  n=q['ordinal'];S.frame_set(n+1);b.context.view_layer.update();err=[]
  for name,target in q['world_matrices'].items():err.append(float(np.max(np.abs(np.asarray(b.data.objects[name].matrix_world)-np.asarray(target)))))
  for name,target in q['native_Dad_bone_pose_matrices'].items():err.append(float(np.max(np.abs(np.asarray(b.data.objects['DAD | R6'].pose.bones[name].matrix)-np.asarray(target)))))
  for name,target in q['native_R6_joint_world_matrices'].items():err.append(float(np.max(np.abs(np.asarray(b.data.objects[name].matrix_world)-np.asarray(target)))))
  assert max(err)<.00008 and abs(S.camera.data.lens-q['lens'])<.00008,(n,max(err))
  w.append({'ordinal':n,'actual_world_matrix_max_abs_error':max(err),'actual_matrices':len(err)})
 return w
before=prove();S.frame_set(1);b.context.view_layer.update();assert actual_native_rig_rest_and_topology()==actual_rig_before;o=R/'runner-transient-CREATIVE-V2-R4.blend';assert not o.exists();b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(o),compress=True);sha=h(o)
b.ops.wm.open_mainfile(filepath=str(o),use_scripts=False);S=b.context.scene;after=prove();S.frame_set(1);b.context.view_layer.update();actual_rig_clean=actual_native_rig_rest_and_topology();assert actual_rig_before==actual_rig_clean and before==after and h(o)==sha
(R/'actual-current-R4-hosted-transient-native-probe-build.json').write_text(json.dumps({'status':'Actual fresh transient numeric native technical only, no formal/visual/cold approval','actual_current_cloud_native_sha256':N['actual_current_creative_native_checkpoint_sha256'],'actual_current_hosted_fresh_native_sha256':sha,'exact_public_base_raw_native_sha256':baseproof['actual_new_transient_native_sha256'],'actual_same_native_binary_claim':False,'actual_T1_original5751_fingerprint':basefp,'actual_original_Misc_all7_verified':True,'actual_native_original_rig_before_R4_replay':actual_rig_before,'actual_native_original_rig_clean_after_R4_replay':actual_rig_clean,'actual_current_anchor_matrices_before_after_clean_reopen':after,'actual_current_public_numeric_sha256':h(p),'actual_github':L['actual_github']},indent=2)+'\n')
print('ACTUAL CURRENT CREATIVE numeric native clean technical build',sha,flush=True)

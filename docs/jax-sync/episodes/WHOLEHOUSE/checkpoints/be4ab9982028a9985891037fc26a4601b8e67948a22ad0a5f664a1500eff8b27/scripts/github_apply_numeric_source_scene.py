"""Hosted technical replay only: apply authored numeric transforms/curves to freshly reconstructed public pinned upstream. No source pixels or restricted geometry exported."""
import bpy as b,math,json,hashlib,numpy as np,sys
from pathlib import Path
from mathutils import Matrix
O=Path(__file__).parent;R=O.parents[1]
assert (R/'runner-technical-lineage.json').exists()
L=json.load(open(R/'runner-technical-lineage.json'));assert L['type']=='GITHUB_ACTIONS_TECHNICAL_RENDER_PROBE_ONLY' and not L['formal_production_start'] and not L['formal_qa_pass']
N=json.load(open(R/'public-numeric-reconstruction.json'));assert N['schema']=='WH-numeric-reconstruction-F-v1'
# Execute the original source static setup on exact original T1. Runner copy has transparent actual-lineage adaptations for freshly generated native SHA only.
exec(compile((O/'native_scene_setup.py').read_text(),str(O/'native_scene_setup.py'),'exec'))
S=b.context.scene; assert S['WH_source_fps']==60 and BASE_FP==N['retained_original_T1_fingerprint']
# Apply E source authored local materials and sky exactly (no original T1 modification).
def rgb(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
roof=b.data.materials['Source cyan blue roof'];roof.diffuse_color=(*rgb('009fdf'),1);roof.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=roof.diffuse_color
r=next(n for n in b.data.materials['WH source gray asphalt physically textured'].node_tree.nodes if n.type=='VALTORGB');r.color_ramp.elements[0].color=(*rgb('4f5963'),1);r.color_ramp.elements[1].color=(*rgb('858c92'),1)
g=b.data.materials['WH source lawn green detail'];r=next(n for n in g.node_tree.nodes if n.type=='VALTORGB');r.color_ramp.elements[0].position=.23;r.color_ramp.elements[0].color=(*rgb('24582e'),1);r.color_ramp.elements[1].position=.77;r.color_ramp.elements[1].color=(*rgb('82c253'),1);next(n for n in g.node_tree.nodes if n.type=='TEX_NOISE').inputs['Detail'].default_value=4
seam=b.data.materials.new('WH source dark blue native roof panel seam');seam.use_nodes=True;seam.diffuse_color=(*rgb('007caf'),1);q=seam.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=seam.diffuse_color;q.inputs['Roughness'].default_value=.75
W=S.world;nd=W.node_tree.nodes;links=W.node_tree.links;amb=nd.get('Background');wo=nd.get('World Output');lp=nd.new('ShaderNodeLightPath');blue=nd.new('ShaderNodeBackground');blue.name='Source camera-visible blue sky only';blue.inputs[0].default_value=(.046,.355,.615,1);blue.inputs[1].default_value=1;mix=nd.new('ShaderNodeMixShader');links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);links.new(amb.outputs[0],mix.inputs[1]);links.new(blue.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],wo.inputs['Surface'])
# Material/mesh data on original supplied cast and licensed donor props come only from the upstream reconstruction.
# Only entirely authored E roof overlap seam geometry is serialized, and two authored F area lights.
RWS=N['numeric_additive_objects'];known=set()
for row in RWS:
 name=row['name'];o=b.data.objects.get(name)
 if o is None:
  if 'authored_seam_geometry' in row:
   a=row['authored_seam_geometry'];m=b.data.meshes.new(a['name']);m.from_pydata(a['vertices'],[],a['faces']);m.update();o=b.data.objects.new(name,m);o.data.materials.append(b.data.materials[a['material']])
  elif 'authored_heat_disk_geometry' in row and name=='WH authored source observed native pan heating disk':
   a=row['authored_heat_disk_geometry'];m=b.data.meshes.new(a['name']);m.from_pydata(a['vertices'],[],a['faces']);m.update();o=b.data.objects.new(name,m);mat=b.data.materials.new(a['material']);mat.use_nodes=True;mat.diffuse_color=(.78,.009,.004,1);bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=mat.diffuse_color;bs.inputs['Emission Color'].default_value=(1,.008,.002,1);bs.inputs['Emission Strength'].default_value=.85;bs.inputs['Roughness'].default_value=.68;o.data.materials.append(mat)
  elif row['type']=='LIGHT' and name in ('WH source real broad northern facade daylight fill','WH source real broad eastern highway daylight fill'):
   a=row['data'];d=b.data.lights.new(a['name'],a['type']);o=b.data.objects.new(name,d)
  else:raise RuntimeError(('Missing public reconstructed static object',name,row['type']))
  for cn in row['collections']:b.data.collections[cn].objects.link(o)
 assert o.type==row['type'] and o.name not in known,name
 known.add(name)
def replay_anim(obj,ks):
 obj.animation_data_clear()
 if not ks:return
 a=b.data.actions.new('WH authored numeric replay '+obj.name);obj.animation_data_create();obj.animation_data.action=a
 for x in ks:
  fc=a.fcurves.new(data_path=x['path'],index=x['index']);fc.keyframe_points.add(len(x['keys']));fc.keyframe_points.foreach_set('co',[c for k in x['keys'] for c in k[:2]])
  for k,v in zip(fc.keyframe_points,x['keys']):k.interpolation=v[2]
  fc.update()
for row in RWS:
 o=b.data.objects[row['name']];o.parent=b.data.objects[row['parent']] if row['parent'] else None;o.parent_type=row['parent_type'];o.parent_bone=row['parent_bone'];o.matrix_parent_inverse=Matrix(row['matrix_parent_inverse']);o.location=row['location'];o.rotation_mode=row['rotation_mode'];o.rotation_quaternion=row['quaternion'];o.rotation_euler=row['euler'];o.scale=row['scale'];o.hide_render=row['hide_render'];o.hide_viewport=row['hide_viewport']
 if o.type=='ARMATURE':
  for p,m in row['native_bone_pose_rotation_mode'].items():o.pose.bones[p].rotation_mode=m
 if o.type=='FONT':
  a=row['data'];assert o.data.body==a['body'];o.data.size=a['size'];o.data.offset=a['offset']
 if o.type=='CAMERA':
  a=row['data'];o.data.lens=a['lens'];o.data.clip_start=a['clip_start'];o.data.clip_end=a['clip_end'];o.data.sensor_fit=a['sensor_fit'];o.data.sensor_height=a['sensor_height'];replay_anim(o.data,a['animation'])
 if o.type=='LIGHT':
  a=row['data'];o.data.energy=a['energy'];o.data.color=a['color']
  if a['shape']:o.data.shape=a['shape'];o.data.size=a['size']
  if a['angle'] is not None:o.data.angle=a['angle']
  replay_anim(o.data,a['animation'])
 replay_anim(o,row['animation'])
assert len([o for o in S.objects if o.name not in known])==5751
S['WH_source_misc_existing_tracks']=json.dumps(N['current_existing_Misc_track_map']);S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=4;S.render.resolution_x=270;S.render.resolution_y=480;S.render.resolution_percentage=100;S.render.threads_mode='FIXED';S.render.threads=2
# Verify actual native rig structure/mesh fingerprints independently against cloud expected original-source proof.
old=json.load(open(R/'public-original-rig-fingerprints.json'));now=json.load(open(R/'handoff/cast/native/actual-recovered-native-cast-rig-misc.json'))
assert old['dad_original_native_rest_and_body']==now['dad_original_native_rest_and_body']
assert old['other_actual_native_body_fingerprints']==now['other_actual_native_body_fingerprints']
assert old['actual_original_packed_Misc']==now['actual_original_packed_Misc']
# Original donor FacePanel UI location driver may be restricted on extraction; it is never an active
# expression controller in this reconstructed film. Canonical face.open_panel(use_scripts=False) extracts
# original sequence/UV data, then actual original Misc images are manually stepped on native head nodes.
assert 'FacePanel' not in S.objects
actual_misc_pixels={}
expected_misc=json.load(open(R/'public-Misc-decoded-pixel-hashes.json'))['actual_required_original_Misc'];assert set(expected_misc)==set(old['actual_original_packed_Misc'])
for name0,packed_size in old['actual_original_packed_Misc'].items():
 im=b.data.images[name0];assert im.packed_file and im.packed_file.size==packed_size==expected_misc[name0]['actual_approved_original_packed_size']
 # Original cloud build_native_scene1.py persistence restoration: Blender append removes fake-user flags.
 before_fake=bool(im.use_fake_user);im.use_fake_user=True
 values=np.empty(384*384*4,dtype='<f4');im.pixels.foreach_get(values);assert np.isfinite(values).all() and im.use_fake_user and tuple(im.size)==tuple(expected_misc[name0]['dimensions'])==(384,384)
 digest=hashlib.sha256(values.tobytes()).hexdigest();assert digest==expected_misc[name0]['actual_approved_original_decoded_float32_RGBA_sha256'],(name0,digest,'exact approved original Misc decoded pixels differ')
 rgba=values.reshape((-1,4));spatial=float(np.max(np.std(rgba[:,:3],axis=0)));assert spatial>.01,(name0,spatial)
 actual_misc_pixels[name0]={'actual_decoded_float32_RGBA_sha256':digest,'actual_matches_approved_original_decoded_pixels':True,'actual_fake_user_after_library_append_before_restore':before_fake,'actual_original_fake_user_restored':bool(im.use_fake_user),'actual_nonblank_spatial_rgb_std_max':spatial,'actual_source_native_packed_size':im.packed_file.size}
for role,a0,b0 in [('Jax',47,32),('Mom',59,115)]:
 assert actual_misc_pixels[f'{role} Misc {a0}']['actual_decoded_float32_RGBA_sha256']!=actual_misc_pixels[f'{role} Misc {b0}']['actual_decoded_float32_RGBA_sha256']

assert len(b.data.objects['DAD | R6'].data.bones)==9
for role,parts in old['other_actual_native_body_fingerprints'].items():
 for a in parts:
  j=b.data.objects[role+' '+a['joint']];m=b.data.objects[role+' | '+a['joint']];assert j.parent==b.data.objects[role] and m.parent==j
def arr(m):return np.array([[float(x) for x in row] for row in m])
def check_matrix(actual,w,key,report):
 err=float(np.max(np.abs(actual-np.asarray(w))));report[key]=err;assert err<.005,(key,err)
reports=[]
for q in N['actual_native_numeric_anchor_witnesses']:
 n=q['ordinal'];S.frame_set(n+1);b.context.view_layer.update();report={}
 for name,m in q['world_matrices'].items():check_matrix(arr(b.data.objects[name].matrix_world),m,name,report)
 for name,m in q['native_Dad_bone_pose_matrices'].items():check_matrix(arr(b.data.objects['DAD | R6'].pose.bones[name].matrix),m,'Dad '+name,report)
 for name,m in q['native_R6_joint_world_matrices'].items():check_matrix(arr(b.data.objects[name].matrix_world),m,name,report)
 assert abs(S.camera.data.lens-q['lens'])<.001;reports.append({'ordinal':n,'actual_world_anchor_max_abs_error':max(report.values()),'actual_native_matrices_verified':len(report)})
S.frame_set(1);b.context.view_layer.update();assert baseline_fingerprint()==BASE_FP
# This native checkpoint is transient only; it must never be uploaded or exposed as an artifact.
b.context.preferences.filepaths.save_version=0;native=R/'runner-transient-WHOLEHOUSE.blend';b.ops.wm.save_as_mainfile(filepath=str(native),compress=True)
h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()

# Actual hosted clean reopen of the same freshly saved transient binary, as proven by local offline compatibility.
base_names=[x.name for x in BASE];saved_native_digest=h(native)
b.ops.wm.open_mainfile(filepath=str(native),use_scripts=False);S=b.context.scene;BASE=[b.data.objects[n] for n in base_names]
S.frame_set(1);b.context.view_layer.update();assert baseline_fingerprint()==BASE_FP and 'FacePanel' not in S.objects and h(native)==saved_native_digest
actual_clean_reopened_Misc={}
for name0,expected in actual_misc_pixels.items():
 im=b.data.images[name0];assert im.packed_file and im.use_fake_user and im.packed_file.size==expected['actual_source_native_packed_size']
 values=np.empty(384*384*4,dtype='<f4');im.pixels.foreach_get(values);digest=hashlib.sha256(values.tobytes()).hexdigest()
 assert tuple(im.size)==(384,384) and digest==expected['actual_decoded_float32_RGBA_sha256'] and digest==expected_misc[name0]['actual_approved_original_decoded_float32_RGBA_sha256']
 actual_clean_reopened_Misc[name0]={'actual_decoded_float32_RGBA_sha256':digest,'fake_user':bool(im.use_fake_user),'packed_size':im.packed_file.size}
actual_clean_reopened_world_anchors=[]
for q in N['actual_native_numeric_anchor_witnesses']:
 n=q['ordinal'];S.frame_set(n+1);b.context.view_layer.update();report={}
 for name,m in q['world_matrices'].items():check_matrix(arr(b.data.objects[name].matrix_world),m,name,report)
 for name,m in q['native_Dad_bone_pose_matrices'].items():check_matrix(arr(b.data.objects['DAD | R6'].pose.bones[name].matrix),m,'Dad '+name,report)
 for name,m in q['native_R6_joint_world_matrices'].items():check_matrix(arr(b.data.objects[name].matrix_world),m,name,report)
 assert abs(S.camera.data.lens-q['lens'])<.001
 actual_clean_reopened_world_anchors.append({'ordinal':n,'actual_world_anchor_max_abs_error':max(report.values()),'actual_native_matrices_verified':len(report)})
for role in N['current_existing_Misc_track_map']:
 head=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'];nodes=[q for m in head.data.materials if m and m.use_nodes for q in m.node_tree.nodes if q.type=='TEX_IMAGE' and q.image and q.image.name.startswith(role+' Misc ')];assert len(nodes)==1 and nodes[0].image.packed_file and nodes[0].image.use_fake_user
assert h(native)==saved_native_digest and len(actual_clean_reopened_Misc)==7 and len(actual_clean_reopened_world_anchors)==len(reports)
print('ACTUAL HOSTED CLEAN NATIVE REOPEN VERIFIED',saved_native_digest,'original T1',BASE_FP,'Misc',len(actual_clean_reopened_Misc),'world anchors',len(actual_clean_reopened_world_anchors),flush=True)
sys.path.insert(0,str(O));from capture_actual_native_render_pose import make_reader
read_pose=make_reader(S,O,'HOSTED')
ordinals=L.get('scope_ordinals',[int(L['scope_ordinal'])]);tracks=N['current_existing_Misc_track_map'];out=Path(L['runner_output_dir']);actual_outputs=[]
for ordinal in ordinals:
 S.frame_set(ordinal+1);switch={}
 for role,t in tracks.items():
  v=t[str(max(int(k) for k in t if int(k)<=ordinal))];head=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'];ns=[q for m in head.data.materials if m and m.use_nodes for q in m.node_tree.nodes if q.type=='TEX_IMAGE' and q.image and q.image.name.startswith(role+' Misc ')];assert len(ns)==1;im=b.data.images[role+' Misc '+str(v)];assert im.packed_file and im.use_fake_user;ns[0].image=im;assert ns[0].image.name==role+' Misc '+str(v);switch[role]=v
 b.context.view_layer.update();actual=out/f'Agent4-WHOLEHOUSE-GITHUB-f{ordinal:04d}.png';S.render.filepath=str(actual);b.ops.render.render(write_still=True);assert actual.exists();actual_outputs.append({'ordinal':ordinal,'source_pts':ordinal*256,'actual_output_file':actual.name,'actual_output_sha256':h(actual),'actual_existing_Misc_values':switch,'actual_native_motion_readback':read_pose(ordinal)})
first=actual_outputs[0]
proof={'actual_github':L['actual_github'],'technical_probe_only':True,'formal_scene_pass':False,'actual_generated_ordinal':first['ordinal'],'source_pts':first['source_pts'],'output_size':[270,480],'review_quality_spp':4,'actual_original_T1_fingerprint':BASE_FP,'actual_original_T1_object_count':len(BASE),'actual_original_source_rig_Misc_fingerprints_match':True,'actual_facepanel_ui_driver_not_linked_to_film':True,'actual_existing_Misc_pixel_readback':actual_misc_pixels,'actual_native_semantic_anchor_checks':reports,'actual_clean_native_reopen_before_render':True,'actual_clean_reopened_native_sha256':saved_native_digest,'actual_clean_reopened_Misc':actual_clean_reopened_Misc,'actual_clean_reopened_world_anchor_checks':actual_clean_reopened_world_anchors,'actual_new_transient_native_sha256':h(native),'historical_cloud_native_sha256':N['actual_source_native_checkpoint_sha256'],'same_native_binary_claim':False,'actual_output_file':first['actual_output_file'],'actual_output_sha256':first['actual_output_sha256'],'actual_github_rendered_anchors':actual_outputs,'actual_global_shadows':bool(S.eevee.use_shadows),'no_source_pixels_or_native_artifact':True}
(out/'actual-github-WHOLEHOUSE-probe.json').write_text(json.dumps(proof,indent=2));print('ACTUAL HOSTED WHOLEHOUSE technical native replay',proof,flush=True)

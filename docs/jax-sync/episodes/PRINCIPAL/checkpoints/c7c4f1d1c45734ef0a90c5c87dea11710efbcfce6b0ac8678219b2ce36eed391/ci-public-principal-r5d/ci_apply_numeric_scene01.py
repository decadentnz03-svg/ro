"""Fresh public-donor CI reconstruction only. Apply actual R5d narrow corrected numeric existing native transforms.
No source media/production ledger or fabricated approval. No native/texture binaries exported.
"""
from pathlib import Path
import os,hashlib,json,bpy as b
P=Path(__file__).resolve().parents[1];ci=json.loads((P/'ci-public-job.json').read_text());assert os.environ.get('PRINCIPAL_PUBLIC_RECONSTRUCTION')=='1' and ci['purpose']=='PUBLIC_CI_RECONSTRUCTION_NOT_APPROVAL' and not ci['production_approval']
assert Path(b.data.filepath).name=='scene01-native-R3.blend'
D=json.loads((P/'ci-data/SCENE01-R5d-numeric-native-recipe.json').read_text());S=b.context.scene;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert D['source_reference_sha256']==ci['source_reference_sha256'] and D['scene_id']=='SCENE01' and D['source_fps']==60 and [r['ordinal'] for r in D['frames']]==list(range(130))
assert D['cloud_native_reference_sha256']=='025f9316a5334715908e51168ca15afa4014f7782fc928d8e48e9b039912af8c'
# All original native local R6 body transforms remain exactly in original parent structure; body
# mesh data not changed by this recipe. All source input native meshes/face loaded on temporary runner.
native=json.loads((P/'repo/assets/cast/jax/avatar.json').read_text())['parts']
for actor in ('Jax','Mom'):
 root=b.data.objects[actor]
 for part,n in native.items():
  j=b.data.objects[actor+' '+part];o=b.data.objects[actor+' | '+part];assert o.parent==j and j.parent==root
  pv=[n['pivot'][0],n['pivot'][2],n['pivot'][1]];assert max(abs(a-b) for a,b in zip(j.location,pv))<1e-6
  assert len(o.data.vertices)==len(n['verts']) and all(max(abs(float(a)-float(v)) for a,v in zip(jv.co,[kv[0],kv[2],kv[1]]))<1e-6 for jv,kv in zip(o.data.vertices,n['verts']))
  assert [list(p.vertices) for p in o.data.polygons]==[list(reversed(f)) for f in n['faces']]
def settr(o,x):
 o.location=x['location'];o.rotation_mode=x['rotation_mode'];o.scale=x['scale']
 if x['rotation_mode']=='QUATERNION':o.rotation_quaternion=x['rotation']
 elif x['rotation_mode']=='XYZ':o.rotation_euler=x['rotation']
 else:raise ValueError('unsupported public numeric rotation mode')
def keytr(o,x,f):
 settr(o,x);o.keyframe_insert('location',frame=f);o.keyframe_insert('scale',frame=f);o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f)
for name,x in D['authored_environment_transform_overrides'].items():assert name in b.data.objects;settr(b.data.objects[name],x)
for name,x in D['physical_light_overrides'].items():
 o=b.data.objects[name];settr(o,x);o.data.energy=x['energy'];o.data.color=x['color'];o.data.shape=x['shape'];o.data.size=x['size'];o.data.size_y=x['size_y'];o.data.use_shadow=x['shadow']
objects={n:b.data.objects[n] for n in D['frames'][0]['transforms']}
for o in objects.values():o.animation_data_clear()
ca={n:b.data.objects[n] for n in ('Scene01 P01 native camera','Scene01 P02 native camera')}
for o in ca.values():o.data.animation_data_clear()
tail=b.data.objects['P-GUM separate tapered strand'];tail.animation_data_clear();tail.data.animation_data_clear();hair=b.data.objects['Jax original hair and blob tracked attachment'];att=hair.constraints['Native Face attachment until actual source hair lift']
for row in D['frames']:
 f=row['ordinal'];S.frame_set(f)
 for n,pose in row['transforms'].items():keytr(objects[n],pose,f)
 for n,lens in row['camera_lens'].items():ca[n].data.lens=lens;ca[n].data.keyframe_insert('lens',frame=f)
 att.influence=row['native_hair_parent_constraint_influence'];att.keyframe_insert('influence',frame=f)
 tail.hide_render=not row['tail_visible'];tail.hide_viewport=not row['tail_visible'];tail.keyframe_insert('hide_render',frame=f);tail.keyframe_insert('hide_viewport',frame=f)
 if row['authored_tail_points'] is not None:
  for i,(p,co) in enumerate(zip(tail.data.splines[0].points,row['authored_tail_points'])):p.co=co;p.radius=row['authored_tail_radius'][i];p.keyframe_insert('co',frame=f)
 S.camera=ca[row['active_camera']]
for o in list(objects.values())+[x.data for x in ca.values()]+[tail,tail.data]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for key in fc.keyframe_points:key.interpolation='CONSTANT' if ('influence' in fc.data_path or 'hide_' in fc.data_path) else 'LINEAR'
# Validate source native expressions/visibility and original rig pivots throughout actual rebuilt timeline.
for row in D['frames']:
 f=row['ordinal'];S.frame_set(f);b.context.view_layer.update()
 assert int(b.data.objects['Jax | Head']['Misc ID'])==row['JAX_native_Misc_id'] and int(b.data.objects['Mom | Head']['Misc ID'])==row['MOM_native_Misc_id']
 assert bool(not tail.hide_render)==row['tail_visible'] and abs(att.influence-row['native_hair_parent_constraint_influence'])<1e-5
 for actor in ('Jax','Mom'):
  for part,n in native.items():assert max(abs(a-v) for a,v in zip(b.data.objects[actor+' '+part].location,[n['pivot'][0],n['pivot'][2],n['pivot'][1]]))<1e-6
 # Exact numeric existing native source transforms, per frame, same public reconstruction recipe.
 for nm,v in row['transforms'].items():
  o=objects[nm];assert max(abs(a-b) for a,b in zip(o.location,v['location']))<1e-4 and max(abs(a-b) for a,b in zip(o.scale,v['scale']))<1e-4
  now=o.rotation_quaternion if v['rotation_mode']=='QUATERNION' else o.rotation_euler
  if v['rotation_mode']=='QUATERNION':assert min(max(abs(a-b) for a,b in zip(now,v['rotation'])),max(abs(a+b) for a,b in zip(now,v['rotation'])))<1e-4
  else:assert max(abs(a-b) for a,b in zip(now,v['rotation']))<1e-4
r=D['render'];S.render.engine='BLENDER_EEVEE_NEXT';S.render.resolution_x=r['width'];S.render.resolution_y=r['height'];S.render.resolution_percentage=r['percentage'];S.eevee.taa_render_samples=r['samples'];S.eevee.use_shadows=r['shadows'];S.view_settings.view_transform=r['view_transform'];S.view_settings.exposure=r['exposure'];S.view_settings.gamma=r['gamma'];S.render.fps=60;S.render.fps_base=1.;S.frame_start=0;S.frame_end=129;S.render.image_settings.file_format='PNG';S.frame_set(0);S.camera=ca['Scene01 P01 native camera']
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
assert b.data.objects['P-CLIPPER'].parent==b.data.objects['Mom Left Arm'];assert all(b.data.objects[n].active_material.node_tree.nodes['Native Misc'].image.packed_file for n in ('Jax | Head','Mom | Head'))
b.context.preferences.filepaths.save_version=0;out=P/'production/SCENE01/scene01-ci-public-reconstructed.blend';assert not out.exists();b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
(P/'ci-rebuild-actual.json').write_text(json.dumps({'status':'FRESH_PUBLIC_NUMERIC_RECONSTRUCTION_NOT_PRODUCTION_APPROVAL','actual_reconstructed_native_sha256':sha(out),'current_cloud_native_reference_sha256':D['cloud_native_reference_sha256'],'current_cloud_source_reference_sha256':D['source_reference_sha256'],'current_numeric_recipe_sha256':sha(P/'ci-data/SCENE01-R5d-numeric-native-recipe.json'),'actual_pose_checks_all130':True,'actual_native_original_body_pivots_geometry':True,'actual_Misc_native_all130':True,'actual_source_media_available':False,'not_same_cloud_frame_track':True,'not_source_QA_pass':True},indent=2)+'\n');print('CI FRESH RECONSTRUCTED NATIVE',sha(out),flush=True)

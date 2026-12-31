'''Public-only reconstruction adapter draft for a future independently authorized uniform V2 render.
Requires a fresh public-donor R5d rebuilt native and a verified numeric-only V2 track. No source MP4/PNG, private native, original raw rig redistribution, credentials or approval claims.
The new V2 creative cadence is 214@60; source-event mapping is not V1 pixel parity. Source/cold QA happens privately after actual render.
'''
from pathlib import Path
import sys,json,hashlib,os,bpy as b,numpy as np
from mathutils import Vector as V,Matrix as M
P=Path(__file__).resolve().parents[1];A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];assert len(A)==1;jobpath=P/A[0];job=json.loads(jobpath.read_text());assert os.environ.get('PRINCIPAL_PUBLIC_V2_RECONSTRUCTION')=='1' and job['purpose']=='PUBLIC_CREATIVE_V2_NUMERIC_RECONSTRUCTION_NOT_APPROVAL' and job['source_media_available'] is False and not job['actual_scene_approval'];sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
num=P/job['numeric_relative_path'];assert sha(num)==job['exact_numeric_sha256'];data=json.loads(num.read_text());assert data['version']=='V2' and data['scene_id']=='SCENE01' and data['frame_count']==214 and data['fps']==60 and [r['ordinal'] for r in data['frames']]==list(range(214));assert data['reference_local_native_sha256']==job['verified_reference_local_native_sha256'];assert sha(Path(b.data.filepath))!=data['reference_local_native_sha256'] # fresh public-donor native only, never cloud binary reuse
S=b.context.scene;C=S.collection;orig=json.loads((P/'repo/assets/cast/jax/avatar.json').read_text())['parts']
for n in ['Jax','Mom']:
 for k,part in orig.items():
  j=b.data.objects[n+' '+k];o=b.data.objects[n+' | '+k];assert j.parent==b.data.objects[n] and o.parent==j
  assert max(abs(a-b) for a,b in zip(j.location,(part['pivot'][0],part['pivot'][2],part['pivot'][1])))<1e-6
  expected=[[v[0],v[2],v[1]] for v in part['verts']];assert len(expected)==len(o.data.vertices) and max(abs(a-b) for v,p in zip(expected,o.data.vertices) for a,b in zip(v,p.co))<1e-6 and [list(p.vertices) for p in o.data.polygons]==[list(reversed(f)) for f in part['faces']]
# Reuse same proven public-native source body/skin, same original packed four native Misc, same rigid cutter and hair+compact blob. No new arbitrary body or source texture.
names=set(data['frames'][0]['native_transforms']);assert len(names)==16 and not any('camera' in n.lower() for n in names);objects={x:b.data.objects[x] for x in names}
for o in objects.values():o.animation_data_clear()
tail=b.data.objects['P-GUM separate tapered strand'];tail.animation_data_clear();tail.data.animation_data_clear();hair=b.data.objects['Jax original hair and blob tracked attachment'];att=hair.constraints['Native Face attachment until actual source hair lift'];jh=b.data.objects['Jax | Head'];mh=b.data.objects['Mom | Head'];nt=jh.active_material.node_tree;nt.animation_data_clear();jh.animation_data_clear();selector=nt.nodes['Native Misc stepped index'].outputs[0]
for o in S.objects:
 if o.type=='FONT' or ' source caption screen anchor' in o.name or ' cap ' in o.name:o.animation_data_clear();o.hide_render=True;o.hide_viewport=True
if S.sequence_editor:S.sequence_editor_clear()
S.timeline_markers.clear();cams={}
for n in sorted(set(r['active_camera'] for r in data['frames'])):
 assert n.startswith('V2_cam_');c=b.data.cameras.new(n);c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.clip_start=.04;c.clip_end=100;ob=b.data.objects.new(n,c);C.objects.link(ob);cams[n]=ob
assert len(cams)==4;active=None

def tr(o,x):
 o.location=x['location'];o.scale=x['scale'];o.rotation_mode=x['rotation_mode'];assert o.rotation_mode in ('XYZ','QUATERNION')
 if o.rotation_mode=='QUATERNION':o.rotation_quaternion=x['rotation']
 else:o.rotation_euler=x['rotation']

def key(o,f):
 for prop in ('location','scale','rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler'):o.keyframe_insert(prop,frame=f)
for row in data['frames']:
 f=row['ordinal'];assert row['output_pts_at_1_60000']==f*1000;assert set(row['native_transforms'])==names;S.frame_set(f)
 for n,d in row['native_transforms'].items():tr(objects[n],d);key(objects[n],f)
 att.influence=float(row['native_hair_constraint_influence']);att.keyframe_insert('influence',frame=f);tail.hide_render=tail.hide_viewport=not row['tail_visible'];tail.keyframe_insert('hide_render',frame=f);tail.keyframe_insert('hide_viewport',frame=f)
 if row['tail_visible']:
  assert len(row['tail_local_control_points'])==len(tail.data.splines[0].points)
  for point,co in zip(tail.data.splines[0].points,row['tail_local_control_points']):point.co=co;point.keyframe_insert('co',frame=f)
 assert row['native_JAX_Misc'] in (116,77,102) and row['native_MOM_Misc']==24;selector.default_value={116:0,77:1,102:2}[row['native_JAX_Misc']];selector.keyframe_insert('default_value',frame=f);jh['Misc ID']=row['native_JAX_Misc'];jh.keyframe_insert(data_path='["Misc ID"]',frame=f)
 c=cams[row['active_camera']];c.matrix_world=M(row['camera_world']);c.rotation_mode='QUATERNION';c.rotation_quaternion=M(row['camera_world']).to_quaternion();c.data.lens=row['camera_lens_mm'];key(c,f);c.data.keyframe_insert('lens',frame=f);S.camera=c
 if active!=c.name:S.timeline_markers.new('V2 native creative '+c.name,frame=f).camera=c;active=c.name
for o in list(objects.values())+[tail,tail.data,nt,jh]+list(cams.values())+[c.data for c in cams.values()]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT' if ('hide_' in fc.data_path or 'influence' in fc.data_path or 'Misc ID' in fc.data_path or ('Native Misc stepped index' in fc.data_path)) else 'LINEAR'
for f,row in enumerate(data['frames']):
 S.frame_set(f);S.camera=cams[row['active_camera']];b.context.view_layer.update();assert int(jh['Misc ID'])==row['native_JAX_Misc'] and int(mh['Misc ID'])==24;assert bool(not tail.hide_render)==row['tail_visible'] and abs(att.influence-row['native_hair_constraint_influence'])<1e-5
 for n,d in row['native_transforms'].items():
  ob=objects[n];assert max(abs(a-b) for a,b in zip(ob.location,d['location']))<1e-4 and max(abs(a-b) for a,b in zip(ob.scale,d['scale']))<1e-4;r=ob.rotation_quaternion if ob.rotation_mode=='QUATERNION' else ob.rotation_euler;err=min(max(abs(a-b) for a,b in zip(r,d['rotation'])),max(abs(a+b) for a,b in zip(r,d['rotation']))) if ob.rotation_mode=='QUATERNION' else max(abs(a-b) for a,b in zip(r,d['rotation']));assert err<1e-4
 assert max(abs(a-b) for a,b in zip([v for r in S.camera.matrix_world for v in r],[v for r in row['camera_world'] for v in r]))<1e-4 and abs(S.camera.data.lens-row['camera_lens_mm'])<1e-4
 assert all(o.hide_render for o in S.objects if o.type=='FONT')
for h,nodes in [(jh,('Native Misc','Native Misc 77','Native Misc 102')),(mh,('Native Misc',))]:
 for n in nodes:
  im=h.active_material.node_tree.nodes[n].image;assert im.packed_file;im.use_fake_user=True
assert b.data.objects['P-CLIPPER'].parent==b.data.objects['Mom Left Arm'];S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.taa_render_samples=20;S.eevee.use_shadows=True;S.render.resolution_x=360;S.render.resolution_y=640;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.frame_start=0;S.frame_end=213;S.render.fps=60;S.render.fps_base=1.;S.frame_set(0);S.camera=cams[data['frames'][0]['active_camera']]
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
out=P/'production/SCENE01-V2-CREATIVE/scene01-V2-public-fresh-reconstructed.blend';out.parent.mkdir(parents=True,exist_ok=True);assert not out.exists();b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);record={'status':'FRESH_HOSTED_PUBLIC_V2_NUMERIC_NATIVE_RECONSTRUCTION_NOT_SOURCE_OR_COLD_PASS','actual_fresh_native_sha256':sha(out),'source_reference_local_native_sha256':data['reference_local_native_sha256'],'actual_numeric_recipe_sha256':sha(num),'frame_count':214,'fps':60,'actual_native_original_12_R6_geometry_parent_pivot':True,'actual_original_native_Misc_all214':True,'actual_numeric_transform_camera_track_all214':True,'actual_font_objects_hidden':True,'source_media_available':False,'no_audio_and_no_words':True,'not_formal_scene_pass':True};(P/'actual_V2_public_fresh_native_reconstruction.json').write_text(json.dumps(record,indent=2)+'\n');print('ACTUAL_NEW_PUBLIC_V2_FRESH_NATIVE',record['actual_fresh_native_sha256'],flush=True)

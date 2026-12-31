"""Only actual clean-reopened native cast preflight turnarounds, no episode scene rendering."""
import bpy as b,hashlib,json,math
from pathlib import Path
from mathutils import Vector as V
R=Path(__file__).resolve().parents[2];O=Path(__file__).parent;F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();before=h(F);assert before==__import__('os').environ['NATIVE_CAST_INPUT_SHA256'];S=b.context.scene;P=json.load(open(O/'native/actual-recovered-native-cast-rig-misc.json'));roles={'Dad':b.data.objects['DAD | R6'],**{n:b.data.objects[n] for n in ['Jax','Brother','Mom','EdgeMover']}}
A=roles['Dad'];assert len(A.data.bones)==9 and b.data.objects['Dad | charcoal stringer'].parent==A
for n,root in roles.items():
 if n!='Dad':
  for part in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg'):
   j=b.data.objects[n+' '+part];m=b.data.objects[n+' | '+part];old=next(x for x in P['other_actual_native_body_fingerprints'][n] if x['joint']==part);q=hashlib.sha256(json.dumps([[round(float(v),7) for v in w.co] for w in m.data.vertices],sort_keys=True,separators=(',',':')).encode()).hexdigest();assert j.parent==root and m.parent==j and q==old['mesh_digest'],(n,part)
 for im in P['actual_Misc_binding'][n]['images']:assert b.data.images.get(im) and b.data.images[im].packed_file
for im in P['actual_original_packed_Misc']:assert b.data.images.get(im) and b.data.images[im].packed_file and b.data.images[im].use_fake_user,im
# Only neutral visual inspection floor in temporary render memory. Actual saved native cast and source rig bytes unchanged.
b.ops.mesh.primitive_plane_add(size=2,location=(0,0,-.025));floor=b.context.object;floor.name='Neutral native cast inspection stage only';floor.scale=(18,9,1);m=b.data.materials.new('Neutral cast matte gray');m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.24,.27,.31,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.87;floor.data.materials.append(m)
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=8;S.render.resolution_x=960;S.render.resolution_y=540;S.render.threads=2;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';cam=S.camera;cam.data.ortho_scale=25.7;cam.location=(.6,-37,7.8);cam.rotation_euler=(V((.6,0,3.0))-cam.location).to_track_quat('-Z','Y').to_euler()
S.view_settings.exposure=-.65
for lamp in b.data.lights:
 if lamp.name.startswith('Cast native '):lamp.color=(1,1,1);lamp.energy*=.68
init={n:o.rotation_euler.copy() for n,o in roles.items()};rows=[]
for view,angle in [('front',0),('side',90),('back',180)]:
 for n,o in roles.items():o.rotation_euler=init[n];o.rotation_euler.z+=math.radians(angle)
 b.context.view_layer.update();path=O/'render'/f'recovered-multi-cast-wardrobe-corrected-{view}-native.png';S.render.filepath=str(path);b.ops.render.render(write_still=True);assert path.exists();rows.append({'view':view,'actual_render_path':str(path.relative_to(R)),'sha256':h(path)});print('ACTUAL REOPEN RECOVERED CURRENT FIVE CAST',view,h(path),flush=True)
assert h(F)==before;(O/'native/recovered-cast-wardrobe-corrected-reopen-visual-evidence.json').write_text(json.dumps({'actual_native_checkpoint_sha256':before,'actual_native_original_gray_Dad_and_6pivot_mesh_hierarchy_verified':True,'actual_packed_original_Misc_readback_verified':True,'actual_cast_views':rows,'status':'Actual source-specific cast preflight images; independent QA5/root pending, no current scene build/render'},indent=2))

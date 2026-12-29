"""Actual licensed online GLB import; geometry swap, unclassified object, nested scene and
collection-instance tests. No production render, no user assets."""
import bpy,sys,copy,tempfile,shutil,os,zipfile,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'06_qa'/'cinematic'))
from gate import Report
from prop_policy import *
from prop_capture import PropAudit,file_hash
PIN='01a60862de55cd4b9f3acfab0b0def86451800f9c42467fcd61052c16cb9838c'
PAGE='https://github.com/KhronosGroup/glTF-Sample-Assets/tree/4995a638c96dbc94376d3d6164e70fee3ac7f7a2/Models/ToyCar'
DOWNLOAD='https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/4995a638c96dbc94376d3d6164e70fee3ac7f7a2/Models/ToyCar/glTF-Binary/ToyCar.glb'
def expect_fail(fn,code):
 try:fn()
 except RuntimeError as e:
  assert code in str(e),(code,str(e))
  print('EXPECTED_FAIL',code,flush=True);return
 raise AssertionError('Expected failure '+code)
def entry(name,source_name):
 return {'object':name,'class':'small_prop','semantic':'toy','purpose':'toy car visible in story','physical_item':'toy-car-01','source_id':'actual-cc0-toycar','source_object':source_name}
def src(name,hash_):
 return dict(id='actual-cc0-toycar',title='Toy Car (Khronos)',author='Guido Odendahl; Eric Chadwick',license='CC0-1.0',license_url='https://creativecommons.org/publicdomain/zero/1.0/',source_url=PAGE,download_url=DOWNLOAD,download_file=name,model_file=name,download_sha256=hash_,model_sha256=hash_)
def m_for(s,rows):
 return {'frames':2,'places':[],'entities':[],'world_look':{'night_ranges':[],'lighting':[]},'prop_provenance':{'version':PROP_VERSION,'sources':[s],'objects':rows}}
with tempfile.TemporaryDirectory(prefix='prop-regression-') as td:
 td=Path(td);asset=td/'ToyCar.glb';shutil.copyfile(os.environ['PROP_TEST_MODEL'],asset);assert file_hash(asset)==PIN
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
 bpy.ops.import_scene.gltf(filepath=str(asset))
 mesh=[o for o in scene.objects if o.type=='MESH'];assert len(mesh)>=3
 rows=[entry(o.name,o.name) for o in mesh];m=m_for(src(asset.name,PIN),rows)
 # Nested physical item, real source model parts, reposition/recolor independently.
 parent=bpy.data.objects.new('Toy-car hierarchy',None);scene.collection.objects.link(parent)
 for i,o in enumerate(mesh):
  o.parent=parent;o.location.x+=.1*i
  if len(o.data.materials):
   mat=o.data.materials[0].copy();o.data.materials[0]=mat;mat.diffuse_color=(.24,.6,.9,1)
 audit=PropAudit(m,td);audit.scan(scene,1);proof=audit.finish('animatic',[1]);assert len(proof['objects'])==len(mesh)
 print('ACTUAL_CC0_IMPORTED_PROP_PASS',list(proof['objects']),flush=True)
 # No imported label on direct handmade cube can fool fingerprint.
 victim=mesh[0];orig_data=victim.data
 bpy.ops.mesh.primitive_cube_add();cube=bpy.context.object;cube.name='Handmade sofa'
 expect_fail(lambda:PropAudit(m,td,catalog=audit.catalog).scan(scene,1),'PROP_UNCLASSIFIED')
 cube.show_instancer_for_render=False # ordinary mesh is not a verified hidden instancer
 expect_fail(lambda:PropAudit(m,td,catalog=audit.catalog).scan(scene,1),'PROP_UNCLASSIFIED')
 cube.show_instancer_for_render=True
 cube.hide_render=True
 victim.data=cube.data
 expect_fail(lambda:PropAudit(m,td,catalog=audit.catalog).scan(scene,1),'PROP_MESH_MISMATCH')
 victim.data=orig_data
 # Reclassified sofa as "structure" blocked before model import.
 bad=copy.deepcopy(m);bad['prop_provenance']['objects'].append({'object':'Handmade sofa','class':'structure','semantic':'wall_shell','physical_item':'sofa seat','purpose':'seat in room'})
 assert 'HANDMADE_PHYSICAL_PROP' in {e['code'] for e in check_prop_plan(bad,Report()).errors}
 # Unclassified object appears only in a collection instance (not scene.objects).
 coll=bpy.data.collections.new('nested unknown');bpy.context.scene.collection.objects.unlink(cube);coll.objects.link(cube);cube.hide_render=False
 inst=bpy.data.objects.new('nest instancer',None);scene.collection.objects.link(inst);inst.instance_type='COLLECTION';inst.instance_collection=coll
 bpy.context.view_layer.update()
 expect_fail(lambda:PropAudit(m,td,catalog=audit.catalog).scan(scene,1),'PROP_UNCLASSIFIED')
 inst.hide_render=True;cube.hide_render=True
 # Model file contained in a real download ZIP: exact member check; alteration fails.
 z=td/'ToyCar.zip'
 with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_STORED) as zz:zz.write(asset,'model/ToyCar.glb')
 zip_src=src(asset.name,PIN);zip_src.update(download_file=z.name,download_sha256=file_hash(z),archive_member='model/ToyCar.glb')
 za=PropAudit(m_for(zip_src,rows),td);za.scan(scene,1);za.finish('animatic',[1])
 bad_zip=copy.deepcopy(zip_src);bad_zip['archive_member']='not-real.glb'
 expect_fail(lambda:PropAudit(m_for(bad_zip,rows),td),'PROP_ARCHIVE_MEMBER')
 # Test-only .blend author-scene wrapper containing genuine source CC0 mesh parts, nested
 # under hierarchy. This is NOT a claim that the locally serialized wrapper was downloaded.
 blend=td/'NestedTest.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend));nested=src(blend.name,file_hash(blend))
 na=PropAudit(m_for(nested,rows),td);na.scan(scene,1);na.finish('animatic',[1])
 print('NESTED_PREBUILT_BLEND_IMPORT_PASS test wrapper of real CC0 source',flush=True)
 bad_hash=copy.deepcopy(m);bad_hash['prop_provenance']['sources'][0]['download_sha256']='0'*64;bad_hash['prop_provenance']['sources'][0]['model_sha256']='0'*64
 expect_fail(lambda:PropAudit(bad_hash,td),'PROP_SOURCE_HASH')
 # Actual authorized toy, architectural shell, faceted canopy and lighting checks.
 from prop_geometry import tree_shape
 from prop_capture import actual_lighting,render_collections
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
 bpy.ops.mesh.primitive_cube_add(size=1);toy=bpy.context.object;toy.name='Original toy rocket'
 bpy.ops.mesh.primitive_cube_add(size=1,location=(2,0,1));win=bpy.context.object;win.name='House glazing'
 mat=bpy.data.materials.new('Actual warm glass');mat.use_nodes=True;b=mat.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(1,.65,.2,1);b.inputs['Emission Strength'].default_value=3;win.data.materials.append(mat)
 rows2=[{'object':toy.name,'class':'authored_toy','semantic':'toy','physical_item':'toy rocket','purpose':'small toy for story','toy_reason':'deliberate original toy approved by owner'},{'object':win.name,'class':'structure','semantic':'glazing_surface','physical_item':'house glazing','purpose':'fixed architectural window surface'}]
 m2={'frames':2,'places':[],'entities':[],'prop_provenance':{'version':PROP_VERSION,'sources':[],'objects':rows2},'world_look':{'night_ranges':[[1,2]],'lighting':[{'object':win.name,'kind':'window_glow','active_ranges':[[1,2]],'why':'warm window during night'}]}}
 scene.frame_set(1);wa=PropAudit(m2,td);wa.scan(scene,1);wa.finish('animatic',[1]);b.inputs['Emission Strength'].default_value=0
 expect_fail(lambda:PropAudit(m2,td).scan(scene,1),'LIGHT_NOT_REAL')
 # Direct geometry and real Blender fixture light checks, no source provenance claim for these test primitives.
 bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=1,depth=3,location=(7,0,1.5));tree=bpy.context.object
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(10,0,1.5));ball=bpy.context.object
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 assert tree_shape(tree,deps)['sphere_components']==0 and tree_shape(tree,deps)['flat_fraction']>=.65
 assert tree_shape(ball,deps)['sphere_components']>=1,tree_shape(ball,deps)
 data=bpy.data.lights.new('Actual warm fixture light','POINT');o=bpy.data.objects.new(data.name,data);scene.collection.objects.link(o);o.location=win.location;data.energy=50;data.color=(1,.65,.25)
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 q={'kind':'fixture_light','light_object':o.name};assert actual_lighting(win,q,scene,deps,render_collections(scene))['warm']
 data.energy=0;assert actual_lighting(win,q,scene,deps,render_collections(scene)) is None
 print('AUTHORIZED_TOY_SHELL_FACETED_TREE_REAL_WARM_LIGHT_PASS',flush=True)
 print('BLENDER_PHYSICAL_PROP_REGRESSION_PASS actual licensed model, nested source, ZIP member, geometry substitution, unclassified mesh/instance, authored sofa, wrong hash',flush=True)

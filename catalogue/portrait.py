"""Catalogue only: use existing Teacher native donor and exact upstream clothing loop.
No source scene/actor edit is saved. No source frame, audio, native archive or hair asset is returned.
"""
import bpy as b, os, sys, json, hashlib, ast, runpy, pathlib, math, struct
import numpy as np
from mathutils import Vector as V
P=pathlib.Path(os.environ['CATALOGUE_CAMERA_DIR']).resolve(); WORK=pathlib.Path(os.environ['CATALOGUE_WORK']).resolve(); OUT=pathlib.Path(os.environ['CATALOGUE_OUTPUT']).resolve()
probe=os.environ.get('CATALOGUE_PROBE_ONLY')=='1'
if not probe:
 assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted'
 assert os.environ.get('GITHUB_REPOSITORY')=='decadentnz03-svg/ro' and os.environ.get('GITHUB_REF_NAME')=='jax-family/catalogue-teacher-v2-20270101'
OUT.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
AUDIT=json.loads((WORK/'teacher/replay/teacher/cast_c1/Teacher_Cast_C6_look_audit.json').read_text())['asset_set']
NATIVE=WORK/'native/cast/Teacher_C6_EDITABLE.blend'; assert sha(NATIVE)=='bddd6cf7a2a739fd7d14a2920cca8d73e284af033abcaa3d68deda1f8a25531d'
ORDER='Lead Orange Brunette LeftStudent Sport BlondDark BlondWhite Nerd CatBlack AuburnPlaid SkyBlue Redhead Davis Principal'.split();assert set(ORDER)==set(AUDIT)
roles=[(r,AUDIT[r]['id']) for r in ORDER]
face_misc=next(p.parent for p in (WORK/'panel').rglob('texture.0032.png') if p.parent.name=='Misc')
relink=WORK/'teacher/scripts/relink_project_misc.py'
# Material recipe exact source file. Compile only the clothing loop (not scene/prop setup).
source=ast.parse((P/'family.py').read_text());setup=next(x for x in source.body if isinstance(x,ast.FunctionDef) and x.name=='setup')
loops=[x for x in setup.body if isinstance(x,ast.For) and ast.unparse(x.target)=='(i, role)' and ast.unparse(x.iter)=='enumerate(order)'];assert len(loops)==1
wardrobe=compile(ast.Module(body=loops,type_ignores=[]),str(P/'family.py'),'exec')
sys.path.insert(0,str(P));import vi_scene

def reopen():
 b.ops.wm.open_mainfile(filepath=str(NATIVE),use_scripts=False)
 S=b.context.scene;proof=runpy.run_path(str(relink))['restore'](face_misc);b.context.view_layer.update()
 roots={o.name:o for o in S.objects if o.get('cast_id')}
 assert set(roots)==set(ORDER) and {x.get('cast_id') for x in roots.values()}=={rid for _,rid in roles}
 for r,root in roots.items():
  assert root.parent is None and root.get('cast_id')==AUDIT[r]['id']
  for part,n in AUDIT[r]['rig'].items():
   ob=S.objects[r+' | '+part];assert len(ob.data.vertices)==n['vertices'] and len(ob.data.polygons)==n['faces'] and ob in root.children_recursive
 return S,roots,proof

def geo_sig(root):
 h=hashlib.sha256()
 for ob in sorted([root,*root.children_recursive],key=lambda x:x.name):
  h.update(json.dumps([ob.name,ob.parent.name if ob.parent else None,ob.type,list(ob.matrix_basis),[list(r) for r in ob.matrix_world]],default=lambda x:list(x),sort_keys=True).encode())
  if ob.type=='MESH':
   coords=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',coords);h.update(coords.tobytes())
   for poly in ob.data.polygons:h.update(struct.pack('<I',len(poly.vertices)));h.update(np.asarray(poly.vertices,dtype='<u4').tobytes())
 return h.hexdigest()

def binding(root):
 info={}
 for part in ('Torso','Left Arm','Right Arm','Left Leg','Right Leg','Head'):
  ob=b.data.objects[root.name+' | '+part];m=ob.active_material
  im=m.node_tree.nodes.active.image if m and m.use_nodes and m.node_tree.nodes.active and m.node_tree.nodes.active.type=='TEX_IMAGE' else None
  info[part]={'material':m.name if m else '', 'image':im.name if im else None,'image_file':pathlib.Path(b.path.abspath(im.filepath)).name if im and im.filepath else None}
  if im:
   px=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(px);info[part]['actual_pixels_sha256']=hashlib.sha256(px.tobytes()).hexdigest()
 return info

def family(S,roots):
 before={r:geo_sig(roots[r]) for r in ORDER}
 base={r:binding(roots[r]) for r in ORDER}
 env={'S':S,'P':P,'order':ORDER,'np':np,'b':b,'changed':[]}
 exec(wardrobe,env)
 expected={r+' | '+k for r in ORDER for k in ('Torso','Left Arm','Right Arm') if not (r=='Nerd' and k.endswith(' Arm'))}|{'Redhead | Left Leg','Redhead | Right Leg'}
 assert {x[0] for x in env['changed']}==expected and len(env['changed'])==42,env['changed'] # exact upstream loop leaves sleeveless Nerd arms untouched
 # exact upstream render styling, no other scene operations.
 vi_scene.block_style(S,ORDER);b.context.view_layer.update()
 for r in ORDER:
  assert geo_sig(roots[r])==before[r],r
  assert binding(roots[r])['Head']==base[r]['Head'],r
  for part in ('Torso','Left Arm','Right Arm'):
   if r=='Nerd' and part.endswith(' Arm'):continue
   a=binding(roots[r])[part]['image_file'];assert a==f"{ORDER.index(r)}-{'body' if part=='Torso' else 'arm'}.png",(r,part,a)
 return env['changed'],base

def isolate(S,root,name):
 obj=list([root,*root.children_recursive]);names={o.name for o in obj};assert len(names)==len(obj)
 source_sig=geo_sig(root);source_bind=binding(root)
 scene=b.data.scenes.new('Verified catalogue '+name)
 scene.world=b.data.worlds.new('Catalogue white '+name);scene.world.color=(.10,.10,.10)
 for o in obj:
  assert not o.hide_render,(name,o.name)
  scene.collection.objects.link(o)
 b.context.window.scene=scene
 scene.frame_set(S.frame_current);b.context.view_layer.update()
 assert geo_sig(root)==source_sig and binding(root)==source_bind
 pts=[o.matrix_world@V(v) for o in obj if o.type=='MESH' for v in o.bound_box];assert pts
 mn=V(tuple(min(p[i] for p in pts) for i in range(3)));mx=V(tuple(max(p[i] for p in pts) for i in range(3)));c=(mn+mx)/2
 C=b.data.objects.new('Catalogue Camera '+name,b.data.cameras.new('Catalogue Camera '+name));scene.collection.objects.link(C);scene.camera=C;C.data.type='ORTHO';C.location=c+V((0,-25,0));C.rotation_euler=(c-C.location).to_track_quat('-Z','Y').to_euler();C.data.ortho_scale=max((mx.z-mn.z),(mx.x-mn.x)*1200/960)*1.1
 assert len(scene.timeline_markers)==0 and {o.name for o in scene.objects}==names|{C.name}
 r=scene.render;r.engine='BLENDER_WORKBENCH';r.resolution_x=960;r.resolution_y=1200;r.resolution_percentage=100;r.pixel_aspect_x=r.pixel_aspect_y=1;r.film_transparent=True;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='8';r.use_file_extension=True;r.use_stamp=False
 sh=scene.display.shading;sh.light='STUDIO';sh.color_type='TEXTURE';sh.show_specular_highlight=False;sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';scene.display.render_aa='16';scene.view_settings.view_transform='Standard'
 r.filepath=str(OUT/(name+'.png'));checks=[]
 def verify(sc,phase):
  assert sc==scene and sc.camera==C and len(sc.timeline_markers)==0 and {o.name for o in sc.objects}==names|{C.name}
  assert all(not o.hide_render for o in obj),name
  assert geo_sig(root)==source_sig and binding(root)==source_bind
  checks.append(phase)
 def pre(sc,*_):verify(sc,'render_pre')
 def post(sc,*_):verify(sc,'render_post')
 verify(scene,'before_render')
 if not probe:
  b.app.handlers.render_pre.append(pre);b.app.handlers.render_post.append(post)
  try:b.ops.render.render(write_still=True,scene=scene.name)
  finally:b.app.handlers.render_pre.remove(pre);b.app.handlers.render_post.remove(post)
  verify(scene,'after_render');assert checks==['before_render','render_pre','render_post','after_render'],checks
  assert pathlib.Path(r.filepath).stat().st_size>1000
 b.context.window.scene=S;b.context.view_layer.update();assert geo_sig(root)==source_sig and binding(root)==source_bind
 rec={'name':name,'source_role':root.name,'cast_id':root.get('cast_id'),'owner_objects':len(obj),'mesh_count':len([o for o in obj if o.type=='MESH']),'pose_geometry_sha256':source_sig,'materials':source_bind,'checks':checks,'source_unchanged':True,'dimensions':[960,1200]}
 if not probe:rec['image_sha256']=sha(r.filepath)
 b.data.scenes.remove(scene);b.data.objects.remove(C,do_unlink=True)
 return rec

S,roots,faces=reopen();changed,base=family(S,roots);rows=[]
for r in ORDER:
 print('CATALOGUE FAMILY',r,flush=True);rows.append(isolate(S,roots[r],r+'__Family39'))
# Earlier Teacher V2 Davis burgundy: exact costume.setup from the previous source commit, verified byte-identical
S,roots,faces2=reopen();before=geo_sig(roots['Davis']);head=binding(roots['Davis'])['Head']
import costume
costume.setup(S);assert geo_sig(roots['Davis'])==before;assert binding(roots['Davis'])['Head']==head
assert binding(roots['Davis'])['Torso']['image'].startswith('JAX textile Davis torso')
rows.append(isolate(S,roots['Davis'],'Davis__TeacherV2_Burgundy'))
assert len(rows)==15
(OUT/('probe-only.json' if probe else 'portrait-receipt.json')).write_text(json.dumps({'mode':'NONRENDER_DATA_PROBE' if probe else 'ACTUAL_GITHUB_RENDER','native_sha256':sha(NATIVE),'family_source_sha256':sha(P/'family.py'),'fabric_source_sha256':sha(P/'fabric.py'),'block_style_source_sha256':sha(P/'vi_scene.py'),'teacher_v2_costume_sha256':sha(P/'costume.py'),'misc':['canonical locked source members',faces,faces2],'family_changed_slots':changed,'records':rows},indent=2))
print('CATALOGUE COMPLETE',len(rows), 'PROBE ONLY' if probe else 'ACTUAL 15 PNGS',flush=True)

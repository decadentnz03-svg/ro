"""FIRSTWORD recovery native cast preflight. No scene production."""
from pathlib import Path
import json,sys,hashlib,math
import bpy as b
import numpy as np
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];repo=R/'repo'
P=R/'preflight';P.mkdir(exist_ok=True)
sys.path[:0]=[str(repo/'scripts'),str(repo/'lab/v2')]
import stage as st,face
C=json.load(open(R/'recovery_scripts/cast_config.json'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def mesh_fp(o):
 return digest({'verts':[[round(float(x),7) for x in v.co] for v in o.data.vertices],
 'faces':[list(p.vertices) for p in o.data.polygons]})
def matrix(m):return [[round(float(x),7) for x in row] for row in m]
def ancestor(o,root):
 while o:
  if o==root:return True
  o=o.parent
 return False
def rig_snapshot(root,role):
 objs=[o for o in b.context.scene.objects if ancestor(o,root)]
 m={o.name:mesh_fp(o) for o in objs if o.type=='MESH' and (role=='Dad' and not o.animation_data or role!='Dad' and o.name in [role+' | '+n for n in ['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']])}
 bones=[];joints=[]
 if root.type=='ARMATURE':
  for x in root.data.bones:bones.append({'name':x.name,'parent':x.parent.name if x.parent else None,'rest':matrix(x.matrix_local)})
 else:
  for o in root.children:
   if o.type=='EMPTY':joints.append({'name':o.name,'location':list(o.location),'parent':o.parent.name})
 return {'root':root.name,'root_scale':list(root.scale),'mesh_fp':m,'bones':bones,'joints':joints}
panel=face.open_panel(repo/'out/face')
b.ops.wm.open_mainfile(filepath=str(repo/'lab/Dad-Tank-V2.blend'),use_scripts=False)
S=st.S=b.context.scene;A=st.A=b.data.objects['DAD | R6'];st.C=S.collection;st.cache={};st.mc={};st.B=st.color('100b14');st.W=st.color('ffffff')
b.context.preferences.filepaths.save_version=0
original_dad_materials={x.name:[m.name for m in x.data.materials] for x in S.objects if ancestor(x,A) and x.type=='MESH' and x.data.materials}
original_dad_scale=list(A.scale)
A.animation_data_clear()
for p in A.pose.bones:p.matrix_basis.identity()
A.location=(0,0,0);A.rotation_euler=(0,0,0);A.scale=(C['Dad']['scale'],)*3
for o in list(S.objects):
 if not ancestor(o,A):
  o.hide_render=True
  o.hide_set(True)
# Native roots and native joint pivots.
roots={'Dad':A};before={'Dad':rig_snapshot(A,'Dad')}
def make_clothing(o,role,part):
 p=P/'wardrobe'/(role+'-'+part.replace(' ','_')+'.png')
 im=b.data.images.load(str(p));im.pack()
 m=b.data.materials.new('FW '+role+' '+part+' wardrobe');m.use_nodes=True
 nt=m.node_tree;bs=nt.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.66
 uvn=nt.nodes.new('ShaderNodeUVMap');uvn.uv_map='FW_RECOVERY_CLOTHES_UV'
 tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;tx.interpolation='Linear';tx.extension='EXTEND'
 nt.links.new(uvn.outputs['UV'],tx.inputs['Vector']);nt.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
 # Native geometry and original UV preserved; append only separate clothes atlas UV.
 uv=o.data.uv_layers.new(name='FW_RECOVERY_CLOTHES_UV')
 mins=[min(v.co[i] for v in o.data.vertices) for i in range(3)]
 maxs=[max(v.co[i] for v in o.data.vertices) for i in range(3)]
 def norm(v,i):return (v[i]-mins[i])/max(1e-8,maxs[i]-mins[i])
 for p in o.data.polygons:
  n=p.normal;axis=max(range(3),key=lambda i:abs(n[i]))
  side=0 if axis==1 and n[1]<0 else 1 if axis==1 else 2 if axis==0 and n[0]<0 else 3 if axis==0 else 4 if n[2]>0 else 5
  for k in p.loop_indices:
   v=o.data.vertices[o.data.loops[k].vertex_index].co
   x=norm(v,0);y=norm(v,1);z=norm(v,2)
   u,w=(x,z) if side==0 else (1-x,z) if side==1 else (y,z) if side==2 else (1-y,z) if side==3 else (x,y if side==4 else 1-y)
   uv.data[k].uv=((side%3+(u*254+1)/256)/3,1-(side//3+(1-w)*254/256+1/256)/2)
 o.data.materials.clear();o.data.materials.append(m)
for i,(role,c) in enumerate(C.items()):
 if role=='Dad':continue
 root=st.actor(role,(i*6,0,3*c['scale']),c['scale'],'normal',None if c['hair']=='shortgray' else c['hair'],outfit='jax/body.png',ch=c['hair_color'])
 roots[role]=root
 before[role]=rig_snapshot(root,role)
 head=b.data.objects[role+' | Head'];head.data.materials.clear();head.data.materials.append(st.color(c['skin']))
 for part in ['Torso','Left Arm','Right Arm','Left Leg','Right Leg']:make_clothing(b.data.objects[role+' | '+part],role,part)
# Exact original FacePanel Misc, stepped selection. No replacement eyes/mouth geometry.
face.tracks={role:[(0,c['misc'])] for role,c in C.items()}
tex=next((repo/'out/face').rglob('textures/Misc/texture.0001.png')).parent
binder=face.attach((panel[0],panel[1],{i:str(tex/f'texture.{i:04}.png') for i in range(1,141)}))
binder(0)
for role in C:
 head=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head']
 # Preserve native front Misc UV. Off-face shader only: correct native constant-UV edge artifact.
 skin=tuple(head.active_material.diffuse_color[:3]);solid=st.mat(role+' native side skin (no new face geometry)',skin)
 head.data.materials.append(solid)
 for poly in head.data.polygons:
  if poly.center.y>=-.22:poly.material_index=len(head.data.materials)-1
 if role in ('Neighbor','CrowdJP'):
  h=head.parent
  if role=='Neighbor':
   cap=st.part(h,(0,0,.995),(1.16,1.03,.225),st.color(C[role]['hair_color']),.035,name='Neighbor source short gray hair cap')
  st.asset(h,'mini-characters/aid-glasses',(0,-.602,.52),(1.19,.20,.41),st.color('383a40'))
# Remove old hidden V1 overlays entirely from non-Dad (native joints/head remain).
for role in C:
 if role=='Dad':continue
 head=b.data.objects[role+' | Head'];anchor=next(o for o in head.parent.children if o.name.startswith('Face'))
 for o in list(anchor.children):
  if o.name!=role+' hair' and o.hide_render:b.data.objects.remove(o,do_unlink=True)
# Neutral cast preflight stage only. Real EEVEE light and physical contact shadows.
def link_obj(name,data):o=b.data.objects.new(name,data);S.collection.objects.link(o);return o
cam=link_obj('FW recovery cast camera',b.data.cameras.new('FW recovery cast camera'))
cam.location=(15,-40,6);cam.rotation_euler=(Vector((15,0,5))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=40;S.camera=cam
def area(name,loc,target,power,size):
 l=b.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size
 o=link_obj(name,l);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
# area positions cover only lineup stage; no scene/environment production.
area('FW native key',(8,-12,19),(13,0,4),2200,18)
area('FW native fill',(20,-8,9),(10,0,4),1300,14)
area('FW native rim',(12,9,12),(10,0,4),1600,13)
S.world=b.data.worlds.new('FW Neutral gray');S.world.use_nodes=True
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.34,.36,.39,1)
S.world.node_tree.nodes['Background'].inputs[1].default_value=.8
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.taa_render_samples=16;S.eevee.use_shadows=True
S.render.resolution_x=1920;S.render.resolution_y=600;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.film_transparent=False
S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0;S.view_settings.gamma=1
S.render.fps=60;S.render.fps_base=1
S.render.filepath='//preflight.png'
# Rig proof is a real before/after fingerprint. User-approved scale is recorded, not called an original rig edit.
b.context.view_layer.update()
after={role:rig_snapshot(root,role) for role,root in roots.items()}
for role in C:
 diff={k:before[role][k]==after[role][k] for k in ['mesh_fp','bones','joints']}
 assert all(diff.values()), (role,diff)
 pp=P/'cast_turnarounds';pp.mkdir(exist_ok=True)
 (pp/(role+'-rig.json')).write_text(json.dumps({'actual_before':before[role],'actual_after':after[role],'fingerprint':digest(after[role]),'native_source':str((repo/'lab/Dad-Tank-V2.blend' if role=='Dad' else repo/'assets/cast/jax/avatar.json').relative_to(R)), 'native_source_sha256':sha(repo/'lab/Dad-Tank-V2.blend' if role=='Dad' else repo/'assets/cast/jax/avatar.json')},indent=2))
 (pp/(role+'-rig-diff.json')).write_text(json.dumps({'exact_geometry_and_existing_joint_rest':diff,'new_control_hierarchy':False,'native_source_scale':original_dad_scale if role=='Dad' else 1,'actual_stable_cast_scale':C[role]['scale'],'append_wardrobe_uv_only':role!='Dad'},indent=2))
for im in b.data.images:
 if im.source in ('FILE','GENERATED') and not im.packed_file:
  try:im.pack()
  except RuntimeError:
   if im.users:raise
for role in C:
 im=b.data.images[role+' Misc '+str(C[role]['misc'])]
 assert im.packed_file and tuple(im.size)==(384,384)
 im.use_fake_user=True
P.joinpath('cast-input-audit.json').write_text(json.dumps({'repo_sha':'80a4d152e7f34c38513b5b0d8279552b41dc468f','face_py_sha256':sha(repo/'lab/v2/face.py'),'stage_py_sha256':sha(repo/'scripts/stage.py'),'misc_panel_scale':panel[:2],'dad_materials_original':original_dad_materials,'original_dad_file_sha256':sha(repo/'lab/Dad-Tank-V2.blend'),'cast':C,'all_native_roots':[r.name for r in roots.values()]},indent=2))
b.ops.wm.save_as_mainfile(filepath=str(P/'FIRSTWORD-cast-R1.blend'),compress=True)
print('RECOVERY CAST SAVED',P/'FIRSTWORD-cast-R1.blend')

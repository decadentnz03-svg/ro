"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Recovery native R6 cast preflight. No episode scenery/shot build."""
from pathlib import Path
import bpy as b,sys,json,math,hashlib,struct
from mathutils import Vector as V
import numpy as np
E=Path(__file__).resolve().parents[1]; P=E/'preflight'; R=E/'repo'
sys.path.insert(0,str(R/'scripts'));sys.path.insert(0,str(R/'lab/v2'))
import stage as st
import face as face
spec=json.loads((P/'recovery-cast-spec.json').read_text()); roles=spec['roles']
# Original Misc binder reads exact project FacePanel data. All IDs required in source episode opening.
face.tracks={role:[(0,q['misc'])] for role,q in roles.items()}
face.tracks['Hero']=[(0,130),(54,16),(67,130),(85,139)]
panel=face.open_panel(P/'face-input')
b.ops.wm.read_factory_settings(use_empty=True)
st.S=b.context.scene;st.C=st.S.collection;st.cache={};st.mc={}
st.B=st.color('100b14');st.W=st.color('ffffff')
b.context.preferences.filepaths.save_version=0
S=st.S;S.render.engine='BLENDER_EEVEE_NEXT';S.render.resolution_x=1536;S.render.resolution_y=540;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.fps=30
S.eevee.taa_render_samples=16;S.eevee.use_shadows=True
S.view_settings.view_transform='Standard';S.view_settings.look='None'
S.world=b.data.worlds.new('Cast neutral environment');S.world.use_nodes=True
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.13,.17,.24,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.55
S.render.film_transparent=False
def mat(n,h,metal=0,rough=.65):
 m=st.mat(n,tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4]));p=m.node_tree.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
def hair(role,head,donor,h,z=.075,scale=(1.02,)*3):
 d=json.loads((R/'assets/cast'/donor/'avatar.json').read_text())['accessories'][0]
 o=st.geo(role+' hair | native '+donor,d,mat(role+' hair tone',h,rough=.55),(0,0,z),scale);o.parent=head
 o['source_asset']='repo/assets/cast/'+donor+'/avatar.json#accessories[0]'
 return o
def path(parent,pts,material,r,name):
 c=b.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=12;c.bevel_depth=r;c.bevel_resolution=3
 p=c.splines.new('POLY');p.points.add(len(pts)-1)
 for i,v in enumerate(pts):p.points[i].co=(*v,1);p.points[i].radius=max(.18,min(1,(len(pts)-i)/7))
 o=b.data.objects.new(name,c);S.collection.objects.link(o);o.parent=parent;o.data.materials.append(material);return o
def shape(pa,p,d,m,style='ball',name='Apparel'):
 o=st.part(pa,p,d,m,.025 if style!='ball' else 0,style,name);return o
def native_fingerprint(role):
 root=b.data.objects[role]
 parts={}
 for n in ['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg']:
  j=b.data.objects[role+' '+n];o=b.data.objects[role+' | '+n]
  vals={'vertices':[list(v.co) for v in o.data.vertices],'polys':[list(p.vertices) for p in o.data.polygons],'origin':list(o.location),'joint_pivot':list(j.location),'parent_ok':o.parent==j and j.parent==root,'body_scale':list(o.scale),'modifiers':[x.type for x in o.modifiers]}
  parts[n]={'sha256':hashlib.sha256(json.dumps(vals,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'vertices':len(o.data.vertices),'faces':len(o.data.polygons),'joint':j.name,'native':vals['parent_ok'],'pivot':vals['joint_pivot'],'part_origin':vals['origin']}
 return parts
def mask(role,head):
 o=head.copy();o.data=head.data.copy();S.collection.objects.link(o);o.name=role+' fixed balaclava';o.scale=(1.043,)*3
 uv=o.data.uv_layers.active
 for poly in o.data.polygons:
  for i in poly.loop_indices:
   x,y,z=o.data.vertices[o.data.loops[i].vertex_index].co
   uv.data[i].uv=(.5+x/1.28,.5+z/1.28) if poly.center.y<-.22 else (.004,.004)
 rgba=np.zeros((512,512,4),dtype=np.float32);rgba[:,:,:3]=.005;rgba[:,:,3]=1
 Y,X=np.mgrid[:512,:512]; xx=(X/511-.5)*1.28;zz=(Y/511-.5)*1.28
 alpha=np.ones_like(xx)
 for x in [-.205,.205]:
  v=((xx-x)/.19)**2+((zz-.09)/.135)**2
  alpha=np.minimum(alpha,np.clip((v-.85)*8,0,1))
 v=(xx/.22)**2+((zz+.25)/.135)**2;alpha=np.minimum(alpha,np.clip((v-.85)*8,0,1));rgba[:,:,3]=alpha
 im=b.data.images.new(role+' fixed cloth mask alpha',512,512,alpha=True,float_buffer=False);im.pixels.foreach_set(rgba.ravel());im.update();im.pack()
 m=mat(role+' fixed dark cloth mask','121217');m.surface_render_method='DITHERED';nt=m.node_tree;n=nt.nodes.new('ShaderNodeTexImage');n.image=im;nt.links.new(n.outputs['Alpha'],nt.nodes.get('Principled BSDF').inputs['Alpha'])
 o.data.materials.clear();o.data.materials.append(m)
 for poly in o.data.polygons:poly.material_index=0
 o['fixed_wardrobe_not_facial_animation']=True
 return o
actors={};before={}
for idx,(role,q) in enumerate(roles.items()):
 u=st.actor(role,((idx%4-1.5)*5.3,0,3),sz=1,mood='normal',hair=None,outfit=str(E/q['atlas_path']))
 actors[role]=u
 head=b.data.objects[role+' | Head'];anchor=next(o for o in head.parent.children if o.name.startswith('Face'))
 for ob in list(anchor.children):b.data.objects.remove(ob,do_unlink=True)
 # Stage helper cache can point at the removed legacy face meshes. Reset cache, not rig.
 st.cache.clear()
 head.data.materials.clear();head.data.materials.append(mat(role+' native skin',q['skin']))
 before[role]=native_fingerprint(role)
 h=q['hair'];k=q['kind']
 if role in ['Hero','BlueFan']:
  hair(role,anchor,'jax' if role=='Hero' else 'remy',h,.055,(1.01,1.0,.97) if role=='Hero' else (.77,.78,.77))
  if role=='Hero':
   hairmat=mat(role+' bun same hair',h);shape(anchor,(.05,.58,.59),(.71,.66,.66),hairmat,name='Hero source rear tied hair')
   for sign in [-1,1]:path(anchor,[(sign*.39,-.28,.63),(sign*.52,-.56,.34),(sign*.47,-.59,-.03)],hairmat,.071,role+' source fringe')
 elif role in ['BrunetteFan','BlondeFan','Anchor','Mom','AlienMom','WhiteFan']:
  haircut='theo';hm=mat(role+' source long strands',h)
  hair(role,anchor,haircut,h,.07,(1.01,1.02,1.20 if role!='WhiteFan' else 1.0))
  for side in [-1,1]:
   for z in range(3 if role=='WhiteFan' else 2):
    xx=(.55+.037*z)*side
    if role=='WhiteFan':pts=[(xx,-.33,.55),(xx*1.08,-.50,.04),(xx*1.02,-.51,-.55),(xx*.86,-.43,-.86)]
    else:
     # Original f375/f817/f856/f1336 and approved V8: narrow visible front locks to mid chest.
     # Keep points in front of torso face y=-.50; old R2 tips hidden inside torso.
     pts=[(xx,-.35,.55),(xx*1.04,-.57,.04),(xx*.98,-.62,-.55),(xx*.93,-.655,-1.10),(xx*.80,-.64,-1.68)]
    path(anchor,pts,hm,.047 if role!='WhiteFan' else .055,role+' fixed side lock')
  if role=='WhiteFan':
   # Existing project aid-glasses donor contains opaque filled lenses; original
   # source and historic actual V8 require openly readable eyes. Correct only static rims.
   gm=mat('WhiteFan fixed clear-source eyewear rim','26242b')
   for side in [-1,1]:
    pts=[]
    for i in range(65):
     t=math.tau*i/64;x=side*.235+.213*math.cos(t);pts.append((x,-.631+.05*(x/.6)**2,.035+.143*math.sin(t)))
    o=path(anchor,pts,gm,.024,'WhiteFan fixed open oval rim');o.data.splines[0].use_cyclic_u=True
    for point in o.data.splines[0].points:point.radius=1
   rod=st.rod(anchor,(-.03,-.63,.04),(.03,-.63,.04),.039,gm)
   for s in [-1,1]:st.rod(anchor,(s*.437,-.604,.035),(s*.55,.04,.037),.035,gm)
 elif role=='CapeKid':
  hair(role,anchor,'dad',h,.17,(.79,.76,.57))
  cape=shape(u,(0,.64,-.04),(1.82,.12,2.72),mat('CapeKid red source cape','ca252a'),style='box',name='CapeKid static cape');cape.rotation_euler.x=math.radians(8)
 elif role=='Girl':
  hm=mat(role+' source ringlets',h)
  hair(role,anchor,'mom',h,.055,(.89,.84,.80))
  shape(anchor,(0,.27,.26),(1.19,1.05,1.17),hm,name='Girl continuous scalp coverage')
  shape(anchor,(0,-.23,.50),(.44,.52,.38),hm,name='Girl hidden crown gap fill same hair')
  for side in [-1,1]:
   for strand in [0,1,2]:
    pts=[]
    for i in range(84):
     t=i/83;theta=t*math.pi*7+strand*math.tau/3;rad=.20*(1-.39*t)
     pts.append((side*(.69+.16*t)+rad*math.sin(theta),-.09-.55*t+rad*math.cos(theta),.48-1.90*t))
    path(anchor,pts,hm,.095,role+' fixed brown curl')
 elif role in ['Police','Driver','General']:
  hm=mat(role+' source cloth cap',h)
  shape(anchor,(0,0,.64),(1.40,1.2,.34),hm,name=role+' source cap crown')
  shape(anchor,(0,-.48,.51),(1.24,.85,.11),hm,style='box',name=role+' cap brim')
  o=shape(anchor,(0,-.59,.66),(.18,.045,.18),mat(role+' cap badge','e3ba3c'),name=role+' gold cap badge')
 elif role=='Robber': pass
 elif role=='AlienPilot':pass
 elif role=='Statue':
  hair(role,anchor,'dad',h,.08,(1.02,1.02,1.04))
  # Gold surface material uses native wardrobe mesh only. Physical foil response, no imposed grade.
  for part in ['Torso','Left Arm','Right Arm','Left Leg','Right Leg']:
   o=b.data.objects[role+' | '+part];m=o.active_material;pr=m.node_tree.nodes['Principled BSDF'];pr.inputs['Metallic'].default_value=.28;pr.inputs['Roughness'].default_value=.48
 if role in ('AlienPilot','AlienMom'):
  m=mat(role+' antenna stem','76c75c'); tip=mat(role+' antenna tips','f7d52d' if role=='AlienPilot' else 'f5afdf')
  for s in [-1,1]:
   st.rod(anchor,(s*.25,0,.51),(s*.50,0,1.35),.075,m)
   shape(anchor,(s*.50,0,1.35),(.25,.25,.25),tip,name=role+' fixed antenna')
change=face.attach(panel)
# Only supplied native binder writes stepped expressions; pack every exact generated role/ID.
for f in [0,54,67,85,0]:
 change(f)
 for im in b.data.images:
  if ' Misc ' in im.name and not im.packed_file: im.update();im.pack()
for role,q in roles.items():
 head=b.data.objects[role+' | Head'];head.data.materials.append(mat(role+' static full rear hood cloth' if role=='Robber' else role+' native side/back skin','111015' if role=='Robber' else q['skin']))
 for poly in head.data.polygons:
  poly.material_index=0 if poly.center.y<-.22 else 1
 if role=='Robber':mask(role,head)
after={r:native_fingerprint(r) for r in roles};assert before==after,'Native rig changed in appearance work'
# Group rows in same coordinate line; each render selects four roles. No additional limb controls.
for role,u in actors.items():
 u['source_role']=role;u['recovery_cast_locked']=True;u['native_rig_fingerprint']=hashlib.sha256(json.dumps(after[role],sort_keys=True).encode()).hexdigest()
 cam=None
cam_data=b.data.cameras.new('Preflight cast witness');cam=b.data.objects.new('Preflight cast witness',cam_data);S.collection.objects.link(cam);cam_data.type='ORTHO';cam_data.ortho_scale=22.1;cam.location=(0,-28,5.9);cam.rotation_euler=(V((0,0,3.15))-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam
for n,l,energy,size,col in [('Key',(-8,-13,14),1550,12,(1,.965,.90)),('Fill',(5,-10,8),1250,9,(.91,.96,1)),('Rim',(0,9,11),1050,10,(1,.97,.91))]:
 d=b.data.lights.new('Cast '+n,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=col;d.use_shadow=True;o=b.data.objects.new('Cast '+n,d);S.collection.objects.link(o);o.location=l;o.rotation_euler=(V((0,0,3))-o.location).to_track_quat('-Z','Y').to_euler()
for im in list(b.data.images):
 if im.source=='FILE' and not im.packed_file:im.pack()
for idx,(role,u) in enumerate(actors.items()):
 for o in [u,*u.children_recursive]:o.hide_render=idx>=4
S.render.filepath='//cast-witness.png';native=P/'SUPERHERO-recovery-preflight-cast.blend'
b.ops.wm.save_as_mainfile(filepath=str(native),compress=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
proof={role:{'rig_equivalent':before[role]==after[role],'body_parts':after[role],'active_native_misc':b.data.objects[role+' | Head'].active_material.node_tree.nodes.active.image.name,'source_anchor_ordinals':q['anchors'],'texture_id':q['misc']} for role,q in roles.items()}
assert all('Misc' in r['active_native_misc'] for r in proof.values())
(P/'recovery-native-build-proof.json').write_text(json.dumps({'native_blend_sha256':sha(native),'native_blend_bytes':native.stat().st_size,'role_order':list(roles),'exact_binder_source':str((R/'lab/v2/face.py').relative_to(E)),'binder_sha256':sha(R/'lab/v2/face.py'),'native_source_body_mesh_sha256':spec['body_source_sha256'],'original_misc_uv_slopes':panel[:2],'packed_misc_images':[{'name':im.name,'packed':bool(im.packed_file),'size':list(im.size)} for im in b.data.images if ' Misc ' in im.name],'roles':proof,'not_scene_build':True},indent=2))
print('CHECKPOINT NATIVE',native,sha(native),native.stat().st_size,'roles',len(proof))

"""Native cast preflight only, no semantic scene production. Same original approved gray Dad and untouched R6 body geometry/hierarchy; source appearance only (hair/costume and canonical Misc)."""
import bpy as b,sys,json,hashlib,math,numpy as np
from pathlib import Path
from mathutils import Vector as V, Matrix
R=Path(__file__).resolve().parents[2];O=Path(__file__).parent;repo=R/'repo';sys.path.insert(0,str(repo/'scripts'));import stage as st;sys.path.insert(0,str(repo/'lab/v2'));import face
roles={
 'Jax':{'id':'W-JAX','scale':.92,'hair':'jax','haircolor':'08090a','skin':'f9dfad','misc':47,'alternate':32},
 'Brother':{'id':'W-BROTHER','scale':.80,'hair':'dad','haircolor':'09090b','skin':'f9dfad','misc':32},
 'Mom':{'id':'W-MOM','scale':.94,'hair':None,'haircolor':'b0d1e1','skin':'f3ddc2','misc':59,'alternate':115},
 'EdgeMover':{'id':'W-EDGE_MOVER','scale':.80,'hair':'ben','haircolor':'0b0b0d','skin':'f8deae','misc':47,'source_visibility':'Partial crop only; no exact hidden identity/pose claimed'}
}
# Canonical original face.py loads the supplied original FacePanel textures and channel. Include all original available indexes before extraction, not invented expression.
face.tracks={n:[(i-1,i) for i in range(1,141)] for n in ['Dad',*roles]};panel=face.open_panel(R/'base/face');st.start('lab/Dad-Tank-V2.blend');S=st.S;A=st.A;A.location.x=0;A.location.y=0
native_dad=lambda:{'armature_name':A.name,'bones':[{'name':x.name,'parent':x.parent.name if x.parent else None,'matrix_local':[[round(float(v),8) for v in row] for row in x.matrix_local]} for x in A.data.bones],'bone_bound_body':[{'name':o.name,'parent_bone':o.parent_bone,'vertices':len(o.data.vertices),'sha256':hashlib.sha256(str([[round(float(q),7) for q in v.co] for v in o.data.vertices]).encode()).hexdigest()} for o in sorted(b.data.objects,key=lambda x:x.name) if o.type=='MESH' and o.parent==A and ('R6 |' in o.name or 'sculpt' in o.name or 'charcoal stringer' in o.name or 'Pal Hair' in o.name)]}
original_dad=native_dad();assert len(A.data.bones)==9 and b.data.objects.get('Dad | charcoal stringer') and not b.data.objects['Dad | charcoal stringer'].hide_render
# Only preflight scene working copy is changed; original native asset, source rig geometry and rest structure never saved over.
keep={A,*A.children_recursive}
for o in list(S.objects):
 if o not in keep and o.type!='CAMERA':b.data.objects.remove(o,do_unlink=True)
C=S.collection;st.C=C;st.cache={};st.mc={};st.B=st.color('100b14');st.W=st.color('ffffff')
def color(x):return tuple((int(x[i:i+2],16)/255)**2.2 for i in (0,2,4))
def mat(n,c,rough=.84):
 m=b.data.materials.new(n);rgb=color(c);m.diffuse_color=(*rgb,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough;return m
def assign(obj,m):obj.data.materials.clear();obj.data.materials.append(m)
def image_mat(n,p):
 m=mat(n,'101113');nt=m.node_tree;im=nt.nodes.new('ShaderNodeTexImage');im.image=b.data.images.load(str(p));im.image.pack();im.image.use_fake_user=True;nt.links.new(im.outputs[0],nt.nodes.get('Principled BSDF').inputs[0]);return m
def fabric(n,c,skin=None,sleeve=None,legs=False):
 m=mat(n,c);nt=m.node_tree;N=nt.nodes;L=nt.links;bs=N.get('Principled BSDF');tc=N.new('ShaderNodeTexCoord');sep=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],sep.inputs[0]);
 if skin is not None:
  ramp=N.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='CONSTANT';e=ramp.color_ramp.elements;e.remove(e[1]);
  if legs:
   e[0].position=0;e[0].color=(*color('c7e2f1'),1);q=e.new(.27);q.color=(*color(skin),1);q=e.new(.77);q.color=(*color('b7dce8'),1)
  else:
   e[0].position=0;e[0].color=(*color(skin),1);q=e.new(sleeve);q.color=(*color(c),1)
  L.new(sep.outputs['Z'],ramp.inputs[0]);L.new(ramp.outputs['Color'],bs.inputs['Base Color'])
 if n.startswith('Mom'):
  no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=44;no.inputs['Detail'].default_value=2;L.new(tc.outputs['Generated'],no.inputs['Vector']);bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.21;bu.inputs['Distance'].default_value=.023;L.new(no.outputs['Fac'],bu.inputs['Height']);L.new(bu.outputs[0],bs.inputs['Normal'])
 return m
def front_2d(n,c,path):
 m=mat(n,c);nt=m.node_tree;N=nt.nodes;L=nt.links;bs=N.get('Principled BSDF');tc=N.new('ShaderNodeTexCoord');sep=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],sep.inputs[0]);combine=N.new('ShaderNodeCombineXYZ');L.new(sep.outputs['X'],combine.inputs['X']);L.new(sep.outputs['Z'],combine.inputs['Y']);im=N.new('ShaderNodeTexImage');im.image=b.data.images.load(str(path));im.image.pack();im.image.use_fake_user=True;L.new(combine.outputs[0],im.inputs['Vector']);test=N.new('ShaderNodeMath');test.operation='LESS_THAN';test.inputs[1].default_value=.42;L.new(sep.outputs['Y'],test.inputs[0]);mx=N.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(*color(c),1);L.new(test.outputs[0],mx.inputs[0]);L.new(im.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],bs.inputs['Base Color']);return m
def hair_mesh(name,verts,faces,parent,material):
 me=b.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=b.data.objects.new(name,me);C.objects.link(o);o.parent=parent;o.data.materials.append(material);for_smooth=[setattr(x,'use_smooth',True) for x in me.polygons];return o
# Source Mom pale blue straight shoulder-length static hair, not a face expression layer. Source source f90 visible crown, center part, paired long locks.
def source_mom_hair(head):
 hmat=mat('Mom icy natural hair source','a8c4d8',.79);lighter=mat('Mom pale icy source fringe','b6d1e2',.78);darker=mat('Mom source shadow locks','95b3c8',.83)
 N=48;vs=[];faces=[]
 for j in range(7):
  t=j/6
  for i in range(N):
   a=i*math.tau/N;x=math.cos(a);y=math.sin(a);front=max(0,-y);mid=max(0,1-abs(x)*1.7);low=.05+.66*front*mid;z=1.11*(1-t)+low*t;r=.15+.60*math.sin(t*math.pi/2);vs.append((x*r,y*r*.90,z))
 for j in range(6):
  for i in range(N):k=j*N+i;faces.append((k,j*N+(i+1)%N,(j+1)*N+(i+1)%N,k+N))
 hair_mesh('Mom source static icy blue crown',vs,faces,head,hmat)
 # Smooth tapered side locks from crown to shoulders with shallow faceted individual strands, no facial overlay.
 for side in (-1,1):
  for i in range(5):
   f=i/4;pts=[(side*(.30+.21*f),-.43+.08*f,.88), (side*(.46+.13*f),-.50+.08*f,.52),(side*(.55+.11*f),-.45+.08*f,.08),(side*(.57+.08*f),-.33+.10*f,-.34+.06*i)]
   verts=[];fs=[]
   for k,(x,y,z) in enumerate(pts):w=(.11-.012*k)*(.80+.10*f);verts.extend([(x-side*w,y-.035,z),(x+side*w,y+.018,z)])
   for k in range(3):fs.append((2*k,2*k+1,2*k+3,2*k+2))
   o=hair_mesh('Mom source static side lock '+str(side)+' '+str(i),verts,fs,head,[hmat,lighter,darker][i%3]);sol=o.modifiers.new('Static hair ribbon thickness','SOLIDIFY');sol.thickness=.025
 for side in (-1,1):
  for j in range(3):
   x=side*(.60+.02*j);verts=[(x-.08,.12+.16*j,.60),(x+.08,.12+.16*j,.60),(x+.09,.25+.16*j,-.27),(x-.09,.25+.16*j,-.27)];o=hair_mesh('Mom source static long back lock',verts,[(0,1,2,3)],head,hmat);sol=o.modifiers.new('Static hair thickness','SOLIDIFY');sol.thickness=.035

def joint_body_fingerprint(name):
 root=b.data.objects[name];rec=[]
 for part in ['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg']:
  j=b.data.objects[name+' '+part];m=b.data.objects[name+' | '+part];rec.append({'joint':part,'parent':j.parent==root,'mesh_parent':m.parent==j,'joint_local':[[round(float(v),7) for v in row] for row in j.matrix_local],'verts':len(m.data.vertices),'mesh_digest':hashlib.sha256(json.dumps([[round(float(q),7) for q in x.co] for x in m.data.vertices],sort_keys=True,separators=(',',':')).encode()).hexdigest()})
 return rec
 before=None
orig={};positions={'Jax':-3.3,'Brother':1.5,'Mom':6.3,'EdgeMover':10.8}
A.location.x=-9
for name,d in roles.items():
 u=st.actor(name,(positions[name],0,3*d['scale']),d['scale'],'normal',d['hair'],'jax/body.png',ch=d['haircolor']);orig[name]=joint_body_fingerprint(name)
 skin=mat(name+' source skin',d['skin'],.72);assign(b.data.objects[name+' | Head'],skin)
 if name=='Jax':
  m=image_mat('Jax source charcoal original UV wardrobe',O/'textures/jax-source-black-native-uv.png')
  for p in ['Torso','Left Arm','Right Arm','Left Leg','Right Leg']:assign(b.data.objects[name+' | '+p],m)
 elif name=='Brother':
  assign(b.data.objects[name+' | Torso'],front_2d('Brother source black chest text','111112',O/'textures/brother-source-native-torso-print.png'))
  for side in ('Left','Right'):assign(b.data.objects[name+' | '+side+' Arm'],fabric('Brother '+side+' sleeve and source skin','111112',d['skin'],.63));assign(b.data.objects[name+' | '+side+' Leg'],fabric('Brother '+side+' charcoal pants','09090c'))
 elif name=='Mom':
  assign(b.data.objects[name+' | Torso'],front_2d('Mom source blue knit white collar','83c5df',O/'textures/mom-source-native-knit-collar.png'))
  for side in ('Left','Right'):assign(b.data.objects[name+' | '+side+' Arm'],fabric('Mom '+side+' blue knit sleeve','83c5df',d['skin'],.10));assign(b.data.objects[name+' | '+side+' Leg'],fabric('Mom '+side+' source shorts socks','b7dce8',d['skin'],legs=True))
  source_mom_hair(b.data.objects['Mom Head'])
 else:
  assign(b.data.objects[name+' | Torso'],fabric('Edge partial source black costume','15151a'))
  for side in ('Left','Right'):assign(b.data.objects[name+' | '+side+' Arm'],fabric('Edge source black sleeve '+side,'15151a',d['skin'],.22));assign(b.data.objects[name+' | '+side+' Leg'],fabric('Edge source black trousers '+side,'0b0b0d'))
 assert joint_body_fingerprint(name)==orig[name],name
# Existing canonical Misc operation; two source alternates kept as actual native packed images in the stage before any render, so Blender cannot purge them.
face.tracks={'Dad':[(0,116)],**{n:[(0,d['misc'])]+([(1,d['alternate'])] if 'alternate' in d else []) for n,d in roles.items()}}
heads={n:b.data.objects['R6 | Head' if n=='Dad' else n+' | Head'] for n in ['Dad',*roles]};skins={n:o.active_material for n,o in heads.items()};express=face.attach(panel);express(0);express(1);express(0)
for n,head in heads.items():
 head.data.materials.append(skins[n]);si=len(head.data.materials)-1;fi=head.active_material_index
 for poly in head.data.polygons:poly.material_index=fi if poly.center.y<-.22 else si
for im in b.data.images:
 if ' Misc ' in im.name:
  if not im.packed_file:im.pack()
  im.use_fake_user=True
# Original source grayscale native Dad body geometry, untouched original skeleton, and unchanged R6 limbs exactly.
assert native_dad()==original_dad
for n in roles:assert joint_body_fingerprint(n)==orig[n]
# Source appearances only. Actual source preflight native stage before any source scene animation or actual image render.
for n in ('Dad Misc 116','Jax Misc 47','Jax Misc 32','Brother Misc 32','Mom Misc 59','Mom Misc 115','EdgeMover Misc 47'):
 im=b.data.images.get(n);assert im and im.packed_file and im.use_fake_user,n
cam=S.camera
if not cam:
 cd=b.data.cameras.new('Cast preflight camera');cam=b.data.objects.new('Cast preflight camera',cd);C.objects.link(cam);S.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=26;cam.location=(.6,-37,8.2);cam.rotation_euler=(V((.6,0,3.2))-cam.location).to_track_quat('-Z','Y').to_euler()
# Neutral preflight real directional lighting and world color, not episode source material approval.
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=12;S.render.resolution_x=960;S.render.resolution_y=540;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_percentage=100
# No backdrop or custom body shapes. Neutral soft physical lights reveal actual source appearances.
for name,loc,power,size,cor in [('Cast native Key',(-7,-10,13),2600,7,(1,.94,.89)),('Cast native Fill',(9,-8,8),1300,7,(.90,.95,1)),('Cast native rim',(0,7,11),1500,8,(1,.91,.82))]:
 d=b.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=cor;o=b.data.objects.new(name,d);C.objects.link(o);o.location=loc;o.rotation_euler=(V((0,0,2.5))-o.location).to_track_quat('-Z','Y').to_euler()
S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.21,.24,.29,1);S.world.node_tree.nodes.get('Background').inputs[1].default_value=.5
S.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
proof={'status':'Actual native cast checkpoint preflight setup only; actual source appearance visual QA still required; no current scene build','source_repo_commit':'80a4d152e7f34c38513b5b0d8279552b41dc468f','original_Dad_Tank_source_SHA256':hashlib.file_digest(open(repo/'lab/Dad-Tank-V2.blend','rb'),'sha256').hexdigest(),'dad_original_native_rest_and_body':original_dad,'dad_gray_actual_materials':[slot.material.name for slot in b.data.objects['Dad | charcoal stringer'].material_slots if slot.material],'stable_role_specs':roles,'other_actual_native_body_fingerprints':orig,'actual_Misc_binding':{n:{'head':heads[n].name,'material':heads[n].active_material.name,'images':[q.image.name for q in heads[n].active_material.node_tree.nodes if q.type=='TEX_IMAGE' and q.image],'channel':{'channel':'misc_fx','object':'Misc','material':'MT_Misc'}} for n in heads},'actual_original_packed_Misc':{n:b.data.images[n].packed_file.size for n in ['Dad Misc 116','Jax Misc 47','Jax Misc 32','Brother Misc 32','Mom Misc 59','Mom Misc 115','EdgeMover Misc 47']},'no_current_scene_animation_or_render':True}
(O/'native'/'actual-recovered-native-cast-rig-misc.json').write_text(json.dumps(proof,indent=2));out=O/'native/WHOLEHOUSE-recovery-native-cast-preflight.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);print('ACTUAL native current five cast preflight packed, no render',hashlib.file_digest(open(out,'rb'),'sha256').hexdigest(),flush=True)

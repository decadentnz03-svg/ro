"""Rebuild preflight cast only from pinned repository R6 asset and exact native Misc.
No scene animation, no invented rig. Geometry/pivots/UV from stage.py; face.py native projection.
"""
import bpy as b,sys,json,hashlib,math
import numpy as np
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'scripts'))
from cast_plan import CAST
SRC=P/'repo/assets/cast'; OUT=P/'preflight'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene; C=S.collection
b.context.preferences.filepaths.save_version=0
def rgb(h):
 sr=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
 return tuple(float(x) for x in np.where(sr<=.04045,sr/12.92,((sr+.055)/1.055)**2.4))
def mat(name,col,roughness=.68):
 m=b.data.materials.new(name);lin=rgb(col);m.diffuse_color=(*lin,1);m.use_nodes=True
 p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*lin,1);p.inputs['Roughness'].default_value=roughness
 p.inputs['Specular IOR Level'].default_value=.25
 return m
def link(o):C.objects.link(o);return o
def empty(name,loc,parent=None):
 o=link(b.data.objects.new(name,None));o.parent=parent;o.location=loc;o.empty_display_size=.14;return o
def xyz(p):return V((p[0],p[2],p[1]))
def geo(name,k,m,loc,parent):
 # Exact stage.py raw R6/rigid accessory coordinates, winding, normals and UV.
 me=b.data.meshes.new(name);me.from_pydata([xyz(p) for p in k['verts']],[],[tuple(reversed(f)) for f in k['faces']]);me.update()
 o=link(b.data.objects.new(name,me));o.parent=parent;o.location=loc;me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 uv=me.uv_layers.new(name='NativeUV')
 for l in me.loops:
  x,y=k['uvs'][l.vertex_index];uv.data[l.index].uv=(x,1-y)
 me.normals_split_custom_set_from_vertices([xyz(a) for a in k['normals']])
 return o
def shape(name,parent,loc,dim,m,sphere=False,bevel=.04):
 if sphere:b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=.5)
 else:b.ops.mesh.primitive_cube_add(size=1)
 o=b.context.object;o.name=name;o.parent=parent;o.location=loc
 for v in o.data.vertices:
  v.co=V([v.co[i]*dim[i] for i in range(3)])
 o.data.materials.append(m)
 if sphere:
  for f in o.data.polygons:f.use_smooth=True
 elif bevel:
  mod=o.modifiers.new('Rounded costume edge','BEVEL');mod.width=min(bevel,min(dim)*.4);mod.segments=3
  o.modifiers.new('Costume normals','WEIGHTED_NORMAL')
 return o
def curve(name,parent,points,r,m):
 d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=8;d.bevel_depth=r;d.bevel_resolution=3
 sp=d.splines.new('POLY');sp.points.add(len(points)-1)
 for p,co in zip(sp.points,points):p.co=(*co,1)
 d.materials.append(m);o=link(b.data.objects.new(name,d));o.parent=parent;return o
def text(name,parent,loc,body,size,m):
 d=b.data.curves.new(name,'FONT');d.body=body;d.size=size;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.001;d.materials.append(m);o=link(b.data.objects.new(name,d));o.parent=parent;o.location=loc;o.rotation_euler.x=math.pi/2;return o
def glasses(anchor,name,big=True):
 # Source-specific clothing accessory; native Misc provides eyes/mouth. Existing CC0 glasses
 # donor reviewed; thicker rounded black rectangular source silhouette required.
 m=mat(name+' eyewear black','131416',.4);w=.30 if big else .27;h=.195 if big else .165
 for s in (-1,1):
  cx=s*.315
  pts=[]
  for ox,oz,a in [(w-.052,h-.052,0),(-w+.052,h-.052,90),(-w+.052,-h+.052,180),(w-.052,-h+.052,270)]:
   for ang in np.linspace(a,a+90,7):
    t=math.radians(float(ang));pts.append((cx+ox+.052*math.cos(t),-.643,.09+oz+.052*math.sin(t)))
  pts.append(pts[0]);curve(name+' spectacle frame '+str(s),anchor,pts,.045 if big else .035,m)
  curve(name+' temple arm '+str(s),anchor,[(s*.60,-.64,.14),(s*.64,-.30,.15),(s*.60,.11,.12)],.033,m)
 curve(name+' bridge',anchor,[(-.06,-.66,.13),(0,-.68,.16),(.06,-.66,.13)],.035,m)
def mustache(anchor):
 dark=mat('Principal moustache gray','66676c',.72);mid=mat('Principal moustache ridges','84868b',.8)
 for side in (-1,1):
  o=shape('Principal mustache accessory',anchor,(side*.19,-.673,-.122),(.40,.10,.165),dark,bevel=.035)
  o.rotation_euler.y=math.radians(7*side)
  for j in range(10):
   x=(j-4.5)*.034+side*.19
   curve('Principal moustache strand',anchor,[(x,-.728,-.054),(x+side*.015,-.735,-.14),(x+side*.009,-.716,-.202)],.0065,mid)
def rolled(anchor):
 base=mat('Grandmother gray hair base','94969b',.72)
 shape('Grandma rolled gray hair crown',anchor,(0,.02,.35),(1.31,1.22,.77),base,True)
 for i,(z,x,y) in enumerate([(.29,1.35,1.26),(.13,1.35,1.20),(-.025,1.25,1.10)]):
  m=mat('Grandma gray hair roll '+str(i),['999ba0','8c8f96','999ba1'][i],.74)
  shape('Grandma original distinct rolled style '+str(i),anchor,(0,.055,z),(x,y,.26),m,True)
 glasses(anchor,'Grandmother',False)
def baseball(anchor):
 m=mat('Bully cap scarlet','c91516',.55);dark=mat('Bully cap seams','941012',.7)
 shape('Bully cap rounded crown',anchor,(0,.03,.43),(1.29,1.24,.65),m,True)
 shape('Bully cap brim backwards',anchor,(0,.58,.25),(1.06,.61,.074),m,bevel=.06)
 shape('Bully cap front strap',anchor,(0,-.59,.28),(.43,.08,.068),m,bevel=.02)
 for x in [-.15,-.05,.05,.15]:shape('Bully cap vent',anchor,(x,-.635,.28),(.024,.023,.025),dark,True)
def backpack(root):
 red=mat('Bully red backpack','d41919',.65);black=mat('Bully backpack black straps','222026')
 shape('Bully red backpack',root,(0,.85,-.06),(1.63,.81,1.88),red,bevel=.11)
 for s in [-1,1]:
  curve('Red backpack straps',root,[(s*.52,.64,.86),(s*.53,-.50,.74),(s*.54,-.54,-.82),(s*.53,.64,-.71)],.055,black)
clothcache={}
def cloth(role,part):
 key=(role,part)
 if key in clothcache:return clothcache[key]
 m=mat(role+' '+part+' source wardrobe','d1d1d1');nt=m.node_tree;n=nt.nodes;l=nt.links;p=n['Principled BSDF']
 tc=n.new('ShaderNodeTexCoord');split=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],split.inputs[0]);xyznode=n.new('ShaderNodeCombineXYZ');l.new(split.outputs['X'],xyznode.inputs['X']);l.new(split.outputs['Z'],xyznode.inputs['Y'])
 pic=n.new('ShaderNodeTexImage');pic.image=b.data.images.load(str(OUT/'materials'/f'{role}-{part}.png'),check_existing=True);pic.image.pack();pic.extension='EXTEND';l.new(xyznode.outputs[0],pic.inputs['Vector'])
 if part=='torso':
  back=n.new('ShaderNodeTexImage');back.image=b.data.images.load(str(OUT/'materials'/f'{role}-torso-back.png'),check_existing=True);back.image.pack();back.extension='EXTEND';l.new(xyznode.outputs[0],back.inputs['Vector'])
  less=n.new('ShaderNodeMath');less.operation='LESS_THAN';l.new(split.outputs['Y'],less.inputs[0]);less.inputs[1].default_value=.19
  mix=n.new('ShaderNodeMixRGB');l.new(less.outputs[0],mix.inputs[0]);l.new(back.outputs['Color'],mix.inputs[1]);l.new(pic.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
 else:l.new(pic.outputs['Color'],p.inputs['Base Color'])
 clothcache[key]=m;return m
# Native projection measured from actual FacePanel DEF_Face via independent readback.
sx,sz=.8259113034965186,.8300135198888013
miscdir=next((P/'source/facepanel').glob('**/textures/Misc'))
layercache={};misc_cache={};miscproof={}
def misc_image(id,idx,skin):
 key=(id,idx)
 if key in misc_cache:return misc_cache[key]
 source=miscdir/f'texture.{idx:04d}.png';assert source.is_file()
 if idx not in layercache:
  src=b.data.images.load(str(source),check_existing=False);src.scale(384,384);pixels=np.empty(384*384*4,dtype=np.float32);src.pixels.foreach_get(pixels);layercache[idx]=pixels.reshape((-1,4));b.data.images.remove(src)
 rgba=layercache[idx].copy();a=rgba[:,3:4].copy();rgba[:,:3]=rgba[:,:3]*a+np.array(rgb(skin),dtype=np.float32)*(1-a);rgba[:,3]=1
 im=b.data.images.new(f'{id} Misc {idx}',384,384,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.update();im.pack()
 assert im.packed_file
 misc_cache[key]=im;miscproof[f'{id}:{idx}']={'id':idx,'source_file':source.name,'source_sha256':sha(source),'packed_name':im.name,'channel':'misc_fx','material_origin':'MT_Misc','actual_native_only':True}
 return im
def attach_misc(id,head,idx,skin,extra):
 uv=head.data.uv_layers.active
 for poly in head.data.polygons:
  for i in poly.loop_indices:
   x,y,z=head.data.vertices[head.data.loops[i].vertex_index].co
   uv.data[i].uv=(.5+sx*x*.92,.5+sz*(z+.085)*.91) if poly.center.y<-.22 else (.001,.001)
 nt=head.active_material.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.name='Native Misc';node.extension='EXTEND';nt.nodes.active=node;nt.links.new(node.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
 for v in sorted(set([idx]+extra)):misc_image(id,v,skin)
 node.image=misc_image(id,idx,skin)
 head['Misc ID']=idx;head['Misc channel']='misc_fx';head['native binder']='lab/v2/face.py'
native=json.loads((SRC/'jax/avatar.json').read_text())['parts']
roster=[];actors=[]
for i,(id,identity,refs,hair,scale,skin,haircolor,role,misc) in enumerate(CAST):
 # Native stage names stable and original six relative joints; root names unique for variant library.
 prefix={'JAX_HAIR':'Jax','JAX_BALD':'JaxBald','MOM':'Mom'}.get(id,id)
 x=(i%3-1)*5.45;z=(2.5-i//3)*6.32
 u=empty(prefix,(x,0,z),None);u.scale=(scale,)*3;u['cast_id']=id;u['identity']=identity;u['source_scale']=scale;u['source_ordinal_refs']=str(refs);u['recovery_pass']='PENDING_INDEPENDENT_CAST_QA'
 body={};head=None
 for n,k in native.items():
  joint=empty(prefix+' '+n,xyz(k['pivot']),u)
  material=mat(id+' skin',skin) if n=='Head' else cloth(role,'arm' if 'Arm' in n else 'leg' if 'Leg' in n else 'torso')
  o=geo(prefix+' | '+n,k,material,xyz(k['center'])-xyz(k['pivot']),joint)
  body[n]=(joint,o)
  if n=='Head':head=o;anchor=empty(prefix+' Face',(0,0,.5),joint)
 assert len(body)==6
 attach_misc(id,head,misc,skin,[77,102,116,126] if id.startswith('JAX_') else [24] if id=='MOM' else [])
 if hair and hair not in ('cap','rolled'):
  g=json.loads((SRC/hair/'avatar.json').read_text())['accessories'][0]
  hmat=mat(id+' hair source tone',haircolor,.72)
  hh=geo(prefix+' hair',g,hmat,(0,0,.075),anchor);hh.scale=(1.02,)*3
  if id=='TEAM_BLUE':
   hh.location.z=.035;hh.scale=(1.06,1.04,1.08)
   # source bangs are a wardrobe accessory, not geometry for eyes; retain supplied hair donor.
   for j in range(7):
    xx=(j-3)*.105;zz=.29-abs(j-3)*.016
    tip=zz-.24-(.035 if j%2 else 0)
    mesh=b.data.meshes.new('Blue bangs source lock')
    mesh.from_pydata([(xx-.068,-.56,zz+.08),(xx+.068,-.565,zz+.08),(xx+.01,-.71,tip),(xx-.042,-.59,zz-.02)],[],[(0,1,2),(0,2,3)]);mesh.update()
    oo=link(b.data.objects.new('Team Blue dark bang',mesh));oo.parent=anchor;mesh.materials.append(hmat)
  if id=='LUNCHLADY':
   hh.scale=(.98,.94,1.09);hh.location=(0,.01,.065)
  if id=='MOM':hh.scale=(1.04,1.08,1.14);hh.location.z=.05
  if id=='TEACHER':hh.rotation_euler.z=math.radians(-12)
  if id=='BLONDE':hh.location.z=.06
 if hair=='cap':baseball(anchor)
 if hair=='rolled':rolled(anchor)
 if id=='PRINCIPAL':glasses(anchor,'Principal',True);mustache(anchor)
 if id=='BULLY_BACKPACK':backpack(u)
 # Exact data witness: same six body parts and same six original native pivot positions, UV except binder.
 parts=[]
 for n,(joint,o) in body.items():
  k=native[n];v=[[float(c) for c in p.co] for p in o.data.vertices]
  expected=[list(xyz(p)) for p in k['verts']]
  assert len(v)==len(expected) and max(abs(a-b) for p,q in zip(v,expected) for a,b in zip(p,q))<1e-7
  faces=[list(poly.vertices) for poly in o.data.polygons];expectedfaces=[list(reversed(f)) for f in k['faces']]
  assert faces==expectedfaces
  assert tuple(joint.location)==tuple(xyz(k['pivot']))
  assert joint.parent==u and o.parent==joint and tuple(o.location)==tuple(xyz(k['center'])-xyz(k['pivot']))
  if n!='Head':
   assert all(abs(float(a)-float(c))<1e-6 for l in o.data.loops for a,c in zip(o.data.uv_layers.active.data[l.index].uv,(k['uvs'][l.vertex_index][0],1-k['uvs'][l.vertex_index][1])))
  parts.append({'part':n,'native_geometry_sha256':digest([k['verts'],k['faces'],k['normals'],k['uvs']]),'joint_suffix':n,'pivot':list(xyz(k['pivot'])),'center_offset':list(o.location),'topology_vertex_count':len(v),'polygon_count':len(faces),'source_uv_unchanged':n!='Head','head_native_misc_projection':n=='Head'})
 fp=digest(parts)
 roster.append({'id':id,'role':identity,'actor_root':prefix,'source_refs':refs,'native_parts':parts,'rig_fingerprint':fp,'actor_scale':scale,'skin':skin,'hair_donor':hair,'hair_tone':haircolor,'wardrobe':role,'witness_misc':misc,'geometry_topology_native_exact':True,'native_pivots_unchanged':True,'no_new_rig_control':True,'historical_approval_not_reused':True})
 actors.append(u)
 print('CAST_NATIVE',id,fp,flush=True)
# Cast proof stage: independent lineup only, no shot movement or narrative camera.
labels=[]
white=mat('Cast slate label','c3c7ce')
for i,(u,info) in enumerate(zip(actors,roster)):
 x,z=u.location.x,u.location.z
 labels.append(text(info['id']+' cast slate',None,(x,-1.1,z-3.04),info['id'],.26,white))
world=b.data.worlds.new('Neutral cast review');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.15,.18,.23,1);world.node_tree.nodes['Background'].inputs[1].default_value=.7;S.world=world
def light(name,typ,loc,energy,aim):
 d=b.data.lights.new(name,typ);d.energy=energy;o=link(b.data.objects.new(name,d));o.location=loc;o.rotation_euler=(V(aim)-o.location).to_track_quat('-Z','Y').to_euler();return d
sun=light('Soft cast key','SUN',(-12,-18,14),2.0,(0,0,0));sun.angle=math.radians(15);sun.use_shadow=True
fill=light('Soft cast fill','SUN',(13,-10,-7),.7,(0,0,0));fill.angle=math.radians(25);fill.use_shadow=True
rim=light('Cast hair rim','SUN',(2,10,10),.65,(0,0,0));rim.angle=math.radians(20);rim.use_shadow=True
camdata=b.data.cameras.new('Cast review camera');camdata.type='ORTHO';cam=link(b.data.objects.new('Cast review camera',camdata));cam.location=(0,-60,0);cam.rotation_euler=(V((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam;camdata.ortho_scale=40
S.render.resolution_x=1320;S.render.resolution_y=2400;S.render.resolution_percentage=100
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=16;S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=-.15;S.view_settings.gamma=1
S.render.image_settings.file_format='PNG';S.render.film_transparent=False;S.render.fps=60;S.frame_start=0;S.frame_end=1
b.context.view_layer.update()
# Verify full grid bounds through actual projection rather than guess camera.
layout=[]
for u,r in zip(actors,roster):
 p=world_to_camera_view(S,cam,u.location)
 assert .06<p.x<.94 and .06<p.y<.94,(r['id'],p)
 layout.append({'id':r['id'],'x':float(p.x),'y':float(p.y)})
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
assert all(im.packed_file for im in misc_cache.values())
S.render.filepath='//cast-proof.png'
OUT.mkdir(exist_ok=True)
(SafeP:=OUT/'cast-native-recovery.blend')
b.ops.wm.save_as_mainfile(filepath=str(SafeP),compress=True)
(OUT/'cast-rig-proof.json').write_text(json.dumps({'upstream_sha':'80a4d152e7f34c38513b5b0d8279552b41dc468f','native_avatar_sha256':sha(SRC/'jax/avatar.json'),'native_stage_sha256':sha(P/'repo/scripts/stage.py'),'native_binder_sha256':sha(P/'repo/lab/v2/face.py'),'asset_version':'PRINCIPAL-RECOVERY-PREFLIGHT-R1','cast':roster,'review_layout':layout,'no_animation_production':True},indent=2))
(OUT/'misc-proof.json').write_text(json.dumps({'native_uv_slope':[sx,sz],'source_archive_sha256':sha(P/'repo/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip'),'misc_entries':miscproof,'native_body_faces_only':True},indent=2))
print('CAST_PREFLIGHT_NATIVE_SAVED',SafeP,flush=True)

"""Fresh actual native FIRSTWORD semantic scene 1, authorized source f0-251.
No rendering in this authoring process. Exact T1 original separate scene retained.
"""
from pathlib import Path
import bpy as b, sys,json,math,hashlib
from math import sin,cos,pi,radians,atan2,sqrt
from mathutils import Vector,Quaternion,Matrix
import numpy as np
R=Path(__file__).resolve().parents[1];repo=R/'repo';OUT=R/'episode/SCENE01-recovery'
sys.path[:0]=[str(repo/'scripts'),str(repo/'lab/v2')]
import stage as st,face
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(n,d): (OUT/n).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def dg(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
assert (OUT/'BUILD1-actual-START-receipt.json').is_file()
assert sha(R/'inputs/T1-original.blend')=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19'
panel=face.open_panel(repo/'out/face')
b.ops.wm.open_mainfile(filepath=str(R/'inputs/T1-original.blend'),use_scripts=False)
base=b.context.scene;b.context.preferences.filepaths.save_version=0
def matrows(o):return [m.name if m else None for m in getattr(o.data,'materials',[])]
def raw_object(o):
 row=[o.name,o.type,o.parent.name if o.parent else None,o.parent_type,o.parent_bone,
      [round(float(x),7) for x in o.location],[round(float(x),7) for x in o.rotation_euler],[round(float(x),7) for x in o.rotation_quaternion],
      [round(float(x),7) for x in o.scale],[[round(float(x),7) for x in a] for a in o.matrix_parent_inverse],matrows(o)]
 if o.type=='MESH':
  row += [dg([[[round(float(x),7) for x in v.co] for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons]])]
 return row
raw0={o.name:dg(raw_object(o)) for o in base.objects};assert len(raw0)==5751
with b.data.libraries.load(str(R/'preflight/FIRSTWORD-cast-R2.blend'),link=False) as (src,dst):dst.scenes=src.scenes
castS=next(s for s in dst.scenes if s is not None and any(o.name=='DAD | R6' for o in s.objects))
S=b.data.scenes.new('FIRSTWORD | SCENE01 recovery D');b.context.window.scene=S
# All original T1 collections remain in canonical base Scene. Episode uses complete physical map except canonical camera/light collection;
# new source-specific lighting/camera only in episode. No original object transforms/deletions/material tweaks.
for c in base.collection.children:
 if c.name!='T0 CAMERAS AND LIGHTS':S.collection.children.link(c)
for o in base.collection.objects:
 if o.type not in ('LIGHT','CAMERA'):S.collection.objects.link(o)
# Temporary CPU-authoring-only collection evaluation skip; restored before native checkpoint/render.
forestlayer=S.view_layers[0].layer_collection.children.get('T0 FACETED FOREST')
if forestlayer:forestlayer.exclude=True
scene_root=b.data.collections.new('FIRSTWORD source-authored family yard');S.collection.children.link(scene_root)
cast_col=b.data.collections.new('FIRSTWORD stable native family cast');S.collection.children.link(cast_col)
prop_col=b.data.collections.new('FIRSTWORD actual licensed 3D props');S.collection.children.link(prop_col)
light_col=b.data.collections.new('FIRSTWORD source lights + camera');S.collection.children.link(light_col)
def anc(o,p):
 while o:
  if o==p:return True
  o=o.parent
 return False
roots={role:b.data.objects['DAD | R6' if role=='Dad' else role] for role in ('Dad','Jax','Mom','Brother')}
for role,root in roots.items():
 for o in castS.objects:
  if anc(o,root) and o.name not in cast_col.objects:cast_col.objects.link(o)
st.S=S;st.A=roots['Dad'];st.C=scene_root;st.cache={};st.mc={};st.B=st.color('100b14');st.W=st.color('ffffff')
O=Vector((-125,14,.68)) # actual open T1 lot between H03/H04; source family plot constructed separately.
def W(p):return O+Vector(p)
def rgb(x):return tuple((int(x[i:i+2],16)/255)**2.2 for i in (0,2,4))
def mkmat(n,h,rough=.65):
 m=b.data.materials.new('FW '+n);m.use_nodes=True;m.diffuse_color=(*rgb(h),1);bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*rgb(h),1);bs.inputs['Roughness'].default_value=rough;return m
def noisy(n,c1,c2,scale,bump=.035):
 m=mkmat(n,c1,.82);nt=m.node_tree;bs=nt.nodes['Principled BSDF'];tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=3.5;tex.inputs['Roughness'].default_value=.72
 coord=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(coord.outputs['Object'],tex.inputs['Vector'])
 ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[0].color=(*rgb(c1),1);ramp.color_ramp.elements[1].position=.79;ramp.color_ramp.elements[1].color=(*rgb(c2),1)
 nt.links.new(tex.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
 bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.23;bu.inputs['Distance'].default_value=bump;nt.links.new(tex.outputs['Fac'],bu.inputs['Height']);nt.links.new(bu.outputs[0],bs.inputs['Normal']);return m
sage=mkmat('source sage wall','96a58f');wood=mkmat('source warm timber','96501d',.62);foundation=mkmat('foundation slate','455d72');block=mkmat('dark slate insets','233745');roof=mkmat('cyan roof slate','17b6e8',.57);roof2=mkmat('cyan eave','0892c5',.64)
frame=mkmat('dark blue frames','394d60');door=mkmat('brown entry','673f28');brass=mkmat('door brass','e9b92d',.45)
chair=mkmat('source maroon chair wood','632436',.68);chair_edge=mkmat('chair seat wood','772c3e',.68)
lawn=noisy('natural granular source lawn','28601f','96ba5b',22,.045)
# Source varied natural lawn texture: combine fine granularity with broad real colour variation, no global grade.
nt=lawn.node_tree;fine=next(n for n in nt.nodes if n.type=='TEX_NOISE');coord=next(n for n in nt.nodes if n.type=='TEX_COORD');ramp=next(n for n in nt.nodes if n.type=='VALTORGB');broad=nt.nodes.new('ShaderNodeTexNoise');broad.inputs['Scale'].default_value=.92;broad.inputs['Detail'].default_value=2;nt.links.new(coord.outputs['Object'],broad.inputs['Vector']);mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.36;nt.links.new(fine.outputs['Fac'],mix.inputs[1]);nt.links.new(broad.outputs['Fac'],mix.inputs[2]);nt.links.new(mix.outputs[0],ramp.inputs[0]);paving=noisy('concrete sidewalk','c5c9c6','d5d6d1',20,.012);curb=mkmat('blue gray curb face','91acba');asphalt=noisy('aggregate asphalt','39495b','9eaab6',13,.038)
glass=mkmat('real warm lit yellow pane','ffdc20',.4);gb=glass.node_tree.nodes['Principled BSDF'];gb.inputs['Emission Color'].default_value=(*rgb('ffe52b'),1);gb.inputs['Emission Strength'].default_value=1.55
def addmesh(name,v,f,mat,col=scene_root):
 me=b.data.meshes.new('FW '+name);me.from_pydata(v,[],f);me.update();o=b.data.objects.new('FW '+name,me);col.objects.link(o);me.materials.append(mat);return o
def box(n,p,d,m,be=.025,rot=0,col=scene_root):
 x,y,z=(q/2 for q in d);v=[(i*x,j*y,k*z) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 o=addmesh(n,v,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m,col);o.location=W(p);o.rotation_euler.x=rot
 if be:
  md=o.modifiers.new('Milled edge bevel','BEVEL');md.width=min(be,min(d)*.25);md.segments=2;md=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def rod(n,a,c,r,m,segments=32):
 a=Vector(a);c=Vector(c);z=(c-a).length
 v=[(r*cos(2*pi*i/segments),r*sin(2*pi*i/segments),k*z/2) for k in [-1,1] for i in range(segments)]
 f=[tuple(range(segments-1,-1,-1)),tuple(range(segments,2*segments))]+[(i,(i+1)%segments,(i+1)%segments+segments,i+segments) for i in range(segments)]
 o=addmesh(n,v,f,m);o.location=W((a+c)/2);o.rotation_euler=(c-a).to_track_quat('Z','Y').to_euler()
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return o
def light(n,t,loc,color,energy,size=1,target=None):
 dat=b.data.lights.new('FW '+n,t);dat.color=rgb(color);dat.energy=energy
 if t=='SUN':dat.angle=radians(size)
 elif t=='AREA':dat.shape='DISK';dat.size=size
 elif t=='POINT':dat.shadow_soft_size=size
 if hasattr(dat,'use_shadow'):dat.use_shadow=True
 o=b.data.objects.new('FW '+n,dat);light_col.objects.link(o);o.location=W(loc)
 if target:o.rotation_euler=(W(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
# Self-authored yard and walk, front road and actual bonded architecture.
box('source granular lawn lot',(0,-.2,-.40),(31,10.8,.80),lawn,0)
box('source curb sidewalk slab',(0,-7.4,-.02),(34,3.8,.31),paving,.018)
box('source curb street side',(0,-9.33,-.22),(34,.38,.41),curb,.024)
box('source asphalt road',(0,-17,-.39),(34,15,.18),asphalt,.008)
pad=box('bounded family pale pad',(6.85,-2.00,.055),(6.75,4.40,.11),paving,.024)
main_y=5.6;back_y=14.5;wx0=-2.70;wx1=3.85;wx2=10.85;wz=5.85;ww=2.45;wh=2.18;ez=9.85
# Full wall with actual window holes, not overlay.
box('main rear wall',(2.65,back_y,ez/2),(23,.43,ez),sage)
for x in (-8.85,14.15):box('main side wall',(x,(main_y+back_y)/2,ez/2),(.43,back_y-main_y,ez),sage)
box('main lower foundation shell',(2.65,(main_y+back_y)/2,.52),(23,back_y-main_y,1.04),foundation,.025)
box('main foundation front cap',(2.65,main_y-.26,1.18),(23,.22,.23),wood,.016)
for ix in range(10):
 x=-7.4+ix*2.23;box('source dark inset %02d'%ix,(x,main_y-.255,.60 if ix%2 else .91),(1.40,.09,.32),block,.008)
def frontwall(a,c,zlo,zhi):
 if c-a>.02 and zhi-zlo>.02:box('actual sage wall section',((a+c)/2,main_y,(zlo+zhi)/2),(c-a,.42,zhi-zlo),sage,.015)
l=-8.85;r=14.15
frontwall(l,r,1.28,wz-wh/2);frontwall(l,r,wz+wh/2,ez)
frontwall(l,wx0-ww/2,wz-wh/2,wz+wh/2);frontwall(wx0+ww/2,wx1-ww/2,wz-wh/2,wz+wh/2);frontwall(wx1+ww/2,wx2-ww/2,wz-wh/2,wz+wh/2);frontwall(wx2+ww/2,r,wz-wh/2,wz+wh/2)
for x in [wx0,wx1,wx2]:
 y=main_y-.29
 for sx in [-1,1]:
  box('rectangular pane jamb',(x+sx*ww/2,y,wz),(.14,.31,wh+.16),frame,.018)
  box('real horizontal window frame',(x,y,wz+sx*wh/2),(ww+.12,.31,.14),frame,.018)
  for sy in [-1,1]:box('real emissive window pane',(x+sx*(ww/4),y+.12,wz+sy*(wh/4)),(ww/2-.13,.055,wh/2-.13),glass,.006)
 box('warm rectangle cross frame horizontal',(x,y-.03,wz),(ww,.22,.12),frame,.01)
 box('warm rectangle cross frame vertical',(x,y-.03,wz),(.12,.22,wh),frame,.01)
 light('actual warm house window point','POINT',(x,main_y-.12,wz),'ffe55f',17,.35)
# Projected left entry wing and physical round lit cross window.
ey=4.38;ex=-6.30
box('entry side wall left',(-9.9,7.5,5.62),(.45,6.25,11.24),sage)
box('entry side wall right',(-3.53,7.5,5.62),(.45,6.25,11.24),sage)
box('entry front sage shell',(ex,ey,5.82),(6.35,.42,11.64),sage,.018)
box('entry front door frame',(ex,ey-.28,2.64),(3.35,.27,5.35),frame,.028)
box('entry physical door leaf',(ex,ey-.44,2.64),(3.04,.14,5.05),door,.03)
rod('entry round door knob',(ex+1.10,ey-.62,2.64),(ex+1.10,ey-.78,2.64),.15,brass)
rod('round dark window bezel',(ex,ey-.35,9.16),(ex,ey-.66,9.16),1.39,door,64)
rod('round real warm pane',(ex,ey-.67,9.16),(ex,ey-.72,9.16),1.18,glass,64)
box('round cross vertical',(ex,ey-.77,9.16),(.16,.10,2.34),door,.012);box('round cross horizontal',(ex,ey-.77,9.16),(2.34,.10,.16),door,.012)
light('actual round entry warm lamp','POINT',(ex,ey-.75,9.16),'ffe55f',16,.28)
for x in [-9.75,-3.14,13.95]:box('source vertical timber post',(x,main_y-.4,5.00),(.45,.38,9.25),wood,.024)
box('source wide orange left pillar',(-3.60,ey-.18,5.50),(1.65,.55,11.0),wood,.025)
# Continuous pitched cyan roofing. Physical slopes with regular planks; borders not protruding into cast.
ridge_y=(main_y+back_y)/2;ridge_z=17.20;front_y=main_y-.85;rear_y=back_y+.8
for side_x in (-8.85,14.15):
 g=addmesh('real source pitched side gable',[(0,main_y,ez),(0,back_y,ez),(0,ridge_y,ridge_z-.1)],[(0,1,2)],sage);g.location=W((side_x,0,0));md=g.modifiers.new('Actual closed gable wall thickness','SOLIDIFY');md.thickness=.38
def slope(n,x,y1,y2,z1,z2,w,mat):
 dy=y2-y1;dz=z2-z1;return box(n,(x,(y1+y2)/2,(z1+z2)/2),(w,sqrt(dy*dy+dz*dz),.48),mat,.034,atan2(dz,dy))
for i in range(17):
 x=-9.10+i*1.51;off=[-.06,.015,.045,-.022][i%4]
 slope('actual cyan front roof plank %02d'%i,x,front_y+off,ridge_y,ez+off*.2,ridge_z,1.48,roof)
 slope('actual cyan rear roof plank %02d'%i,x,ridge_y,rear_y,ridge_z,ez,1.48,roof)
box('continuous roof ridge wood',(2.94,ridge_y,ridge_z+.18),(25.3,.24,.23),wood,.03)
box('continuous cyan front eave',(2.94,front_y,ez-.12),(25.3,.28,.22),roof2,.025)
# Entry gable roof pitched in x axis with short physical overhang across source left.
for sgn in [-1,1]:
 for i in range(5):
  x=ex+sgn*(.42+.70*i);z=12.85-abs(x-ex)*.60
  o=box('entry cyan gable slab',(x,ey-0.36,z),(.80,3.30,.31),roof,.026);o.rotation_euler.y=sgn*radians(25)
# Real chair, native family pose; original body shape and native joint transforms used only.
A=roots['Dad'];A.location=W((0,.1,-.95));A.rotation_euler=(0,0,0)
for p in A.pose.bones:p.matrix_basis.identity()
def bone_rot(n,x=0,y=0,z=0):
 p=A.pose.bones[n];q=p.bone.matrix_local.to_quaternion();p.rotation_mode='QUATERNION';p.rotation_quaternion=q.inverted()@Quaternion((0,0,1),radians(z))@Quaternion((0,1,0),radians(y))@Quaternion((1,0,0),radians(x))@q
for side,sgn in [('Left',-1),('Right',1)]:
 bone_rot(side+' Leg',-96,sgn*3,0)
 bone_rot(side+' Arm',-3,-sgn*6,0)
 bone_rot(side+' Hand',0,0,0)
b.context.view_layer.update()
def bbox(o):
 a=o.evaluated_get(b.context.evaluated_depsgraph_get());return [a.matrix_world@Vector(v) for v in a.bound_box]
def center(o):
 pts=bbox(o);return sum(pts,Vector())/len(pts)
def local(p):return Vector(p)-O
seatZ=2.02;railZ=4.12;railX=2.40;frontLegY=-1.58;backLegY=1.46
seat=box('real maroon chair seat',(0,-.02,seatZ-.11),(4.40,2.98,.23),chair_edge,.055)
for sx in [-1,1]:
 for yy in [frontLegY,backLegY]:box('chair grounded structural leg',(sx*2.11,yy,seatZ*.5),(.27,.38,seatZ),chair,.028)
 box('chair near arm upright',(sx*railX,frontLegY,railZ/2),(.30,.34,railZ),chair,.04)
 box('chair rear arm upright',(sx*railX,backLegY,railZ/2),(.31,.34,railZ),chair,.04)
 box('chair real hand rail',(sx*railX,-.01,railZ),(.63,3.55,.24),chair_edge,.045)
 box('chair side lower brace',(sx*2.11,.0,.55),(.22,3.2,.33),chair,.025)
box('chair lower front cross member',(0,frontLegY,.46),(4.45,.28,.36),chair,.04)
box('chair back lower cross member',(0,backLegY,2.12),(4.40,.26,.34),chair,.03)
box('chair back upper rail',(0,backLegY+.08,5.05),(4.55,.28,.26),chair,.04)
for x in [-1.65,-.83,0,.83,1.65]:box('chair real back slat',(x,backLegY+.08,3.57),(.29,.22,2.8),chair,.025)
# Existing 6 R6 native roles. Root/leg support world exact.
family={'Jax':(-4.30,-1.27,0,78),'Mom':(6.02,-2.55,.11,-16),'Brother':(9.60,-2.20,.11,-16)}
for role,(x,y,z,yaw) in family.items():
 root=roots[role];root.location=W((x,y,z+3*root.scale[0]));root.rotation_euler=(0,0,radians(yaw))
 for part in ['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']:
  jou=b.data.objects[role+' '+part];jou.rotation_mode='XYZ';jou.rotation_euler=(0,0,0)
 if role in ('Mom','Brother'):b.data.objects[role+' Head'].rotation_euler.z=radians(-32 if role=='Mom' else -34)
 b.context.view_layer.update()
# Source Jax one visible near-arm rail touch computed at exact actual native distal pivot.
def distal(role,side):
 j=b.data.objects[role+' '+side+' Arm']
 # existing R6 arm mesh centered at x±.5 and z-.5 relative joint; lower end z-1.5.
 return j.matrix_world@Vector((-.5 if side=='Left' else .5,0,-1.5))
def aim_arm(role,side,target):
 j=b.data.objects[role+' '+side+' Arm'];par=j.parent.matrix_world
 pos=j.matrix_world.translation;v=Vector(target)-pos
 localv=par.to_3x3().inverted()@v
 rest=Vector((-.5 if side=='Left' else .5,0,-1.5))
 j.rotation_mode='QUATERNION';j.rotation_quaternion=rest.rotation_difference(localv)
 b.context.view_layer.update()
 return distal(role,side)
rail_target=W((-railX,-1.53,railZ+.14))
sides=['Left','Right'];jax_side=min(sides,key=lambda k:abs((b.data.objects['Jax '+k+' Arm'].matrix_world.translation-rail_target).length-(1.5**2+.5**2)**.5))
jp=b.data.objects['Jax '+jax_side+' Arm'];q=aim_arm('Jax',jax_side,rail_target)
# Move Jax root minimally along horizontal ray to bring actual existing distal length within rail grip.
roots['Jax'].location+=Vector((rail_target.x-q.x,rail_target.y-q.y,0))
b.context.view_layer.update();q=aim_arm('Jax',jax_side,rail_target)
# Source Mom's near camera-left native arm held diagonally near lower torso, then changes at f212.
mom_side='Left';mj=b.data.objects['Mom '+mom_side+' Arm'];mj.rotation_mode='XYZ';mj.rotation_euler=(radians(-32),radians(-16),radians(4));b.context.view_layer.update()
held_mom=tuple(mj.rotation_euler);mom_target=distal('Mom',mom_side)
# Native Misc binding: original exact binder, packed per-source state, no new face geometry.
face.tracks={'Dad':[(0,8),(164,23)],'Jax':[(0,8)],'Mom':[(0,6),(115,47),(192,18),(224,102)],'Brother':[(0,4),(115,47),(192,29)]}
for r in roots:b.data.objects['R6 | Head' if r=='Dad' else r+' | Head'].active_material_index=0
tex=next((repo/'out/face').rglob('textures/Misc/texture.0001.png')).parent
binder=face.attach((panel[0],panel[1],{i:str(tex/f'texture.{i:04}.png') for i in range(1,141)}))
def node(role):
 head=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'];m=head.data.materials[0];ps=m.node_tree.nodes['Principled BSDF'];return next(l.from_node for l in m.node_tree.links if l.to_node==ps and l.to_socket.name=='Base Color')
misc_manifest={r:[] for r in roots}
for f in sorted(set(x for tr in face.tracks.values() for x,_ in tr)):
 binder(f)
 for r,tr in face.tracks.items():
  idx=next(i for x,i in reversed(tr) if x<=f);im=node(r).image
  if not misc_manifest[r] or misc_manifest[r][-1]['native_misc_index']!=idx:misc_manifest[r].append({'first':f,'native_misc_index':idx,'actual_packed_image':im.name,'source_atlas_sha256':sha(tex/f'texture.{idx:04}.png')})
  if not im.packed_file:im.pack()
  im.use_fake_user=True
binder(0)
# Actual licensed imports via native Blender; preserve GLB topology, apply physical local coordinate normalization.
def import_actual(name,path):
 before=set(b.data.objects)
 b.ops.import_scene.gltf(filepath=str(path))
 imported=[o for o in b.data.objects if o not in before]
 meshes=[o for o in imported if o.type=='MESH'];assert len(meshes)==1
 o=meshes[0];world=o.matrix_world.copy();o.data.transform(world);o.parent=None;o.matrix_world=Matrix.Identity(4)
 for c in list(o.users_collection):c.objects.unlink(o)
 prop_col.objects.link(o)
 for q in imported:
  if q!=o:b.data.objects.remove(q,do_unlink=True)
 o.name='FW actual CC0 '+name
 return o
def normalize(o,dims,axes=None):
 verts=np.array([tuple(v.co) for v in o.data.vertices],dtype=float)
 if axes is not None:verts=verts@axes
 mi=verts.min(0);ma=verts.max(0);ctr=(mi+ma)/2;new=(verts-ctr)*np.array(dims)/np.maximum(ma-mi,1e-7)
 for v,p in zip(o.data.vertices,new):v.co=p
 o.data.update();return new
bird=import_actual('Blue Chick',R/'inputs/assets/bird_chick.glb')
normalize(bird,(.47,.53,.57))
# Palette recolor original source chick yellow to blue while retaining orange beak and dark eyes.
bm=bird.data.materials[0];pnode=next(n for n in bm.node_tree.nodes if n.type=='TEX_IMAGE')
im=pnode.image;pix=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(pix);ar=pix.reshape(-1,4);h=(ar[:,0]>.72)&(ar[:,1]>.39)&(ar[:,1]<.94)&(ar[:,2]<.46)&(ar[:,0]-ar[:,1]>.02)
# Existing Blender image pixels scene linear or source gamma depending input, hue selection tuned to actual GLB.
h|=((ar[:,0]>.68)&(ar[:,1]>.44)&(ar[:,0]>ar[:,1])&(ar[:,1]>ar[:,2]*1.4)&(ar[:,2]<.52))
ar[h,:3]=np.column_stack((ar[h,0]*.065,ar[h,1]*.78,ar[h,0]*.96))
ni=b.data.images.new('FW CC0 chick blue recolored original atlas',im.size[0],im.size[1],alpha=True);ni.pixels.foreach_set(ar.ravel());ni.update();ni.pack();pnode.image=ni
web=import_actual('Quaternius cobweb',R/'inputs/assets/web.glb')
# Orient original tangled web broad local X/Z in front of Dad.
arr=np.array([tuple(v.co) for v in web.data.vertices]);cov=np.cov((arr-arr.mean(0)).T);_,v=np.linalg.eigh(cov)
axis=np.column_stack((v[:,2],v[:,0],v[:,1]));normalize(web,(2.04,.19,2.09),axis)
web.data.materials.clear();web.data.materials.append(mkmat('source blue-gray web','8daec4',.68))
web_thick=web.modifiers.new('Source strand readable same topology','DISPLACE');web_thick.strength=.018;web_thick.mid_level=0
slide=import_actual('Mint slide',R/'inputs/assets/slide.glb')
arr=np.array([tuple(v.co) for v in slide.data.vertices]);_,v=np.linalg.eigh(np.cov((arr-arr.mean(0)).T));ax=np.column_stack((v[:,1],v[:,2],v[:,0]))
if np.linalg.det(ax)<0:ax[:,0]*=-1
normalize(slide,(.47,.87,.22),ax)
# Preserve actual CC0 scan UV/normal/diffuse shape detail; recolor actual diffuse to source blue.
sm=slide.data.materials[0];nt=sm.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
link=next((l for l in nt.links if l.to_node==bs and l.to_socket.name=='Base Color'),None)
if link:
 srcsock=link.from_socket;nt.links.remove(link);bw=nt.nodes.new('ShaderNodeRGBToBW');nt.links.new(srcsock,bw.inputs[0])
 ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.04;ramp.color_ramp.elements[0].color=(*rgb('12539a'),1);ramp.color_ramp.elements[1].position=.65;ramp.color_ramp.elements[1].color=(*rgb('298feb'),1);nt.links.new(bw.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
else:bs.inputs['Base Color'].default_value=(*rgb('137adb'),1)
bs.inputs['Roughness'].default_value=.65
# Source actual Mom knit: same wardrobe UV/material and body mesh, local subtle source texture relief.
for objname in ('Mom | Torso','Mom | Left Arm','Mom | Right Arm'):
 m=b.data.objects[objname].data.materials[0];tt=m.node_tree;bb=tt.nodes['Principled BSDF'];co=tt.nodes.new('ShaderNodeTexCoord');noise=tt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=53;noise.inputs['Detail'].default_value=3;tt.links.new(co.outputs['Object'],noise.inputs['Vector']);bu=tt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.19;bu.inputs['Distance'].default_value=.012;tt.links.new(noise.outputs['Fac'],bu.inputs['Height']);tt.links.new(bu.outputs[0],bb.inputs['Normal'])
# Camera fit via exact source/manual actual landmark table. Physically coherent world and no body rescaling.
dadhead=b.data.objects['R6 | Head'];dad_center=local(center(dadhead));hair=b.data.objects.get('Pal Hair | 63690008')
hairtop=max(local(v).z for v in bbox(hair)) if hair else dad_center.z+.86
birdpos=Vector((dad_center.x,dad_center.y-.12,hairtop+.287));webpos=Vector((dad_center.x,dad_center.y-.79,dad_center.z-.08))
bird.location=W(birdpos);bird.rotation_euler.z=0;web.location=W(webpos);slide.location=mom_target+Vector((0,0,-.36))
b.context.view_layer.update()
def headlocal(role):return local(center(b.data.objects[role+' | Head']))
def feetlocal(role):
 root=roots[role];return Vector((root.location.x-O.x,root.location.y-O.y-.02,.11 if role in ('Mom','Brother') else 0))
armmeshL=b.data.objects.get('Left Arm | sculpt');armmeshR=b.data.objects.get('Right Arm | sculpt')
larm=local(center(armmeshL));rarm=local(center(armmeshR));dl=min(local(z).x for z in bbox(armmeshL));dr=max(local(z).x for z in bbox(armmeshR))
P={'DL':Vector((dl,larm.y,dad_center.z-1.48)),'DR':Vector((dr,rarm.y,dad_center.z-1.48)),'W0':Vector((wx0,main_y-.34,wz)),'D':dad_center,'B':birdpos,'CL':Vector((-railX,frontLegY,0)),'CR':Vector((railX,frontLegY,0)),'J':headlocal('Jax'),'JF':feetlocal('Jax'),'M':headlocal('Mom'),'MF':feetlocal('Mom'),'BR':headlocal('Brother'),'BF':feetlocal('Brother'),'W1':Vector((wx1,main_y-.34,wz)),'W2':Vector((wx2,main_y-.34,wz)),'R':Vector((ex,ey-.70,9.16)),'E':Vector((1,front_y,ez)),'PL':Vector((3.48,-4.20,.11)),'PN':Vector((6.85,-4.20,.11)),'CV':Vector((5.35,-9.33,-.4)),'SW':Vector((5.35,-5.55,.13))}
srcnotes=json.load(open(R/'preflight/SCENE01-source-camera-recovery-notes.json'))
n2=json.load(open(R/'source/S002-source-notes.json'));n3=json.load(open(R/'source/S003-source-notes.json'));n45=json.load(open(R/'source/scene01-context/scene01-source-camera-landmarks.json'))
groups=[]
def wa(key,t,w=1):return (key,t,w)
g1=[]
for r in srcnotes['S001']['samples']:
 g1.append((r['f'],[wa('D',r['Dad_head'],4),wa('B',r['bird'],1.4),wa('CL',r['chair_front_L'],2),wa('CR',r['chair_front_R'],2),wa('J',r['Jax_head'],1.3),wa('R',r['round_glass_center'],.8),wa('DL',[.315+.00045*r['f'],None],2.7),wa('DR',[.907+.0010*r['f'],None],2.7)]))
groups.append(g1);g2=[]
for r in n2['source_samples']:
 g2.append((r['ordinal'],[wa('D',r['dad_head_approx'],4),wa('B',r['bird'],1.4),wa('CL',r['chair_front_feet'][0],2),wa('CR',r['chair_front_feet'][1],2),wa('DL',[.12,None],3),wa('DR',[.76+.0009*(r['ordinal']-61),None],3),wa('W0',[.32,.40],1.2),wa('W1',[.84,.40],1.2),wa('R',[-.19,None],.8),wa('M',[1.34,None],1.6)]))
groups.append(g2);g3=[]
for r in n3['source_samples_approx_normalized_top_left']:
 ca=r['chair_front_feet'];g3.append((r['ordinal'],[wa('D',r['Dad_head_center'],3),wa('B',r['bird_center'],1),wa('DL',[.125-.0004*(r['ordinal']-115),None],2),wa('DR',[.55-.0003*(r['ordinal']-115),None],2),wa('CL',[ca[0],ca[2]],1.6),wa('CR',[ca[1],ca[2]],1.6),wa('M',r['Mom_head_center'],3),wa('MF',[None,r['Mom_feet_y']],2),wa('BR',r['Brother_head_center'],1.8),wa('W1',r['first_rectangular_pane_center'],1),wa('W2',r['second_pane_center_estimate'],.8),wa('SW',[None,r['sidewalk_front_lawn_boundary_y']],1),wa('CV',[None,r['road_curb_bottom_y']],.7)]))
groups.append(g3);g4=[]
for r in n45['S004']['anchors']:
 aa=[wa('D',r['dad_head'],3.8),wa('DL',[.24-.0018*(r['f']-158),None],2.1),wa('DR',[.68+.0026*(r['f']-158),None],2.1),wa('CL',r['chair_front_l'],1.5),wa('CR',r['chair_front_r'],1.5),wa('J',r['jx_head'],1.2),wa('W1',r['window1'],.75),wa('W2',r['window2'],.7),wa('E',[None,r['roof_eave_v']],.5)]
 if r['f']<=166:aa.append(wa('B',r['bird'],.9))
 if 'mom_feet' in r:aa.append(wa('MF',r['mom_feet'],1))
 g4.append((r['f'],aa))
groups.append(g4);g5=[]
for r in n45['S005']['anchors']:
 aa=[wa('M',r['mom_head'],4),wa('MF',r['mom_feet'],3),wa('BR',r['bro_head'],2.6),wa('BF',r['bro_feet'],2)]
 if 'window_left' in r:aa.extend([wa('W1',r['window_left'],1),wa('W2',r['window_right'],1),wa('PN',[None,r['pad_near_v']],.7),wa('SW',[None,r['sidewalk_top_v']],.7),wa('CV',[None,r['curb_bottom_v']],1)])
 g5.append((r['f'],aa))
groups.append(g5)
# q = camera eye (local x,y,z), horizontal yaw/pitch, log lens/32. Projection actual physical camera sensor fit.
def axes(q):
 ang,up=q[3:5];fw=np.array([sin(ang)*cos(up),cos(ang)*cos(up),sin(up)]);rt=np.array([cos(ang),-sin(ang),0]);uv=np.cross(rt,fw);return fw,rt,uv
def proj(p,q):
 fw,rt,uv=axes(q);r=np.asarray(p)-q[:3];d=max(.04,np.dot(r,fw));k=math.exp(q[5]);return np.array([.5+k*np.dot(r,rt)/(d*9/16),.5-k*np.dot(r,uv)/d])
def initial(eye,target,lens):
 d=np.array(target)-np.array(eye);return np.array([*eye,atan2(d[0],d[1]),atan2(d[2],sqrt(d[0]**2+d[1]**2)),math.log(lens/32)])
init=[initial((-5.0,-16.5,6.3),(-1.0,0,4.7),31),initial((-1.0,-16.5,6.0),(1.0,0,4.3),31),initial((2.5,-23.0,6.2),(3.4,0,4.8),31),initial((.2,-18.0,5.8),(.8,0,4.3),29),initial((6.8,-17.0,.85),(6.9,-1,3.4),31)]
limits=[([-11,-26,4.8,.10,-.29,math.log(20/32)],[-1.5,-10,7.6,.58,.14,math.log(50/32)]),([-5,-28,4.7,-.15,-.30,math.log(20/32)],[3,-10,7.4,.38,.14,math.log(50/32)]),([-3,-38,4.5,-.17,-.27,math.log(20/32)],[8,-16,7.5,.36,.12,math.log(50/32)]),([-3,-30,4.5,-.20,-.28,math.log(20/32)],[4,-10,7.2,.30,.15,math.log(50/32)]),([1,-29,.25,-.16,-.15,math.log(20/32)],[11,-9,2.30,.43,.28,math.log(50/32)])]
def residual(q,marks,prior):
 z=[]
 for k,t,w in marks:
  pp=proj(P[k],q)
  for ax in (0,1):
   if t[ax] is not None:z.append((pp[ax]-t[ax])*w)
 # Weak priors keep source physical camera from degenerating. Wide/low source shot allowed low eye.
 z += list((q-prior)*np.array([.012,.006,.085,.12,.055,.055]))
 return np.array(z)
def solve(q,marks,prior,limit):
 q=q.copy();lam=.002
 lo=np.array(limit[0]);hi=np.array(limit[1])
 for j in range(75):
  rr=residual(q,marks,prior);J=[]
  for k in range(6):
   t=q.copy();eps=1e-4 if k>=3 else .001;t[k]+=eps;J.append((residual(t,marks,prior)-rr)/eps)
  J=np.stack(J,axis=1)
  step=np.linalg.solve(J.T@J+lam*np.eye(6),-J.T@rr)
  cand=np.clip(q+step,lo,hi)
  if np.linalg.norm(residual(cand,marks,prior))<np.linalg.norm(rr):
   q=cand;lam=max(lam*.72,1e-7)
  else:lam=min(lam*2.5,5e4)
  if np.linalg.norm(step)<1e-5:break
 return q
camdat=b.data.cameras.new('FW source exact camera');cam=b.data.objects.new('FW source exact camera',camdat);light_col.objects.link(cam);camdat.sensor_fit='VERTICAL';camdat.sensor_height=32;S.camera=cam;cam.rotation_mode='QUATERNION'
cam_samples={};solved=[]
for i,gg in enumerate(groups):
 prior=init[i];tvals=[]
 for f,marks in gg:
  q=solve(prior,marks,prior,limits[i]);tvals.append((f,q));prior=q
  solved.append({'ordinal':f,'camera_params':q.tolist(),'actual_predicted':{k:proj(P[k],q).tolist() for k,_,_ in marks},'source_marks':marks,'score':float(np.linalg.norm(residual(q,marks,q)))})
 for f in range(tvals[0][0],tvals[-1][0]+1):
  q=np.array([np.interp(f,[a for a,_ in tvals],[q[k] for _,q in tvals]) for k in range(6)]);cam_samples[f]=q
assert list(sorted(cam_samples))==list(range(252))
def ray_point(q,uv,plane_y):
 fw,rt,up=axes(q);k=math.exp(q[5]);v=fw+rt*((uv[0]-.5)*(9/16)/k)+up*((.5-uv[1])/k)
 t=(plane_y-q[1])/max(.03,v[1]);return Vector(q[:3]+t*v)
for f,q in cam_samples.items():
 fw,rt,up=axes(q);cam.location=W(q[:3]);cam.rotation_quaternion=Vector(fw).to_track_quat('-Z','Y');camdat.lens=32*math.exp(q[5]);cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f);camdat.keyframe_insert(data_path='lens',frame=f)
# Real sun & fill, real contact/directional shadows. No global frame grading.
sun=light('source natural sun','SUN',(-10,-15,16),'fff6eb',1.92,4,(0,0,0))
light('source open sky face fill','AREA',(1,-8,10),'fff3e4',450,11,(0,0,3.5))
light('source localized facade bounce','AREA',(4,2.1,5.8),'fff3de',64,6,(4,main_y,4.5))
world=b.data.worlds.new('FW source sky');world.use_nodes=True;nt=world.node_tree;nt.nodes['Background'].inputs[0].default_value=(*rgb('58b7e2'),1);nt.nodes['Background'].inputs[1].default_value=.90;S.world=world
# Source temporal property ownership. All physical actors stay planted. Same source slide/web/bird objects throughout.
prop_data=json.load(open(R/'source/scene01-context/scene01-source-prop-pixel-track.json'))
sp={x['ordinal']:x['source_blue_visible']['centroid'] for x in prop_data['slide_frames'] if x.get('source_blue_visible')}
bp={}
for x in prop_data.get('bird_frames',[]):
 v=x.get('source_blue_visible') or x.get('blue_visible') or x.get('bird_blue_candidate')
 if isinstance(v,dict) and 'centroid' in v:bp[x['ordinal']]=v['centroid']
# Reliable visual bird path from exact source anchors (actual last visible182).
bird_keys=[(166,(.449,.316)),(169,(.444,.302)),(173,(.418,.291)),(176,(.31,.235)),(180,(.156,.176)),(182,(-.02,.13)),(183,(-.20,.08))]
web_keys=[(170,(.445,.430)),(174,(.445,.45)),(176,(.445,.49)),(178,(.445,.55)),(180,(.445,.65)),(182,(.445,.71)),(184,(.445,.77)),(186,(.413,.834)),(191,(.4302,.9031))]
def interp(keys,f):return [float(np.interp(f,[x[0] for x in keys],[x[1][i] for x in keys])) for i in range(2)]
for o in [bird,web,slide]:o.rotation_mode='QUATERNION'
# Original web asset flatten shape key, not new mesh, source first lawn contact f186.
web.shape_key_add(name='Original actual web');flat=web.shape_key_add(name='Source ground flatten')
for i,v in enumerate(web.data.vertices):flat.data[i].co.y*=.26
held_slide=None;lastslide=None;groundslide=None;track=[]
for f in range(252):
 S.frame_set(f);q=cam_samples[f]
 if f<=211:
  mj.rotation_mode='XYZ';mj.rotation_euler=held_mom
 else:mj.rotation_mode='XYZ';mj.rotation_euler=(0,0,0)
 mj.keyframe_insert(data_path='rotation_euler',frame=f);b.context.view_layer.update()
 p=local(distal('Mom',mom_side))
 # Actual slide geometry's long axis local Y maps along downward native cuff axis; grip top of shoe touches hand.
 if f<=221:
  if f<=211:rot=Quaternion((1,0,0),radians(88))@Quaternion((0,0,1),radians(-18))
  else:
   a=(f-212)/9;rot=Quaternion((1,0,0),radians(80-28*a))@Quaternion((0,1,0),radians(15*a))
  top=rot@Vector((0,.43,0));loc=p-top
  # Use continuous same hand-relative physical offset; source holder state unchanged until exact f222.
  slide.location=W(loc);slide.rotation_quaternion=rot;lastslide=(loc.copy(),rot.copy())
 elif f<=229:
  a=(f-221)/8
  loc=lastslide[0].copy();target=ray_point(q,sp.get(f,[.29,.64]),p.y-.30)
  loc.x=(1-a)*loc.x+a*target.x;loc.y=lastslide[0].y-.16*a;loc.z=(1-a*a)*lastslide[0].z+.20*a*a
  rot=lastslide[1].slerp(Quaternion((0,0,1),radians(-35)),min(1,a))
  if f==229:
   loc.z=.11+.12;groundslide=loc.copy()
  slide.location=W(loc);slide.rotation_quaternion=rot
 else:
  if groundslide is None:groundslide=Vector((p.x-.5,p.y-.15,.23))
  slide.location=W((groundslide.x,groundslide.y,.11+.11));slide.rotation_quaternion=Quaternion((0,0,1),radians(-35))
 if f<=166:bird.location=W(birdpos);bird.rotation_quaternion=Quaternion((0,0,1),0)
 elif f<=182:
  uv=interp(bird_keys,f);target=ray_point(q,uv,birdpos.y-.14);a=min(1,(f-166)/4);bird.location=W(birdpos.lerp(target,a));bird.rotation_quaternion=Quaternion((0,0,1),radians(-18*(f-166)))
 else:bird.location=W((-7.7,birdpos.y,11.2));bird.rotation_quaternion=Quaternion((0,0,1),radians(-95))
 if f<=169:web.location=W(webpos);web.rotation_quaternion=Quaternion((0,0,1),0);flat.value=0
 elif f<=185:
  uv=interp(web_keys,f);target=ray_point(q,uv,webpos.y-.10);a=min(1,(f-169)/4);loc=webpos.lerp(target,a)
  web.location=W(loc);web.rotation_quaternion=Quaternion((1,0,0),radians(5+(f-170)*4.6));flat.value=0
 else:
  if f==186:
   target=ray_point(q,interp(web_keys,f),-2.10);webground=Vector((target.x,-2.12,.115))
  web.location=W(webground);web.rotation_quaternion=Quaternion((1,0,0),radians(90));flat.value=1
 if f>=229:
  b.context.view_layer.update();slide.location.z+=W((0,0,.11)).z-min(a.z for a in bbox(slide))
 if f>=186:
  b.context.view_layer.update();web.location.z+=W((0,0,.001)).z-min(a.z for a in bbox(web))
 for o in [bird,web,slide]:
  o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_quaternion',frame=f)
 flat.keyframe_insert(data_path='value',frame=f)
 track.append({'ordinal':f,'source_pts':f*256,'actual_native_Mom_grip_side':mom_side,'Mom_native_distal':list(distal('Mom',mom_side)),'Jax_native_distal':list(distal('Jax',jax_side)),'chair_rail_target':list(rail_target),'actual_slide_center':list(slide.location),'actual_bird_center':list(bird.location),'actual_web_center':list(web.location),'slide_state':'held' if f<=221 else 'release/fall' if f<=228 else 'pad_contact','bird_state':'perched' if f<=166 else 'departure_visible' if f<=182 else 'off camera source exit','web_state':'face' if f<=169 else 'fall' if f<=185 else 'lawn'})
# Set native linear interpolation only for per-frame authored keys. Source exact hard cuts at camera frames (no interpolated output).
for o in list(roots.values())+[mj,cam,camdat,bird,web,slide,web.data.shape_keys]:
 if o and o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
S.frame_start=0;S.frame_end=251;S.render.fps=60;S.render.fps_base=1
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.taa_render_samples=8;S.eevee.use_shadows=True
S.render.resolution_x=540;S.render.resolution_y=960;S.render.resolution_percentage=100;S.render.film_transparent=False;S.render.image_settings.file_format='PNG';S.render.filepath='//raw.png'
S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0;S.view_settings.gamma=1
if forestlayer:forestlayer.exclude=False
S.frame_set(0);binder(0);b.context.view_layer.update()
for im in b.data.images:
 if im.source in ('FILE','GENERATED') and im.users and not im.packed_file:
  try:im.pack()
  except RuntimeError:raise
raw1={o.name:dg(raw_object(o)) for o in base.objects};assert raw0==raw1
dump('scene-D-map-preservation.json',{'canonical_original_file_sha256':sha(R/'inputs/T1-original.blend'),'canonical_scene_name':base.name,'original_objects':len(raw0),'raw_rest_before_sha256':dg(raw0),'raw_rest_after_sha256':dg(raw1),'equal_original_raw_mesh_transforms_materials':raw0==raw1,'episode_only_new_collection':scene_root.name,'episode_links_complete_original_geometry':True,'canonical_camera_lights_not_in_episode':'Original scene remains complete; dedicated episode source camera and lighting only.','episode_world_origin':list(O)})
dump('scene-D-native-misc-track.json',{'original_binder_sha256':sha(repo/'lab/v2/face.py'),'tracks':misc_manifest,'actual_native_dad_bones':list(A.data.bones.keys()),'root_ids':{r:roots[r].name for r in roots}})
dump('scene-D-camera-solve.json',{'source_exact_ordinal_range':[0,251],'physical_landmarks_local':{k:list(v) for k,v in P.items()},'source_camera_anchors_solved':solved,'source_camera_per_frame':{str(f):q.tolist() for f,q in cam_samples.items()}})
dump('scene-D-native-prop-track.json',{'actual_native_source_clock':'PTS n*256 @1/15360','rows':track,'native_props':{o.name:{'vertices':len(o.data.vertices),'polygons':len(o.data.polygons)} for o in [bird,web,slide]},'source_T1_sha':sha(R/'inputs/T1-original.blend'),'actual_licensed_model_sha256':{n:sha(R/f'inputs/assets/{n}.glb') for n in ['bird_chick','web','slide']},'source_seating_note':'Actual initial chair seat height and native joints authoring; visual + reopen contact/architecture checks must be done after real render. Not self approved.'})
dump('scene-D-build-record.json',{'actual_scene_name':S.name,'source_frames':252,'episode_root_positions':{r:list(o.location) for r,o in roots.items()},'native_jax_rail_gap_initial':(distal('Jax',jax_side)-rail_target).length,'source_actor_hold_native_misc':misc_manifest,'scene_global_shadows':S.eevee.use_shadows,'scene_real_lights':[o.name for o in light_col.objects if o.type=='LIGHT'],'original_t1_unchanged':True,'private_START_receipt_sha256':sha(OUT/'BUILD1-actual-START-receipt.json')})
b.ops.wm.save_as_mainfile(filepath=str(OUT/'FIRSTWORD-SCENE01-native-D.blend'),compress=True)
print('NATIVE WHOLE SCENE D SAVED. No actual rendered frame yet.',OUT/'FIRSTWORD-SCENE01-native-D.blend',flush=True)

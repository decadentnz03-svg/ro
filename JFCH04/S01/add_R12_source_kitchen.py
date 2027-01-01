"""Owner-selected source-visible kitchen clock/cupboards, same native materials; no render."""
import bpy,hashlib,json,math
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;src=p/'JFCH04_S01_native.blend';H=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert H(src)=='92e47e5eba34c78d8e1c1ab1eab6afb59f9151e6708df9f97320e73281e4db3e'
s=bpy.context.scene;O=bpy.data.objects;kit=bpy.data.collections['House 01 • kitchen'];cam=O['Jax / empty fridge']; mats=bpy.data.materials
cam.data.lens=43;cam.rotation_euler=(Vector((3.95,-.6,2.6))-cam.location).to_track_quat('-Z','Y').to_euler()
new=[];resized=[]
def relink(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 kit.objects.link(o);new.append(o.name);return o
def box(n,loc,dim,mat,bev=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mats[mat])
 if bev:
  mod=o.modifiers.new('Practical native edge','BEVEL');mod.width=min(bev,min(dim)/4);mod.segments=2;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return relink(o)
def disc(n,loc,r,depth,mat):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=depth,location=loc,rotation=(0,math.pi/2,0));o=bpy.context.object;o.name=n;o.data.materials.append(mats[mat]);return relink(o)
# Source room should not have a visible open stage edge; same kitchen floor/ceiling material and z.
for name in ['House 01 • kitchen / floor','House 01 • kitchen / white ceiling','House 01 • kitchen / rear wall','House 01 • kitchen / upper wall closure']:
 o=O.get(name)
 if not o:continue
 old=list(o.dimensions);o.scale.x*=14.8/old[0];bpy.context.view_layer.update();resized.append({'name':name,'old_dimensions':old,'new_dimensions':list(o.dimensions)})
wall=box('House 01 • kitchen / right wall source context',(7.32,-.05,3.75),(.24,10.9,7.5),'warm plaster',0)
# Visible source red ring clock, same generic native materials, attached to actual right wall.
cy=.35;cz=6.30
disc('Kitchen wall clock / scarlet outer rim',(7.13,cy,cz),.68,.14,'scarlet')
disc('Kitchen wall clock / porcelain dial',(7.025,cy,cz),.585,.08,'porcelain white')
disc('Kitchen wall clock / dark center pin',(6.965,cy,cz),.045,.035,'charcoal')
# Hands on dial plane. Source clock contextual not story cue; simple analog indication.
for n,a,L in [('hour',-1.10,.29),('minute',.56,.43)]:
 dy=-math.sin(a);dz=math.cos(a)
 ob=box('Kitchen wall clock / '+n+' hand',(6.966,cy+dy*L/2,cz+dz*L/2),(.026,.06,L),'charcoal',.008);ob.rotation_euler.x=a
# Shape language consistent existing source blue cupboards and slate kitchen worktop.
ucy=-1.92;ucz=6.12
box('Kitchen upper cupboard / native blue carcass',(6.92,ucy,ucz),(.50,2.32,1.44),'kitchen sage-blue')
for i in [-1,1]:
 yy=ucy+i*.56
 box('Kitchen upper cupboard / blue door '+('L' if i<0 else 'R'),(6.635,yy,ucz),(.095,1.10,1.34),'kitchen sage-blue',.028)
 box('Kitchen upper cupboard / handle '+('L' if i<0 else 'R'),(6.555,ucy+i*.16,ucz-.35),(.08,.09,.26),'satin appliance',.015)
lcy=-1.88
box('Kitchen right counter / blue lower carcass',(6.82,lcy,1.08),(.76,2.68,2.16),'kitchen sage-blue')
box('Kitchen right counter / slate worktop',(6.76,lcy,2.21),(.91,2.84,.16),'slate',.03)
for i in [-1,1]:
 yy=lcy+i*.66
 box('Kitchen right counter / blue door '+('L' if i<0 else 'R'),(6.405,yy,1.10),(.09,1.26,2.05),'kitchen sage-blue')
 box('Kitchen right counter / small handle '+('L' if i<0 else 'R'),(6.345,lcy+i*.19,1.70),(.075,.09,.24),'satin appliance',.012)
# Scope code only. Physical source retest later before video.
s.frame_set(149);bpy.context.view_layer.update()
(p/'R12-kitchen-context-delta.json').write_text(json.dumps({'scope':'Owner asked visible source cupboard/clock after R11 board. Source-context hardware only, same existing material palette and unchanged character rigs/poses/face. New attached side wall and floor/ceiling span only, no full art PASS. Slight final camera zoom-out lens43 to match source actor framing.','previous_native_sha256':H(src),'new_objects':new,'resized_architecture':resized,'source_reference_ordinal':296,'camera':{'position':list(cam.location),'rotation':list(cam.rotation_euler),'lens':cam.data.lens}},indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.filepaths.file_preview_type='NONE';s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True,relative_remap=False)

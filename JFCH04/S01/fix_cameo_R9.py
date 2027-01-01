"""Owner-approved R9 source-scope correction. Blender native data only; no rendering."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=Path(__file__).resolve().parent
donor=Path(sys.argv[sys.argv.index('--')+1]); di=Path(sys.argv[sys.argv.index('--')+2])
assert hashlib.sha256((p/'JFCH04_S01_native.blend').read_bytes()).hexdigest()=='6adf8c6bfb791410a82ecff18241de38116ac6578b3f9ebead53bee3785c2c51'
s=bpy.context.scene;cast=bpy.data.collections['Cast / native identities'];bath=bpy.data.collections['House 02 • bathroom']; props=bpy.data.collections['Hero props']
window=[o for o in bath.objects if 'window' in o.name.lower()];assert len(window)==6,[o.name for o in window]
window_delta=[]
for o in window:
 old=list(o.location);o.location.x-=.35;window_delta.append({'object':o.name,'old':old,'new':list(o.location)})
parts=json.loads(di.read_text())['actors']['Brother']['parts'];names=[v['object'] for v in parts]
assert set(names).isdisjoint(bpy.data.objects.keys())
with bpy.data.libraries.load(str(donor),link=False) as (src,dst):
 assert set(names)<=set(src.objects);dst.objects=list(names)
for o in dst.objects:
 cast.objects.link(o);o.animation_data_clear()
B=bpy.data.objects['Brother'];B.rotation_mode='XYZ';B.rotation_euler=(0,0,-.2)
B.location=(4.92,-4.20,2.76)
for o in B.children:
 if o.type=='EMPTY':o.rotation_mode='XYZ';o.rotation_euler=(0,0,0)
arm=bpy.data.objects['Brother Left Arm'];arm.rotation_euler=(0,1.12,0)
head=bpy.data.objects['Brother Head'];head.rotation_euler=(.03,0,.08)
# Preserve original exact all donor mesh/texture/pivots and .92 scale.
bpy.context.view_layer.update()
# Generic small curved banana solid beside the hand. Geometry explicitly physically attached to the same arm.
anchor=bpy.data.objects.new('Brother banana semantic anchor',None);props.objects.link(anchor);anchor.parent=arm;anchor.location=(-.02,0,-1.38)
anchor.rotation_euler=(0,-1.12,0)
bpy.context.view_layer.update();anchor_matrix=anchor.matrix_world.copy();anchor.parent=None;anchor.matrix_world=anchor_matrix
banana_mat=bpy.data.materials.new('R9 Banana / peel golden yellow');banana_mat.diffuse_color=(.94,.64,.035,1);banana_mat.use_nodes=True;banana_mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.94,.64,.035,1)
stem_mat=bpy.data.materials.new('R9 Banana / brown tip');stem_mat.diffuse_color=(.15,.075,.015,1)
# Short curved spindle tube with tapered radial profile. Palm-side tip around intended hand point.
verts=[];faces=[];N=12;R=10
for i in range(N):
 t=i/(N-1);c=Vector((.12*math.sin(math.pi*t),0,-.32*t));r=.045*(.28+.72*math.sin(math.pi*t)**.5)
 for j in range(R):
  a=2*math.pi*j/R;verts.append(tuple(c+Vector((r*math.cos(a),r*math.sin(a),0))))
for i in range(N-1):
 for j in range(R):faces.append((i*R+j,i*R+(j+1)%R,(i+1)*R+(j+1)%R,(i+1)*R+j))
faces += [tuple(reversed(range(R))),tuple(range((N-1)*R,N*R))]
m=bpy.data.meshes.new('Banana native peel mesh');m.from_pydata(verts,[],faces);m.update()
ob=bpy.data.objects.new('Brother banana / peel',m);props.objects.link(ob);ob.parent=anchor;ob.data.materials.append(banana_mat);ob.data.materials.append(stem_mat)
for j,poly in enumerate(ob.data.polygons):poly.use_smooth=j<len(faces)-2;poly.material_index=int(j>=len(faces)-2)
# No visible cameo until source cut n118. Banana is source visible only after n135; stays same held prop.
def vis(o,flag,f):
 o.hide_render=not flag;o.keyframe_insert(data_path='hide_render',frame=f)
for o in [B,*B.children_recursive]:
 vis(o,False,1);vis(o,True,119)
for o in [anchor,ob]:
 vis(o,False,1);vis(o,True,136)
# Offstage body position avoids collector false comparisons before the actual source cut.
pos=B.location.copy();B.location=(25,90,pos.z);B.keyframe_insert(data_path='location',frame=1);B.keyframe_insert(data_path='location',frame=118);B.location=pos;B.keyframe_insert(data_path='location',frame=119)
for o in [B,*B.children_recursive,anchor,ob]:
 if o.animation_data and o.animation_data.action:
  for f in o.animation_data.action.fcurves:
   for k in f.keyframe_points:k.interpolation='CONSTANT'
s.frame_set(149);bpy.context.view_layer.update()
def screen(o):
 return [[float(v) for v in world_to_camera_view(s,s.camera,o.matrix_world@Vector(c))] for c in o.bound_box]
proof={'previous_native_sha256':'6adf8c6bfb791410a82ecff18241de38116ac6578b3f9ebead53bee3785c2c51','donor_native_sha256':hashlib.sha256(donor.read_bytes()).hexdigest(),'window_delta':window_delta,'unchanged_existing_actors':'Dad and Redhead no edits','brother_original_objects':[v['object'] for v in parts],'brother_location':list(pos),'brother_scale':list(B.scale),'source_scope':'n118..148 partial cropped right-edge Brother; n135..148 banana evidence','screen_n148':{o.name:screen(o) for o in [bpy.data.objects['Brother | Head'],bpy.data.objects['Brother | Left Arm'],ob]}}
(p/'R9-narrow-delta.json').write_text(json.dumps(proof,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'JFCH04_S01_native.blend'),compress=True)

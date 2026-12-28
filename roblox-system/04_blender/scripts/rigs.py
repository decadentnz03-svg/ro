"""Blocky R6 từ gói gốc. Không thực thi Python từ blend tải về."""
import bpy,math
from mathutils import Vector,Matrix
from common import ROOT,collection,relocate,material,bbox,ground
FK=('Head','Upperarm.L','Lowerarm.L','Hand.L','Upperarm.R','Lowerarm.R','Hand.R','Upperleg.L','Lowerleg.L','Foot.L','Upperleg.R','Lowerleg.R','Foot.R')
def fix_driver_links(arm):
 # Rig gốc đã đổi phiên bản Blender; FK không cần các điều khiển Fancy Feet/Wrists.
 # Chỉ bỏ driver bị lỗi trên bản import cá nhân, không ghi đè hay phân phối file rig nguồn.
 for block in [arm,arm.data]:
  if not block.animation_data:continue
  for f in list(block.animation_data.drivers):
   if f.data_path in ['bones["Front.L"].hide','bones["Front.R"].hide','pose.bones["Hand.R"].constraints["Transformation"].influence']:
    try: block.driver_remove(f.data_path,f.array_index)
    except TypeError:block.driver_remove(f.data_path)
 for side in ('L','R'):
  b=arm.pose.bones.get('Front.'+side)
  if b:b.bone.hide=True
  b=arm.pose.bones.get('Hand.'+side)
  if b and b.constraints.get('Transformation'):b.constraints['Transformation'].influence=0
  for part in ('Arm','Leg'):
   b=arm.pose.bones[part+' Settings.'+side];b['IK/FK Switch']=0
def import_rig(name,where,heading=180,shirt='#ed823c',pants='#26394b',skin='#dca475',face='Cheerful Grin.png',height=1.78):
 p=next((ROOT/'local/import/rigs').rglob('Starter_Blocky_Rig.blend'),None)
 fp=next((ROOT/'local/import/faces').rglob(face),None)
 if p is None or fp is None:raise FileNotFoundError('Chạy studio.py import 4 ZIP gốc (không chép bản sửa).')
 with bpy.data.libraries.load(str(p)) as (src,dst):dst.collections=['Starter Blocky Rig']
 c=dst.collections[0];c.name='Actor • '+name;bpy.context.scene.collection.children.link(c)
 arm=next(o for o in c.all_objects if o.type=='ARMATURE');arm.name='Rig • '+name
 missing=set(FK)-set(arm.pose.bones.keys())
 if missing:raise ValueError('Thiếu xương '+str(missing))
 arm.scale=(height/5.1,)*3;arm.rotation_euler.z=math.radians(heading);arm.location=where
 fix_driver_links(arm)
 top=material(name+' | Áo',shirt);bot=material(name+' | Quần',pants);sk=material(name+' | Da',skin)
 for o in c.all_objects:
  if o.type!='MESH' or o.hide_render:continue
  o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(bot if 'Leg' in o.name else top if o.name.startswith('Torso') else sk)
 bpy.context.view_layer.update()
 # Face plane on +Y, follows Head via Armature modifier.
 mesh=bpy.data.meshes.new('Mặt • '+name);mesh.from_pydata([(.51,.602,3.93),(-.51,.602,3.93),(-.51,.602,4.95),(.51,.602,4.95)],[],[(0,1,2,3)]);mesh.update();uv=mesh.uv_layers.new(name='FaceUV')
 for loop in mesh.loops:uv.data[loop.index].uv=[(0,0),(1,0),(1,1),(0,1)][loop.vertex_index]
 fo=bpy.data.objects.new('Mặt • '+name,mesh);c.objects.link(fo);fo.parent=arm;mod=fo.modifiers.new('Theo đầu','ARMATURE');mod.object=arm;fo.vertex_groups.new(name='Head').add(list(range(4)),1,'REPLACE')
 mat=material(name+' | '+face,'#ffffff');nodes=mat.node_tree.nodes;t=nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(fp),check_existing=True);pr=nodes.get('Principled BSDF')
 mat.node_tree.links.new(t.outputs['Color'],pr.inputs['Base Color']);mat.node_tree.links.new(t.outputs['Alpha'],pr.inputs['Alpha']);mat.surface_render_method='DITHERED';mesh.materials.append(mat)
 return arm,fo,c
def face_key(face_obj,png,frame):
 # Change material index with constant interpolation; original PNGs stay local.
 p=next((ROOT/'local/import/faces').rglob(png),None)
 if p is None:raise FileNotFoundError(png)
 m=material(face_obj.name+' | '+png,'#ffffff');t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p),check_existing=True);pr=m.node_tree.nodes.get('Principled BSDF')
 m.node_tree.links.new(t.outputs['Color'],pr.inputs['Base Color']);m.node_tree.links.new(t.outputs['Alpha'],pr.inputs['Alpha']);m.surface_render_method='DITHERED'
 face_obj.data.materials.append(m)
 idx=len(face_obj.data.materials)-1
 # keyed polygon index is supported on Blender meshes (material_index).
 for poly in face_obj.data.polygons:
  poly.material_index=idx;poly.keyframe_insert(data_path='material_index',frame=frame)
 action=face_obj.data.animation_data.action
 for fc in action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
def pose(arm,frame,values=None,location=None,constant=False):
 values=values or {}
 for n in FK:
  pb=arm.pose.bones[n];pb.rotation_mode='XYZ';pb.rotation_euler=tuple(math.radians(v) for v in values.get(n,(0,0,0)));pb.keyframe_insert('rotation_euler',frame=frame,group=n)
 if location is not None:arm.location=location;arm.keyframe_insert('location',frame=frame,group='Root')
 action=arm.animation_data.action
 for curve in action.fcurves:
  for k in curve.keyframe_points:
   if abs(k.co.x-frame)<.001:k.interpolation='CONSTANT' if constant else 'BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
def idle(arm,start,last,phase=0.0,base_pose=None):
 # Tuyệt đối không key ở frame sau cuối shot (cut tiếp theo).
 if last<start:raise ValueError('shot rỗng')
 frames=sorted(set([start,last]+list(range(start+6,last,6))))
 for f in frames:
  t=(f-start)/24+phase;vals=dict(base_pose or {});drift={'Head':(2.5*math.sin(t*2.2),6*math.sin(t*1.2),1.4*math.cos(t*1.3)),'Upperarm.L':(2*math.sin(t*2.1),0,3),'Upperarm.R':(-2*math.sin(t*2.1),0,-3)}
  for n,delta in drift.items():vals[n]=tuple(a+b for a,b in zip(vals.get(n,(0,0,0)),delta))
  pose(arm,f,vals)
def attach_prop(arm,obj,bone='Hand.R'):
 bpy.context.view_layer.update();world=obj.matrix_world.copy();obj.parent=arm;obj.parent_type='BONE';obj.parent_bone=bone;bpy.context.view_layer.update();obj.matrix_world=world;bpy.context.view_layer.update()

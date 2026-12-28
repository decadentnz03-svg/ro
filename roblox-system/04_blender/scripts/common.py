import bpy, math, os
from pathlib import Path
from mathutils import Matrix,Vector,Euler
ROOT=Path(__file__).resolve().parents[2];AS=ROOT/'04_blender/assets';OUT=ROOT/'05_output'
def collection(name):
 c=bpy.data.collections.get(name)
 if c is None:c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c)
 return c
def relocate(o,c):
 for old in list(o.users_collection):old.objects.unlink(o)
 c.objects.link(o)
def gltf(uid,collection_name,scale=1.0):
 """Only import audited glTF assets. Freeze source world transforms; keep source names."""
 from pathlib import Path
 p=next((AS/'sketchfab'/uid/'model').rglob('*.gltf'),None) or next((AS/'sketchfab'/uid/'model').rglob('*.glb'),None)
 if p is None:raise FileNotFoundError(uid+' chưa được tải bằng fetch_assets.py')
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p));bpy.context.view_layer.update()
 items=[o for o in bpy.data.objects if o not in before];meshes=[o for o in items if o.type=='MESH'];c=collection(collection_name)
 transforms={o:(o.parent.name if o.parent else o.name, o.matrix_world.copy()) for o in meshes}
 for o,(name,mat) in transforms.items():
  o.name=collection_name+' • '+name;o.parent=None;o.matrix_world=Matrix.Scale(scale,4)@mat;relocate(o,c)
 for o in items:
  if o.type!='MESH':bpy.data.objects.remove(o,do_unlink=True)
 bpy.context.view_layer.update()
 return meshes
def bbox(objs):
 vs=[o.matrix_world@Vector(v) for o in objs for v in o.bound_box]
 return Vector([min(v[i] for v in vs) for i in range(3)]),Vector([max(v[i] for v in vs) for i in range(3)])
def ground(x,y,z_start=25,collection_name=None):
 """Return actual ground Z from ray casting. Never assume a constant Z."""
 s=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get();origin=Vector((x,y,z_start));down=Vector((0,0,-1))
 if collection_name is not None:
  coll=bpy.data.collections.get(collection_name)
  if coll is None:raise ValueError('Missing ground collection '+collection_name)
  heights=[]
  for ob in coll.all_objects:
   if ob is None or ob.type!='MESH':continue
   ev=ob.evaluated_get(deps);inv=ev.matrix_world.inverted_safe()
   ray=(inv.to_3x3()@down).normalized()
   hit,loc,norm,_=ev.ray_cast(inv@origin,ray,distance=1000)
   if hit:
    wp=ev.matrix_world@loc;wn=(inv.to_3x3().transposed()@norm).normalized()
    if wp.z<=z_start+.001 and wn.z>.12:heights.append(wp.z)
  if heights:return max(heights)
  raise ValueError(f'Không tìm thấy sàn trong {collection_name} tại ({x},{y}).')
 for _ in range(64):
  hit,loc,n,_,obj,_=s.ray_cast(deps,origin,down,distance=60)
  if not hit:raise ValueError(f'Không tìm thấy sàn tại ({x},{y}).')
  if n.z>.12 and (collection_name is None or any(c.name==collection_name for c in obj.users_collection)):return loc.z
  origin=loc+down*.015
 raise ValueError('Quá nhiều lớp chắn raycast.')
def move_to(objs,at,height=None):
 lo,hi=bbox(objs);center=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));factor=height/(hi.z-lo.z) if height else 1
 mat=Matrix.Translation(Vector(at))@Matrix.Scale(factor,4)@Matrix.Translation(-center)
 for o in objs:o.matrix_world=mat@o.matrix_world
 bpy.context.view_layer.update()
def camera(name,eye,target,lens=36):
 s=bpy.context.scene;data=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,data);collection('Cameras').objects.link(ob);ob.location=eye;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();data.lens=lens;data.clip_start=.05;data.clip_end=200
 return ob
def camera_clear(camera,target,skip_collections=()):
 deps=bpy.context.evaluated_depsgraph_get();v=Vector(target)-camera.location
 origin=camera.location.copy();u=v.normalized();distance=v.length
 for _ in range(32):
  hit,loc,_,_,ob,_=bpy.context.scene.ray_cast(deps,origin,u,distance=distance)
  if not hit:return True
  if (Vector(target)-loc).length < .04:return True
  if any(c.name in skip_collections for c in ob.users_collection):
   origin=loc+u*.02;distance=(Vector(target)-origin).length
   if distance<.04:return True
   continue
  return False
 return False
def lm(h):
 h=h.lstrip('#')
 def f(v):return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
 return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def material(name,hex,rough=.72):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=lm(hex);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;return m
def cube(n,size,at,mat=None,coll='Set Dressing'):
 bpy.ops.mesh.primitive_cube_add(size=1,location=at);o=bpy.context.object;o.name=n;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);relocate(o,collection(coll));bpy.context.view_layer.update()
 if mat:o.data.materials.append(mat)
 return o

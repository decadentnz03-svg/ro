"""Dựng phố từ model CC-BY thật (không dùng các khối giả nhà trong prototype)."""
import bpy,math
from mathutils import Vector,Matrix
from common import collection,relocate,gltf,bbox,ground,move_to,cube,material,ROOT,AS
STREET='200fc33b8a2b4da98e71590feeb255a8';PROPS='8013d8e6af4645d1a7c3d5b24054bfc8';TREE='9d14f5bc63d94f49b23e94128bf797c0'
def anchors():
 # x/y nơi đặt chân. Chiều cao đo qua raycast thật. Sàn mẫu model được thu nhỏ 0.018.
 points={'hero':(-.8,-2.7),'friend':(1.0,-1.4),'vendor':(-1.15,-.1),'street_center':(0,0),'street_far':(-.2,4.8),'wait':(1.15,3.7)}
 result={}
 for k,(x,y) in points.items():
  result[k]=[x,y,ground(x,y,z_start=2,collection_name='01 • Phố gốc')+.015]
  ob=bpy.data.objects.new('Anchor • '+k,None);collection('Mốc quay').objects.link(ob);ob.location=result[k];ob.empty_display_size=.25
 return result
def tree_scatter(points):
 objs=gltf(TREE,'Asset • Decor Tree')
 if not objs:raise ValueError('Tree không có mesh')
 # Join mesh source, áp dụng tỷ lệ; origin ở gốc cây, Geometry Nodes chỉ instance vào điểm.
 move_to(objs,(0,0,0),3.0)
 for o in bpy.context.selected_objects:o.select_set(False)
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();tree=bpy.context.object
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 tree.name='Decor Tree • nguồn instance';tree.location=(-500,-500,-100);tree.select_set(False)
 mesh=bpy.data.meshes.new('Điểm trồng');mesh.from_pydata(points,[],[]);mesh.update()
 ob=bpy.data.objects.new('Cây phố • Geometry Nodes',mesh);collection('03 • Thảm thực vật').objects.link(ob)
 ng=bpy.data.node_groups.new('Scatter trees • source CC-BY','GeometryNodeTree');ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 inp=ng.nodes.new('NodeGroupInput');out=ng.nodes.new('NodeGroupOutput');info=ng.nodes.new('GeometryNodeObjectInfo');info.inputs['Object'].default_value=tree;info.inputs['As Instance'].default_value=True
 ins=ng.nodes.new('GeometryNodeInstanceOnPoints');ng.links.new(inp.outputs['Geometry'],ins.inputs['Points']);ng.links.new(info.outputs['Geometry'],ins.inputs['Instance']);ng.links.new(ins.outputs['Instances'],out.inputs['Geometry'])
 mod=ob.modifiers.new('Instance cây trên điểm','NODES');mod.node_group=ng
 return ob
def original_props():
 objs=gltf(PROPS,'02 • Đạo cụ phố')
 # Crop pack into named individual props from CC-BY model, don't keep asset display grid.
 subsets={'bench':['Wood Bench_36','Bench Support_37'],'light':['Street Light_54'],'post':['Post Box_55'],'hydrant':['Fire Hydrant_52']}
 locations={'bench':(1.75,3.5,.85),'light':(-1.7,4.0,3.2),'post':(-1.6,-1.1,1),'hydrant':(1.5,-3.5,.66)}
 chosen=set();placed={}
 for tag,names in subsets.items():
  items=[o for o in objs if any(n in o.name for n in names)]
  if not items:raise RuntimeError('Không tìm thấy '+tag+' trong prop pack.')
  x,y,h=locations[tag];z=ground(x,y,z_start=2,collection_name='01 • Phố gốc')
  move_to(items,(x,y,z),h);chosen.update(items);placed[tag]=items
 for o in objs:
  if o not in chosen:bpy.data.objects.remove(o,do_unlink=True)
 return placed
def build_world():
 street=gltf(STREET,'01 • Phố gốc',.018)
 for o in street:
  o['source_asset']=STREET
 p=original_props()
 marks=anchors()
 pts=[]
 for x,y in [(-2.0,-7.3),(2.1,7.8),(-2.0,9.0),(2.0,-8.2)]:
  try:pts.append((x,y,ground(x,y,z_start=2,collection_name='01 • Phố gốc')))
  except ValueError:raise
 tree=tree_scatter(pts)
 return marks,p

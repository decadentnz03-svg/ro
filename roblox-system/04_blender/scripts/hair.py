import bpy,json
from mathutils import Vector,Matrix
from common import AS,material
B=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
def attach_hair(arm,coll,ident):
 target=AS/'roblox/hair'/str(ident);rec=json.loads((target/'hair.json').read_text())
 att=rec['attachment'];M=Matrix(att['rot']).inverted_safe();offset=Vector(rec['offset']);scale=Vector(rec['scale']);center=Vector((0,0,4.43+.6))
 pos=[center+B@(M@(Vector((p[0]*scale.x,p[1]*scale.y,p[2]*scale.z))+offset-Vector(att['pos']))) for p in rec['vertices']]
 me=bpy.data.meshes.new(rec['name']);me.from_pydata(pos,[],rec['faces']);me.update();uv=me.uv_layers.new(name='RobloxHairUV')
 for loop in me.loops:uv.data[loop.index].uv=rec['uvs'][loop.vertex_index]
 for p in me.polygons:p.use_smooth=True
 o=bpy.data.objects.new(rec['name'],me);coll.objects.link(o);o.parent=arm;mod=o.modifiers.new('Head transform','ARMATURE');mod.object=arm;o.vertex_groups.new(name='Head').add(list(range(len(pos))),1,'REPLACE')
 m=material(rec['name'],'#ffffff',.55);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(target/'texture.png'),check_existing=True);pr=m.node_tree.nodes.get('Principled BSDF');m.node_tree.links.new(t.outputs['Color'],pr.inputs['Base Color']);m.node_tree.links.new(t.outputs['Alpha'],pr.inputs['Alpha']);m.surface_render_method='DITHERED';me.materials.append(m);return o

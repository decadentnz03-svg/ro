"""Classic skin -> pants -> shirt layering and official 585×559 RbxTemplate UV projection."""
import bpy
from mathutils import Vector
from common import AS,lm,material
TORSO={'R':(165,74,64,128),'F':(231,74,128,128),'L':(361,74,64,128),'B':(427,74,128,128),'U':(231,8,128,64),'D':(231,204,128,64)}
RIGHT={'L':(19,355,64,128),'B':(85,355,64,128),'R':(151,355,64,128),'F':(217,355,64,128),'U':(217,289,64,64),'D':(217,485,64,64)}
LEFT={'F':(308,355,64,128),'L':(374,355,64,128),'B':(440,355,64,128),'R':(506,355,64,128),'U':(308,289,64,64),'D':(308,485,64,64)}
def project_uv(o,arm,part):
 # Rest pose world -> arm-local; rig faces +Y, +Z up; UV independent of later animation.
 transform=arm.matrix_world.inverted()@o.matrix_world;norm_m=transform.to_3x3().inverted_safe().transposed()
 vv=[transform@v.co for v in o.data.vertices];lo=Vector([min(v[i] for v in vv) for i in range(3)]);hi=Vector([max(v[i] for v in vv) for i in range(3)]);span=[max(1e-6,hi[i]-lo[i]) for i in range(3)]
 mapping=TORSO if part=='torso' else RIGHT if part=='right' else LEFT
 uv=o.data.uv_layers.get('RbxTemplate') or o.data.uv_layers.new(name='RbxTemplate')
 for poly in o.data.polygons:
  n=norm_m@poly.normal;axis=max(range(3),key=lambda i:abs(n[i]));face=('R' if n.x>0 else 'L') if axis==0 else ('F' if n.y>0 else 'B') if axis==1 else ('U' if n.z>0 else 'D')
  xx,yy,w,h=mapping[face]
  for loop in poly.loop_indices:
   c=vv[o.data.loops[loop].vertex_index];x,y,z=[min(1,max(0,(c[i]-lo[i])/span[i])) for i in range(3)]
   u,v={'F':(1-x,1-z),'B':(x,1-z),'R':(y,1-z),'L':(1-y,1-z),'U':(1-x,y),'D':(1-x,1-y)}[face]
   uv.data[loop].uv=((xx+.6+u*(w-1.2))/585,1-(yy+.6+v*(h-1.2))/559)
 return uv
def layered(name,skin,ids):
 m=material(name,skin);n=m.node_tree.nodes;l=m.node_tree.links;pr=n.get('Principled BSDF');rgb=n.new('ShaderNodeRGB');rgb.outputs[0].default_value=lm(skin);ck=rgb.outputs[0];uv=n.new('ShaderNodeUVMap');uv.uv_map='RbxTemplate'
 for ident in ids:
  path=AS/'roblox'/f'{ident}.png'
  if not path.is_file():raise FileNotFoundError(path.name+' cần tải fetch_roblox.py')
  image=n.new('ShaderNodeTexImage');image.image=bpy.data.images.load(str(path),check_existing=True);image.extension='CLIP';l.new(uv.outputs['UV'],image.inputs['Vector'])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(image.outputs['Alpha'],mix.inputs[0]);l.new(ck,mix.inputs[1]);l.new(image.outputs['Color'],mix.inputs[2]);ck=mix.outputs[0]
 l.new(ck,pr.inputs['Base Color']);return m
def apply(arm,coll,skin,shirt,pants):
 bpy.context.view_layer.update()
 for o in coll.all_objects:
  if o.type!='MESH' or o.hide_render:continue
  n=o.name
  if not ('Torso' in n or 'Arm' in n or 'Leg' in n):continue
  part='torso' if 'Torso' in n else 'right' if 'Right' in n else 'left'
  project_uv(o,arm,part);ids=[pants,shirt] if part=='torso' else [shirt] if 'Arm' in n else [pants]
  o.data.materials.clear();o.data.materials.append(layered(n+' official Roblox',skin,ids))

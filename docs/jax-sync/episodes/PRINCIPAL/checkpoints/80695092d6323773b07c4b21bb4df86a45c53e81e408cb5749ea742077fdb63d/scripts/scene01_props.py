"""Preflight-only recovered source-specific special 3D props, no episode animation or set.
Functions reusable when whole Scene01 receives actual authorization."""
import bpy as b
import math
from mathutils import Vector
def mat(name,hex,rough=.5,metal=0):
 h=tuple(int(hex[i:i+2],16)/255 for i in (0,2,4));lin=tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in h)
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*lin,1)
 p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*lin,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Specular IOR Level'].default_value=.24
 return m
def empty(name,loc=(0,0,0),parent=None):
 o=b.data.objects.new(name,None);b.context.scene.collection.objects.link(o);o.parent=parent;o.location=loc;return o
def mesh(name,pts,faces,parent,loc,material,bevel=.025):
 m=b.data.meshes.new(name);m.from_pydata(pts,[],faces);m.update()
 o=b.data.objects.new(name,m);b.context.scene.collection.objects.link(o);o.parent=parent;o.location=loc;m.materials.append(material)
 if bevel:
  mod=o.modifiers.new('Source soft edge','BEVEL');mod.width=bevel;mod.segments=3;o.modifiers.new('Prop normals','WEIGHTED_NORMAL')
 return o
def box(name,parent,loc,dim,material,bevel=.025):
 x,y,z=(q/2 for q in dim)
 v=[(sx*x,sy*y,sz*z) for sz in [-1,1] for sy in [-1,1] for sx in [-1,1]]
 f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
 return mesh(name,v,f,parent,loc,material,bevel)
def create_clipper():
 root=empty('P-CLIPPER')
 black=mat('Clipper matte black housing','13171f',.52);edge=mat('Clipper dark collar','3d4a57',.55);silver=mat('Clipper silver comb teeth','9ca6ab',.42,.5)
 # Source taper: narrow handle/base, broad blade neck, dark rectangular faceted shape.
 v=[]
 for z,w,d in [(-.46,.41,.27),(.23,.66,.31),(.41,.64,.29)]:
  v.extend([(sx*w/2,sy*d/2,z) for sy in [-1,1] for sx in [-1,1]])
 f=[(0,2,3,1),(8,9,11,10)]
 for a in [0,4]:
  for i,j in [(0,1),(1,3),(3,2),(2,0)]:f.append((a+i,a+j,a+4+j,a+4+i))
 mesh('Clipper tapered housing',v,f,root,(0,0,0),black,.045)
 box('Clipper top dark-gray collar',root,(0,0,.395),(.66,.33,.14),edge,.026)
 box('Clipper silver blade base',root,(0,-.015,.465),(.65,.295,.070),silver,.012)
 for j in range(8):
  box('Clipper silver tooth '+str(j+1),root,((j-3.5)*.077,-.018,.519),(.054,.27,.083),silver,.009)
 box('Clipper switch',root,(0,-.165,.03),(.16,.027,.15),edge,.013)
 root['grip_local']='(0,0,-.16)';root['cutting_edge_local']='(0,0,.555)';root['source_ordinals']='0–129';root['source_causal_mom_hand']='same existing Mom native Left Arm, do not invent wrist';return root
def blob_lobe(parent,name,loc,scale,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=18,radius=1)
 o=b.context.object;o.name=name;o.parent=parent;o.location=loc;o.scale=scale;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def create_gum():
 root=empty('P-GUM')
 pink=mat('Pink chewed gum','e85da5',.53)
 blob=empty('P-GUM blob only',(0,0,0),root)
 blob_lobe(blob,'Gum big irregular lobe',(0,0,0),(.40,.25,.26),pink)
 blob_lobe(blob,'Gum small lobe',(-.29,-.018,.106),(.205,.19,.175),pink)
 blob_lobe(blob,'Gum joined irregular lobe',(.21,.035,-.08),(.223,.19,.205),pink)
 d=b.data.curves.new('Gum stretched tail','CURVE');d.dimensions='3D';d.bevel_depth=.088;d.bevel_resolution=4;d.resolution_u=12;d.materials.append(pink)
 s=d.splines.new('POLY');points=[(-.29,0,.08),(-.47,-.04,-.20),(-.62,-.07,-.45),(-.87,-.08,-.75),(-1.10,-.07,-1.05)]
 s.points.add(4)
 for i,(p,co) in enumerate(zip(s.points,points)):p.co=(*co,1);p.radius=[1.05,1,.85,.63,.34][i]
 tail=b.data.objects.new('P-GUM separate tapered strand',d);b.context.scene.collection.objects.link(tail);tail.parent=root;root['source_tail_release_ordinal']=79;root['source_hair_blob_flight_range']='97–112 without tail';return root,blob,tail
if __name__=='__main__':
 from pathlib import Path
 import json,hashlib
 P=Path(__file__).resolve().parents[1];O=P/'preflight/props'
 b.ops.wm.read_factory_settings(use_empty=True);clip=create_clipper();gum,blob,tail=create_gum();clip.location=(1.65,0,0);gum.location=(-.9,0,.5)
 # No scene camera/environment or animation in asset checkpoint; only local 3D props.
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(O/'scene01-special-props.blend'),compress=True)
 a=[{'id':'P-CLIPPER','root':clip.name,'mesh_parts':sum(1 for o in clip.children_recursive if o.type=='MESH'),'silver_teeth':sum(1 for o in clip.children if o.name.startswith('Clipper silver tooth')),'source_grip':clip['grip_local'],'cutting_edge':clip['cutting_edge_local']},{'id':'P-GUM','root':gum.name,'blob_mesh_parts':sum(1 for o in blob.children if o.type=='MESH'),'separate_deformable_curve':tail.name,'curve_points':len(tail.data.splines[0].points),'source_release':79,'source_hair_blob_flight':'97–112; remove tail, move only blob with original hair'}]
 (O/'prop-native-proof.json').write_text(json.dumps({'native_asset_only':True,'production_scene_not_built':True,'props':a},indent=2))
 print('NATIVE_PROP_PREFLIGHT',a,flush=True)

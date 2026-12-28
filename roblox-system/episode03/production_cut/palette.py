"""Biến thể cục bộ của tài sản tải thật: tint ít theo instance, giữ albedo, normal, roughness, alpha; không đổi grade toàn ảnh."""
import bpy
def tint_instances(parts):
 swatches={'shop':[(1.09,.98,.89,1)],'row':[(.85,.97,1.02,1),(1.09,.97,.85,1),(.97,1.03,.91,1)],'tent':[(.68,1.04,1.04,1)],'stall':[(1.06,.92,.76,1)]}
 clones={};n=0
 for kind,colors in swatches.items():
  base=parts.P.get(kind)
  if not base:continue
  instances=sorted((o for o in bpy.context.scene.objects if o.instance_collection==base),key=lambda o:tuple(o.location))
  for j,root in enumerate(instances):
   c=colors[j%len(colors)];key=(kind,c)
   if key not in clones:
    group=bpy.data.collections.new('Décor teinté • '+kind+str(j));mats={};clones[key]=group
    for ob in base.objects:
     cp=ob.copy();group.objects.link(cp)
     if cp.type!='MESH':continue
     for slot in cp.material_slots:
      mat=slot.material
      if not mat or not mat.use_nodes:continue
      if mat not in mats:
       ma=mat.copy();ma.name=mat.name+' / '+kind+' ton '+str(j);mats[mat]=ma;n+=1;pr=ma.node_tree.nodes.get('Principled BSDF')
       if pr:
        soc=pr.inputs['Base Color'];li=ma.node_tree.links
        if soc.links:
         old=soc.links[0].from_socket;mix=ma.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.62;mix.inputs[2].default_value=c;li.new(old,mix.inputs[1]);li.new(mix.outputs[0],soc)
      slot.link='OBJECT';slot.material=mats[mat]
   root.instance_collection=clones[key]
 return n

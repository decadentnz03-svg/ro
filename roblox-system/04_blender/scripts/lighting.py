import bpy,math
from mathutils import Vector
from common import AS,collection
LOOKS={
 'bright':{'label':'A • Bright game','sun':4.8,'color':(1,.86,.74),'ambient':.8,'exposure':.45,'sky_angle':-.6,'tone':'AgX - Medium High Contrast'},
 'natural':{'label':'B • Natural / hoàng hôn','sun':5.1,'color':(1,.64,.36),'ambient':.48,'exposure':.35,'sky_angle':-.6,'tone':'AgX - Medium High Contrast'},
 'film':{'label':'C • Film mood / bí ẩn','sun':1.35,'color':(.48,.65,1),'ambient':.18,'exposure':-.18,'sky_angle':.6,'tone':'AgX - High Contrast'}}
def look(style):
 s=bpy.context.scene;cfg=LOOKS[style]
 for ob in list(collection('Lighting').all_objects):
  if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
 world=bpy.data.worlds.new('Poly Haven • Kloppenheim 06 Pure Sky');s.world=world;world.use_nodes=True;n=world.node_tree.nodes;n.clear();l=world.node_tree.links
 env=n.new('ShaderNodeTexEnvironment');p=AS/'polyhaven/kloppenheim_06_puresky/kloppenheim_06_puresky.hdr';env.image=bpy.data.images.load(str(p),check_existing=True)
 tex=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeMapping');mapping.inputs['Rotation'].default_value[2]=cfg['sky_angle'];l.new(tex.outputs['Generated'],mapping.inputs['Vector']);l.new(mapping.outputs['Vector'],env.inputs['Vector'])
 bg=n.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=cfg['ambient'];l.new(env.outputs['Color'],bg.inputs['Color']);w=n.new('ShaderNodeOutputWorld');l.new(bg.outputs['Background'],w.inputs['Surface'])
 sun=bpy.data.lights.new('Sun • aligned approx sky','SUN');sun.energy=cfg['sun'];sun.color=cfg['color'];sun.angle=math.radians(.35);ob=bpy.data.objects.new(sun.name,sun);collection('Lighting').objects.link(ob);ob.rotation_euler=tuple(map(math.radians,(34,-52,-38)))
 for mat in bpy.data.materials:
  if not mat.use_nodes or not mat.node_tree:continue
  ns=mat.node_tree.nodes;lk=mat.node_tree.links
  pr=next((n for n in ns if n.type=='BSDF_PRINCIPLED'),None)
  if not pr:continue
  base=pr.inputs['Base Color']
  if not base.is_linked:continue
  sat=ns.get('Guide Look Saturation')
  if sat is None:
   src=base.links[0].from_socket;sat=ns.new('ShaderNodeHueSaturation');sat.name='Guide Look Saturation';lk.new(src,sat.inputs['Color']);lk.new(sat.outputs['Color'],base)
  sat.inputs['Saturation'].default_value={'bright':1.07,'natural':.76,'film':.52}[style]
 s.view_settings.view_transform='AgX';s.view_settings.look=cfg['tone'];s.view_settings.exposure=cfg['exposure']
 # Low energy practicals, stronger in mystery look.
 for n,pt in enumerate([(-2.3,4,2.5),(2.1,-1.8,2.1),(-1.7,-3.3,2.9)]):
  d=bpy.data.lights.new('Practical %02d'%n,'POINT');d.energy=30 if style!='film' else 75;d.color=(1,.53,.22);d.shadow_soft_size=.35;ob=bpy.data.objects.new(d.name,d);collection('Lighting').objects.link(ob);ob.location=pt
def actor_lights(actor,eye,target,style):
 # Shot-specific light rig. Link where the render engine supports linking.
 around=Vector(target);view=(Vector(eye)-around).normalized();side=view.cross(Vector((0,0,1))).normalized()
 for role,offset,energy,col in [('KEY',view*2+side*2+Vector((0,0,2.5)),180,(1,.85,.68)),('FILL',view*2-side*2+Vector((0,0,1)),80,(.68,.78,1)),('RIM',-view*2+Vector((0,0,2.2)),130,(1,.64,.35))]:
  d=bpy.data.lights.new(actor.name+' '+role,'AREA');d.energy=energy;d.color=col;d.shape='DISK';d.size=2;ob=bpy.data.objects.new(d.name,d);collection('Lighting').objects.link(ob);ob.location=around+offset;ob.rotation_euler=(around-ob.location).to_track_quat('-Z','Y').to_euler();ob['light_link_target']=actor.name
  # Light linking is supported for Cycles in Blender 4.3, EEVEE support varies.
  if hasattr(ob,'light_linking'):
   try:ob.light_linking.receiver_collection=actor
   except (TypeError,AttributeError):pass

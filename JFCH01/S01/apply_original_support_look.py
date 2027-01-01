"""Same original source-role material design on active scene and genuine neutral actor-only donor.
No new rig/mesh/UV/hair, no source face pixels/atlas. Canonical family and other roles untouched.
"""
import bpy,sys,hashlib,json
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];art=Path(args[0]);out=Path(args[1]);mode=args[2]
assert mode in ('scene','donor')
src=Path(bpy.data.filepath);mft=json.loads((art/'original-art-manifest.json').read_text());O=bpy.data.objects
roots={'Grandma':'FR01.Grandma','Uncle':'FR01.Uncle','Neighbor':'FR01.Neighbor'}
names={k:{o.name for o in [O[r],*O[r].children_recursive]} for k,r in roots.items()}
allnames=set().union(*names.values())
for f,h in mft['images'].items():assert hashlib.sha256((art/f).read_bytes()).hexdigest()==h
# Exact source role material ownership. Never change canonical family's materials by shared slot.
users={m.name:{o.name for o in bpy.context.scene.objects if any(sl.material==m for sl in o.material_slots)} for m in bpy.data.materials}
oldimages=set();changed=[]
def linear(c):
 c=c/255.;return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def color(rgb):return (*[linear(x) for x in rgb],1.0)
def img(file):
 a=bpy.data.images.load(str(art/file),check_existing=True);a.name='JFCH01 original role art | '+file;a.colorspace_settings.name='sRGB';a.pack();return a
def mk(name,file,skin=None,band=None,neck=False):
 m=bpy.data.materials[name];assert users[m.name] and users[m.name]<=allnames
 if m.node_tree:
  for no in m.node_tree.nodes:
   if no.type=='TEX_IMAGE' and no.image:oldimages.add(no.image)
 m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();n=nt.nodes;l=nt.links
 coords=n.new('ShaderNodeTexCoord');tex=n.new('ShaderNodeTexImage');tex.image=img(file);tex.interpolation='Linear';tex.extension='EXTEND';l.new(coords.outputs['UV'],tex.inputs['Vector'])
 col=tex.outputs['Color']
 def mathnode(op,a,b):
  q=n.new('ShaderNodeMath');q.operation=op
  for i,v in enumerate((a,b)):
   if isinstance(v,(int,float)):q.inputs[i].default_value=v
   else:l.new(v,q.inputs[i])
  return q.outputs[0]
 if skin is not None or band is not None or neck:
  sep=n.new('ShaderNodeSeparateXYZ');l.new(coords.outputs['Generated'],sep.inputs[0])
 if skin is not None:
  mask=mathnode('LESS_THAN',sep.outputs['Z'],.18)
  q=n.new('ShaderNodeMixRGB');q.blend_type='MIX';l.new(mask,q.inputs[0]);l.new(col,q.inputs[1]);q.inputs[2].default_value=color(skin);col=q.outputs[0]
 if band is not None:
  mask=mathnode('LESS_THAN',sep.outputs['Z'],.16)
  q=n.new('ShaderNodeMixRGB');q.blend_type='MIX';l.new(mask,q.inputs[0]);l.new(col,q.inputs[1]);q.inputs[2].default_value=color(band);col=q.outputs[0]
 if neck:
  # Original flat narrow white shirt V-neck on front (-Y), not traced garment pixels.
  z=mathnode('SUBTRACT',sep.outputs['Z'],.70);w=mathnode('MULTIPLY',z,.60);absx=mathnode('ABSOLUTE',mathnode('SUBTRACT',sep.outputs['X'],.5),0.)
  a=mathnode('LESS_THAN',absx,w);b=mathnode('GREATER_THAN',sep.outputs['Z'],.70);c=mathnode('LESS_THAN',sep.outputs['Y'],.18)
  mask=mathnode('MULTIPLY',mathnode('MULTIPLY',a,b),c)
  q=n.new('ShaderNodeMixRGB');q.blend_type='MIX';l.new(mask,q.inputs[0]);l.new(col,q.inputs[1]);q.inputs[2].default_value=color((244,233,210));col=q.outputs[0]
 bs=n.new('ShaderNodeBsdfPrincipled');l.new(col,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.90;bs.inputs['Metallic'].default_value=0.;bs.inputs['Specular IOR Level'].default_value=.08;bs.inputs['Subsurface Weight'].default_value=0.
 ou=n.new('ShaderNodeOutputMaterial');l.new(bs.outputs['BSDF'],ou.inputs['Surface'])
 m.diffuse_color=color(skin or (220,205,181))
 changed.append({'material':name,'image':file,'exact_users':sorted(users[name]),'packed_sha256':mft['images'][file],'source_role_scope':next(k for k,ns in names.items() if users[name]<=ns)})
mk('FR01 Grandma / existing face surface','Grandma_face_original.png')
mk('FR01 Grandma / front','Grandma_original_floral.png')
mk('FR01 Grandma / back','Grandma_original_floral.png')
mk('FR01 Grandma / arm','Grandma_original_floral.png',skin=mft['skin_colors_srgb']['Grandma'])
mk('FR01 Grandma / leg','Grandma_original_cream.png',band=(249,245,237))
mk('FR01 Uncle / existing face surface','Uncle_face_original.png')
mk('FR01 Uncle / front','Uncle_original_black.png')
mk('FR01 Uncle / back','Uncle_original_black.png')
mk('FR01 Uncle / arm','Uncle_original_black.png',skin=mft['skin_colors_srgb']['Uncle'])
mk('FR01 Uncle / leg','Uncle_original_black.png')
mk('FR01 Neighbor / existing face surface','Neighbor_face_original.png')
mk('FR01 Neighbor / front','Neighbor_original_jacket_plaid.png',neck=True)
mk('FR01 Neighbor / back','Neighbor_original_jacket_plaid.png')
mk('FR01 Neighbor / arm','Neighbor_original_jacket_plaid.png',skin=mft['skin_colors_srgb']['Neighbor'])
mk('FR01 Neighbor / leg','Neighbor_original_trouser_check.png')
# Source opening Grandma does not wear prominent old black purse as seen in rejected R4.
# Preserve all existing trusted native accessory geometry/identity; only source-motivated visibility in active S01.
hidden_accessories=[]
if mode=='scene':
 for o in O['FR01.Grandma'].children_recursive:
  if any(k in o.name.lower() for k in ('purse','crossbody strap','pastry bag mouth')):
   for f in (1,271):
    o.hide_render=True;o.keyframe_insert('hide_render',frame=f)
   for fc in o.animation_data.action.fcurves:
    if fc.data_path=='hide_render':
     for kp in fc.keyframe_points:kp.co.y=1.;kp.interpolation='CONSTANT'
   hidden_accessories.append(o.name)
# Remove only previously referenced now-unused role images, no protected other role images.
removed=[]
for im in oldimages:
 if im.users==0 and not im.use_fake_user:
  removed.append(im.name);bpy.data.images.remove(im)
s=bpy.context.scene;s.frame_set(s.frame_start)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
report={'prior_native_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'current_native_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':mode,'original_art_manifest_sha256':hashlib.sha256((art/'original-art-manifest.json').read_bytes()).hexdigest(),'roles':list(roots),'material_changes':changed,'scene_only_hidden_accessory_visibility':hidden_accessories,'unused_old_role_images_removed':removed,'no_mesh_uv_hair_rig_change':True,'all_canonical_family_and_other_roles_untouched':True,'approval':'Direct owner rejected current looks; Root directs original source-specific noncanonical supporting design and independent authentic new donor verification. Actual user look approval pending real GH focused review.'}
(out.parent/(out.stem+'-source-role-look.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

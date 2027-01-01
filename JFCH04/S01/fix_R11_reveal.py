"""Scene-only R11 fridge reveal, source genuine Misc135, exact owner-authorized diagnostic candidate. No render."""
import bpy as b,hashlib,json,sys,zipfile,math
from pathlib import Path
from mathutils import Vector,Euler,Quaternion
p=Path(__file__).resolve().parent;src=p/'JFCH04_S01_native.blend';H=lambda x:hashlib.sha256(x).hexdigest()
assert H(src.read_bytes())=='7dce3a97dc5e73fbd0b63e744b3e53cc9d1a34887c7017b84b6794a068e689dc'
archive,manifest=map(Path,sys.argv[sys.argv.index('--')+1:]);m=json.loads(manifest.read_text());assert H(archive.read_bytes())==m['archive_sha256']=='4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f'
s=b.context.scene;O=b.data.objects;J=O['Redhead'];B=O['Brother'];banana=O['Brother banana semantic anchor'];cam=O['Jax / empty fridge']
LA=O['Redhead Left Arm'];RA=O['Redhead Right Arm'];HD=O['Redhead Head'];legs=[O['Redhead Left Leg'],O['Redhead Right Leg']]
# Preserve genuine all earlier source shots and initial actual fridge grip n118–122.
# Final reveal blocking: shift after release toward the right side as source narrator turns.
# Current still design is review-only; complete gait/contact validation and code QA before video.
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def quat(v):return Euler(v,'XYZ').to_quaternion()
rows=[];original={}
for n in range(119,150):
 s.frame_set(n);b.context.view_layer.update();original[n]={o.name:(o.location.copy(),o.rotation_euler.copy()) for o in [J,B,banana,LA,RA,HD,*legs]}
for n in range(119,150):
 s.frame_set(n);b.context.view_layer.update()
 # Move the already-approved Brother and corresponding banana rigidly together in the source edge cameo.
 B.location=original[n][B.name][0]+Vector((.62,-.25,0));B.keyframe_insert('location',frame=n)
 banana.location=original[n][banana.name][0]+Vector((.62,-.25,0));banana.keyframe_insert('location',frame=n)
 if n>=124:
  u=smooth((n-124)/25);J.location=original[n][J.name][0]+Vector((2.0*u,0,0))
  oldq=original[n][J.name][1].to_quaternion();newq=quat((0,0,-.888843297958374));J.rotation_euler=oldq.slerp(newq,u).to_euler('XYZ',J.rotation_euler)
  pose=smooth((n-133)/16)
  LA.rotation_euler=original[n][LA.name][1].to_quaternion().slerp(quat((-2.15,.4,.25)),pose).to_euler('XYZ',LA.rotation_euler)
  RA.rotation_euler=original[n][RA.name][1].to_quaternion().slerp(quat((.05,-.04,.24)),pose).to_euler('XYZ',RA.rotation_euler)
  HD.rotation_euler=original[n][HD.name][1].to_quaternion().slerp(quat((.05,0,.06)),pose).to_euler('XYZ',HD.rotation_euler)
  for o in legs:o.rotation_euler=original[n][o.name][1].to_quaternion().slerp(quat((0,0,0)),pose).to_euler('XYZ',o.rotation_euler)
  b.context.view_layer.update()
  # Keep actual evaluated lowest visible foot vertex at floor; stance anchoring remains later whole-scene code QA.
  dg=b.context.evaluated_depsgraph_get();zz=[]
  for side in ('Left','Right'):
   o=O['Redhead | '+side+' Leg'].evaluated_get(dg);mesh=o.to_mesh();zz.append(min((o.matrix_world@v.co).z for v in mesh.vertices));o.to_mesh_clear()
  J.location.z-=min(zz)
  for o,prop in [(J,'location'),(J,'rotation_euler'),(LA,'rotation_euler'),(RA,'rotation_euler'),(HD,'rotation_euler'),*( (o,'rotation_euler') for o in legs)]:o.keyframe_insert(prop,frame=n)
 rows.append({'output_ordinal':n-1,'Jax_location':list(J.location),'Jax_rotation':list(J.rotation_euler),'left_arm':list(LA.rotation_euler),'Brother_location':list(B.location),'banana_location':list(banana.location)})
# Camera only dedicated shot; no camera edits in first 5 cuts/bath/living room.
cam.location=(-2,-6.5,3.5);cam.rotation_euler=(Vector((4.,-.6,2.6))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=46
for o in [J,B,banana,LA,RA,HD,*legs]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for kp in fc.keyframe_points:
    if fc.data_path=='hide_render':kp.interpolation='CONSTANT'
    else:kp.interpolation='LINEAR'
# Exact original user's MISC135 frown, preserved base diffuse/skin co-ordinates; no custom face art.
head=O['Redhead | Head'];mat=head.active_material;nt=mat.node_tree;base_node=nt.nodes.get('Image Texture');assert base_node and base_node.image and base_node.image.packed_file
base=base_node.image;base_sha=H(base.packed_file.data);w,hh=base.size
px=list(base.pixels);corneridx=[0,w-1,w*(hh-1),w*hh-1];colors=[tuple(px[i*4:i*4+4])for i in corneridx];assert all(max(abs(x[j]-colors[0][j])for j in range(4))<1e-6for x in colors)
matte=colors[0][:3];assert abs(colors[0][3]-1)<1e-7
assert len(nt.nodes.get('Principled BSDF').inputs['Base Color'].links)==1 and nt.nodes.get('Principled BSDF').inputs['Base Color'].links[0].from_node==base_node
mem=m['exact_member_prefix']+'texture.0135.png';members={x['member']:x['sha256']for x in m['members']}
with zipfile.ZipFile(archive)as z:raw=z.read(mem)
rawsha=H(raw);assert rawsha==members[mem]=='d1cdc19369db65d7d6303b54f40b95542259d3c83fe20ee280e50b8e4615a1a7'
import tempfile
with tempfile.TemporaryDirectory()as q:
 f=Path(q)/'exact-MISC0135.png';f.write_bytes(raw)
 im=b.data.images.load(str(f),check_existing=False);im.scale(w,hh);rgba=list(im.pixels);b.data.images.remove(im)
out=[]
for i in range(0,len(rgba),4):
 a=rgba[i+3];out.extend([rgba[i+j]*a+matte[j]*(1-a)for j in range(3)]+[1.])
im=b.data.images.new('Redhead | genuine MISC0135 source state',w,hh,float_buffer=True,alpha=True);im.colorspace_settings.name=base.colorspace_settings.name;im.alpha_mode=base.alpha_mode;im.pixels.foreach_set(out);im.update();im.pack();im.filepath='//packed/Redhead-source-MISC0135.exr';im['owner_exact_member']=mem;im['owner_exact_png_sha256']=rawsha
tex=nt.nodes.new('ShaderNodeTexImage');tex.name='Redhead genuine MISC0135 source reaction';tex.image=im;tex.extension=base_node.extension;tex.interpolation=base_node.interpolation
if base_node.inputs['Vector'].links:nt.links.new(base_node.inputs['Vector'].links[0].from_socket,tex.inputs['Vector'])
mix=nt.nodes.new('ShaderNodeMixRGB');mix.name='Redhead reversible source MISC0135 selector';mix.blend_type='MIX'
nt.links.new(base_node.outputs['Color'],mix.inputs[1]);nt.links.new(tex.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color']);nt.nodes.active=base_node
for n,v in ((1,0),(130,0),(131,1),(149,1)):
 mix.inputs[0].default_value=v;mix.inputs[0].keyframe_insert('default_value',frame=n)
for fc in nt.animation_data.action.fcurves:
 for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
assert H(base.packed_file.data)==base_sha
s.frame_set(149);b.context.view_layer.update()
proof={'scope':'R11 scene-only source representative correction; not full scene physical or V1.1 lock. Prior actual R10 visual blocked unreadable cavity, gesture, expression, dead ceiling/floor. Earlier scenes and original actual grip n118–122 unchanged; final reveal camera+actor staging, source existing Brother/banana edge; actor native meshes/wardrobe/rig/skin/hair preserved. No custom face art.','previous_native_sha256':H(src.read_bytes()),'face':{'base_image_sha256':base_sha,'base_name':base.name,'raw_misc_member':mem,'raw_sha256':rawsha,'packed_sha256':H(im.packed_file.data),'owner_archive_sha256':m['archive_sha256'],'selector':mix.name,'native_matte':matte,'source_output_range':[130,148],'source_reference_ordinal':296,'source_reference_pts':75776,'source_intent':'Exact genuine worried asymmetric frown MISC0135 in source F296.'},'camera':{'name':cam.name,'location':list(cam.location),'rotation':list(cam.rotation_euler),'lens':cam.data.lens},'rows':rows}
(p/'R11-reveal-delta.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
b.context.preferences.filepaths.save_version=0;b.context.preferences.filepaths.file_preview_type='NONE';s.frame_set(1);b.context.view_layer.update()
b.ops.wm.save_as_mainfile(filepath=str(src),compress=True,relative_remap=False)

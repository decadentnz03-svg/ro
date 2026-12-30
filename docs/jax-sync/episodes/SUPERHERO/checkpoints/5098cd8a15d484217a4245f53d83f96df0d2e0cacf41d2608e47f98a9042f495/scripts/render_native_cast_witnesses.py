"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Native clean reopen preflight witness; render 16 roles as 4 grouped rows × three angles."""
from pathlib import Path
import bpy as b,sys,json,hashlib,math
E=Path(__file__).resolve().parents[1];P=E/'preflight';D=P/'recovered-cast-witnesses';D.mkdir(exist_ok=True)
native=P/'SUPERHERO-recovery-preflight-cast.blend'
proof=json.loads((P/'recovery-native-build-proof.json').read_text());roles=proof['role_order']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(native)==proof['native_blend_sha256']
b.ops.wm.open_mainfile(filepath=str(native),use_scripts=False)
S=b.context.scene
def fingerprint(role):
 root=b.data.objects[role];out={}
 for n in ['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg']:
  j=b.data.objects[role+' '+n];o=b.data.objects[role+' | '+n]
  vals={'vertices':[list(v.co) for v in o.data.vertices],'polys':[list(p.vertices) for p in o.data.polygons],'origin':list(o.location),'joint_pivot':list(j.location),'parent_ok':o.parent==j and j.parent==root,'body_scale':list(o.scale),'modifiers':[x.type for x in o.modifiers]}
  out[n]=hashlib.sha256(json.dumps(vals,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 return out
reopen={}
for role in roles:
 q=proof['roles'][role];fp=fingerprint(role)
 assert fp=={n:r['sha256'] for n,r in q['body_parts'].items()},role
 head=b.data.objects[role+' | Head'];node=head.active_material.node_tree.nodes.active;im=node.image
 assert im and im.packed_file and im.name==q['active_native_misc'],role
 # Verify actual face pixels after clean reopen, not merely a packed name.
 pixels=list(im.pixels[0:4]);assert max(pixels[:3])>1e-5 or role=='Statue'
 reopen[role]={'rig_equivalent':True,'native_part_sha256':fp,'active_misc':im.name,'packed':bool(im.packed_file),'pixel_probe':pixels,'original_role_source_ordinals':q['source_anchor_ordinals']}
external=[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file]
assert not external,external
(D/'reopen-proof.json').write_text(json.dumps({'native_scene':str(native.relative_to(E)),'sha256':sha(native),'reopen_native_roles':reopen,'all_external_file_images_unpacked':external,'global_shadows':S.eevee.use_shadows,'not_scene_render':True},indent=2))
for j in range(4):
 for view,angle in [('front',0),('side',90),('back',180)]:
  for i,role in enumerate(roles):
   root=b.data.objects[role];root.rotation_euler.z=math.radians(angle)
   for obj in [root,*root.children_recursive]:obj.hide_render=i//4!=j
  b.context.view_layer.update();S.render.filepath=str(D/f'group{j+1}-{view}.png')
  b.ops.render.render(write_still=True)
  print('CAST WITNESS',j+1,view,flush=True)

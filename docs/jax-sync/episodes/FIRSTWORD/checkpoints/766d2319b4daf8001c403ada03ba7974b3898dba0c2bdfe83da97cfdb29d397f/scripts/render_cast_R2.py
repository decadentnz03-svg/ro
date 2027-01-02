"""Read-only reopen native .blend, verify packed Misc, render true cast turnaround."""
from pathlib import Path
import bpy as b,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
R=Path(__file__).resolve().parents[1];P=R/'preflight';C=json.load(open(R/'recovery_scripts/cast_config.json'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def image_pixels(im):
 a=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(a);return a
def ancestor(o,root):
 while o:
  if o==root:return True
  o=o.parent
 return False
S=b.context.scene;roots={k:b.data.objects['DAD | R6' if k=='Dad' else k] for k in C};deps=b.context.evaluated_depsgraph_get()
P.joinpath('cast_turnarounds-R2').mkdir(exist_ok=True)
tex=next((R/'repo/out/face').rglob('textures/Misc/texture.0001.png')).parent
asset_audit={}
for role,c in C.items():
 head=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'];mat=head.data.materials[0];node=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and ' Misc ' in n.image.name)
 im=node.image;a=image_pixels(im);rgb=a.reshape(-1,4)[:,:3]
 assert im.packed_file and list(im.size)==[384,384] and np.std(rgb)>.02,role
 assert im.name==role+' Misc '+str(c['misc']),im.name
 info={'native_saved_scene_sha256':sha(P/'FIRSTWORD-cast-R2.blend'),'actual_reopen_misc_image':im.name,'image_size':list(im.size),'packed':bool(im.packed_file),'rgba_sha256':hashlib.sha256(a.tobytes()).hexdigest(),'rgba_min':float(a.min()),'rgba_max':float(a.max()),'rgb_stddev':float(rgb.std()),'native_misc_atlas_sha256':sha(tex/f"texture.{c['misc']:04}.png"),'native_misc_atlas':str((tex/f"texture.{c['misc']:04}.png").relative_to(R)),'shader_material':mat.name,'native_front_misc_polygon_count':sum(p.center.y<-.22 for p in head.data.polygons),'nonface_solid_count':sum(p.center.y>=-.22 for p in head.data.polygons),'original_native_binder_sha256':sha(R/'repo/lab/v2/face.py')}
 P.joinpath('cast_turnarounds-R2',role+'-misc.json').write_text(json.dumps(info,indent=2));asset_audit[role]=info
assert len(set(x['rgba_sha256'] for x in asset_audit.values()))>5
unpacked=[x.name for x in b.data.images if x.source=='FILE' and x.users and not x.packed_file]
assert not unpacked,unpacked
original={o.name:(tuple(o.location),tuple(o.rotation_euler),o.hide_render) for o in roots.values()}
for role,root in roots.items():
 obs=[o for o in S.objects if ancestor(o,root) and o.type=='MESH' and not o.hide_render]
 b.context.view_layer.update()
 pts=[o.matrix_world@Vector(v) for o in obs for v in o.bound_box]
 asset_audit[role]['visible_height']=max(p.z for p in pts)-min(p.z for p in pts)
 asset_audit[role]['visible_ground_z']=min(p.z for p in pts)
 asset_audit[role]['visible_top_z']=max(p.z for p in pts)
 asset_audit[role]['visible_width']=max(p.x for p in pts)-min(p.x for p in pts)
S.camera.location=(0,-45,5.25);S.camera.rotation_euler=(Vector((0,0,5.25))-S.camera.location).to_track_quat('-Z','Y').to_euler()
S.camera.data.ortho_scale=33.6;S.render.resolution_x=1680;S.render.resolution_y=580
for name,loc,target,pow in [('FW native key',(-9,-13,16),(0,0,5),2700),('FW native fill',(11,-10,11),(0,0,5),1700),('FW native rim',(1,9,14),(0,0,5),1600)]:
 o=b.data.objects[name];o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=pow
(P/'cast-R2-reopen-audit.json').write_text(json.dumps({'actual_native_reopen':True,'packed_misc':asset_audit,'unpacked_external_images':unpacked,'actual_dad_bones':list(roots['Dad'].data.bones.keys()),'real_eevee_shadows':bool(S.eevee.use_shadows)},indent=2))
# No saved modification; turnaround positions are virtual comparison booth only.
roles=list(C);bounds=[];views=[('front',0),('side',math.pi/2),('back',math.pi)]
for g in range(4):
 group=roles[g*5:g*5+5]
 for view,a in views:
  for role,root in roots.items():
   loc,rot,_=original[role and root.name]
   root.location=((group.index(role)-2)*6.0 if role in group else 1000+roles.index(role)*12,0,loc[2]-asset_audit[role]['visible_ground_z'])
   root.rotation_euler=(0,0,a)
  b.context.view_layer.update()
  path=P/'cast_turnarounds-R2'/f'Group{g+1}-{view}.png'
  S.render.filepath=str(path);b.ops.render.render(write_still=True)
  print('CAST_TURNAROUND_REAL',path,flush=True)
  bounds.append({'group':g+1,'view':view,'roles':group,'native_actual_path':str(path.relative_to(R)),'sha256':sha(path)})
(P/'cast-R2-turnaround-manifest.json').write_text(json.dumps(bounds,indent=2))

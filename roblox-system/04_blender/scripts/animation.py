"""Applies a resolved voice-clock plan to Blender; each shot has its own camera marker."""
import bpy,math
from mathutils import Vector
from rigs import pose,FK,idle
from common import camera_clear,ROOT,material
def set_visibility(coll,on,frame,render_flags):
 for o in list(coll.all_objects):
  if o is None:continue
  o.hide_render=(not on) or render_flags.get(o.name,False);o.keyframe_insert('hide_render',frame=frame)
  if o.animation_data and o.animation_data.action:
   for fc in o.animation_data.action.fcurves:
    if fc.data_path=='hide_render':
     for k in fc.keyframe_points:k.interpolation='CONSTANT'
def camera_path(cam,keys):
 previous=None
 for f,eye,target in keys:
  cam.location=eye;q=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y');rot=q.to_euler('XYZ',previous) if previous is not None else q.to_euler('XYZ');cam.rotation_euler=rot;previous=rot.copy()
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 for fc in cam.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
def expression_variant(face_obj,filename):
 path=next((ROOT/'local/import/faces').rglob(filename),None)
 if path is None:raise FileNotFoundError(filename)
 cl=face_obj.users_collection[0];ob=face_obj.copy();ob.data=face_obj.data.copy();ob.name=face_obj.name+' '+filename;cl.objects.link(ob)
 ob.animation_data_clear();m=material(ob.name,'#ffffff');n=m.node_tree.nodes;tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path),check_existing=True);pr=n.get('Principled BSDF');m.node_tree.links.new(tex.outputs['Color'],pr.inputs['Base Color']);m.node_tree.links.new(tex.outputs['Alpha'],pr.inputs['Alpha']);m.surface_render_method='DITHERED';ob.data.materials.clear();ob.data.materials.append(m);ob.hide_render=True;return ob
def set_expression(face_obj,variants,filename,frame,on):
 for key,ob in variants.items():
  ob.hide_render=not(on and key==filename);ob.keyframe_insert('hide_render',frame=frame)
  for fc in ob.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
def mark_shots(scene,plan):
 scene.timeline_markers.clear();scene.frame_start=1;scene.frame_end=plan['frames'];scene.render.fps=plan['fps']
 for s in plan['shots']:
  cam=bpy.data.objects.get(s['camera'])
  if cam is None or cam.type!='CAMERA':raise ValueError('Thiếu camera '+s['camera'])
  mk=scene.timeline_markers.new(s['shot'],frame=s['frame_in']);mk.camera=cam
def actor_alias(arm):
 name=arm.name
 if name.startswith('Rig • '):name=name[len('Rig • '):]
 return name.split(' • ')[0].strip().upper()
def chosen_actor(sh,actors):
 query=(sh.get('actor') or '').strip().upper()
 picks=[v for v in actors if actor_alias(v[0])==query or v[0].name.upper()==query]
 if not picks:raise ValueError('Shot '+sh['shot']+' thiếu actor '+query+'; chọn alias trong scene.')
 return picks[0]
def planned_pose(sh):
 import json
 raw=sh.get('pose_json') or '{}';v=json.loads(raw) if isinstance(raw,str) else raw
 if set(v)-set(FK):raise ValueError('Unknown FK bones '+str(set(v)-set(FK)))
 if any(len(x)!=3 or not all(isinstance(t,(int,float)) and math.isfinite(t) for t in x) for x in v.values()):raise ValueError('Pose must XYZ finite degrees')
 return {k:tuple(a) for k,a in v.items()}
def key_actor_lights(scene,actors,plan,anchor_map):
 # Re-key light rig at each cut (constant across cut), following camera axis and main actor.
 for sh in plan['shots']:
  arm,face,col=chosen_actor(sh,actors)
  cam=bpy.data.objects[sh['camera']];scene.frame_set(sh['frame_in']);target=Vector(anchor_map[sh['anchor']])+Vector((0,0,1.05));view=(cam.location-target).normalized();side=view.cross(Vector((0,0,1))).normalized()
  for role,offset in [('KEY',view*2+side*2+Vector((0,0,2.5))),('FILL',view*2-side*2+Vector((0,0,1))),('RIM',-view*2+Vector((0,0,2.2)))]:
   lamp=bpy.data.objects.get(col.name+' '+role)
   if lamp is None:continue # Only existing light rig configured; add extra character light rigs before production.
   lamp.location=target+offset;lamp.rotation_euler=(target-lamp.location).to_track_quat('-Z','Y').to_euler()
   lamp.keyframe_insert('location',frame=sh['frame_in']);lamp.keyframe_insert('rotation_euler',frame=sh['frame_in'])
   for f in lamp.animation_data.action.fcurves:
    for k in f.keyframe_points:k.interpolation='CONSTANT'
def apply_plan(scene,plan,actors,anchor_map):
 mark_shots(scene,plan)
 variants={}
 for sh in plan['shots']:
  ar,face,c=chosen_actor(sh,actors);variants.setdefault(ar.name,{})
  key=sh.get('face') or ''
  if key and key not in variants[ar.name]:variants[ar.name][key]=expression_variant(face,key)
 flags={o.name:o.hide_render for arm,face,c in actors for o in c.all_objects if o is not None}
 original_loc={arm.name:arm.location.copy() for arm,face,c in actors}
 for arm,face,c in actors:
  if arm.animation_data:arm.animation_data.action=None
 for i,sh in enumerate(plan['shots']):
  start=sh['frame_in'];end=sh['last_pose_frame'];names={arm.name for arm,_,_ in actors}
  target_actor=chosen_actor(sh,actors)[0];sel=sh.get('visible_actors')
  aliases={x.strip().upper() for x in sel.split('|')} if sel else None
  selected={arm.name for arm,_,_ in actors if aliases is None or actor_alias(arm) in aliases or arm.name.upper() in aliases}
  first=start if i==0 else min(start+1,end)
  for j,(arm,face,c) in enumerate(actors):
   on=arm.name in selected;set_visibility(c,on,start,flags)
   if arm.name in variants:
    active=(sh.get('face') or '') if arm==target_actor else ''
    set_expression(face,variants[arm.name],active,start,on)
    face.hide_render=not(on and not active);face.keyframe_insert('hide_render',frame=start)
    for fc in face.animation_data.action.fcurves:
     for k in fc.keyframe_points:k.interpolation='CONSTANT'
   if first<=end:
    if arm==target_actor:
     base=planned_pose(sh)
    else:base={}
    idle(arm,first,end,j*.38,base)
    if arm==target_actor and sh.get('actor_anchor'):
     key=sh['actor_anchor']
     if key not in anchor_map:raise ValueError('Unknown actor anchor '+key)
     arm.location=Vector(anchor_map[key]);arm.keyframe_insert('location',frame=first)
     if end>first:arm.keyframe_insert('location',frame=end)
     for fc in arm.animation_data.action.fcurves:
      if fc.data_path=='location':
       for k in fc.keyframe_points:k.interpolation='CONSTANT'
  cam=bpy.data.objects[sh['camera']]
  target=Vector(anchor_map[sh['anchor']])+Vector((0,0,1.05));eye=cam.location.copy()
  if not camera_clear(cam,target,tuple(c.name for _,_,c in actors)):raise ValueError(sh['shot']+' máy bị hình học chắn, cần sửa staging.')
  if first<end:
   original=eye+(cam.rotation_euler.to_matrix()@Vector((0,0,-1)))*max(3,(target-eye).length)
   camera_path(cam,[(first,eye,original),(end,eye+Vector((.08,0,0)),original)])
 key_actor_lights(scene,actors,plan,anchor_map)
 scene.frame_set(1)
def sync_rider(vehicle,actor,keys):
 # Reuse interpolation for vehicle/rider; keys (frame, vehicle position, rider position).
 for f,v,r in keys:
  vehicle.location=v;vehicle.keyframe_insert('location',frame=f);actor.location=r;actor.keyframe_insert('location',frame=f)
 for o in (vehicle,actor):
  for fc in o.animation_data.action.fcurves:
   if fc.data_path=='location':
    for k in fc.keyframe_points:k.interpolation='LINEAR'

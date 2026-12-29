"""Blender evaluated telemetry. Invoke during exact same low-res frame render, not from plan values."""
from __future__ import annotations
import bpy, math, hashlib,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from gate import *
def h(x):return hashlib.sha256(canonical(x)).hexdigest()
def rounded(v):return [round(float(x),6) for x in v]
def ob(name):
 x=bpy.data.objects.get(name)
 if x is None:raise RuntimeError('Missing actual scene object: '+name)
 return x
def render_visible(x):
 if x.hide_render:return False
 # Render visibility includes ancestor hierarchy/collections (one allowed owning collection).
 if x.users_collection and all(c.hide_render for c in x.users_collection):return False
 p=x.parent
 while p is not None:
  if p.hide_render:return False
  p=p.parent
 return True
def evaluated_bounds(x,deps):
 e=x.evaluated_get(deps)
 return [e.matrix_world@Vector(p) for p in e.bound_box]
def project(scene,cam,x,deps):
 pts=evaluated_bounds(x,deps);p=[world_to_camera_view(scene,cam,v) for v in pts]
 if not any(v.z>0 for v in p):return None,None
 # Return top-left normalized bbox and actual world centroid.
 front=[v for v in p if v.z>0];bb=[min(v.x for v in front),1-max(v.y for v in front),max(v.x for v in front),1-min(v.y for v in front)]
 center=sum(pts,Vector((0,0,0)))/len(pts)
 return rounded(bb),center
def line_visible(scene,deps,eye,target,allowed):
 d=target-eye;length=d.length
 if length<1e-6:return True
 u=d.normalized();pos=eye.copy()
 for _ in range(96):
  left=(target-pos).length
  if left<.015:return True
  hit,loc,_,_,x,_=scene.ray_cast(deps,pos,u,distance=left)
  if not hit:return True
  if (target-loc).length<.06:return True
  origin=getattr(x,'original',x)
  if origin.name in allowed:return True
  if not render_visible(origin):pos=loc+u*.025;continue
  return False
 return False
def camera_height(scene,deps,eye,ground_names):
 vals=[]
 for name in ground_names:
  x=ob(name);e=x.evaluated_get(deps);m=e.matrix_world;inv=m.inverted_safe();v=(inv.to_3x3()@Vector((0,0,-1))).normalized()
  hit,at_,normal,_=e.ray_cast(inv@eye,v,distance=1000)
  if hit:
   p=m@at_;n=(inv.to_3x3().transposed()@normal).normalized()
   if p.z<=eye.z+.001 and n.z>.1:vals.append(p.z)
 if not vals:raise RuntimeError('No evaluated ground under camera at '+str(rounded(eye)))
 return eye.z-max(vals)
from collision import collision,collision_report
def face_sig(x,deps):
 e=x.evaluated_get(deps);out=[]
 if hasattr(e.data,'materials'):
  for m in e.data.materials:
   if not m:continue
   imgs=[]
   if m.use_nodes:
    imgs=[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
   out.append((m.name,imgs))
 if getattr(e.data,'shape_keys',None):out += [(k.name,round(k.value,5)) for k in e.data.shape_keys.key_blocks]
 return h(out)
def pose_sig(x,deps):
 e=x.evaluated_get(deps)
 if e.type=='ARMATURE':return h([(b.name,[rounded(row) for row in b.matrix]) for b in e.pose.bones])
 return h([(z.name,[rounded(row) for row in z.evaluated_get(deps).matrix_local]) for z in [x,*x.children_recursive]])
def environment_snapshot(scene,deps,cam,pdef,stud):
 eye=cam.evaluated_get(deps).matrix_world.translation;context=[]
 for x in pdef['layout']:
  obj=ob(x['object']);bb,c=project(scene,cam,obj,deps)
  v=bool(render_visible(obj) and box_visible(bb) and c is not None and line_visible(scene,deps,eye,c,{obj.name}))
  # Large landscape mesh center may be occluded by town; test actual visible bbox points too.
  if not v and render_visible(obj) and box_visible(bb):
   for q in evaluated_bounds(obj,deps):
    uv=world_to_camera_view(scene,cam,q)
    if 0<=uv.x<=1 and 0<=uv.y<=1 and uv.z>0 and line_visible(scene,deps,eye,q,{obj.name}):v=True;break
  context.append(dict(object=obj.name,role=x['role'],visible=v,bbox=bb,depth_studs=round((c-eye).length/stud,4) if c is not None else 0.0))
 return context
def actual_material_sig(o,deps):
 e=o.evaluated_get(deps);rows=[]
 def value(x):
  if isinstance(x,(float,int,bool,str)):return x
  try:return [round(float(q),5) for q in x]
  except (ValueError,TypeError):return str(x)
 if hasattr(e.data,'materials'):
  for m in e.data.materials:
   if m is None:continue
   nodes=[]
   if m.use_nodes:
    for n in m.node_tree.nodes:
     ins=[]
     for q in n.inputs:
      if hasattr(q,'default_value'):ins.append((q.name,value(q.default_value),[(lk.from_node.type,lk.from_socket.name) for lk in q.links]))
     nodes.append((n.type,ins,n.image.name if n.type=='TEX_IMAGE' and n.image else None))
   rows.append((value(m.diffuse_color),nodes))
 return h(rows)
def world_layout(pdef,deps):
 rows=[]
 for x in pdef['layout']:
  o=ob(x['object'])
  if str(o.get('asset_key',''))!=x['asset_key']:raise RuntimeError('Missing actual source asset_key: '+o.name)
  pts=evaluated_bounds(o,deps)
  rows.append(dict(object=o.name,lo=rounded([min(q[i] for q in pts) for i in range(3)]),hi=rounded([max(q[i] for q in pts) for i in range(3)]),material_sig=actual_material_sig(o,deps)))
 return dict(objects=rows,zone_positions={z['id']:rounded(ob(z['anchor_object']).evaluated_get(deps).matrix_world.translation) for z in pdef['zones']})
class Collector:
 def __init__(self,manifest,source_commit):
  self.m=manifest;self.required=set(required_frames(manifest));self.samples=[];self.layouts={};self.source_commit=source_commit;self.places=idx(manifest['places']);self.ents=idx(manifest['entities'])
 def capture(self,scene,frame):
  if frame not in self.required:return
  if bpy.context.scene!=scene:raise RuntimeError('Scene was replaced during render: place-owned state broken')
  bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();cam=scene.camera
  if cam is None:raise RuntimeError('No actual active scene camera')
  p=at(self.m['shots'],frame)['place'];pdef=self.places[p]
  eye=cam.evaluated_get(deps).matrix_world.translation;forward=(cam.evaluated_get(deps).matrix_world.to_3x3()@Vector((0,0,-1))).normalized()
  view=cam.data.view_frame(scene=scene);fov=math.degrees(2*math.atan(max(abs(v.y/v.z) for v in view)))
  if p not in self.layouts:
   out=[]
   for x in pdef['layout']:
    obj=ob(x['object'])
    if str(obj.get('asset_key',''))!=x['asset_key']:raise RuntimeError('Builder must set source asset_key on actual mesh: '+obj.name)
    pts=evaluated_bounds(obj,deps);lo=[min(y[i] for y in pts) for i in range(3)];hi=[max(y[i] for y in pts) for i in range(3)]
    out.append({'object':obj.name,'asset_key':x['asset_key'],'lo':rounded(lo),'hi':rounded(hi)})
   self.layouts[p]=out
  visible_layout=[]
  for x in pdef['layout']:
   o=ob(x['object']);bb,c=project(scene,cam,o,deps)
   if render_visible(o) and box_visible(bb) and c is not None and line_visible(scene,deps,eye,c,{o.name}):visible_layout.append(o.name)
  states={}
  for eid,e in self.ents.items():
   root=ob(e['root_object']);pr=ob(e['projection_object']);root_eval=root.evaluated_get(deps);bb,c=project(scene,cam,pr,deps)
   allowed={x.name for x in [root,*root.children_recursive,pr]}
   visible=render_visible(root) and render_visible(pr) and box_visible(bb) and c is not None and line_visible(scene,deps,eye,c,allowed)
   if e['kind']=='actor':
    head=ob(e['head_object']);face=ob(e['face_object']);pose=ob(e['pose_object']);hb,hc=project(scene,cam,head,deps);allowed.update([head.name,face.name]);hv=visible and render_visible(head) and box_visible(hb) and hc is not None and line_visible(scene,deps,eye,hc,allowed)
    ps=pose_sig(pose,deps);fs=face_sig(face,deps)
   else:hb=None;hv=False;ps=pose_sig(root,deps);fs=face_sig(pr,deps)
   states[eid]={'instance':str(root.as_pointer()),'pos':rounded(root_eval.matrix_world.translation),'quat':rounded(root_eval.matrix_world.to_quaternion()),'active':bool(render_visible(root) and render_visible(pr)),'visible':bool(visible),'bbox':bb,'head_visible':bool(hv),'head_bbox':hb,'parent':root.parent.name if root.parent else '', 'pose_sig':ps,'face_sig':fs}
  # Actual place label from active director, not inferred by manifest alone.
  if scene.get('cinematic_place')!=p:raise RuntimeError('Adapter has not activated actual owning place '+p)
  shot=at(self.m['shots'],frame);route=next(r for r in self.m['routes'] if r['id']==shot['route']);station=max((q for q in route['stations'] if q['frame']<=frame),key=lambda q:q['frame'],default=route['stations'][0])
  need_context=shot['kind'] not in ('insert','reaction') and station['size'] in ('wide','full','medium','drone')
  check=collision_report(scene,deps,eye,self.m['avatar_height_units']/5,cam,need_context,render_visible)
  self.samples.append({'frame':frame,'place':p,'scene_token':str(scene.as_pointer()),'camera_collision':check['blocked'],'camera_collision_detail':check,'camera':{'pos':rounded(eye),'forward':rounded(forward),'height':round(camera_height(scene,deps,eye,pdef['ground_objects']),6),'fov':round(fov,6),'perspective':cam.data.type=='PERSP','dof':bool(cam.data.dof.use_dof)},'entities':states,'visible_layout':visible_layout,'context':environment_snapshot(scene,deps,cam,pdef,self.m['avatar_height_units']/5)})
 def finish(self,path):
  if set(x['frame'] for x in self.samples)!=self.required:raise RuntimeError('Not all required actual evaluated frames captured')
  write(path,{'producer':'blender-evaluated-v1','blender_version':bpy.app.version_string,'manifest_digest':digest(self.m),'source_commit':self.source_commit,'samples':self.samples,'layouts':self.layouts})

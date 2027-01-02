"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Render authorized actual native scene frames; evaluate original body and physics at every source ordinal."""
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
import bpy as b,sys,json,hashlib,math
E=Path(__file__).resolve().parents[1];N=E/'scene001';args=sys.argv[sys.argv.index('--')+1:]
revision=args[0];ordinals=[int(x) for x in args[1].split(',')];assert all(0<=f<=101 for f in ordinals)
scene=N/f'SCENE001-recovery-V1-native-{revision}.blend';proof=json.loads((N/f'native-build-{revision}-proof.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(scene)==proof['native_scene_sha256']
D=N/f'renders-{revision}';D.mkdir(exist_ok=True)
b.ops.wm.open_mainfile(filepath=str(scene),use_scripts=False);S=b.context.scene
roles=proof['actor_roles'];cast=json.loads((E/'preflight/recovery-native-build-proof.json').read_text())['roles']
def rig_fingerprint(role):
 root=b.data.objects[role];parts={}
 for n in ['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg']:
  j=b.data.objects[role+' '+n];o=b.data.objects[role+' | '+n]
  vals={'vertices':[list(v.co) for v in o.data.vertices],'polys':[list(p.vertices) for p in o.data.polygons],'origin':list(o.location),'joint_pivot':list(j.location),'parent_ok':o.parent==j and j.parent==root,'body_scale':list(o.scale),'modifiers':[x.type for x in o.modifiers]}
  parts[n]=hashlib.sha256(json.dumps(vals,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 return parts
for role in roles:
 assert rig_fingerprint(role)=={n:p['sha256'] for n,p in cast[role]['body_parts'].items()},role
 assert b.data.objects[role+' | Head'].active_material.node_tree.nodes.active.image.packed_file,role
unpacked=[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file];assert not unpacked,unpacked
required_misc=['Hero Misc 130','Hero Misc 16','Hero Misc 139','Statue Misc 139']
for n in required_misc:
 im=b.data.images[n];assert im.packed_file,n
 if n.startswith('Hero'):assert im.use_fake_user,n
 pix=list(im.pixels[0:4]);assert max(pix[:3])>0.05,(n,pix)
print('CLEAN REOPEN ALL REQUIRED STEPPED MISC',[(n,bool(b.data.images[n].packed_file),b.data.images[n].use_fake_user) for n in required_misc],flush=True)
def points(o,dg):
 ev=o.evaluated_get(dg);m=ev.to_mesh()
 try:return [ev.matrix_world@v.co for v in m.vertices]
 finally:ev.to_mesh_clear()
def bbox(v):return [min(x[k] for x in v) for k in range(3)]+[max(x[k] for x in v) for k in range(3)]
def projected_bbox(v):
 out=[]
 for p in v:
  q=world_to_camera_view(S,S.camera,p)
  if q.z>0:out.append((float(q.x*540),float((1-q.y)*960)))
 if not out:return None
 return [min(p[0] for p in out),min(p[1] for p in out),max(p[0] for p in out),max(p[1] for p in out)]
def matrix(o):return [list(x) for x in o.matrix_world]
def actual_foot(role,side,dg):
 o=b.data.objects[role+' | '+side+' Leg'];v=points(o,dg);lo=min(p.z for p in v);sel=[p for p in v if p.z-lo<.035];ctr=sum(sel,V((0,0,0)))/len(sel)
 ctr.z=lo;surf=proof['statue_surface_z'] if role=='Statue' else 0.0
 return dict(evaluated_sole_xyz=list(ctr),surface_z=surf,gap=lo-surf,actual_mesh=o.name)
def actual_hand(role,side,dg):
 joint=b.data.objects[role+' '+side+' Arm'];mesh=b.data.objects[role+' | '+side+' Arm'];local=V((-.5 if side=='Left' else .5,0,-1.4));end=joint.matrix_world@local
 v=points(mesh,dg);near=sorted(v,key=lambda q:(q-end).length)[:14];top=max(p.z for p in near)
 return dict(distal_endpoint_world_xyz=list(end),native_arm=mesh.name,original_joint=joint.name,near_distal_world_bbox=bbox(near),near_distal_top=top,actual_mesh_world_bbox=bbox(v),joint_world_matrix=matrix(joint))
def all_world(f):
 dg=b.context.evaluated_depsgraph_get();actor={}
 for role in roles:
  root=b.data.objects[role];parts={};allpts=[]
  for n in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg'):
   o=b.data.objects[role+' | '+n];v=points(o,dg);allpts.extend(v);parts[n]={'world_bbox':bbox(v),'projected_bbox':projected_bbox(v),'world_matrix':matrix(o)}
  hd=b.data.objects[role+' | Head'];misc=hd.active_material.node_tree.nodes.active.image.name
  actor[role]=dict(root_world_xyz=list(root.matrix_world.translation),root_world_matrix=matrix(root),root_scale=list(root.scale),body_bbox=bbox(allpts),body_projection=projected_bbox(allpts),parts=parts,misc=misc,left_hand=actual_hand(role,'Left',dg),right_hand=actual_hand(role,'Right',dg),left_foot=actual_foot(role,'Left',dg),right_foot=actual_foot(role,'Right',dg),rig_equivalent=True)
 piano=b.data.objects['PIANO source main assembly'];cash=b.data.objects['CASH actual CC0 donor single banknote bundle'];pianoparts={}
 for o in [*piano.children_recursive,*[b.data.objects[n] for n in proof['detached_piano_fragments']]]:
  if o.type!='MESH':continue
  v=points(o,dg);pianoparts[o.name]=dict(world_bbox=bbox(v),min_z=min(p.z for p in v),visible=not o.hide_render)
 pv=[p for o in piano.children_recursive if o.type=='MESH' for p in points(o,dg)]
 cv=points(cash,dg);hand=b.data.objects['Hero | Left Arm'];hb=BVHTree.FromObject(hand,dg);inv=hand.matrix_world.inverted();mind=float('inf');samples=0;nearest=None
 for v in cv:
  loc,nor,idx,dist=hb.find_nearest(inv@v)
  if loc is not None:
   wp=hand.matrix_world@loc;d=(wp-v).length
   if d<mind:mind=d;nearest=(list(v),list(wp),int(idx))
   if d<.035:samples+=1
 placards={}
 for role in ('BlondeFan','BrunetteFan','BlueFan','WhiteFan'):
  sign=b.data.objects.get(role+' | physical grip placard')
  if sign:
   pivot=V(actor[role]['right_hand']['distal_endpoint_world_xyz'])
   placards[role]=dict(actual_parent=sign.parent.name if sign.parent else None,actual_sign_grip_world=list(sign.matrix_world.translation),actual_distal_grip_distance=(sign.matrix_world.translation-pivot).length)
 source_papers=[dict(name=o.name,visible=not o.hide_render,world_xyz=list(o.matrix_world.translation)) for o in S.objects if o.name.startswith('Statue actual white crossing') or o.name.startswith('Statue source green falling')]
 actual_dust=[dict(name=o.name,visible=not o.hide_render,world_xyz=list(o.matrix_world.translation),scale=list(o.scale)) for o in S.objects if o.name.startswith('PIANO SOURCE DUST')]
 cashbb=bbox(cv);armbb=actor['Hero']['left_hand']['actual_mesh_world_bbox']
 # Actual upper-surface triangle raycast: sample physical cash footprint (not only AABB or vertices).
 probes=[];direction=inv.to_3x3()@V((0,0,-1));direction.normalize()
 for i in range(7):
  for j in range(5):
   x=cashbb[0]+(i+.5)*(cashbb[3]-cashbb[0])/7;y=cashbb[1]+(j+.5)*(cashbb[4]-cashbb[1])/5
   loc,nor,idx,dist=hb.ray_cast(inv@V((x,y,cashbb[5]+.12)),direction,6)
   if loc is not None:
    w=hand.matrix_world@loc;gap=cashbb[2]-w.z
    probes.append(dict(world_xy=[x,y],actual_native_arm_triangle=int(idx),surface_world_xyz=list(w),cash_lower_plane_gap=gap))
 good=[p for p in probes if abs(p['cash_lower_plane_gap'])<.025]
 plane_gap=min([abs(p['cash_lower_plane_gap']) for p in probes] or [99.0])
 return dict(ordinal=f,pts=f*512,scene_native_sha256=sha(scene),camera_world_xyz=list(S.camera.location),camera_matrix=matrix(S.camera),camera_lens=S.camera.data.lens,ground_landmark_world_xyz=[0,0,0],actor_samples=actor,actual_native_placard_grips=placards,source_paper_world=source_papers,actual_source_dust_world=actual_dust,portrait={'world_matrix':matrix(b.data.objects['SOURCE PHYSICAL HERO DISPLAY']),'texture':b.data.objects['Display | source native Hero Head'].active_material.node_tree.nodes.active.image.name},piano={'root_world_xyz':list(piano.matrix_world.translation),'main_world_bbox':bbox(pv),'actual_projected_bbox':projected_bbox(pv),'main_named_meshes':pianoparts,'main_foot_z':{n:pianoparts[n]['min_z'] for n in proof['main_piano_support_parts'] if n in pianoparts},'visible':not piano.hide_render,'physical_clearance_hero_y':bbox(pv)[1]-actor['Hero']['body_bbox'][4]},cash={'world_bbox':cashbb,'actual_projected_bbox':projected_bbox(cv),'world_matrix':matrix(cash),'visible':not cash.hide_render,'source_mesh_vertices':len(cash.data.vertices),'actual_nearest_native_left_arm_surface_distance':mind,'nearest_witness':nearest,'vertices_within_0035_of_native_surface':samples,'actual_aabb_overlap_xyz':[min(cashbb[i+3],armbb[i+3])-max(cashbb[i],armbb[i]) for i in range(3)],'actual_support_plane_gap':cashbb[2]-actor['Hero']['left_hand']['near_distal_top'],'actual_cash_footprint_support_rays':probes,'actual_close_upper_plane_ray_count':len(good),'actual_min_abs_physical_surface_ray_gap':plane_gap},global_shadows=S.eevee.use_shadows)
# Actual source original binder-generated packed images; stepped switch only, no geometry expression layers.
face=b.data.objects['Hero | Head'].active_material.node_tree.nodes.active
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.resolution_percentage=100
for f in ordinals:
 S.frame_set(f+1);idx=130 if f<=53 or 67<=f<=84 else 16 if 54<=f<=66 else 139
 face.image=b.data.images[f'Hero Misc {idx}'];b.context.view_layer.update()
 r=D/f'raw-f{f:04d}.png';S.render.filepath=str(r);b.ops.render.render(write_still=True)
 assert r.exists();w=all_world(f);w['native_raw_frame_sha256']=sha(r);(D/f'world-f{f:04d}.json').write_text(json.dumps(w,indent=2))
 print('ACTUAL NATIVE',revision,f,sha(r),flush=True)

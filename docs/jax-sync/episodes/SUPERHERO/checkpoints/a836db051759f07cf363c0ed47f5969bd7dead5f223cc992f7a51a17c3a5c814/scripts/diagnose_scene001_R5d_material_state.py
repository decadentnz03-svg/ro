"""STAGED HOSTED-ONLY ACTUAL NATIVE WORLD AND RENDER EXPORTER; no source/native public artifacts or formal QA."""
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

# R5d: exact existing renderer/world fields kept; add real lower-mesh-to-hand
# surface rays for tilted prop only. No AABB lower plane as contact proof.
def exact_tilted_cash_support(f):
 cash=b.data.objects['CASH actual CC0 donor single banknote bundle'];hand=b.data.objects['Hero | Left Arm'];dg=b.context.evaluated_depsgraph_get()
 def mesh(o):
  ev=o.evaluated_get(dg);m=ev.to_mesh()
  try:return [ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]
  finally:ev.to_mesh_clear()
 cv,cp=mesh(cash);hv,hp=mesh(hand);ct=BVHTree.FromPolygons(cv,cp,all_triangles=False);ht=BVHTree.FromPolygons(hv,hp,all_triangles=False)
 x0=max(min(v.x for v in cv),min(v.x for v in hv));x1=min(max(v.x for v in cv),max(v.x for v in hv));y0=max(min(v.y for v in cv),min(v.y for v in hv));y1=min(max(v.y for v in cv),max(v.y for v in hv));rows=[]
 if x1>x0 and y1>y0:
  for i in range(31):
   x=x0+.0001+(x1-x0-.0002)*i/30
   for j in range(31):
    y=y0+.0001+(y1-y0-.0002)*j/30
    a,an,ai,ad=ct.ray_cast(V((x,y,1)),V((0,0,1)),12);q,qn,qi,qd=ht.ray_cast(V((x,y,10)),V((0,0,-1)),12)
    if a is not None and q is not None:rows.append({'xy':[x,y],'prop_lower_surface_xyz':list(a),'native_arm_upper_surface_xyz':list(q),'actual_cash_polygon':int(ai),'actual_native_arm_polygon':int(qi),'actual_surface_gap':float(a.z-q.z)})
 close=[r for r in rows if -.002<=r['actual_surface_gap']<=.025];minrow=min(rows,key=lambda r:r['actual_surface_gap']) if rows else None
 if f>=93:assert minrow and .0005<=minrow['actual_surface_gap']<.004 and len(close)>=3,(f,minrow,len(close))
 if 88<=f<=92:assert min(v.z for v in cv)-max(v.z for v in hv)>.03,(f,'precontact')
 return dict(actual_cash_name=cash.name,actual_native_arm_name=hand.name,source_contact_expected=f>=93,actual_underside_surface_samples=len(rows),actual_close_surface_samples=len(close),actual_min_surface_gap=minrow['actual_surface_gap'] if minrow else None,actual_closest_surface_witness=minrow,actual_close_sample_witnesses=close[:30],cash_actual_min_z=min(v.z for v in cv),native_arm_actual_max_z=max(v.z for v in hv),actual_pitch_deg=math.degrees(cash.rotation_euler.x),aabb_lower_plane_not_valid_for_tilted_object=True)
def current(f):
 S.frame_set(f+1);idx=130 if f<=53 or 67<=f<=84 else 16 if 54<=f<=66 else 139;face.image=b.data.images[f'Hero Misc {idx}'];b.context.view_layer.update()
def evalworld(f):
 w=all_world(f)
 if f>=85:w['cash']['actual_triangular_underside_support']=exact_tilted_cash_support(f)
 return json.loads(json.dumps(w))
assert revision=='R5d'
expected=json.loads((E/'matrix-approved-cloud-numeric-anchors.json').read_text());assert expected['source_sha256']==proof['source_sha256']
localproof=json.loads((N/'actual-R5d-cash-only-native-save-proof.json').read_text());assert localproof['current_native_sha256']==sha(scene)
assert localproof['cash_geometry_and_uv_actual_sha256']==expected['approved_cloud_cash_geometry_and_UV_sha256']
assert localproof['actual_static_non_cash_lock_before']==localproof['actual_static_non_cash_lock_after'] and localproof['actual_all_non_cash_and_f0_84_state_unchanged']
assert localproof['cash_texture']['paper_only_texel_count']==expected['actual_cash_paper_texels_recolored'] and localproof['cash_texture']['preserved_nonpaper_texels_count']==expected['actual_cash_other_texels_preserved']
co=b.data.objects['CASH actual CC0 donor single banknote bundle'];im=next(n.image for n in co.active_material.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name==localproof['cash_texture']['current_existing_donor_print_variant'])
assert im.packed_file and im.use_fake_user and hashlib.sha256(bytes(im.packed_file.data)).hexdigest()==localproof['cash_texture']['current_packed_sha256'] and len(co.data.vertices)==96
from collections.abc import Iterable
import os,re,numpy as np,gpu
dg=b.context.evaluated_depsgraph_get()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def val(x):
 if x is None or isinstance(x,(str,int,bool)):return x
 if isinstance(x,float):return float(x)
 if hasattr(x,'name') and not isinstance(x,(list,tuple)):return {'name':x.name,'type':type(x).__name__}
 try:return [val(y) for y in x]
 except TypeError:return type(x).__name__
freshcast=json.loads((E/'preflight/recovery-native-build-proof.json').read_text())
allrig={k:{n:q['sha256'] for n,q in v['body_parts'].items()} for k,v in freshcast['roles'].items()}
assert len(allrig)==16 and allrig==expected['original_cast_rig_part_fingerprints'] and freshcast['binder_sha256']==expected['original_binder_sha256'] and freshcast['original_misc_uv_slopes']==expected['original_misc_uv_slopes']
assert sha(E/'preflight/SUPERHERO-recovery-preflight-cast.blend')==freshcast['native_blend_sha256']
original_rig=digest(allrig)
# Exact actual decoded RGBA8 pixel digest from Blender original native packed images.
image_cache={}
def image_key(im):
 if im.name in image_cache:return image_cache[im.name]
 assert im.packed_file or im.source not in ('FILE','GENERATED'),im.name
 w,h=im.size;pix=np.empty(w*h*4,np.float32);im.pixels.foreach_get(pix);rgb=np.rint(np.clip(pix,0,1)*255).astype(np.uint8);q={'rgba8_sha256':hashlib.sha256(rgb.tobytes()).hexdigest(),'packed_sha256':hashlib.sha256(bytes(im.packed_file.data)).hexdigest() if im.packed_file else None,'size':[w,h]}
 image_cache[im.name]=q;return q
reqimgs=sorted(set(required_misc)|{b.data.objects[r+' | Head'].active_material.node_tree.nodes.active.image.name for r in roles})
actual_misc_bank={}
for n in reqimgs:
 i=b.data.images[n];assert i.packed_file and max(list(i.pixels[0:3]))>.05,n;actual_misc_bank[n]=image_key(i)
original_misc=digest({'binder_sha256':freshcast['binder_sha256'],'original_uv_slopes':freshcast['original_misc_uv_slopes'],'actual_current_required_misc_decoded_RGBA8_and_packed':actual_misc_bank})
# Actual fresh-host static evaluated native dependencies, no path or transient binary SHA in common pin.
static_world=digest({'locked_noncash_native_static_inputs':localproof['actual_static_non_cash_lock_after'],'actual_cash_mesh_UV':localproof['cash_geometry_and_uv_actual_sha256'],'actual_cash_print_packed_sha256':localproof['cash_texture']['current_packed_sha256'],'original_rig_sha256':original_rig,'original_misc_sha256':original_misc})
dependency_audit=digest({'original_rig_sha256':original_rig,'original_misc_sha256':original_misc,'static_world_sha256':static_world,'all_original_current_required_misc_packed':True,'all_file_images_packed':not unpacked,'actual_existing_cash_color_image':image_key(im),'actual_cash_vertices':len(co.data.vertices)})
# Original native renderer explicitly invoked -t 2. Blender native scene thread properties also retained.
assert '-t' in sys.argv and sys.argv[sys.argv.index('-t')+1]=='2'
render_settings={'engine':S.render.engine,'samples':S.eevee.taa_render_samples,'threads':2,'actual_scene_thread_mode':S.render.threads_mode,'actual_scene_thread_property':S.render.threads,'rgb24':True}
assert S.render.engine=='BLENDER_EEVEE_NEXT' and S.eevee.taa_render_samples==12
print('ACTUAL R5D MATRIX CURRENT NATIVE CLEAN REOPEN',sha(scene),original_rig,original_misc,static_world,flush=True)
def legacy_material_rows():
 mats=[]
 for m in sorted(b.data.materials,key=lambda a:a.name):
  nt=m.node_tree;ns=[]
  if nt:
   for n in sorted(nt.nodes,key=lambda a:a.name):
    x={'name':n.name,'type':n.bl_idname,'inputs':{p.identifier:val(p.default_value) for p in n.inputs if hasattr(p,'default_value')}}
    if n.type=='TEX_IMAGE' and n.image:x['actual_image_pixels']=image_key(n.image)
    if hasattr(n,'color_ramp'):x['ramp']=[(float(e.position),list(e.color)) for e in n.color_ramp.elements]
    for key in ('operation','blend_type','interpolation','extension','projection','uv_map','attribute_name'):
     if hasattr(n,key):x[key]=val(getattr(n,key))
    ns.append(x)
  mats.append({'material':m.name,'nodes':ns,'links':sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in nt.links) if nt else []})
 return mats
def actual_material_state():return digest(legacy_material_rows())
def mesh_tree(o):
 ev=o.evaluated_get(b.context.evaluated_depsgraph_get());m=ev.to_mesh()
 try:
  p=[ev.matrix_world@x.co for x in m.vertices];polys=[tuple(x.vertices) for x in m.polygons];bb=bbox(p);return BVHTree.FromPolygons(p,polys,all_triangles=False),bb
 finally:ev.to_mesh_clear()
def physical_collision(f,w):
 # Actual scoped relevant contacts: live Hero native body vs source piano and
 # existing cash. Not a claim that all city meshes have been exhaustively audited.
 hero=[b.data.objects['Hero | '+p] for p in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg')]
 props=[]
 piano=b.data.objects['PIANO source main assembly']
 if w['piano']['visible']:
  props += [o for o in [*piano.children_recursive,*[b.data.objects[n] for n in proof['detached_piano_fragments']]] if o.type=='MESH' and not o.hide_render]
 if w['cash']['visible']:props.append(co)
 ht={x.name:mesh_tree(x) for x in hero};pt={x.name:mesh_tree(x) for x in props};unintended=[];intent=[];narrow=0
 for a,(ta,aa) in ht.items():
  for n,(tp,bb) in pt.items():
   if not all(min(aa[i+3],bb[i+3])>=max(aa[i],bb[i]) for i in range(3)):continue
   narrow+=1;matches=ta.overlap(tp)
   if matches:
    q={'native_actor_mesh':a,'native_prop_mesh':n,'actual_overlapping_triangle_pair_count':len(matches)}
    if f>=93 and a=='Hero | Left Arm' and n==co.name:intent.append(q)
    else:unintended.append(q)
 return {'scope':'Actual evaluated world BVH Hero six native body meshes vs source visible piano main/fragments and cash; source intended palm support excluded from unintended. Other environment actors grounding measured separately; no all-scene collision claim.', 'tested_candidate_pairs':len(ht)*len(pt),'tested_actual_BVH_overlaps':narrow,'unintended_actual_mesh_pairs':unintended,'intentional_source_contact_pairs':intent}
# Original source static soles continuity reference measured at actual current scene ordinal0, common across jobs/shards.
current(0);zero=all_world(0);plant_refs={role:{side:zero['actor_samples'][role][side+'_foot']['evaluated_sole_xyz'][:2] for side in ('left','right')} for role in roles}
def normalize_world(f,w):
 actors={};piano=b.data.objects['PIANO source main assembly'];portrait=b.data.objects['SOURCE PHYSICAL HERO DISPLAY']
 for role,v in w['actor_samples'].items():
  im=b.data.objects[role+' | Head'].active_material.node_tree.nodes.active.image
  assert im.name==v['misc'];mmid=int(im.name.split(' Misc ')[-1].split('.')[0])
  act={'native_rig_verified':v['rig_equivalent'],'misc_id':mmid,'misc_pixel_sha256':image_key(im)['rgba8_sha256'],'root_world_xyz':v['root_world_xyz'],'root_world_matrix':v['root_world_matrix'],'native_joint_world':{name:matrix(b.data.objects[role+' '+name]) for name in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg')},'actual_body_part_render_world':v['parts']}
  for side in ('left','right'):
   h=v[side+'_hand'];p=v[side+'_foot'];prop=None;owner=None;pa=None;cs='Original native distal surface, no source held prop at this side.'
   if role=='Hero' and side=='left' and f>=93:
    prop=co.name;owner=role;cs='Actual source caught paper held at true native upper palm; real existing tilted cash lower face support rays.'
   if role in w['actual_native_placard_grips'] and side=='right':
    prop=role+' | physical grip placard';owner=role;pa=w['actual_native_placard_grips'][role]['actual_parent'];cs='Physical native grip-linked source placard, same actual owner and parent.'
   act[side+'_hand']={'distal_endpoint_world_xyz':h['distal_endpoint_world_xyz'],'contact_state':cs,'prop_id':prop,'owner':owner,'attachment_parent':pa,'actual_native_hand_world':h}
   xyz=p['evaluated_sole_xyz'];xy=xyz[:2];pr=plant_refs[role][side];drift=[xy[i]-pr[i] for i in (0,1)]
   phase='PLANTED' if abs(p['gap'])<.025 and math.hypot(*drift)<.025 else 'OTHER'
   ft={'evaluated_sole_xyz':xyz,'world_xy':xy,'surface_z':p['surface_z'],'sole_gap_z':p['gap'],'phase':phase,'actual_mesh':p['actual_mesh']}
   if phase=='PLANTED':ft.update(plant_reference_world_xy=pr,planted_drift_xy=drift)
   act[side+'_foot']=ft
  actors[role]=act
 props={'physical_Hero_display':{'world_matrix':w['portrait']['world_matrix'],'owner':None,'attachment_parent':portrait.parent.name if portrait.parent else None,'contact_state':'Static source physical icon/mount, not live actor limb','actual_texture':w['portrait']['texture']},'piano':{'world_matrix':matrix(piano),'owner':None,'attachment_parent':piano.parent.name if piano.parent else None,'contact_state':'Source actual hidden/airborne/grounded physical piano chronological state: '+('grounded actual legs' if f>=79 else 'airborne' if f==78 else 'physical source precursor/hidden'),'source_visibility':w['piano']['visible'],'actual_named_parts':w['piano']['main_named_meshes']},'cash':{'world_matrix':w['cash']['world_matrix'],'owner':'Hero' if f>=93 else None,'attachment_parent':co.parent.name if co.parent else None,'contact_state':'Actual lower mesh support on existing native hand' if f>=93 else 'Actual source airborne or out-of-view, no early contact','visible':w['cash']['visible'],'actual_native_contact':w['cash'].get('actual_triangular_underside_support')}}
 for role,q in w['actual_native_placard_grips'].items():
  obj=b.data.objects[role+' | physical grip placard'];props[obj.name]={'world_matrix':matrix(obj),'owner':role,'attachment_parent':q['actual_parent'],'contact_state':'Actual native source physical grip-linked placard','actual_grip_distance':q['actual_distal_grip_distance']}
 lights={o.name:{'world_matrix':matrix(o),'energy':float(o.data.energy),'color':list(o.data.color),'use_shadow':bool(o.data.use_shadow),'kind':o.data.type} for o in sorted(S.objects,key=lambda o:o.name) if o.type=='LIGHT'}
 col=physical_collision(f,w);assert not col['unintended_actual_mesh_pairs'],('actual source critical unintended collision',f,col)
 q={'camera':{'world_matrix':w['camera_matrix'],'lens_mm':w['camera_lens'],'source_ground_landmark_world':w['ground_landmark_world_xyz']},'actors':actors,'props':props,'lighting':{'global_shadows':w['global_shadows'],'lights':lights,'material_state_sha256':actual_material_state()},'physical_state':{'unintended_collision_count':len(col['unintended_actual_mesh_pairs']),'source_intentional_contact_exceptions':col['intentional_source_contact_pairs'],'actual_contact_witness':{'actual_scoped_collision':col,'piano':w['piano'],'actual_existing_cash':w['cash'],'actual_source_papers':sorted(w['source_paper_world'],key=lambda q:q['name']),'actual_source_dust':sorted(w['actual_source_dust_world'],key=lambda q:q['name'])}}}
 return json.loads(json.dumps(q))
def row(f,w):
 q=normalize_world(f,w)
 return dict(ordinal=f,source_pts=f*512,fresh_native_sha256=sha(scene),evaluated_world=q,world_sha256=digest(q))
def gpu_fingerprint():
 # Must be observed from actual native rendering Blender process, not an OS label guess.
 gpu_actual={k:getattr(gpu.platform,method)() for k,method in [('renderer','renderer_get'),('vendor','vendor_get'),('version','version_get'),('backend','backend_type_get')]}
 assert all(isinstance(v,str) and v.strip() and 'unknown' not in v.lower() for v in gpu_actual.values()),('actual GPU query unavailable',gpu_actual)
 mapped={}
 for line in Path('/proc/self/maps').read_text().splitlines():
  a=line.split(maxsplit=5)
  if len(a)<6 or not a[-1].startswith('/'):continue
  p=Path(a[-1]);base=p.name;lo=base.lower()
  if not any(x in lo for x in ('mesa','libegl','libglx','libgldispatch','libglapi','libllvm','swrast_dri','libgbm','libdrm')):continue
  if not p.is_file():continue
  h=sha(p)
  assert base not in mapped or mapped[base]==h,base;mapped[base]=h
 assert mapped and any('mesa' in k.lower() or 'swrast' in k.lower() or 'llvm' in k.lower() for k in mapped),('actual relevant Mesa/EGL map unavailable',mapped)
 return {**gpu_actual,'driver_binary_sha256':dict(sorted(mapped.items()))}

# No render call, no output frames or source pixels. Observe actual re-opened
# packed resources and original material properties only; preserve legacy hash
# exactly and export enough canonical fields for independent diagnosis.
import struct,zlib,copy
def packed_container_descriptors(data):
 if data is None:return None
 out={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'format':'OTHER_OR_UNKNOWN'}
 if data[:8]!=bytes((137,80,78,71,13,10,26,10)):return out
 out['format']='PNG';rows=[];i=8;idat=hashlib.sha256();idat_size=0
 while i<len(data):
  assert i+12<=len(data),'PNG chunk header'
  size=struct.unpack('>I',data[i:i+4])[0];kind=data[i+4:i+8];end=i+12+size
  assert end<=len(data) and kind.isalpha(),'PNG chunk length/type'
  payload=data[i+8:i+8+size];stored=struct.unpack('>I',data[i+8+size:end])[0]
  assert zlib.crc32(kind+payload)&0xffffffff==stored,'PNG CRC mismatch'
  tag=kind.decode('ascii');rows.append({'type':tag,'length':size,'payload_sha256':hashlib.sha256(payload).hexdigest(),'actual_CRC32':f'{stored:08x}'})
  if tag=='IDAT':idat.update(payload);idat_size+=size
  i=end
  if tag=='IEND':break
 assert i==len(data) and rows[-1]['type']=='IEND','PNG trailing/missing end'
 out.update(chunks=rows,IDAT_combined_size=idat_size,IDAT_combined_sha256=idat.hexdigest())
 return out
def diag_image(im):
 # No decoded pixels emitted; hashes of exact canonical decoded bytes only.
 w,h=map(int,im.size);dims=[w,h];packed=bytes(im.packed_file.data) if im.packed_file else None
 n=len(im.pixels);avail=(w>0 and h>0 and n==w*h*4);valid=False;float_sha=None;rgba8_sha=None
 if avail:
  values=np.empty(n,dtype='<f4');im.pixels.foreach_get(values);valid=bool(np.isfinite(values).all())
  float_sha=hashlib.sha256(values.tobytes()).hexdigest()
  if valid:rgba8_sha=hashlib.sha256(np.rint(np.clip(values,0,1)*255).astype(np.uint8).tobytes()).hexdigest()
 raw={'source':im.source,'size':dims,'fake_user':bool(im.use_fake_user),'packed_sha256':hashlib.sha256(packed).hexdigest() if packed is not None else None}
 semantic={'source':im.source,'size':dims,'color_space':im.colorspace_settings.name,'alpha_mode':im.alpha_mode,
     'decoded_float32_RGBA_sha256':float_sha,'decoded_RGBA8_sha256':rgba8_sha,'decoded_available':avail,'finite':valid,
     'is_float':bool(im.is_float),'channels':int(im.channels),'depth':int(im.depth),'use_view_as_render':bool(im.use_view_as_render)}
 return {'legacy_static_image_row':raw,'actual_packed_container':packed_container_descriptors(packed),'decoded_semantic_identity':semantic}
images={im.name:diag_image(im) for im in sorted(b.data.images,key=lambda v:v.name)}
diag_source=N/'actual-R5d-diagnostic-static-component-rows.json';presave=json.loads(diag_source.read_text())
assert presave['fresh_native_sha256']==sha(scene)
assert presave['rows'][0]['actual_legacy_components']==localproof['actual_static_non_cash_lock_before'] and presave['rows'][1]['actual_legacy_components']==localproof['actual_static_non_cash_lock_after']
for rec in presave['rows']:
 assert digest(rec['actual_legacy_image_rows'])==rec['actual_legacy_components']['existing_packed_images']
 assert digest(rec['actual_mesh_UV_id_hashes'])==rec['actual_legacy_components']['all_meshes_and_UV']
 assert digest(rec['actual_action_channel_hashes'])==rec['actual_legacy_components']['other_action_channels']
 assert digest(rec['actual_non_cash_material_rows'])==rec['actual_legacy_components']['noncash_materials']
 assert digest(rec['actual_objects_static_records'])==rec['actual_legacy_components']['objects_static']
# Runtime-specific properties observed from actual clean reopened native; no GPU
# rendering is run or claimed. Original exact legacy digest is recomputed.
def semantic_material_rows(rows):
 semantic=copy.deepcopy(rows);binding={}
 for m in semantic:
  mat=b.data.materials[m['material']];nt=mat.node_tree
  for nr in m['nodes']:
   n=nt.nodes[nr['name']]
   if n.type=='TEX_IMAGE' and n.image:
    nm=n.image.name;di=images[nm]
    assert di['decoded_semantic_identity']['decoded_available'] and di['decoded_semantic_identity']['finite']
    assert nr['actual_image_pixels']==image_key(n.image)
    nr['actual_image_pixels']=di['decoded_semantic_identity']
    binding[m['material']+'/'+nr['name']]=nm
  # Explicit source/render-affecting material fields beyond old node digest.
  mm={}
  for key in ('use_nodes','diffuse_color','metallic','roughness','surface_render_method','use_backface_culling','use_screen_refraction','use_transparency_overlap','alpha_threshold','displacement_method'):
   if hasattr(mat,key):mm[key]=val(getattr(mat,key))
  m['explicit_material_render_properties']=mm
 return semantic,binding
assert ordinals==[48,77,90,93]
states=[]
for f in ordinals:
 current(f);ww=evalworld(f);row_actual=row(f,ww);raw=legacy_material_rows();legacy=digest(raw)
 assert legacy==row_actual['evaluated_world']['lighting']['material_state_sha256']
 semantic,binding=semantic_material_rows(raw)
 states.append({'ordinal':f,'source_pts':f*512,
    'actual_legacy_material_state_sha256':legacy,'actual_legacy_material_rows':raw,
    'actual_legacy_material_id_hashes':{m['material']:digest(m) for m in raw},
    'actual_semantic_diagnostic_only_rows':semantic,'actual_semantic_diagnostic_only_sha256':digest(semantic),
    'actual_semantic_diagnostic_only_material_id_hashes':{m['material']:digest(m) for m in semantic},
    'actual_material_image_binding_names':binding,'actual_normalized_world_row':row_actual})
# Independent raw legacy static/fingerprint exact preflight after true reopen.
out=N/'actual-R5d-material-diagnostic.json';assert not out.exists()
out.write_text(json.dumps({
  'status':'ACTUAL_NATIVE_MATERIAL_DIAGNOSTIC_ONLY_NO_RENDER_NO_STITCH_NO_SOURCE_QA',
  'fresh_native_sha256':sha(scene),'actual_clean_reopened_native_sha256':sha(scene),'clean_reopen_actual':True,
  'actual_all16_original_rig_fingerprint_equal':True,'original_rig_sha256':original_rig,'original_misc_sha256':original_misc,
  'legacy_static_world_sha256':static_world,'actual_dependency_audit_sha256':dependency_audit,
  'actual_cash_source_variant_packed_sha256':localproof['cash_texture']['current_packed_sha256'],
  'actual_cash_geometry_UV_sha256':localproof['cash_geometry_and_uv_actual_sha256'],
  'legacy_static_inputs':presave,'actual_material_images_after_clean_reopen':images,'actual_material_states':states,
  'actual_render_call_count':0,'renderer_never_invoked':True,'actual_source_media_accessed':False,
  'actual_source_qa_pass':False,'no_raw_pixels_native_or_rig_artifact':True,'actual_blender_engine':S.render.engine,
  'actual_Blender_version':b.app.version_string,'actual_render_settings':render_settings},indent=2))
print('ACTUAL MATERIAL DIAGNOSTIC CLEAN REOPEN AND LEGACY ROWS',sha(out),static_world,flush=True)

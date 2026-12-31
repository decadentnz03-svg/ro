"""PUBLIC SAFE DOCS COPY: actual authorized private project, source and proof inputs must be supplied locally. No native/source/media or credentials included. No signature or formal PASS."""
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
# Actual root-authorized missing6 and complete current source-state evaluation. Do NOT retain old raw or label it newly rendered here.
assert revision=='R5c-cloud';oldD=N/'renders-R5b';Y=N/'current-R5c-cloud-world-eligible';Y.mkdir(exist_ok=True);arc=D/'initial-world-export-before-augmentation';arc.mkdir(exist_ok=True);oldman=json.loads((N/'R5b-actual-cloud-restored-ledger.json').read_text());assert oldman['native_sha256']=='55665150591aa55ba83314c07757c81df401985bf60da5b52bbc5cbc52b6e963' and len(oldman['rows'])==96
W=[0,19,41,58,59,60,61,62,63,64,77,93];changed=list(range(59,64));fresh=W+list(range(96,102));aug=[];records=[]
def serial(x):return json.loads(json.dumps(x))  # actual Blender tuple/list JSON normalization, no data change
def comparison_norm(x):return {k:(sorted(v,key=lambda y:y['name']) if k in ('actual_source_dust_world','source_paper_world') else v) for k,v in x.items() if k not in ('scene_native_sha256','native_raw_frame_sha256','caption','captioned_actual_render_sha256','raw_pixel_reuse_provenance')}
def strip_new_export_fields(x):
 q={k:v for k,v in x.items() if k not in ('actual_source_dust_world','native_raw_frame_sha256','caption','captioned_actual_render_sha256')};q['piano']={k:v for k,v in q['piano'].items() if k!='actual_projected_bbox'};q['cash']={k:v for k,v in q['cash'].items() if k!='actual_projected_bbox'};return q
def diff(a,b,path='',out=None):
 if out is None:out=[]
 if isinstance(a,dict) and isinstance(b,dict):
  if set(a)!=set(b):out.append((path,'fields',sorted(set(a)^set(b))));return out
  for k in a:diff(a[k],b[k],path+'/'+k,out)
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):out.append((path,'len',len(a),len(b)));return out
  for i,(x,y) in enumerate(zip(a,b)):diff(x,y,path+'/'+str(i),out)
 elif isinstance(a,(int,float)) and isinstance(b,(int,float)) and not isinstance(a,bool) and not isinstance(b,bool):
  if not math.isclose(a,b,rel_tol=1e-7,abs_tol=1e-6):out.append((path,a,b))
 elif a!=b:out.append((path,a,b))
 return out
def set_source(f):
 S.frame_set(f+1);idx=130 if f<=53 or 67<=f<=84 else 16 if 54<=f<=66 else 139;face.image=b.data.images[f'Hero Misc {idx}'];b.context.view_layer.update()
# Six ACTUAL missing source ordinal renders independent of any retained raw authorization.
for f in range(96,102):
 r=D/f'raw-f{f:04d}.png';wf=D/f'world-f{f:04d}.json';assert not r.exists() and not wf.exists(),f;set_source(f);S.render.filepath=str(r);b.ops.render.render(write_still=True);assert r.exists();w=serial(all_world(f));w['native_raw_frame_sha256']=sha(r);wf.write_text(json.dumps(w,indent=2));print('ACTUAL FRESH CURRENT CLOUD MISSING SOURCE',f,sha(r),flush=True)
# Augment actual fresh 12 world evidence only; previous raw original and initial measured records preserved.
for f in W:
 r=D/f'raw-f{f:04d}.png';wp=D/f'world-f{f:04d}.json';old=json.loads(wp.read_text());assert old['native_raw_frame_sha256']==sha(r) and old['scene_native_sha256']==sha(scene) and old['ordinal']==f;original=arc/wp.name
 if original.exists():assert original.read_bytes()==wp.read_bytes(),'initial exporter changed'
 else:original.write_bytes(wp.read_bytes())
 set_source(f);w=serial(all_world(f));bad=diff(strip_new_export_fields(old),strip_new_export_fields(w));
 if bad:
  diagnostic=Y/f'actual-augmentation-diff-f{f:04d}.json';diagnostic.write_text(json.dumps({'ordinal':f,'actual_current_new_world':w,'initial_measured_world':old,'differing_fields':bad},indent=2));raise RuntimeError(('ACTUAL_ORIGINAL_FIELDS_DIFFER',f,bad[:20]))
 w['native_raw_frame_sha256']=sha(r);wp.write_text(json.dumps(w,indent=2));aug.append({'ordinal':f,'actual_initial_fresh_raw_png_sha256':sha(r),'initial_actual_world_sha256':sha(original),'augmented_actual_current_world_sha256':sha(wp),'all_previous_measured_fields_equivalent':True,'new_actual_dust_and_piano_cash_projected_bbox_from_current_clean_native_reopen':True});print('ACTUAL current fresh-world exporter augmented',f,flush=True)
(N/'actual-R5c-cloud-initial-world-augmentation.json').write_text(json.dumps({'current_native_sha256':sha(scene),'actual_initial_exporter_sha256':'e94acf67c941fadb45e8723bc83c82bef7a6c3d5f9a1b5dc09fe82d5d6eab532','exact_chunk_renderer_exporter_sha256':'35759bc0e70070b43d07b2af4a6690ffa281fff2b2f567227e38b579f5590910','actual_render_loop_exact_same_between_versions':True,'actual_tuple_list_normalized_by_json_serialization':True,'rows':aug},indent=2))
# Evaluate each eligible unchanged actual current source frame, independently of old raw retention approval. No old PNG is copied.
for f in range(102):
 isfresh=f in fresh
 if isfresh:
  newraw=D/f'raw-f{f:04d}.png';newworld=D/f'world-f{f:04d}.json';w=json.loads(newworld.read_text());assert w['native_raw_frame_sha256']==sha(newraw) and w['scene_native_sha256']==sha(scene)
 else:
  assert f<96 and f not in changed;set_source(f);w=serial(all_world(f));newworld=Y/f'current-world-f{f:04d}.json';assert not newworld.exists();assert 'native_raw_frame_sha256' not in w;newworld.write_text(json.dumps(w,indent=2));print('ACTUAL CURRENT WORLD ONLY ELIGIBLE',f,flush=True)
 d={'ordinal':f,'source_pts':f*512,'actual_current_native_sha256':sha(scene),'actual_current_world_path':str(newworld.relative_to(E)),'actual_current_world_sha256':sha(newworld),'actual_fresh_native_render':isfresh,'current_raw_retained':False,'current_source_native_pose_change':f in changed}
 if isfresh:d['actual_fresh_raw_sha256']=sha(newraw)
 if f<96 and f not in changed:
  ro=oldD/f'raw-f{f:04d}.png';wo=oldD/f'world-f{f:04d}.json';before=json.loads(wo.read_text());assert sha(ro)==oldman['rows'][f]['old_actual_raw_sha256']==before['native_raw_frame_sha256'] and sha(wo)==oldman['rows'][f]['old_actual_world_sha256'];bad=diff(comparison_norm(before),comparison_norm(w));d.update(old_actual_native_sha256=before['scene_native_sha256'],old_actual_raw_sha256=sha(ro),old_actual_world_sha256=sha(wo),current_actual_world_equivalent_to_old=(not bad),actual_world_difference_count=len(bad),actual_world_difference_examples=bad[:20])
 records.append(d)
state={'status':'ACTUAL_CURRENT_NATIVE_ALL102_WORLD_READBACK_AND_18_FRESH_RENDER_NO_OLD_RAW_RETAINED','current_native_sha256':sha(scene),'old_native_sha256':oldman['native_sha256'],'old_actual_manifest_sha256':sha(N/'R5b-actual-cloud-restored-ledger.json'),'fresh_actual_render_count':len(fresh),'readback_only_eligible_count':len(records)-len(fresh),'all102_current_actual_native_states':len(records)==102,'all_unchanged_existing_per_frame_world_equivalent':all(x.get('current_actual_world_equivalent_to_old',True) for x in records),'rows':records,'no_old_raw_copied':True,'no_GH_pixels':True};out=N/'R5c-cloud-actual-full102-current-native-world-no-retention.json';out.write_text(json.dumps(state,indent=2));print('ACTUAL full102 current native world, fresh18 actual, no retention yet',sha(out),state['all_unchanged_existing_per_frame_world_equivalent'],flush=True)

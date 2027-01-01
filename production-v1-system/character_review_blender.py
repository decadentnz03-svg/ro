"""Actual GH-only review stills. Focus uses a separate temporary scene linking ONLY the exact native owner hierarchy.
No animated hide_render override, no production marker camera in focus, no copied/remeshed actors or source file save.
"""
import bpy,math,json,sys,os,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def pose_digest(names,d):
 rows=[]
 for n in names:
  e=bpy.data.objects[n].evaluated_get(d)
  shape=[] if e.type!='MESH' or e.data.shape_keys is None else [(k.name,round(float(k.value),9)) for k in e.data.shape_keys.key_blocks]
  bones=[] if e.type!='ARMATURE' else [(b.name,[[round(float(v),8) for v in row] for row in b.matrix],[[round(float(v),8) for v in row] for row in b.matrix_basis]) for b in sorted(e.pose.bones,key=lambda b:b.name)]
  rows.append([n,[[round(float(v),8) for v in row] for row in e.matrix_world],bool(e.hide_render),shape,bones])
 return hashlib.sha256(json.dumps(rows,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def activate(scene,f):
 bpy.context.window.scene=scene
 scene.frame_set(f)
 bpy.context.view_layer.update()
 return bpy.context.evaluated_depsgraph_get()
def marker_signature(scene):
 return [(m.frame,m.name,m.camera.name if m.camera else None) for m in scene.timeline_markers]
def native_camera(scene,f,base):
 marks=sorted([m for m in scene.timeline_markers if m.camera and m.frame<=f],key=lambda m:m.frame)
 return marks[-1].camera if marks else base
def view_settings_copy(source,focus):
 focus.render.engine=source.render.engine
 focus.render.fps=source.render.fps;focus.render.fps_base=source.render.fps_base
 focus.display_settings.display_device=source.display_settings.display_device
 focus.view_settings.view_transform=source.view_settings.view_transform
 focus.view_settings.look=source.view_settings.look
 focus.view_settings.exposure=source.view_settings.exposure
 focus.view_settings.gamma=source.view_settings.gamma
 focus.view_settings.use_curve_mapping=source.view_settings.use_curve_mapping
 # Review-only clean studio light; original materials/pose unchanged. No production compositor/FX in this independent inspection scene.
 focus.use_nodes=False
def configure(scene):
 scene.render.resolution_x=540;scene.render.resolution_y=960;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.film_transparent=False
def light(scene,name,position,target,power,size,color):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color
 if hasattr(data,'specular_factor'):data.specular_factor=.06
 o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.location=position;o.rotation_euler=(target-position).to_track_quat('-Z','Y').to_euler();return o
def get_root(actor,parts,row):
 q=[x for x in parts if x['part_id']=='root'];assert len(q)==1
 return q[0]['object']
def collection_render_enabled(names,view_layer):
 # Actual active render collection paths; source roles can have hidden face-preset collections.
 visible=set()
 def walk(lc,inherited):
  col=lc.collection;enabled=inherited and not lc.exclude and not col.hide_render
  if enabled:visible.update(o.name for o in col.objects)
  for child in lc.children:walk(child,enabled)
 walk(view_layer.layer_collection,True)
 return {n:n in visible for n in names}
def effective_render_visibility(names,view_layer):
 c=collection_render_enabled(names,view_layer)
 return {n:bool(c[n] and not bpy.data.objects[n].hide_render and getattr(bpy.data.objects[n],'visible_camera',True)) for n in names}
def create_focus(source,f,actor,parts,row,source_pose,scope=None):
 """Actual same existing role Objects linked into a distinct scene, not duplicated/converted or posed."""
 names=[q['object'] for q in parts];root_name=get_root(actor,parts,row);r=bpy.data.objects[root_name]
 assert root_name in names
 if scope is not None and scope[0]=='JFCH02' and str(scope[1]).lower()=='sky01':
  # Exact actual EP02 stock identity includes an owned semantic leaf slot under external fit parent
  # and stage carrier with all drawable descendants; root remains anatomical actor front.
  ids={x['part_id']:x['object'] for x in parts};assert {'root','stage_carrier','slot'}<=set(ids)
  carrier=bpy.data.objects[ids['stage_carrier']];slot=bpy.data.objects[ids['slot']]
  assert r.parent==carrier and carrier.parent is None and slot.type=='EMPTY' and not slot.children
  assert slot.parent is not None and slot.parent.name=='BLOCKING_WORLD_ONLY_unit_fit' and slot.parent.name not in names
  assert ({o.name for o in [carrier,*carrier.children_recursive]}&set(names))==set(names)-{slot.name}
  owner_structure={'anatomical_root':root_name,'owned_stage_carrier':carrier.name,'owned_semantic_leaf_slot':slot.name,'exact_scope':'JFCH02 sky01 only'}
 else:
  assert r.parent is None or r.parent.name not in names
  assert len({o.name for o in [r,*r.children_recursive]}&set(names))==len(names)
  owner_structure={'anatomical_root':root_name,'single_owner_root':root_name}
 original_collection_paths=collection_render_enabled(names,bpy.context.view_layer)
 original_effective_vis=effective_render_visibility(names,bpy.context.view_layer)
 # Save original source frame/root pose in source depsgraph (caller), then use only this owner's objects.
 focus=bpy.data.scenes.new('JFCH REVIEW ONLY '+row['id'])
 focus.frame_start=source.frame_start;focus.frame_end=source.frame_end
 view_settings_copy(source,focus);configure(focus)
 hidden=bpy.data.collections.new('JFCH review preserve hidden owner collection '+row['id']);hidden.hide_render=True;focus.collection.children.link(hidden)
 for n in names:(focus.collection if original_collection_paths[n] else hidden).objects.link(bpy.data.objects[n])
 assert {o.name for o in focus.objects}==set(names) and len(focus.timeline_markers)==0
 d=activate(focus,f);assert pose_digest(names,d)==source_pose,'Isolated review scene source role actual pose/visibility/shape/bone differs'
 assert effective_render_visibility(names,bpy.context.view_layer)==original_effective_vis,'Effective source collection and drawable visibility differs'
 root=bpy.data.objects[root_name].evaluated_get(d)
 points=[]
 for name in names:
  o=bpy.data.objects[name]
  if o.type!='MESH' or not original_effective_vis[name]:continue
  e=o.evaluated_get(d);points.extend([e.matrix_world@Vector(v) for v in e.bound_box])
 assert points
 lo=Vector(tuple(min(v[k] for v in points) for k in range(3)));hi=Vector(tuple(max(v[k] for v in points) for k in range(3)));target=(lo+hi)/2
 front=root.matrix_world.to_quaternion()@Vector((0,-1,0));front.z=0;front.normalize();direction=Matrix.Rotation(math.radians(row['yaw_deg']),3,'Z')@front
 dat=bpy.data.cameras.new('JFCH real focus camera '+row['id']);dat.lens=55;dat.sensor_fit='HORIZONTAL';dat.sensor_width=36.;dat.dof.use_dof=False
 cam=bpy.data.objects.new('JFCH real focus camera '+row['id'],dat);focus.collection.objects.link(cam);focus.camera=cam
 # Min distance fitting every visible original evaluated owner mesh; do not leave subject arbitrarily tiny.
 def measure(distance):
  pos=target+direction*distance+Vector((0,0,.13*(hi.z-lo.z)));rot=(target-pos).to_track_quat('-Z','Y');q=rot.inverted()
  v=[q@(x-pos) for x in points];p=[(.5+x.x/max(.000001,-x.z)*55/36,.5+x.y/max(.000001,-x.z)*55/36*540/960,-x.z) for x in v]
  bbox=[min(a[0] for a in p),min(a[1] for a in p),max(a[0] for a in p),max(a[1] for a in p)]
  fit=all(x[2]>.2 for x in p) and .055<=bbox[0] and bbox[2]<=.945 and .055<=bbox[1] and bbox[3]<=.945
  return fit,pos,rot,bbox
 low=.22;high=max(3.,max(hi-lo)*3.)
 while not measure(high)[0]:high*=1.3;assert high<150
 for _ in range(32):
  mid=(low+high)/2
  if measure(mid)[0]:high=mid
  else:low=mid
 fit,pos,rot,bounds=measure(high+.001);assert fit
 cam.location=pos;cam.rotation_euler=rot.to_euler()
 w=bpy.data.worlds.new('JFCH temporary neutral game backdrop '+row['id']);w.use_nodes=True;bg=w.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.19,.23,.29,1);bg.inputs['Strength'].default_value=.48;focus.world=w
 side=Vector((direction.y,-direction.x,0));H=max(hi.z-lo.z,2.)
 lights=[light(focus,'JFCH review diffuse key',target+direction*H*.9+side*H*.6+Vector((0,0,H*.65)),target,430*(H/4.5)**2,4.2*(H/4.5),(1.,.95,.85)),light(focus,'JFCH review diffuse fill',target+direction*H*.75-side*H*.75+Vector((0,0,H*.4)),target,280*(H/4.5)**2,4.6*(H/4.5),(.89,.95,1.)),light(focus,'JFCH review silhouette fill',target-direction*H*.55+Vector((0,0,H*.85)),target,160*(H/4.5)**2,3.2*(H/4.5),(1.,.97,.91))]
 d=activate(focus,f)
 assert focus.camera==cam and len(focus.timeline_markers)==0
 assert {o.name for o in focus.objects}==set(names)|{cam.name,*[o.name for o in lights]}
 assert pose_digest(names,d)==source_pose
 evidence={'focus_scene':focus.name,'camera_object':cam.name,'camera_world':list(pos),'target_world':list(target),'lens':55,'actual_actor_ndc_bbox':bounds,'actor_world_bbox':[list(lo),list(hi)],'review_yaw_from_actual_actor_front_deg':row['yaw_deg'],'actual_same_linked_owner_objects':len(names),'actual_owner_structure':owner_structure,'effective_source_owner_visibility_equal':True,'effective_source_owner_visibility_sha256':hashlib.sha256(json.dumps(original_effective_vis,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'temporary_hidden_collection':hidden.name,'foreign_source_actor_objects':0,'marker_count':0,'actual_focus_pose_sha256_equal_source':True,'neutral_focus_only':'Exact source native actor pose and materials, independent neutral light, no parcel/environment/compositor effects; source scene/group images separately use actual native camera.'}
 return focus,cam,lights,w,evidence
def drop_focus(source,focus,cam,lights,w,f):
 bpy.context.window.scene=source
 hidden=[c for c in focus.collection.children if c.name.startswith('JFCH review preserve hidden owner collection ')]
 bpy.data.scenes.remove(focus,do_unlink=True)
 for c in hidden:
  if c.users==0:bpy.data.collections.remove(c)
 for o in [cam,*lights]:
  dat=o.data;typ=o.type;bpy.data.objects.remove(o,do_unlink=True)
  if dat.users==0:
   if typ=='CAMERA':bpy.data.cameras.remove(dat)
   elif typ=='LIGHT':bpy.data.lights.remove(dat)
 if w.users==0:bpy.data.worlds.remove(w)
 return activate(source,f)
def face_state(actual):
 # Exact R14 native expression layer: base20 original genuine packed unchanged, genuine115 node inactive at requested n96/114/119; verify full actual linked chain + selector across source, isolated focus, lifecycle then restored.
 obj=bpy.data.objects[actual['head_object']];m=obj.active_material;assert m.name==actual['head_mat'];nt=m.node_tree
 base=nt.nodes.get('Image Texture');assert base and base.type=='TEX_IMAGE' and base.image and base.image.packed_file
 s=actual['selector'];mix=nt.nodes[s['selector']];assert mix.type=='MIX_RGB' and mix.blend_type=='MIX'
 assert mix.inputs[0].default_value==s['expected_factor']==0.0
 assert len(mix.inputs[1].links)==1 and mix.inputs[1].links[0].from_node==base and mix.inputs[1].links[0].from_socket.name=='Color'
 assert len(mix.inputs[2].links)==1;variant=mix.inputs[2].links[0].from_node;assert variant.type=='TEX_IMAGE' and variant.image.packed_file
 assert hashlib.sha256(variant.image.packed_file.data).hexdigest()==s['packed_sha256'] and variant.image.get('owner_exact_png_sha256')==s['raw_sha256'] and variant.image.get('owner_exact_member')==s['member']
 col=nt.nodes.get('Principled BSDF').inputs['Base Color'];assert len(col.links)==1 and col.links[0].from_node==mix and col.links[0].from_socket.name=='Color'
 sha_im=hashlib.sha256(base.image.packed_file.data).hexdigest();assert sha_im==actual['packed_composite_sha256']
 return {'head_object':obj.name,'head_mat':m.name,'image':base.image.name,'packed_composite_sha256':sha_im,'source_active_selector_match':True,'selector_node':mix.name,'actual_selector_factor':float(mix.inputs[0].default_value),'inactive_variant_sha256':s['packed_sha256'],'inactive_variant_raw_sha256':s['raw_sha256'],'colorspace':base.image.colorspace_settings.name,'dimensions':list(base.image.size),'raw_owner_png_sha256':actual['raw_owner_png_sha256'],'source_member':actual['member']}
def render_actual(scene,cam,names,file,kind,actual_native_frame,exact_face=None):
 """Observe actual render lifecycle instead of a pre-call camera assertion."""
 expected_scene=scene.name;expected_camera=cam.name;expected_objects={o.name for o in scene.objects};events=[]
 def evidence(sc,phase):
  cam_actual=sc.camera.name if sc.camera else None;objects={o.name for o in sc.objects};cam_count=sum(o.type=='CAMERA' for o in sc.objects)
  events.append({'phase':phase,'actual_native_frame1':sc.frame_current,'scene':sc.name,'camera':cam_actual,'object_count':len(objects),'camera_count':cam_count,'marker_count':len(sc.timeline_markers),'same_expected_scene_camera_objects':sc.name==expected_scene and cam_actual==expected_camera and objects==expected_objects,'selected_owner_objects_present':set(names)<=objects})
  if exact_face:events[-1]['actual_face_state']=face_state(exact_face)
 def pre(sc,*_):evidence(sc,'render_pre')
 def post(sc,*_):evidence(sc,'render_post')
 bpy.app.handlers.render_pre.append(pre);bpy.app.handlers.render_post.append(post)
 try:
  scene.render.filepath=str(file)
  bpy.ops.render.render(scene=scene.name,write_still=True)
 finally:
  bpy.app.handlers.render_pre.remove(pre);bpy.app.handlers.render_post.remove(post)
 assert file.is_file() and file.stat().st_size>1000
 assert {r['phase'] for r in events}=={'render_pre','render_post'} and all(r['same_expected_scene_camera_objects'] and r['selected_owner_objects_present'] and r['actual_native_frame1']==actual_native_frame for r in events),events
 if kind=='focused-role':
  assert all(r['camera_count']==1 and r['marker_count']==0 for r in events),events
 return events
def main():
 a=sys.argv[sys.argv.index('--')+1:];P=Path(a[0]);out=Path(a[1]);admit=Path(a[2]);plan=json.loads((P/'character-review-plan.json').read_text());approval=json.loads(admit.read_text());source=bpy.context.scene
 assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted'
 assert os.environ.get('GITHUB_REPOSITORY')==plan['repository'] and os.environ.get('GITHUB_REF')==plan['branch'] and os.environ.get('GITHUB_RUN_ID','').isdigit()
 assert plan['purpose']=='character_review_only_no_scene_lock' and approval['status']=='REVIEW_ONLY_ADMITTED_NO_PRODUCTION_LOCK'
 assert sha(Path(bpy.data.filepath))==plan['native_sha256']==approval['native_sha256'] and sha(P/'character-review-plan.json')==approval['plan_sha256']
 spec=json.loads((P/'spec.json').read_text());inv=json.loads((P/spec['inventory']).read_text())
 out.mkdir(parents=True,exist_ok=True);images=out/'png';images.mkdir(exist_ok=True)
 actor_names={k:[q['object'] for q in a['parts']] for k,a in inv['actors'].items()}
 source_objects={o.name for o in source.objects};base_cam=source.camera;base_markers=marker_signature(source);baseworld=source.world
 prop=set(inv['prop_anchors'].values())|{o.name for o in source.objects if o.parent and o.parent.name in inv['prop_anchors'].values()}
 all_roles=sorted(set().union(*map(set,actor_names.values()))|prop)
 configure(source);receipts=[]
 for kind,rows in [('focused-role',plan['portraits']),('source-relative-position',plan['positions'])]:
  for row in rows:
   f=spec['blender_first_frame']+row['output_ordinal']-spec['output_ordinals'][0]
   d=activate(source,f)
   assert {o.name for o in source.objects}==source_objects and source.world==baseworld and marker_signature(source)==base_markers
   expected=native_camera(source,f,base_cam);assert source.camera==expected
   actor=row.get('actor');names=actor_names[actor] if actor else all_roles
   rawpose=pose_digest(names,d);original=source.camera.name;file=images/(row['id']+'.png')
   if actor:
    exact_face=plan['exact_authored_role_face_states'][actor];source_face=face_state(exact_face)
    focus,cam,lights,w,metadata=create_focus(source,f,actor,inv['actors'][actor]['parts'],row,rawpose,(spec['episode'],spec['scene']))
    assert face_state(exact_face)==source_face
    events=render_actual(focus,cam,names,file,kind,f,exact_face)
    assert all(e['actual_face_state']==source_face for e in events)
    d=activate(focus,f);after=pose_digest(names,d);assert after==rawpose and face_state(exact_face)==source_face
    assert hashlib.sha256(json.dumps(effective_render_visibility(names,bpy.context.view_layer),sort_keys=True,separators=(',',':')).encode()).hexdigest()==metadata['effective_source_owner_visibility_sha256']
    d=drop_focus(source,focus,cam,lights,w,f)
    assert pose_digest(names,d)==rawpose and source.camera==expected and marker_signature(source)==base_markers
    metadata['confirmed_actual_after_render_pose_sha256']=after
    metadata['original_source_scene_unchanged_after_focus']=True
    assert face_state(exact_face)==source_face
    metadata['source_focus_after_restored_actual_face_state']=source_face
   else:
    cam=source.camera;metadata={'native_active_camera':cam.name,'camera_world':list(cam.matrix_world.translation),'lens':cam.data.lens,'exact_source_native_scene_camera_and_all_actors_unchanged':True}
    events=render_actual(source,cam,names,file,kind,f)
    d=activate(source,f);assert pose_digest(names,d)==rawpose and source.camera==expected
   rr={'kind':kind,'row':row,'source_sha256':plan['source_sha256'],'native_sha256':plan['native_sha256'],'source_actual_native_frame1':f,'source_native_pose_sha256':rawpose,'native_original_scene_camera':original,'real_render_sha256':sha(file),'bytes':file.stat().st_size,'size':[540,960],'file':str(file.relative_to(out)),'camera_evidence':metadata,'render_lifecycle_evidence':events,'scope':'Actual GitHub character/placement review-only, not V1.1 stock chunk or character appearance approval.'}
   receipts.append(rr);(out/'partial-review-receipt.json').write_text(json.dumps({'rows':receipts},indent=2)+'\n');print('Actual review PNG',row['id'],rr['real_render_sha256'],flush=True)
 assert sha(Path(bpy.data.filepath))==plan['native_sha256'] and {o.name for o in source.objects}==source_objects and marker_signature(source)==base_markers
 (out/'actual-character-review-render-receipt.json').write_text(json.dumps({'schema':1,'scope':'Actual GHA review-only isolated actor focus and original scene position renders. No V1.1 stock chunk or appearance/scene approval.','repository':os.environ['GITHUB_REPOSITORY'],'branch':os.environ['GITHUB_REF'],'commit':os.environ['GITHUB_SHA'],'run_id':int(os.environ['GITHUB_RUN_ID']),'run_attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),'job_key':os.environ['GITHUB_JOB'],'runner_name':os.environ['RUNNER_NAME'],'native_sha256':plan['native_sha256'],'plan_sha256':approval['plan_sha256'],'rows':receipts},indent=2)+'\n')
 (out/'partial-review-receipt.json').unlink(missing_ok=True)
if __name__=='__main__':main()

"""Actual GitHub-only native character focus/role position render. Supplemental review; not stock V1.1."""
import bpy,math,json,sys,os,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index('--')+1:];P=Path(a[0]);out=Path(a[1]);admit=Path(a[2]);plan=json.loads((P/'character-review-plan.json').read_text());approval=json.loads(admit.read_text());s=bpy.context.scene
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted'
assert os.environ.get('GITHUB_REPOSITORY')==plan['repository'] and os.environ.get('GITHUB_REF')==plan['branch'] and os.environ.get('GITHUB_RUN_ID','').isdigit()
assert plan['purpose']=='character_review_only_no_scene_lock' and approval['status']=='REVIEW_ONLY_ADMITTED_NO_PRODUCTION_LOCK'
assert sha(Path(bpy.data.filepath))==plan['native_sha256']==approval['native_sha256']
assert sha(P/'character-review-plan.json')==approval['plan_sha256']
spec=json.loads((P/'spec.json').read_text());assert spec['episode']=='JFCH03' and spec['scene']=='S01';inv=json.loads((P/spec['inventory']).read_text())
out.mkdir(parents=True,exist_ok=True);images=out/'png';images.mkdir(exist_ok=True)
actor_names={actor:[q['object'] for q in r['parts']] for actor,r in inv['actors'].items()}
original={o.name: bool(o.hide_render) for o in s.objects};baseworld=s.world;base_camera=s.camera;dims=(540,960);s.render.resolution_x=dims[0];s.render.resolution_y=dims[1];s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.film_transparent=False
scene_objects=list(s.objects);scene_names={o.name for o in scene_objects};parts_seen=set().union(*map(set,actor_names.values()))
receipts=[];temp=[]
def reset():
 for o in temp:
  if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 temp.clear();s.world=baseworld;s.camera=base_camera
 for o in scene_objects:o.hide_render=original[o.name]
def role_pose_digest(names,d):
 rows=[]
 for n in names:
  e=bpy.data.objects[n].evaluated_get(d)
  shape=[] if e.type!='MESH' or e.data.shape_keys is None else [(k.name,round(float(k.value),9)) for k in e.data.shape_keys.key_blocks]
  bones=[]
  if e.type=='ARMATURE':
   bones=[(b.name,[[round(float(v),8) for v in row] for row in b.matrix],[[round(float(v),8) for v in row] for row in b.matrix_basis]) for b in sorted(e.pose.bones,key=lambda b:b.name)]
  rows.append([n,[[round(float(v),8) for v in row] for row in e.matrix_world],bool(e.hide_render),shape,bones])
 return hashlib.sha256(json.dumps(rows,sort_keys=False,separators=(',',':')).encode()).hexdigest()
def light(name,position,targ,power,size,color):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color
 if hasattr(data,'specular_factor'):data.specular_factor=.06
 o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=position;o.rotation_euler=(targ-position).to_track_quat('-Z','Y').to_euler();temp.append(o)
def role_camera(actor,angle,root_part_id):
 dg=bpy.context.evaluated_depsgraph_get()
 roots=actor_names[actor];root_part=next(q for q in inv['actors'][actor]['parts'] if q['part_id']==root_part_id);root_name=root_part['object'];root_original=bpy.data.objects[root_name]
 # The specified actor owner must be its actual native hierarchy root, not a leaf/joint alias.
 assert root_name in roots and (root_original.parent is None or root_original.parent.name not in roots)
 assert len({o.name for o in [root_original,*root_original.children_recursive]} & set(roots))==len(roots),'EP03 asserted exact owner root not complete actual actor part hierarchy'
 root=root_original.evaluated_get(dg)
 vv=[]
 for n in roots:
  ob=bpy.data.objects[n]
  if ob.type!='MESH' or ob.hide_render:continue
  eo=ob.evaluated_get(dg);vv.extend([eo.matrix_world@Vector(v) for v in eo.bound_box])
 assert len(vv)>0
 lo=Vector(tuple(min(v[k] for v in vv) for k in range(3)));hi=Vector(tuple(max(v[k] for v in vv) for k in range(3)));t=(lo+hi)/2
 front=root.matrix_world.to_quaternion()@Vector((0,-1,0));front.z=0;front.normalize()
 dr=Matrix.Rotation(math.radians(angle),3,'Z')@front
 dat=bpy.data.cameras.new('Role review actual lens');dat.lens=55;dat.sensor_fit='HORIZONTAL';dat.sensor_width=36.;dat.dof.use_dof=False
 cam=bpy.data.objects.new('Role review actual camera',dat);s.collection.objects.link(cam);temp.append(cam)
 s.camera=cam;distance=max(3.,max(hi-lo)*2.2)
 def fit(pos,rot):
  q=rot.inverted();v=[q@(x-pos) for x in vv]
  return all(-x.z>.2 and .055<=.5+x.x/(-x.z)*55/36<=.945 and .055<=.5+x.y/(-x.z)*55/36*540/960<=.945 for x in v)
 for _ in range(45):
  pos=t+dr*distance+Vector((0,0,.16*(hi.z-lo.z)))
  r=(t-pos).to_track_quat('-Z','Y')
  if fit(pos,r):break
  distance*=1.09
 assert fit(pos,r)
 cam.location=pos;cam.rotation_euler=r.to_euler()
 # Hero pose is actual original native role, no materials/swaps/shape edits. Neutral review-only light.
 for o in scene_objects:
  if o.name not in roots and o.type!='CAMERA':o.hide_render=True
 w=bpy.data.worlds.new('Review only neutral game backdrop');w.use_nodes=True;bg=w.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.19,.23,.29,1);bg.inputs['Strength'].default_value=.52;s.world=w
 side=Vector((dr.y,-dr.x,0))
 H=max(hi.z-lo.z,2.)
 light('Review only broad diffuse key',t+dr*H*.90+side*H*.60+Vector((0,0,H*.65)),t,570*(H/4.5)**2,4.2*(H/4.5),(1.,.95,.85))
 light('Review only clean diffuse fill',t+dr*H*.75-side*H*.75+Vector((0,0,H*.40)),t,390*(H/4.5)**2,4.6*(H/4.5),(.88,.95,1.))
 light('Review only hair silhouette fill',t-dr*H*.55+Vector((0,0,H*.85)),t,260*(H/4.5)**2,3.2*(H/4.5),(1.,.97,.91))
 return cam,{'camera_world':list(pos),'target_world':list(t),'lens':55,'actor_world_bbox':[list(lo),list(hi)],'review_yaw_from_actual_actor_front_deg':angle,'source_pose_untouched':True,'environment_only_hidden_for_character_inspection':True}
for kind,rows in [('focused-role',plan['portraits']),('source-relative-position',plan['positions'])]:
 for row in rows:
  reset();s.frame_set(spec['blender_first_frame']+row['output_ordinal']-spec['output_ordinals'][0]);d=bpy.context.evaluated_depsgraph_get()
  markers=sorted([m for m in s.timeline_markers if m.camera and m.frame<=s.frame_current],key=lambda m:m.frame)
  expected=markers[-1].camera if markers else base_camera
  assert s.camera==expected,'native timeline camera not restored before review'
  actor=row.get('actor');names=actor_names[actor] if actor else sorted(parts_seen|{o.name for o in s.objects if o.name in inv['prop_anchors'].values() or (o.parent and o.parent.name in inv['prop_anchors'].values())})
  rawpose=role_pose_digest(names,d);native_camera=s.camera.name;native_visible={n:bool(bpy.data.objects[n].hide_render) for n in names}
  if actor:
   assert any(bpy.data.objects[n].type=='MESH' and not bpy.data.objects[n].hide_render for n in names),'source actual actor not visible'
   cam,metadata=role_camera(actor,row['yaw_deg'],row['actor_root_part_id']);bpy.context.view_layer.update()
   assert role_pose_digest(names,bpy.context.evaluated_depsgraph_get())==rawpose,'actual source actor pose/visible part changed'
  else:
   assert s.world==baseworld and {o.name for o in s.objects}==scene_names and not temp
   cam=s.camera;metadata={'native_active_camera':cam.name,'camera_world':list(cam.matrix_world.translation),'lens':cam.data.lens,'exact_source_native_scene_camera_and_all_actors_unchanged':True}
  file=images/(row['id']+'.png');s.render.filepath=str(file);bpy.ops.render.render(write_still=True)
  assert file.is_file() and file.stat().st_size>1000
  rr={'kind':kind,'row':row,'source_sha256':plan['source_sha256'],'native_sha256':plan['native_sha256'],'source_actual_native_frame1':s.frame_current,'source_native_pose_sha256':rawpose,'native_original_scene_camera':native_camera,'real_render_sha256':sha(file),'bytes':file.stat().st_size,'size':list(dims),'file':str(file.relative_to(out)),'camera_evidence':metadata,'scope':'Actual review-only renderer, no scene-lock or stock raw frame receipt; source remains private.'}
  receipts.append(rr);(out/'partial-review-receipt.json').write_text(json.dumps({'rows':receipts},indent=2)+'\n');print('Actual review PNG',row['id'],rr['real_render_sha256'],flush=True)
reset()
assert sha(Path(bpy.data.filepath))==plan['native_sha256']
(out/'actual-character-review-render-receipt.json').write_text(json.dumps({'schema':1,'scope':'Actual GitHub review-only focused role and scene placement renders, not V1.1 stock chunk, no character/scene approval.','repository':os.environ['GITHUB_REPOSITORY'],'branch':os.environ['GITHUB_REF'],'commit':os.environ['GITHUB_SHA'],'run_id':int(os.environ['GITHUB_RUN_ID']),'run_attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),'job_key':os.environ['GITHUB_JOB'],'runner_name':os.environ['RUNNER_NAME'],'native_sha256':plan['native_sha256'],'plan_sha256':approval['plan_sha256'],'rows':receipts},indent=2)+'\n')
(out/'partial-review-receipt.json').unlink(missing_ok=True)

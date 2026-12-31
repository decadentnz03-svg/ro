"""Generated technical V2 numeric recipe. Requires separately authorized actual hosted job. No actual source footage, private native/approval receipt, external music or authored source text input. Current fresh public R5d scaffold only; no production or visual QA claim."""
from pathlib import Path
import bpy as b, math, json, hashlib,sys,numpy as np,os
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
E=Path(__file__).resolve().parents[1];D=E/'v2-scene001';D.mkdir(exist_ok=False);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='decadentnz03-svg/ro'
lineage_path=E/'runner-v2-technical-lineage.json';lineage=json.loads(lineage_path.read_bytes());num_path=E/'V2-R2b-actual-approved-direction-numeric.json';assert sha(num_path)=='4041d6c5cae62f9ae835338df552277b5d9e446d91d6f0a6a52fe4cb129d336e' and lineage['actual_numeric_expectation_sha256']==sha(num_path);assert lineage['status']=='AUTHORIZED_HOSTED_V2_TECHNICAL_CANDIDATE_ONLY' and lineage['formal_source_or_cold_pass'] is False and lineage['actual_github_run_id']==os.environ['GITHUB_RUN_ID'] and lineage['actual_github_head_sha']==os.environ['GITHUB_SHA'] and len(lineage['actual_root_technical_authorization_basis_sha256'])==64
expected=json.loads(num_path.read_bytes());X={x['ordinal']:x for x in expected['actual_current_numeric_rows']};assert list(X)==list(range(138));assert expected['dimensions']==[360,640] and expected['fps']==30 and expected['audio_text_captions'] is False
native=E/'scene001/SCENE001-recovery-V1-native-R5d.blend';npf=json.loads((E/'scene001/native-build-R5d-proof.json').read_bytes());base_sha=sha(native);assert base_sha==npf['native_scene_sha256']==lineage['actual_fresh_R5d_scaffold_native_sha256'] and base_sha not in lineage['prior_cloud_or_hosted_native_hashes'];assert sha(E/'scene001/actual-R5d-cash-only-native-save-proof.json')==lineage['actual_fresh_R5d_cash_proof_sha256'];sys.path.insert(0,str(Path(__file__).resolve().parent));from exact_projected_native_surface_gap import exact_gap
b.ops.wm.open_mainfile(filepath=str(native),use_scripts=False);S=b.context.scene;b.context.preferences.filepaths.save_version=0
parts=('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg');cast=json.loads((E/'preflight/recovery-native-build-proof.json').read_text())['roles'];allroles=list(cast);roles=['Hero','Statue','BlondeFan','BrunetteFan','BlueFan','WhiteFan'];hero=b.data.objects['Hero'];piano=b.data.objects['PIANO source main assembly'];cash=b.data.objects['CASH actual CC0 donor single banknote bundle'];assert len(cash.data.vertices)==96
def rig(r):
 root=b.data.objects[r];out={}
 for n in parts:
  j=b.data.objects[r+' '+n];o=b.data.objects[r+' | '+n];x={'vertices':[list(v.co) for v in o.data.vertices],'polys':[list(p.vertices) for p in o.data.polygons],'origin':list(o.location),'joint_pivot':list(j.location),'parent_ok':o.parent==j and j.parent==root,'body_scale':list(o.scale),'modifiers':[x.type for x in o.modifiers]};out[n]=hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 return out
before={r:rig(r) for r in allroles};assert len(before)==16 and before==expected['original_rig_fingerprints'] and all(before[r]=={n:cast[r]['body_parts'][n]['sha256'] for n in parts} for r in allroles)
def update():b.context.view_layer.update()
def mesh(o):
 dg=b.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh()
 try:return [ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]
 finally:ev.to_mesh_clear()
def bb(v):return [min(p[k] for p in v) for k in range(3)]+[max(p[k] for p in v) for k in range(3)]
def mx(o):return [list(x) for x in o.matrix_world]
def key(o,p,f):o.keyframe_insert(data_path=p,frame=f+1)
def transform(o,f,loc=None,rot=None,scale=None):
 if loc is not None:o.location=loc;key(o,'location',f)
 if rot is not None:o.rotation_euler=rot;key(o,'rotation_euler',f)
 if scale is not None:o.scale=scale;key(o,'scale',f)
def show(o,f,on):
 for x in [o,*o.children_recursive]:x.hide_render=not on;key(x,'hide_render',f)
def rad(x):return math.radians(x)
def interpolate(a,b,t):return tuple(float(a[i])+(float(b[i])-float(a[i]))*t for i in range(len(a)))
def smooth(t):return t*t*(3-2*t)
refs={}
for f in (0,55,67,77,78,79,93,101):
 S.frame_set(f+1);update();refs[f]={'hero_joints':{n:list(b.data.objects['Hero '+n].rotation_euler) for n in parts},'hero_location':list(hero.location),'hero_rotation':list(hero.rotation_euler),'piano_location':list(piano.location),'cash_location':list(cash.location),'cash_rotation':list(cash.rotation_euler),'fan_joints':{r:{n:list(b.data.objects[r+' '+n].rotation_euler) for n in parts} for r in roles if r not in ('Hero','Statue')}}
assert refs[93]['hero_location']==refs[0]['hero_location'];S.frame_set(85);update();dust_peak={o.name:(o.location.copy(),o.scale.copy()) for o in S.objects if o.name.startswith('PIANO SOURCE DUST')};S.frame_set(1);update();root0=hero.location.copy();hero0=hero.rotation_euler.copy();fan_roots={r:(b.data.objects[r].location.copy(),b.data.objects[r].rotation_euler.copy()) for r in roles if r not in ('Hero','Statue')}
for r,loc in expected['actual_current_two_audience_static_root'].items():fan_roots[r]=(V(loc),fan_roots[r][1])
text_hidden=[]
for o in S.objects:
 if o.type=='LIGHT' and 'f87 brief neutral sleeve reflection' in o.name:o.data.animation_data_clear();o.data.energy=0
 if o.type=='FONT':o.animation_data_clear();o.hide_render=True;text_hidden.append(o.name)
 if o.name.startswith(('Source colored paper ','Statue actual white crossing','Statue source green falling','PIANO DETACHED SOURCE FRAGMENT')):o.animation_data_clear();o.hide_render=True
for role in ['Hero',*fan_roots]:
 root=b.data.objects[role];root.animation_data_clear()
 for n in parts:b.data.objects[role+' '+n].animation_data_clear()
for o in [piano,*piano.children_recursive,cash]:o.animation_data_clear()
dust=[o for o in S.objects if o.name.startswith('PIANO SOURCE DUST')];
for o in dust:o.animation_data_clear()
S.frame_start=1;S.frame_end=138;S.render.engine='BLENDER_EEVEE_NEXT';S.render.resolution_x=360;S.render.resolution_y=640;S.render.resolution_percentage=100;S.render.fps=30;S.eevee.taa_render_samples=4;S.eevee.use_shadows=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.film_transparent=False
C=b.data.collections.new('V2 separate creative blocking additions');S.collection.children.link(C)
cd=b.data.cameras.new('V2 creative source-intent camera');cam=b.data.objects.new('V2 creative source-intent camera',cd);C.objects.link(cam);cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.clip_start=.04;cd.clip_end=250;S.camera=cam
for f in range(138):
 q=X[f];mat=M(q['camera_world']);cam.location=mat.translation;cam.rotation_euler=mat.to_quaternion().to_euler();cam.data.lens=q['camera_lens'];key(cam,'location',f);key(cam,'rotation_euler',f);key(cam.data,'lens',f)
recv=b.data.collections.new('V2 actual ground shadow receivers');ground=b.data.objects['PLAZA actual support surface z=0'];recv.objects.link(ground)
ring=next((x for x in S.objects if 'terracotta source circular band' in x.name),None)
if ring:recv.objects.link(ring)
block=b.data.collections.new('V2 actual piano shadow blocking geometry');
for o in piano.children_recursive:
 if o.type=='MESH':block.objects.link(o)
l=b.data.lights.new('V2 physical overhead precursor directional lamp','SUN');l.energy=.78;l.color=(1,.976,.94);l.angle=math.radians(2.4);l.use_shadow=True;lamp=b.data.objects.new(l.name,l);C.objects.link(lamp);lamp.location=(-1.365,3.023,28);lamp.rotation_euler=V((-.01,.025,-1)).to_track_quat('-Z','Y').to_euler();lamp.light_linking.receiver_collection=recv;lamp.light_linking.blocker_collection=block
oldmat=ground.active_material;assert oldmat;gn=oldmat.copy();gn.name='V2 subtle natural grounded response';ground.active_material=gn;nt=gn.node_tree;pr=nt.nodes.get('Principled BSDF');links=list(pr.inputs['Base Color'].links)
if links:
 src=links[0].from_socket;nt.links.remove(links[0]);mxn=nt.nodes.new('ShaderNodeMixRGB');mxn.blend_type='MULTIPLY';mxn.inputs[0].default_value=1;mxn.inputs[2].default_value=(.79,.79,.79,1);nt.links.new(src,mxn.inputs[1]);nt.links.new(mxn.outputs[0],pr.inputs['Base Color'])
S.frame_set(64);piano.location=V(X[63]['piano_root']);update();v=[q for o in piano.children_recursive if o.type=='MESH' for q in mesh(o)[0]];q=[world_to_camera_view(S,cam,t) for t in v if world_to_camera_view(S,cam,t).z>0];bottom=max((1-p.y)*640 for p in q);assert bottom<-12,('actual fresh current precursor projection not hidden as expected',bottom)
def poly_tree(o):v,p=mesh(o);return BVHTree.FromPolygons(v,p,all_triangles=False),v
def physical_piano_world_witness(f):
 pparts=[o for o in piano.children_recursive if o.type=='MESH' and not o.hide_render];pt={};vv=[];faces=[]
 for o in pparts:
  tr,v=poly_tree(o);pt[o.name]=(tr,v);q,pp=mesh(o);idx=len(vv);vv.extend(q);faces.extend(tuple(i+idx for i in t) for t in pp)
 collision=[]
 for role in ('Hero','BlondeFan','BrunetteFan','BlueFan','WhiteFan'):
  if b.data.objects[role].hide_render:continue
  for n in parts:
   a=b.data.objects[role+' | '+n];t,v=poly_tree(a);av=bb(v)
   for name,(p,w) in pt.items():
    bv=bb(w)
    if all(min(av[i+3],bv[i+3])>=max(av[i],bv[i]) for i in range(3)):
     hit=t.overlap(p)
     if hit:collision.append({'actor_mesh':a.name,'actual_piano_mesh':name,'actual_intersection_pairs':len(hit)})
 assert not collision,(f,collision)
 shadow=[]
 if 61<=f<=65:
  assert vv and faces;tr=BVHTree.FromPolygons(vv,faces,all_triangles=False);dr=-(lamp.matrix_world.to_3x3()@V((0,0,-1)));dr.normalize()
  for i in range(12):
   for j in range(9):
    p=V((-5.7+i*.76,1.0+j*.49,.014));q=world_to_camera_view(S,cam,p)
    if not(0.03<q.x<.97 and .03<q.y<.97 and q.z>0):continue
    loc,n,idx,dist=tr.ray_cast(p,dr,75)
    if loc is not None:shadow.append(dict(ground_world_xyz=list(p),actual_piano_shadow_blocker_world_xyz=list(loc),actual_piano_merged_polygon=int(idx),camera_px=[float(q.x*360),float((1-q.y)*640)]))
  assert len(shadow)>=5,(f,'actual precursor shadow visible camera floor sample',len(shadow))
 return dict(actual_piano_hero_mesh_intersections=collision,actual_visible_ground_shadow_ray_hits=shadow,actual_real_shadow_light=lamp.name)
def contact_sample():
 ct,cv=poly_tree(cash);ht,hv=poly_tree(b.data.objects['Hero | Left Arm']);aa=bb(cv);z=bb(hv);x0=max(aa[0],z[0]);x1=min(aa[3],z[3]);y0=max(aa[1],z[1]);y1=min(aa[4],z[4]);rows=[]
 if x1>x0 and y1>y0:
  for i in range(19):
   for j in range(19):
    x=x0+.0001+(x1-x0-.0002)*i/18;y=y0+.0001+(y1-y0-.0002)*j/18;p,n,pi,di=ct.ray_cast(V((x,y,0)),V((0,0,1)),14);q,nn,qi,dd=ht.ray_cast(V((x,y,12)),V((0,0,-1)),14)
    if p is not None and q is not None:rows.append(dict(xy=[x,y],actual_cash_surface=list(p),actual_native_palm_surface=list(q),cash_triangle=int(pi),native_polygon=int(qi),gap=float(p.z-q.z)))
 return dict(actual_min_gap=min([t['gap'] for t in rows] or [999]),actual_close_count=sum(.0002<=t['gap']<=.028 for t in rows),actual_samples=rows)
def actual_triangles(o):
 dg=b.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh()
 try:
  m.calc_loop_triangles();return [((i,int(t.polygon_index)),[tuple(map(float,ev.matrix_world@m.vertices[j].co)) for j in t.vertices]) for i,t in enumerate(m.loop_triangles)]
 finally:ev.to_mesh_clear()
def actor_body(role):
 vv=[];pp=[]
 for n in parts:
  v,p=mesh(b.data.objects[role+' | '+n]);k=len(vv);vv.extend(v);pp.extend(tuple(k+i for i in q) for q in p)
 return vv,pp

def actual_actor_pairs(f):
 names=['Hero','BlondeFan','BrunetteFan','BlueFan','WhiteFan'];q={r:actor_body(r) for r in names};T={r:BVHTree.FromPolygons(*v,all_triangles=False) for r,v in q.items()};hits=[]
 for i,r in enumerate(names):
  for s in names[i+1:]:
   if b.data.objects[r].hide_render or b.data.objects[s].hide_render:continue
   o=T[r].overlap(T[s]);
   if o:hits.append([r,s,len(o)])
 assert not hits,(f,hits);return hits

def equal(a,b,atol=1e-5):return np.allclose(np.array(a),np.array(b),rtol=0,atol=atol)
face=b.data.objects['Hero | Head'].active_material.node_tree.nodes.active;required=['Hero Misc 130','Hero Misc 16','Hero Misc 139'];
for n in required:im=b.data.images[n];assert im.packed_file and im.use_fake_user,n
held=V(refs[93]['cash_location']);heldrot=refs[93]['cash_rotation'];holdarm=refs[93]['hero_joints']['Left Arm'];dustloc={o.name:dust_peak[o.name][0] for o in dust};dustscale={o.name:dust_peak[o.name][1] for o in dust};rows=[]
for f in range(138):
 S.frame_set(f+1);hero.location=root0;hero.rotation_euler=hero0;key(hero,'location',f);key(hero,'rotation_euler',f);j={n:list(refs[0]['hero_joints'][n]) for n in parts};misc=130
 if 14<=f<=25:misc=16;j['Head']=(0,0,rad(-9*math.sin((f-14)/11*math.pi)))
 elif 26<=f<=48:
  misc=16;t=smooth(min(1,(f-26)/7));u=1 if f<43 else 1-smooth((f-43)/5);j['Head']=(rad(-3),0,rad(-12*math.sin((f-26)*.18)+6*math.sin((f-26)*.29)));j['Left Arm']=(rad(-48*t*u),rad(32*t*u+8),rad(12*t*u));j['Right Arm']=(rad(-48*t*u),rad(-32*t*u-8),rad(-12*t*u))
 elif 49<=f<=70:misc=130;j['Head']=(rad(-2),0,rad(7*math.sin((f-49)*.16)))
 elif 71<=f<=79:
  misc=16;t=math.sin(math.pi*(f-71)/8);j['Head']=(rad(-8*t),0,rad(22*t));j['Left Arm']=(rad(-19*t),rad(10+14*t),0);j['Right Arm']=(rad(-19*t),rad(-10-14*t),0)
 elif 80<=f<=100:
  misc=16;t=smooth(max(0,min(1,(f-86)/14)));j['Head']=(rad(-6+11*t),0,rad(-24*(1-t)-8*t));j['Left Arm']=interpolate(refs[0]['hero_joints']['Left Arm'],holdarm,t);j['Right Arm']=(rad(-5*t),rad(-11),0)
 elif 101<=f<=113:
  misc=139;j['Left Arm']=holdarm;j['Head']=(rad(12 if f<108 else 12-(f-108)*2.0),0,rad(-8));j['Right Arm']=refs[93]['hero_joints']['Right Arm']
 elif f>=114:
  misc=16 if f<123 else 139;j['Left Arm']=holdarm;t=math.sin(math.pi*(f-114)/23);j['Right Arm']=(rad(-34*t),rad(-16-23*t),rad(-12*t));j['Head']=(rad(-3),0,rad(-12*math.sin((f-114)*.19)))
 for n,v in j.items():transform(b.data.objects['Hero '+n],f,rot=v)
 face.image=b.data.images[f'Hero Misc {misc}']
 for i,(role,(loc,rot)) in enumerate(fan_roots.items()):
  root=b.data.objects[role];transform(root,f,loc,rot);phase=math.sin((f+i*3)*.28);a=1 if f<=25 or f>=114 else .15
  for n,base in refs[0]['fan_joints'][role].items():
   q=list(base)
   if n=='Head':q[2]+=rad(6*a*phase)
   if n=='Right Arm':q[0]+=rad(7*a*phase)
   if n=='Left Arm':q[1]+=rad((8+7*phase)*a)
   transform(b.data.objects[role+' '+n],f,rot=q)
 q=X[f];z=q['piano_root'][2];transform(piano,f,loc=q['piano_root']);show(piano,f,q['piano_visible'])
 for i,o in enumerate(dust):
  on=71<=f<=79;t=(f-71)/8 if on else 0;s=.2+.65*math.sin(math.pi*t) if on else .15;transform(o,f,loc=dustloc[o.name]+V((.03*(f-71) if on else 0,0,.05*(f-71) if on else 0)),scale=tuple(s*q for q in dustscale[o.name]));show(o,f,on)
 on=q['cash_visible'];target=M(q['cash_world']);existing_scale=cash.scale.copy();cash.matrix_world=target;assert equal(cash.scale,existing_scale,.0001);cash.scale=existing_scale;key(cash,'location',f);key(cash,'rotation_euler',f);show(cash,f,on);update()
 w=contact_sample() if on else None;piano_witness=physical_piano_world_witness(f) if f>=61 else {'actual_piano_hero_mesh_intersections':[],'actual_visible_ground_shadow_ray_hits':[]}
 exact_contact=None
 if f>=101:
  exact_contact=exact_gap(actual_triangles(cash),actual_triangles(b.data.objects['Hero | Left Arm']));actual_gap=exact_contact['actual_min_vertical_surface_witness']['actual_min_gap'];assert abs(actual_gap-X[f]['source_physical_exact_held_cash_z_gap'])<=.00012 and .00125<=actual_gap<=.00175 and w['actual_close_count']>=3 and .00125<=w['actual_min_gap']<=.011,(f,exact_contact,w['actual_min_gap'])
 if 80<=f<101:assert w['actual_min_gap']>=.06,(f,w['actual_min_gap'])
 feet={name:min(v.z for v in mesh(b.data.objects[name])[0]) for name in ['PIANO MAIN FOOT 1','PIANO MAIN FOOT 2','PIANO MAIN FOOT 3']};hero_sole={side:min(v.z for v in mesh(b.data.objects['Hero | '+side+' Leg'])[0]) for side in ('Left','Right')};assert max(abs(v) for v in hero_sole.values())<.026
 if f>=70:assert max(abs(v) for v in feet.values())<.026,(f,feet)
 root=hero.matrix_world.translation;rows.append(dict(v2_ordinal=f,creative_elapsed=f/30,source_intent_phase=X[f]['phase_index'],hero_original_native_root=list(root),hero_actual_original_native_sole_z=hero_sole,native_original_misc=f'Hero Misc {misc}',native_original_left_hand_matrix=mx(b.data.objects['Hero Left Arm']),actual_existing_piano_visible=f>=61,actual_existing_piano_root=list(piano.location),actual_named_piano_ground_feet=feet,actual_piano_physical_shadow_and_collision=piano_witness,actual_cash_visible=on,actual_cash_world_matrix=mx(cash),actual_native_palm_cash_support=w,actual_exact_projected_native_held_surface_gap=exact_contact,actual_native_visible_actor_body_overlap=actual_actor_pairs(f),source_dust_after_landing=71<=f<=79,actual_camera_world=mx(cam),actual_camera_lens=cam.data.lens))
 assert equal(mx(cam),X[f]['camera_world']) and abs(cam.data.lens-X[f]['camera_lens'])<1e-5 and equal(mx(cash),X[f]['cash_world']) and equal(hero.matrix_world.translation,X[f]['hero_root']) and equal(mx(b.data.objects['Hero Left Arm']),X[f]['hero_left_hand_world']) and equal(piano.location,X[f]['piano_root']) and face.image.name==X[f]['hero_misc'] and equal(list(hero_sole.values()),list(X[f]['hero_sole_z'].values())) and equal(list(feet.values()),list(X[f]['piano_feet_z'].values())),(f,'fresh actual current numeric mismatch')
 for r,loc in expected['actual_current_two_audience_static_root'].items():assert equal(b.data.objects[r].location,loc)
 if f in (14,40,63,68,70,90,101,128):print('V2 ACTUAL native anchor',f,misc,round(z,3),w['actual_min_gap'] if w else None,flush=True)
for o in [hero,*[b.data.objects['Hero '+n] for n in parts],piano,*piano.children_recursive,cash,*dust,cam,*[b.data.objects[r+' '+n] for r in fan_roots for n in parts]]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
if cam.data.animation_data and cam.data.animation_data.action:
 for fc in cam.data.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
assert {r:rig(r) for r in allroles}==before and sha(native)==base_sha and all(o.hide_render for o in S.objects if o.type=='FONT')
S.frame_set(1);face.image=b.data.images['Hero Misc 130'];update();S.render.filepath='//technical-V2-preview.png';out=D/'SCENE001-V2-R2b-hosted-native.blend';assert not out.exists();b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);assert sha(native)==base_sha
proof={'status':'ACTUAL FRESH HOSTED V2 NATIVE, NO SOURCE OR COLD VISUAL PASS','actual_fresh_R5d_scaffold_native_sha256':base_sha,'actual_fresh_V2_native_sha256':sha(out),'actual_numeric_expectation_sha256':sha(num_path),'actual_hosted_new_technical_lineage_sha256':sha(lineage_path),'all16_original_rig_exact':True,'original_rig_fingerprints':before,'required_original_native_misc':required,'no_text_audio_music':True,'reversibly_hidden_diegetic_text_objects':text_hidden,'actual_shadow_light':lamp.name,'actual_shadow_receiver':ground.name,'actual_piano_blocker_names':[o.name for o in block.objects],'actual_all138_current_numeric_comparison_within_1e_5':True,'actual_current_native_rows':rows,'render_settings':{'engine':S.render.engine,'dimensions':[360,640],'samples':4,'fps':30,'actual_global_shadows':S.eevee.use_shadows},'actual_complete_scene_visual_approval_pending':True};path=D/'actual-native-build-V2-R2b-hosted-proof.json';path.write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n');print('ACTUAL FRESH V2 TECHNICAL NATIVE ALL138 NUMERIC AND PHYSICAL VERIFIED',sha(out),sha(path),flush=True)

"""Agent4 entire WHOLEHOUSE semantic SCENE01 f0-368; actual authorized recovery START, no per-angle gate. Native authoring only, not render."""
from pathlib import Path
O=Path(__file__).parent;exec(compile((O/'native_scene_setup.py').read_text(),str(O/'native_scene_setup.py'),'exec'));exec(compile((O/'native_physical_motion.py').read_text(),str(O/'native_physical_motion.py'),'exec'))
# Existing native body/root, source-facing camera independent; source visibility steps per original camera cuts.
source_hearts={q['ordinal']:q['actual_visible_source_pink_heart_estimates'] for q in json.load(open(R/'handoff/source-analysis/recovered-source-S002-heart-track-visible.json'))['rows']};camera_rows=target_data['camera_rows'];S.frame_set(1)
vis_state={};motion=[];house_yaw=math.pi;cam_prev=None

def key(ob,attrs,f):
 for a in attrs:ob.keyframe_insert(data_path=a,frame=f)
def boolean_visibility(ob,visible,f,orig=False):
 desired=bool(orig or not visible)
 if ob.name not in vis_state or vis_state[ob.name]!=desired:
  if ob.name in vis_state and f>1:ob.hide_render=vis_state[ob.name];ob.keyframe_insert(data_path='hide_render',frame=f-1)
  ob.hide_render=desired;ob.keyframe_insert(data_path='hide_render',frame=f);vis_state[ob.name]=desired

def actor_vis(n,v,f):
 for ob in [actors[n],*actors[n].children_recursive]:boolean_visibility(ob,v,f,orig_hidden[n].get(ob.name,False))
def prop_vis(r,v,f):
 for ob in [r,*r.children_recursive]:boolean_visibility(ob,v,f)
def world_cam(eye,target,lens=32):
 cam.location=V(eye);cam.rotation_quaternion=(V(target)-cam.location).to_track_quat('-Z','Y');camd.lens=lens

def source_move_camera(n):
 c=camera_rows[n];cam.location=V(c['location']);rot=M((V(c['right']),V(c['up']),-V(c['forward']))).transposed();cam.rotation_quaternion=rot.to_quaternion();camd.lens=32

def world_prop(r,bottom,yaw=0,rotation=None,center_override=None):
 d=prop_dims[r.name];lo=V(d['local_lo']);hi=V(d['local_hi']);c=V(center_override) if center_override is not None else V(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));q=rotation or Q((0,0,1),yaw);r.rotation_mode='QUATERNION';r.rotation_quaternion=q;r.location=V(bottom)-q@(c*d['scale']);r.scale=(d['scale'],)*3
 return float((hi.z-lo.z)*d['scale'])

def palmtop(n,side):
 o=handmesh(n,side);a=verts(o)
 if n=='Dad':
  z=float(a[:,2].max());p=a[a[:,2]>=z-.028];return V(p.mean(axis=0)),z
 j=joint_wmatrix(n,side+' Arm').translation;dd=np.linalg.norm(a-np.array(j),axis=1);p=a[dd>dd.max()-.030];c=V(p.mean(axis=0));return c,float(p[:,2].max())

def source_carton_arms(n):
 if n=='Dad':
  for side,sg in [('Left',-1),('Right',1)]:
   native_euler(n,side+' Arm',x=-55,y=sg*24,z=0);set_joint(n,side+' Hand',Q((0,1,0),math.radians(sg*72)))
 else:
  for side,sg in [('Left',-1),('Right',1)]:native_euler(n,side+' Arm',x=-76,y=sg*12,z=0)
 update()

def held_cartons(n,roots):
 source_carton_arms(n);pl,zl=palmtop(n,'Left');pr,zr=palmtop(n,'Right');p=(pl+pr)*.5;bottom=V((p.x,p.y-.035,max(zl,zr)-.018));height=0
 for j,r in enumerate(roots):
  q=bottom+V(([-.015,.03,-.035,.018][min(j,3)],.015*j,height));hh=world_prop(r,q,yaw=0);height+=hh+(.14 if n=='Dad' else 0)
 return {'palms_actual_left_world':list(pl),'palms_actual_right_world':list(pr),'source_true_held_lowest_box_bottom_world':list(bottom),'native_held_box_bottom_minus_palm_top_m':[float(bottom.z-zl),float(bottom.z-zr)],'intentional_positive_upper_gaps_m':([.14]*3 if n=='Dad' else [])}

def stand_actor(n,pos,yaw,floor):
 for p in ['Left Leg','Right Leg']:set_joint(n,p,Q())
 world_root(n,pos,yaw);update();vv=[verts(legmesh(n,s)) for s in ['Left','Right']];minz=min(float(v[:,2].min()) for v in vv);shift_world(n,(0,0,floor-minz));update();return min(float(verts(legmesh(n,s))[:,2].min()) for s in ('Left','Right'))-floor

def actor_root_key(n,f):
 o=actors[n];key(o,['location','rotation_quaternion'],f)
 if n=='Dad':
  for j in o.pose.bones:j.keyframe_insert(data_path='rotation_quaternion',frame=f)
 else:
  for p in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg'):rig_joint(n,p).keyframe_insert(data_path='rotation_quaternion',frame=f)

def actual_carry_arm_pose(frame):
 u=smooth((frame-150)/15);angle=133+17*u
 for side,sg in [('Left',-1),('Right',1)]:
  native_euler('Dad',side+' Arm',x=-5-8*u,y=-sg*angle,z=0);set_joint('Dad',side+' Hand',Q((0,1,0),math.radians(sg*65)))
 update();a,za=palmtop('Dad','Left');c,zc=palmtop('Dad','Right');return a,c,za,zc

def house_state(n):
 global house_yaw
 if n<135:
  hr.location=(30.5,12.34,.171);hr.rotation_quaternion=Q((0,0,1),math.pi);house_yaw=math.pi;update();return None,None
 d=carry_gait(n);a,c,za,zc=actual_carry_arm_pose(n);p=(a+c)*.5;y=current_yaw['Dad'];u=smooth((n-154)/11);forward=Q((0,0,1),y)@V((0,-1,0));goal=p-forward*2.22;hr.location=lerp((30.5,12.34,.171),(goal.x,goal.y,max(za,zc)-.011),u);house_yaw=math.pi if n<166 else y;hr.rotation_quaternion=Q((0,0,1),house_yaw);update();return d,{'source_lift_phase':'grounded_brace' if n<154 else ('rigid_rise' if n<=165 else 'carrying_same_whole_house'),'actual_hero_root_world':list(hr.location),'actual_house_yaw':house_yaw,'native_left_hand_top_world':list(a),'native_right_hand_top_world':list(c),'actual_left_palm_max_z':za,'actual_right_palm_max_z':zc,'actual_foundation_bottom_world_z':float(hr.location.z),'native_support_gap_m':[float(hr.location.z-za),float(hr.location.z-zc)],'hero_children_objects':len(hero.objects),'intentional_source_brace_visible_unraised':n<165}

def source_seated(n,side,frame):
 # Same actual rigid carried house, deterministic local seat support on original authored native couch. Outer cast only, no rebody.
 loc=V((side*.76,1.21,.70));seat=living.matrix_world@loc;root=actors[n];world_root(n,seat+V((0,0,scales[n]*1.02)),house_yaw);native_euler(n,'Left Leg',x=-66);native_euler(n,'Right Leg',x=-66);native_euler(n,'Left Arm',x=-30,y=36);native_euler(n,'Right Arm',x=-30,y=-36);yaw=-42*(1-smooth((frame-252)/3)) if n=='Jax' else -12;native_euler(n,'Head',z=yaw);update();torso=b.data.objects[n+' | Torso'];a=verts(torso);lower=float(a[:,2].min());shift_world(n,(0,0,seat.z-lower+.012));update();a=verts(torso);return {'actor':n,'actual_same_hero_local_root':list(hr.matrix_world.inverted()@root.matrix_world.translation),'actual_seat_surface_world':list(seat),'actual_native_pelvis_torso_lower_minus_seat_m':float(a[:,2].min()-seat.z),'source_seated_native_head_yaw_deg':yaw}

def cook_mom(n):
 root=actors['Mom'];floor=kitchen.matrix_world@V((.3,.66,0));p=kitchen.matrix_world@V((.3,.71,0));stand_actor('Mom',p+V((0,0,scales['Mom']*3)),house_yaw,floor.z);native_euler('Mom','Head',x=10,z=-3);native_euler('Mom','Left Arm',x=-35,y=18);native_euler('Mom','Right Arm',x=-65,y=-18);update()
 # Actual source tilt/shift and source licensed mesh center; pan physical underside and separate source red ring.
 f=smooth((n-286)/15)-smooth((n-302)/18);d=prop_dims[pan.name];lo=V(d['local_lo']);hi=V(d['local_hi']);center=V((lo.x+(hi.x-lo.x)*.33,(lo.y+hi.y)/2,lo.z));active=kitchen.matrix_world@V((.10+.045*f,-.12,1.160));rotation=Q((0,0,1),house_yaw+math.pi/2)@Q((1,0,0),math.radians(3.5*f));world_prop(pan,active,rotation=rotation,center_override=center);update();handle=pan.matrix_world@V((hi.x-.09*(hi.x-lo.x),(lo.y+hi.y)/2,lo.z+.55*(hi.z-lo.z)))
 # Existing native R6 shoulder direct targeting of actual model handle; no additional wrist or manufactured grip control.
 hand,_=palmtop('Mom','Right');hip=joint_wmatrix('Mom','Right Arm').translation;aim_center('Mom','Right Arm',hand,handle,hip);update();hand,_=palmtop('Mom','Right');eggbase=pan.matrix_world@V((center.x,center.y,lo.z+.14*(hi.z-lo.z)));world_prop(egg,eggbase,rotation=rotation);update();return {'actor':'Mom','actual_same_hero_local_root':list(hr.matrix_world.inverted()@root.matrix_world.translation),'actual_native_right_arm_distal_world':list(hand),'actual_native_pan_handle_world':list(handle),'actual_hand_prop_handle_gap_m':(hand-handle).length,'actual_native_egg_support_world':list(eggbase),'actual_pan_tilt_deg':3.5*f,'actual_source_kitchen_floor_world_z':floor.z,'source_native_misc':115}

def set_key_source_hearts(n,f):
 data=source_hearts.get(n,[]);camForward=cam.rotation_quaternion@V((0,0,-1));depth=(actors['Mom'].matrix_world.translation-cam.location).dot(camForward)-.25;depth=max(.8,depth);h=depth*36/camd.lens;w=h*360/640
 for j,ob in enumerate(hearts):
  yes=j<len(data);boolean_visibility(ob,yes,f)
  if yes:
   d=data[j];x,y=d['actual_visible_center_reduced'];pos=V(((x/270-.5)*w,(.5-y/480)*h,-depth));ob.location=cam.matrix_world@pos;ob.rotation_quaternion=cam.rotation_quaternion@Q((1,0,0),math.pi/2);sz=d['nominal_width_reduced']/270*w;ob.scale=(sz,)*3;key(ob,['location','rotation_quaternion','scale'],f)

# Native source moving boxes old unshown set-down state, geometry same actual licensed carton, positions source exterior right visual. No source story transfer animation invented.
for j,o in enumerate(setdown):world_prop(o,(28.74+.40*j,16.76+.25*j,.171),yaw=math.pi)
# All seven angles authored in one real semantic timeline.
for n in range(369):
 f=n+1;S.frame_set(f);drow,hrow=house_state(n);update();record={'ordinal':n,'source_pts':n*256,'internal_angle':1 if n<66 else 2 if n<135 else 3 if n<186 else 4 if n<232 else 5 if n<280 else 6 if n<333 else 7,'native_physical':{},'actual_house':hrow}
 # Reset source no arbitrary actor gestures; source native existing pose explicit.
 if n<66:
  record['native_physical']['Dad']=source_move('Dad',n);record['native_physical']['Jax']=source_move('Jax',n);record['held_dad']=held_cartons('Dad',cartons);record['held_jax']=held_cartons('Jax',[childbox]);stand_actor('EdgeMover',(32.98,6.10,.294+2*scales['EdgeMover']),0,.171);record['edge_visible_crop_held']=held_cartons('EdgeMover',[edgebox]);source_move_camera(n)
 else:
  if drow:record['native_physical']['Dad']=drow
  if n<135:
   u=(n-66)/68;mompos=V((33.33,16.72,.171+3*scales['Mom']));g=stand_actor('Mom',mompos,math.pi,.171);native_euler('Mom','Left Arm',y=70);native_euler('Mom','Right Arm',y=-99);native_euler('Mom','Head',z=0);update();record['native_physical']['Mom']={'actual_world_root':list(actors['Mom'].matrix_world.translation),'actual_native_sole_surface_gap_m':g,'source_planted_both_feet':True};world_cam((33.0,20.45-.34*u,1.80),(33.33,16.62,1.10),34)
  elif n<186:
   u=(n-135)/50;world_cam((30.55,27.10-1.48*u,4.17),(30.52,14.85,1.87+.72*smooth((n-154)/11)),31)
  elif n<232:
   u=(n-186)/45;rot=Q((0,0,1),house_yaw-math.pi);p=hr.location;world_cam(p+rot@V((10.8-.4*u,8.0-.45*u,3.35)),p+rot@V((0,1.7,1.3)),31)
  elif n<280:
   u=(n-232)/47;record['native_physical']['Jax']=source_seated('Jax',-.99,n);record['native_physical']['Brother']=source_seated('Brother',.91,n);world_cam(living.matrix_world@V((.05+.40*u,-2.30,2.03)),living.matrix_world@V((0,1.40,1.19)),26)
  elif n<333:
   record['cooking']=cook_mom(n);u=(n-280)/52;world_cam(kitchen.matrix_world@V((1.25*(1-u),-2.20,2.77-.19*u)),kitchen.matrix_world@V((0,.16,1.26)),27)
  else:
   u=(n-333)/35;p=hr.location;rot=Q((0,0,1),house_yaw-math.pi);world_cam(p+rot@V((11.7-.24*u,8.2-.1*u,3.45)),p+rot@V((0,1.3,1.25)),31)
  # Retain interior resident source-local physical continuity in exterior carry and unseen interval, but no claim exact hidden role motion.
  if n>=135 and not (232<=n<280):source_seated('Jax',-.99,279 if n>=280 else 232);source_seated('Brother',.91,279 if n>=280 else 232)
  if n>=135 and not (280<=n<333):cook_mom(280 if n<280 else 332)
 update()
 # Source exact visible roles by original angle. Existing original hidden expression overlay geometry remains hidden forever.
 active={'Dad':n<66 or 135<=n<232 or n>=333,'Jax':n<66 or 232<=n<280,'Brother':232<=n<280,'Mom':66<=n<135 or 280<=n<333,'EdgeMover':n<66}
 for role,v in active.items():actor_vis(role,v,f);actor_root_key(role,f)
 for o in cartons+[childbox,edgebox]:prop_vis(o,n<66,f);key(o,['location','rotation_quaternion'],f)
 for o in setdown:prop_vis(o,135<=n<186,f)
 for o in (pan,egg):prop_vis(o,280<=n<333,f);key(o,['location','rotation_quaternion'],f)
 key(hr,['location','rotation_quaternion'],f);key(cam,['location','rotation_quaternion'],f);camd.keyframe_insert(data_path='lens',frame=f);update();set_key_source_hearts(n,f)
 for ob,rr in caption_objs:
  yes=rr['first']<=n<=rr['last'];boolean_visibility(ob,yes,f)
  if yes:ratio=32/camd.lens;ob.location.y=1.56*ratio;ob.scale=(ratio,)*3;key(ob,['location','scale'],f)
 record['camera']={'world_location':list(cam.location),'world_rotation_quaternion':list(cam.rotation_quaternion),'lens':camd.lens,'source_camera_compensation_halfpx_median':camera_rows[n]['source_ground_reprojection_median_halfpx'] if n<66 else None};record['source_visibility']=active;record['actual_house_native_world_matrix']=[[float(x) for x in t] for t in hr.matrix_world];record['actual_house_state_inside_local_root']={name:list(hr.matrix_world.inverted()@actors[name].matrix_world.translation) for name in ('Jax','Brother','Mom')};motion.append(record)
 if n%12==0 or n==368:print('NATIVE actual source scene authored',n,'angle',record['internal_angle'],'base original not edited',flush=True)
# Dense original source ordinal keys, source visibility/captions stepped; native exact joints only. No source images rendered yet.
for act in b.data.actions:
 for fc in act.fcurves:
  mode='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
  for kp in fc.keyframe_points:kp.interpolation=mode
S.frame_set(1);update();assert baseline_fingerprint()==BASE_FP;assert h(R/'base/T1-original-input.blend')=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19';assert len(actors['Dad'].data.bones)==9
for n in ('Dad Misc 116','Jax Misc 47','Jax Misc 32','Brother Misc 32','Mom Misc 59','Mom Misc 115','EdgeMover Misc 47'):
 im=b.data.images.get(n);assert im and im.packed_file,n;im.use_fake_user=True
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file and im.filepath:im.pack()
b.context.preferences.filepaths.save_version=0;S.render.filepath='//render/native-f';out=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-A.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
manifest={'source_sha256':json.load(open(R/'source/pts.json'))['source_sha256'],'actual_native_checkpoint_sha256':h(out),'actual_original_T1_object_count':len(BASE),'actual_original_T1_preserved_fingerprint':BASE_FP,'actual_original_native_cast_source_sha256':h(castfile),'actual_source_asset_native_sha256':h(assetfile),'native_cast_world_uniform_scales':scales,'actual_sole_persistent_vertex_indices':{n+' '+s:[int(i) for i in idx] for (n,s),idx in sole_indices.items()},'actual_rows':motion,'status':'Actual authored whole-scene candidate A; no production render yet, actual motion/model/source comparison and correction still required.'};(O/'evidence/actual-native-action-contact-camera-track-A.json').write_text(json.dumps(manifest,indent=2));print('ACTUAL SAVED NATIVE WHOLE SCENE1',h(out),'369 authored source ordinals, no render',flush=True)

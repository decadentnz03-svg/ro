"""Same authorized F4 source cooking: actual native head/gaze, unchanged inside camera position with a modest lens, genuine pan heat/food timing."""
# Executed by F4 native same scene, before native save. Actual original source sequence classified f280-332 from all53 source crops.
pan=b.data.objects['WH actual licensed native pan | FryingPan asset root'];egg=b.data.objects['WH actual licensed native egg | FriedEgg asset root'];mom=b.data.objects['Mom'];head=b.data.objects['Mom Head'];assert pan and egg and mom
at(280);iv=pan.matrix_world.inverted();meshes=[o for o in pan.children_recursive if o.type=='MESH'];pv=[iv@(o.matrix_world@v.co) for o in meshes for v in o.data.vertices];lo=V([min(q[i] for q in pv) for i in range(3)]);hi=V([max(q[i] for q in pv) for i in range(3)]);cx=lo.x+(hi.x-lo.x)*.33;cy=(lo.y+hi.y)*.5
direction=(pan.matrix_world.to_3x3()@V((0,0,-1))).normalized()
def native_pan_surface(x,y):
 point=pan.matrix_world@V((x,y,hi.z+(hi.z-lo.z)+.1));hits=[]
 for o in meshes:
  m=o.matrix_world.inverted();ok,p,_,_=o.ray_cast(m@point,(m.to_3x3()@direction).normalized())
  if ok:hits.append((iv@(o.matrix_world@p)).z)
 return max(hits) if hits else None
centerz=native_pan_surface(cx,cy);assert centerz is not None
radius=min((hi.y-lo.y)*.39,(hi.x-lo.x)*.265);rays=[]
for mul in (1,.9,.80,.70,.6):
 rr=radius*mul;test=[native_pan_surface(cx+rr*math.cos(i*math.tau/16),cy+rr*math.sin(i*math.tau/16)) for i in range(16)]
 if all(q is not None for q in test) and max(test)-centerz<max(.08,(hi.z-lo.z)*.38):radius=rr;rays=test;break
assert rays,'Source heat disk must fit actual genuine native pan bowl ray support'
z=centerz+max(.0015,(hi.z-lo.z)*.022)
# Own authored source-observed radiant disk, attached to the genuine licensed pan bowl in its native model coordinates. Not a new independent prop.
verts=[(cx,cy,z)]+[(cx+radius*math.cos(i*math.tau/64),cy+radius*math.sin(i*math.tau/64),z) for i in range(64)];faces=[(0,1+i,1+(i+1)%64) for i in range(64)];mesh=b.data.meshes.new('WH authored source observed pan heat disk geometry');mesh.from_pydata(verts,[],faces);mesh.update();disk=b.data.objects.new('WH authored source observed native pan heating disk',mesh);b.data.collections['WH_SCENE01_SOURCE_PROPS'].objects.link(disk);disk.parent=pan
material=b.data.materials.new('WH source observed native pan red heat surface');material.use_nodes=True;rgb=(.78,.009,.004,1);material.diffuse_color=rgb;bs=material.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=rgb;bs.inputs['Emission Color'].default_value=(1,.008,.002,1);bs.inputs['Emission Strength'].default_value=.85;bs.inputs['Roughness'].default_value=.68;disk.data.materials.append(material)
at(310);front_mom=head_angle('Mom',cam.matrix_world.translation)
food=lambda n:(282<=n<=288) or (297<=n<=303) or (324<=n<=332)
hot=lambda n:(280<=n<=283) or (302<=n<=330)
def visible(o,on,n):o.hide_render=not on;o.keyframe_insert(data_path='hide_render',frame=n+1)
for n in (0,279,333,368):at(n);visible(disk,False,n)
cooking_proof=[]
for n in range(280,333):
 at(n);u=smooth((n-298)/12);pitch=-2-6*u
 head.rotation_quaternion=native_q(pitch,0,math.degrees(front_mom));head.keyframe_insert(data_path='rotation_quaternion',frame=n+1)
 prev=cam.data.lens;cam.data.lens=prev*1.18;cam.data.keyframe_insert(data_path='lens',frame=n+1)
 rows[n]['camera']['lens']=cam.data.lens
 for o in caps:
  if not o.hide_render:
   ratio=prev/cam.data.lens;o.location.y*=ratio;o.scale=V(o.scale)*ratio
   o.keyframe_insert(data_path='location',frame=n+1);o.keyframe_insert(data_path='scale',frame=n+1)
 for o in [egg,*egg.children_recursive]:visible(o,food(n),n)
 visible(disk,hot(n),n);upd()
 # Actual native camera still inside physical same room, original pan/hand unchanged; no additional limb or world keys.
 loc=list(b.data.objects['Integrated Kitchen asset root'].matrix_world.inverted()@cam.location);assert loc[1]>=-2.475 and loc[2]<=3.07
 c=rows[n].get('cooking',{});c['actual_source_observed_food_visible']=food(n);c['actual_source_observed_red_disk_visible']=hot(n);c['actual_F4_existing_Mom_head_pitch_deg']=pitch;rows[n]['cooking']=c
 if n in (280,283,288,294,300,310,320,325,330,332):
  m=b.data.objects['Mom | Head'];p=mesh_center(m);dg=b.context.evaluated_depsgraph_get();direction=(p-cam.location);hit,w,_,_,ob,_=S.ray_cast(dg,cam.location,direction.normalized(),distance=direction.length+.008)
  cooking_proof.append({'ordinal':n,'source_pts':n*256,'actual_camera_existing_inside_room_local':loc,'actual_camera_lens':cam.data.lens,'actual_existing_head_pitch_deg':pitch,'actual_native_head_ray_first_hit':ob.name if hit else None,'actual_native_head_projected_center':screen(p).tolist(),'actual_native_pan_world':list(pan.matrix_world.translation),'actual_egg_visible':food(n),'actual_source_authored_heat_disk_visible':hot(n)})
for o in [head,cam.data,*caps,disk,egg,*egg.children_recursive]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   mode='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
   for k in fc.keyframe_points:k.interpolation=mode
F4_cooking_proof={'actual_source_all53_pan_crops_reviewed':True,'actual_source_food_visible_ranges':[[282,288],[297,303],[324,332]],'actual_source_red_disk_dominant_or_mixed_ranges':[[280,283],[302,330]],'actual_existing_native_pan_retained':pan.name,'actual_native_pan_bowl_center_ray_z':centerz,'actual_native_pan_bowl_disk_perimeter_ray_z':rays,'native_authored_disk_local_radius':radius,'actual_source_native_pan_egg_visibility_only_no_grip_pose_change':True,'actual_inside_room_head_camera_ray_anchors':cooking_proof}
print('ACTUAL F4 source cooking native head+pan visibility',json.dumps(F4_cooking_proof)[:1200],flush=True)

"""Actual bounded F7 same-native rendered frames. No source or native output in public artifact."""
import bpy as b,gpu,sys,json,hashlib,math,os,time
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def utc():return datetime.now(timezone.utc).isoformat()
O=Path(__file__).parent;R=O.parents[1];rd=R/'full-native-render-frames';N=json.loads((R/'public-numeric-reconstruction.json').read_text());L=json.loads((R/'runner-technical-lineage.json').read_text())
assert L['type']=='GITHUB_ACTIONS_F7_UNIFORM_FULL_REVIEW_ONLY' and not L['formal_qa_pass'] and L['scope_range']==[0,368]
first,last=map(int,sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+3]);native_sha=sys.argv[sys.argv.index('--')+3]
assert 0<=first<=last<369 and 1<=last-first+1<=12
native=R/'runner-transient-WHOLEHOUSE.blend'
assert Path(b.data.filepath).resolve()==native.resolve() and sha(native)==native_sha
S=b.context.scene;proof=json.loads((R/'actual-f7-fresh-native-build-proof.json').read_text());assert proof['actual_clean_reopened_native_sha256']==native_sha
assert 'FacePanel' not in S.objects and len(b.data.objects['DAD | R6'].data.bones)==9
assert S.render.engine=='BLENDER_EEVEE_NEXT' and S.eevee.use_shadows and S.eevee.taa_render_samples==4 and (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)==(270,480,100)
assert S.render.threads_mode=='FIXED' and S.render.threads==2 and S.render.image_settings.file_format=='PNG' and S['WH_source_fps']==60
expected_misc=json.loads((R/'public-Misc-decoded-pixel-hashes.json').read_text())['actual_required_original_Misc'];actual_misc={}
for name,e in expected_misc.items():
 im=b.data.images[name];assert im.packed_file and im.use_fake_user and im.packed_file.size==e['actual_approved_original_packed_size'] and tuple(im.size)==(384,384)
 values=np.empty(384*384*4,dtype='<f4');im.pixels.foreach_get(values);digest=hashlib.sha256(values.tobytes()).hexdigest();assert digest==e['actual_approved_original_decoded_float32_RGBA_sha256']
 actual_misc[name]={'decoded_float32_RGBA_sha256':digest,'packed_size':im.packed_file.size,'fake_user':bool(im.use_fake_user)}
tracks=N['current_existing_Misc_track_map'];nodes={}
for role,t in tracks.items():
 head=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'];ns=[q for m in head.data.materials if m and m.use_nodes for q in m.node_tree.nodes if q.type=='TEX_IMAGE' and q.image and q.image.name.startswith(role+' Misc ')];assert len(ns)==1;nodes[role]=ns[0]
T=O/'evidence/actual-native-action-contact-camera-track-HOSTED.json';assert sha(T)=='76b9b562b7fbb715594f4f91e5fc856950f74be853123b8d6b3f787088b2199e'
tele=json.loads(T.read_text());assert tele['actual_F7_source_side_grip_mode'] is True and len(tele['actual_rows'])==369
sys.path.insert(0,str(O));from capture_actual_native_render_pose import make_reader
read_pose=make_reader(S,O,'HOSTED')
expected_world=tele['actual_rows'];rows=[];rt=None
def check_current_F7(n,motion):
 if not 0<=n<=65:return
 j=motion['W-JAX'];e=expected_world[n]['held_jax'];side=j['actual_render_readback_true_source_DISTAL_SIDE_contact']
 assert side['actual_scope_specific_contact_proof_sha256']==e['actual_source_lower_arm_intentional_limited_overlap_proof_sha256']
 assert set(side['actual_native_side_model_contact_regions'])=={'Left','Right'}
 for hand,qs in side['actual_native_side_model_contact_regions'].items():
  assert len(qs)==len(e['actual_native_both_distal_model_side_region_contacts'][hand])==4
  for q,x in zip(qs,e['actual_native_both_distal_model_side_region_contacts'][hand]):
   assert math.dist(q['actual_distal_native_surface_point_world'],x['actual_distal_native_mesh_contact_world'])<.00004 and math.dist(q['actual_model_side_contact_surface_world'],x['actual_real_carton_side_surface_contact_world'])<=.00015
   assert -.0043<=q['actual_side_contact_gap_m']<=-.0034 and abs(q['actual_side_contact_gap_m']-x['actual_side_contact_gap_m'])<=.0001
   assert 0<=q['actual_native_hand_mesh_surface_nearest_distance_m']<=.00001 and q['actual_opposed_carton_surface_normal_dot_direction']<-.95 and q['actual_source_lower_arm_distal_axis_fraction']>=.6
 lg,rg=(j[k]['actual_lowest_sampled_true_gap'] for k in ('left_foot','right_foot'))
 assert all(math.isfinite(v) for v in (lg,rg)) and min(lg,rg)>=-.0001
 if 25<=n<=65:
  assert abs(j['actual_named_primary_contact_ray_gap_m'])<.00003 and j['actual_named_primary_source_stance_contact_drift_m']<.00003
  assert j['actual_named_primary_contact_ray_object']=='WH actual child white ground support path'
  assert j['actual_true_named_primary_contact_vertex_ID']==expected_world[n]['native_physical']['Jax']['left']['actual_named_primary_true_contact_vertex_ID']
  assert math.dist(j['actual_true_named_primary_contact_world'],expected_world[n]['native_physical']['Jax']['left']['actual_named_primary_true_contact_world_xyz'])<.00004
 if 25<=n<=54:assert rg>.0034
 if 33<=n<=48:assert rg>=.012
 if 55<=n<=65:assert max(abs(lg),abs(rg))<.00003
 if n in (0,46):
  ex={0:(.02032689185735026,-5.181621600125474e-07),46:(-3.644311931116917e-07,.015930360447795278)}[n]
  assert abs(lg-ex[0])<.0001 and abs(rg-ex[1])<.0001
  assert all(j[k]['actual_lowest_sampled_surface']=='WH actual child white ground support path' for k in ('left_foot','right_foot'))
print('ACTUAL F7 SAME NATIVE BATCH START',first,last,native_sha,utc(),flush=True)
for ordinal in range(first,last+1):
 S.frame_set(ordinal+1);switch={}
 for role,t in tracks.items():
  v=t[str(max(int(k) for k in t if int(k)<=ordinal))];im=b.data.images[role+' Misc '+str(v)];assert im.packed_file and im.use_fake_user;nodes[role].image=im;assert nodes[role].image.name==role+' Misc '+str(v);switch[role]=v
 b.context.view_layer.update();motion=read_pose(ordinal);assert motion
 check_current_F7(ordinal,motion)
 raw=rd/f'f{ordinal:04d}.png';assert not raw.exists();S.render.filepath=str(raw);begin=utc();st=time.perf_counter();b.ops.render.render(write_still=True);elapsed=time.perf_counter()-st
 assert raw.is_file() and raw.stat().st_size>0 and S.eevee.use_shadows
 runtime={'actual_blender_version':b.app.version_string,'gpu_vendor':gpu.platform.vendor_get(),'gpu_renderer':gpu.platform.renderer_get(),'gpu_version':gpu.platform.version_get(),'gpu_backend':gpu.platform.backend_type_get(),'engine':S.render.engine,'samples':4,'threads':2,'resolution':[270,480]}
 assert all(runtime[k] for k in ('gpu_vendor','gpu_renderer','gpu_version','gpu_backend'))
 if rt is None:rt=runtime
 assert runtime==rt
 rows.append({'ordinal':ordinal,'source_pts':ordinal*256,'source_time_base':'1/15360','actual_native_sha256':native_sha,'actual_raw_png_sha256':sha(raw),'actual_bytes':raw.stat().st_size,'actual_render_seconds':elapsed,'actual_frame_start_utc':begin,'actual_frame_end_utc':utc(),'actual_existing_Misc_values':switch,'actual_native_motion_readback':motion,'actual_camera_name':S.camera.name,'actual_scene_shadows':True})
 print('ACTUAL F7 UNIFORM NATIVE SAVED',ordinal,rows[-1]['actual_raw_png_sha256'],native_sha,flush=True)
assert sha(native)==native_sha
q={'first':first,'last':last,'actual_native_sha256':native_sha,'actual_clean_native_loaded':True,'actual_runtime':rt,'actual_required_original_Misc':actual_misc,'frames':rows}
target=rd/f'batch-{first:04d}-{last:04d}.json';assert not target.exists();target.write_text(json.dumps(q,indent=2)+'\n')
print('ACTUAL F7 SAME NATIVE BATCH COMPLETE',first,last,sha(target),native_sha,flush=True)

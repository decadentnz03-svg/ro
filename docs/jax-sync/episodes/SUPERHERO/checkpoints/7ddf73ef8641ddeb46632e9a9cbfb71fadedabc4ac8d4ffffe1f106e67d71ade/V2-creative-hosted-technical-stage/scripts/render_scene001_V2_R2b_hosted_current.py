"""Clean actual separate V2 native render only; mute study. Real native source-role/camera/physical pose readback and exact raw RGB frame receipts."""
from pathlib import Path
import bpy as b,sys,json,hashlib,math,numpy as np,os,gpu
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
E=Path(__file__).resolve().parents[1];D=E/'v2-scene001';sys.path.insert(0,str(Path(__file__).resolve().parent));from exact_projected_native_surface_gap import exact_gap
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest();args=sys.argv[sys.argv.index('--')+1:];assert len(args)==1;ordinals=[int(x) for x in args[0].split(',')];assert all(0<=f<=137 for f in ordinals) and 0<len(ordinals)<=12 and len(set(ordinals))==len(ordinals)
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='decadentnz03-svg/ro';lineage=E/'runner-v2-technical-lineage.json';line=json.loads(lineage.read_bytes());assert line['status']=='AUTHORIZED_HOSTED_V2_TECHNICAL_CANDIDATE_ONLY' and line['formal_source_or_cold_pass'] is False and line['actual_github_run_id']==os.environ['GITHUB_RUN_ID']
num=E/'V2-R2b-actual-approved-direction-numeric.json';assert sha(num)=='4041d6c5cae62f9ae835338df552277b5d9e446d91d6f0a6a52fe4cb129d336e';expect=json.loads(num.read_bytes());X={x['ordinal']:x for x in expect['actual_current_numeric_rows']}
native=D/'SCENE001-V2-R2b-hosted-native.blend';proof=D/'actual-native-build-V2-R2b-hosted-proof.json';p=json.loads(proof.read_text());assert sha(native)==p['actual_fresh_V2_native_sha256'] and p['all16_original_rig_exact'] and p['no_text_audio_music'] and p['actual_all138_current_numeric_comparison_within_1e_5'] and p['actual_numeric_expectation_sha256']==sha(num) and p['actual_hosted_new_technical_lineage_sha256']==sha(lineage);source=E/'scene001/SCENE001-recovery-V1-native-R5d.blend';assert sha(source)==p['actual_fresh_R5d_scaffold_native_sha256'];R={q['v2_ordinal']:q for q in p['actual_current_native_rows']};assert list(R)==list(range(138))
b.ops.wm.open_mainfile(filepath=str(native),use_scripts=False);S=b.context.scene;assert [S.render.resolution_x,S.render.resolution_y]==[360,640] and S.eevee.taa_render_samples==4 and S.render.fps==30 and S.eevee.use_shadows and S.render.engine=='BLENDER_EEVEE_NEXT';assert all(o.hide_render for o in S.objects if o.type=='FONT');assert not [i.name for i in b.data.images if i.source=='FILE' and not i.packed_file]
parts=('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg');cast=json.loads((E/'preflight/recovery-native-build-proof.json').read_text())['roles'];
for r in cast:
 root=b.data.objects[r]
 for n in parts:
  j=b.data.objects[r+' '+n];o=b.data.objects[r+' | '+n];z={'vertices':[list(v.co) for v in o.data.vertices],'polys':[list(i.vertices) for i in o.data.polygons],'origin':list(o.location),'joint_pivot':list(j.location),'parent_ok':o.parent==j and j.parent==root,'body_scale':list(o.scale),'modifiers':[x.type for x in o.modifiers]};assert hashlib.sha256(json.dumps(z,sort_keys=True,separators=(',',':')).encode()).hexdigest()==cast[r]['body_parts'][n]['sha256'],(r,n)
ims={}
for n in p['required_original_native_misc']:
 im=b.data.images[n];assert im.packed_file and im.use_fake_user;nw,nh=im.size;assert (nw,nh)==(384,384);a=np.empty(nw*nh*4,dtype=np.float32);im.pixels.foreach_get(a);assert np.isfinite(a).all() and max(a[:3])>.05;ims[n]={'actual_packed_sha256':hashlib.sha256(bytes(im.packed_file.data)).hexdigest(),'actual_decoded_float_pixels_sha256':hashlib.sha256(a.tobytes()).hexdigest()}
for role in ['Hero','Statue','BlondeFan','BrunetteFan','BlueFan','WhiteFan']:
 z=b.data.objects[role+' | Head'].active_material.node_tree.nodes.active;assert z.type=='TEX_IMAGE' and z.image and z.image.packed_file;im=z.image;nw,nh=im.size;assert (nw,nh)==(384,384);a=np.empty(nw*nh*4,dtype=np.float32);im.pixels.foreach_get(a);assert np.isfinite(a).all() and max(a[:3])>.05;ims[im.name]={'actual_packed_sha256':hashlib.sha256(bytes(im.packed_file.data)).hexdigest(),'actual_decoded_float_pixels_sha256':hashlib.sha256(a.tobytes()).hexdigest()}
face=b.data.objects['Hero | Head'].active_material.node_tree.nodes.active;assert face.type=='TEX_IMAGE';cash=b.data.objects['CASH actual CC0 donor single banknote bundle'];piano=b.data.objects['PIANO source main assembly'];hero=b.data.objects['Hero'];lamp=b.data.objects[p['actual_shadow_light']];assert lamp.data.use_shadow and lamp.light_linking.receiver_collection and lamp.light_linking.blocker_collection

def mesh(o):
 dg=b.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh()
 try:return [ev.matrix_world@v.co for v in m.vertices],[tuple(t.vertices) for t in m.polygons]
 finally:ev.to_mesh_clear()
def box(v):return [min(x[k] for x in v) for k in range(3)]+[max(x[k] for x in v) for k in range(3)]
def tree(o):v,p=mesh(o);return BVHTree.FromPolygons(v,p,all_triangles=False),v

def equal(a,b):return np.allclose(np.array(a),np.array(b),rtol=0,atol=2e-6)
def matr(o):return [list(t) for t in o.matrix_world]
def support():
 ct,cv=tree(cash);ht,hv=tree(b.data.objects['Hero | Left Arm']);a=box(cv);h=box(hv);x0=max(a[0],h[0]);x1=min(a[3],h[3]);y0=max(a[1],h[1]);y1=min(a[4],h[4]);rows=[]
 if x1>x0 and y1>y0:
  for i in range(19):
   for j in range(19):
    x=x0+.0001+(x1-x0-.0002)*i/18;y=y0+.0001+(y1-y0-.0002)*j/18;p,n,pi,di=ct.ray_cast(V((x,y,0)),V((0,0,1)),14);q,nn,qi,dd=ht.ray_cast(V((x,y,12)),V((0,0,-1)),14)
    if p is not None and q is not None:rows.append(dict(xy=[x,y],actual_cash_surface=list(p),actual_native_palm_surface=list(q),cash_triangle=int(pi),native_polygon=int(qi),gap=float(p.z-q.z)))
 return dict(actual_min_gap=min([t['gap'] for t in rows] or [999]),actual_close_count=sum(.0002<=t['gap']<=.028 for t in rows),actual_samples=rows)

def actual_triangles(o):
 dg=b.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh()
 try:
  m.calc_loop_triangles();return [((i,int(q.polygon_index)),[tuple(map(float,ev.matrix_world@m.vertices[j].co)) for j in q.vertices]) for i,q in enumerate(m.loop_triangles)]
 finally:ev.to_mesh_clear()

def current_exact_surface_gap(f,ref):
 v=exact_gap(actual_triangles(cash),actual_triangles(b.data.objects['Hero | Left Arm']));q=v['actual_min_vertical_surface_witness'];assert q is not None and .00125<=q['actual_min_gap']<=.00175,(f,v);expected=ref['actual_exact_projected_native_held_surface_gap']['actual_min_vertical_surface_witness']['actual_min_gap'];assert abs(q['actual_min_gap']-expected)<1e-5 and abs(q['actual_min_gap']-X[f]['source_physical_exact_held_cash_z_gap'])<=.00012,(f,q,expected)
 return v

def piano_physical(f):
 if f<61:return {'actual_actor_piano_mesh_collision_pairs':[],'actual_visible_ground_shadow_ray_hits':[]}
 pp=[o for o in piano.children_recursive if o.type=='MESH' and not o.hide_render];ts={};vv=[];faces=[]
 for o in pp:
  t,v=tree(o);ts[o.name]=(t,v);q,fcs=mesh(o);k=len(vv);vv.extend(q);faces.extend(tuple(k+i for i in fc) for fc in fcs)
 collisions=[]
 for role in ('Hero','BlondeFan','BrunetteFan','BlueFan','WhiteFan'):
  if b.data.objects[role].hide_render:continue
  for n in parts:
   o=b.data.objects[role+' | '+n];a,v=tree(o);av=box(v)
   for name,(piano_bvh,w) in ts.items():
    bv=box(w)
    if all(min(av[k+3],bv[k+3])>=max(av[k],bv[k]) for k in range(3)):
     hit=a.overlap(piano_bvh)
     if hit:collisions.append(dict(actor_mesh=o.name,piano_mesh=name,actual_triangle_pairs=len(hit)))
 assert not collisions,(f,collisions);shadow=[]
 if 61<=f<=65:
  t=BVHTree.FromPolygons(vv,faces,all_triangles=False);direction=-(lamp.matrix_world.to_3x3()@V((0,0,-1)));direction.normalize()
  for i in range(12):
   for j in range(9):
    p=V((-5.7+i*.76,1.0+j*.49,.014));q=world_to_camera_view(S,S.camera,p)
    if not(0.03<q.x<.97 and .03<q.y<.97 and q.z>0):continue
    loc,n,k,d=t.ray_cast(p,direction,75)
    if loc is not None:shadow.append(dict(actual_ground_world=list(p),actual_piano_blocker_world=list(loc),actual_piano_merged_polygon=int(k),camera_px=[float(q.x*360),float((1-q.y)*640)]))
  assert len(shadow)>=5,(f,len(shadow))
 return dict(actual_actor_piano_mesh_collision_pairs=collisions,actual_visible_ground_shadow_ray_hits=shadow)

def actor_pair_physics(f):
 names=['Hero','BlondeFan','BrunetteFan','BlueFan','WhiteFan'];trees={}
 for role in names:
  vs=[];ps=[]
  for n in parts:
   v,p=mesh(b.data.objects[role+' | '+n]);k=len(vs);vs+=v;ps.extend(tuple(k+i for i in q) for q in p)
  trees[role]=BVHTree.FromPolygons(vs,ps,all_triangles=False)
 hit=[]
 for i,r in enumerate(names):
  for s in names[i+1:]:
   q=trees[r].overlap(trees[s]);
   if q:hit.append([r,s,len(q)])
 assert not hit,(f,hit);return hit

def gpu_fingerprint():
 a={k:getattr(gpu.platform,m)() for k,m in [('renderer','renderer_get'),('vendor','vendor_get'),('version','version_get'),('backend','backend_type_get')]};assert all(isinstance(v,str) and v.strip() and 'unknown' not in v.lower() for v in a.values());mapped={}
 for x in Path('/proc/self/maps').read_text().splitlines():
  v=x.split(maxsplit=5)
  if len(v)<6 or not v[-1].startswith('/'):continue
  p=Path(v[-1]);k=p.name;lo=k.lower()
  if not any(y in lo for y in ('mesa','libegl','libglx','libgldispatch','libglapi','libllvm','swrast_dri','libgbm','libdrm')) or not p.is_file():continue
  h=sha(p);assert k not in mapped or mapped[k]==h;mapped[k]=h
 assert mapped and any('mesa' in k.lower() or 'swrast' in k.lower() or 'llvm' in k.lower() for k in mapped);return {**a,'driver_binary_sha256':dict(sorted(mapped.items()))}
out=D/'renders';out.mkdir(exist_ok=True);receipt={'status':'ACTUAL_CLEAN_REOPEN_V2_NATIVE_ORIGINAL_RIG_MISC_NOT_VISUAL_PASS','native_sha256':sha(native),'actual_native_proof_sha256':sha(proof),'actual_fresh_R5d_scaffold_native_sha256':sha(source),'actual_numeric_expectation_sha256':sha(num),'actual_hosted_new_technical_lineage_sha256':sha(lineage),'actual_no_source_or_cold_PASS':True,'all16_original_rig_fingerprints_equal':True,'actual_native_original_misc_packed_and_decoded':ims,'no_visible_diegetic_text':True,'actual_render_settings':p['render_settings'],'rows':[]}
for f in ordinals:
 S.frame_set(f+1);ref=R[f];face.image=b.data.images[ref['native_original_misc']];b.context.view_layer.update();assert equal(hero.matrix_world.translation,ref['hero_original_native_root']) and equal(matr(S.camera),ref['actual_camera_world']) and abs(S.camera.data.lens-ref['actual_camera_lens'])<1e-5 and equal(matr(cash),ref['actual_cash_world_matrix']) and equal(piano.location,ref['actual_existing_piano_root']),f
 assert equal(matr(S.camera),X[f]['camera_world']) and equal(matr(cash),X[f]['cash_world']) and equal(matr(b.data.objects['Hero Left Arm']),X[f]['hero_left_hand_world']) and equal(hero.matrix_world.translation,X[f]['hero_root']) and equal(piano.location,X[f]['piano_root']) and face.image.name==X[f]['hero_misc'],f
 for r,loc in expect['actual_current_two_audience_static_root'].items():assert equal(b.data.objects[r].location,loc)
 cp=support() if f>=80 else None;exact_contact=None
 if f>=101:
  exact_contact=current_exact_surface_gap(f,ref);assert cp['actual_close_count']>=3 and .00125<=cp['actual_min_gap']<=.011,(f,cp['actual_min_gap'])
 if 80<=f<101:assert cp['actual_min_gap']>=.06,(f,cp['actual_min_gap'])
 pp=piano_physical(f);actor_pairs=actor_pair_physics(f);feet={side:min(v.z for v in mesh(b.data.objects['Hero | '+side+' Leg'])[0]) for side in ('Left','Right')};assert max(abs(v) for v in feet.values())<.026
 pf={n:min(v.z for v in mesh(b.data.objects[n])[0]) for n in ['PIANO MAIN FOOT 1','PIANO MAIN FOOT 2','PIANO MAIN FOOT 3']};
 if f>=70:assert max(abs(v) for v in pf.values())<.026
 raw=out/f'raw-f{f:04d}.png';w=out/f'world-f{f:04d}.json';assert not raw.exists() and not w.exists();S.render.filepath=str(raw);b.ops.render.render(write_still=True);assert raw.exists();w.write_text(json.dumps(dict(v2_ordinal=f,elapsed=f/30,current_native_sha256=sha(native),actual_raw_png_sha256=sha(raw),actual_original_native_hero_misc=face.image.name,actual_camera_world=matr(S.camera),actual_lens_mm=S.camera.data.lens,actual_hero_root=list(hero.matrix_world.translation),actual_hero_sole_z=feet,actual_real_piano_main_foot_z=pf,actual_piano_visibility=not piano.hide_render,actual_piano_state=pp,actual_visible_actor_pair_intersections=actor_pairs,actual_hero_left_hand_world=matr(b.data.objects['Hero Left Arm']),actual_current_numeric_row_sha256=digest(X[f]),actual_same_native_numeric_compare=True,actual_cash_visibility=not cash.hide_render,actual_cash_world_matrix=matr(cash),actual_current_native_cash_support=cp,actual_exact_projected_native_held_surface_gap=exact_contact,actual_current_printed_note_face_normal_camera_dot=(float((cash.matrix_world.to_3x3()@V((0,0,1))).normalized().dot((S.camera.matrix_world.translation-cash.matrix_world.translation).normalized())) if f>=80 else None),no_captions_audio_text=True),indent=2)+'\n');receipt['rows'].append(dict(ordinal=f,actual_raw_sha256=sha(raw),actual_world_sha256=sha(w)));print('ACTUAL V2 native source creative anchor/sequence',f,sha(raw),flush=True)
receipt['actual_render_gpu']=gpu_fingerprint();receipt['actual_native_render_original_rig_fingerprint_sha256']=digest(p['original_rig_fingerprints']);receipt['actual_native_render_original_misc_fingerprint_sha256']=digest(ims);receipt['actual_current_batch_ordinals']=ordinals;r=out/f'actual-clean-batch-{ordinals[0]}-{ordinals[-1]}.json';assert not r.exists();r.write_text(json.dumps(receipt,indent=2)+'\n');print('ACTUAL V2 native batch',sha(r),flush=True)

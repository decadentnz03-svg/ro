"""R5b source-specific early Mom clipper stance and actual foreground visibility only (root/QA5 authorized after full draft).
Original native Left Arm rotation, fixed clipper parent/local grip, no body/camera/set/face changes.
Source actual grid landmarks f0/24/52/71/72: clipper beside Mom temple, sleeve visually diagonal.
Actual evaluated triangle BVH across affected f0–72; untouched native channels f73–129. Save only.
"""
from pathlib import Path
import bpy as b,math,json,hashlib,itertools,sys
from mathutils import Vector as V, Matrix as M, Euler as E, Quaternion as Q
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';S=b.context.scene;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();base=Path(b.data.filepath)
assert base.name=='scene01-native-R4b.blend' and sha(base)=='23106cb17b838d091e49f837f1cfcf48fd83d3622a5ab2300384923ae40fff42'
yaw_delta=float(sys.argv[sys.argv.index('--')+1]);assert yaw_delta in (-6.,6.,-12.,12.);TAG='R5c-Mom-yaw-'+('m' if yaw_delta<0 else 'p')+str(int(abs(yaw_delta)))
print('ACTUAL_SCOPED_MOM_EARLY_YAW_DEGREES',yaw_delta,'fixed root XY/Z no scale',flush=True)
l=json.loads((P/'scene-ledger-recovery.json').read_text());a=l['scenes'][0]['v1_attempts'][-1];assert a['attempt_started_utc'] and not a['voided_utc'] and sha(P/a['receipt']['path'])==a['receipt']['sha256'];assert S.eevee.use_shadows
b.context.preferences.filepaths.save_version=0;mom=b.data.objects['Mom'];arm=b.data.objects['Mom Left Arm'];armmesh=b.data.objects['Mom | Left Arm'];mh=b.data.objects['Mom | Head'];clip=b.data.objects['P-CLIPPER'];assert clip.parent==arm and armmesh.parent==arm and arm.rotation_mode=='QUATERNION'
parts=('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg');J=[b.data.objects['Jax | '+p] for p in parts];OM=[b.data.objects['Mom | '+p] for p in parts if p!='Left Arm'];MArmOthers=[x for x in OM if not x.name.endswith(' | Torso')];MClipOthers=OM
obs=[o for o in S.objects if o.type=='MESH' and any(z in o.name for z in ('Kitchen back wall','Kitchen left wall','Kitchen right wall','Kitchen ceiling','Tile foundation','Teal lower cabinet','Source stool real support','Source pink seat','Source pink backrest','Source early yellow table','Source child table blue leg','Source green toy chair','White kitchen fridge','Countertop','Continuous source gray countertop'))]
assert obs
# Root-approved last bounded stance alternative: only Mom early native root yaw around original
# fixed root; existing f73+ root/pose remains exact. No source translation/snap or body scale.
assert mom.rotation_mode=='XYZ';S.frame_set(0);b.context.view_layer.update();early_root=mom.location.copy();early_yaw=mom.rotation_euler.z;assert abs(early_root.z-3)<1e-6
mfc=[f for f in mom.animation_data.action.fcurves if f.data_path=='rotation_euler'];assert len(mfc)==3
late_root_keys={f.array_index:[(float(k.co.x),float(k.co.y),k.interpolation) for k in f.keyframe_points if k.co.x>=73] for f in mfc};late_roots={}
for i in range(73,130):S.frame_set(i);b.context.view_layer.update();late_roots[i]=(list(mom.location),list(mom.rotation_euler),list(mom.scale))
for i in range(73):
 S.frame_set(i);assert (mom.location-early_root).length<1e-6;mom.rotation_euler.z=early_yaw+math.radians(yaw_delta);mom.keyframe_insert('rotation_euler',index=2,frame=i)
for f in mfc:
 if f.array_index==2:
  for k in f.keyframe_points:
   if k.co.x<=72:k.interpolation='LINEAR'
assert late_root_keys=={f.array_index:[(float(k.co.x),float(k.co.y),k.interpolation) for k in f.keyframe_points if k.co.x>=73] for f in mfc}
for i in range(73,130):
 S.frame_set(i);b.context.view_layer.update();assert all(max(abs(a-b) for a,b in zip(v,ov))<1e-6 for v,ov in zip((mom.location,mom.rotation_euler,mom.scale),late_roots[i]))
S.frame_set(0);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();qold=arm.rotation_quaternion.copy();cliplt=clip.matrix_local.copy();armchild=armmesh.matrix_local.copy();grip=V((0,0,-.16));tip=V((0,0,.555));actual_native_palm=V((-.50,-.04,-1.50));assert (cliplt@grip-actual_native_palm).length<1e-4

def local(o,d):
 q=o.evaluated_get(d);me=q.to_mesh();vs=[v.co.copy() for v in me.vertices];ps=[list(p.vertices) for p in me.polygons];q.to_mesh_clear();return vs,ps

def geom(g,m):
 vs=[m@v for v in g[0]];lo=V([min(v[i] for v in vs) for i in range(3)]);hi=V([max(v[i] for v in vs) for i in range(3)]);return [vs,g[1],lo,hi,None]
def tree(g):
 if g[4] is None:g[4]=BVHTree.FromPolygons(g[0],g[1],all_triangles=False)
 return g[4]
def overlap(g,h):
 if not all(g[2][j]<=h[3][j]+1e-7 and h[2][j]<=g[3][j]+1e-7 for j in range(3)):return 0
 return len(tree(g).overlap(tree(h)))
def meshworld(o,d):return geom(local(o,d),o.evaluated_get(d).matrix_world.copy())
armgeo=local(armmesh,dg);clipgeos=[(o.name,local(o,dg),clip.matrix_world.inverted()@o.matrix_world) for o in clip.children_recursive if o.type=='MESH'];assert len(clipgeos)>=12
# R5 self-FAIL: its good projection was behind actual Mom hair (grip world y2.27, root y1.04).
# R5b must use real camera rays through evaluated scene meshes to visible dark housing/silver teeth
# and actual diagonal near sleeve, plus front-depth and offscreen constraints. No hidden prop.
arm_moving={arm.name,*[o.name for o in arm.children_recursive]};clip_moving={clip.name,*[o.name for o in clip.children_recursive]};moving=arm_moving|clip_moving
mom_hair=[o for o in mom.children_recursive if o.type=='MESH' and o.name not in moving and 'hair' in o.name.lower() and not o.hide_render]
print('ACTUAL_MOM_HAIR_OCCLUDER_MESHES',[o.name for o in mom_hair],flush=True)
assert mom_hair,'No actual Mom hair occluder identified; no projection-only fallback.'
def combine(gg):
 vs=[];ps=[]
 for v,faces in gg:
  k=len(vs);vs.extend(v);ps.extend([[k+i for i in f] for f in faces])
 assert vs and ps
 return BVHTree.FromPolygons(vs,ps,all_triangles=False)
def samples(g):
 v,p=g;z=list(v)
 for face in p:z.append(sum([v[i] for i in face],V((0,0,0)))/len(face))
 # Bound sampling but retain many real visible surfaces.
 step=max(1,len(z)//80);return z[::step]
housing=[(n,g,l) for n,g,l in clipgeos if 'tapered housing' in n];teeth=[(n,g,l) for n,g,l in clipgeos if 'silver tooth' in n or 'silver blade base' in n]
assert len(housing)==1 and len(teeth)>=8
housing_pts=[l@v for n,g,l in housing for v in samples(g)];teeth_pts=[l@v for n,g,l in teeth for v in samples(g)];teeth_pts=teeth_pts[::max(1,len(teeth_pts)//80)]
sleeve_pts=[armchild@v for v in samples(armgeo) if -1.35 < (armchild@v).z < -.05]
if len(sleeve_pts)<4:sleeve_pts=[armchild@v for v in samples(armgeo)]
assert len(housing_pts)>=8 and len(teeth_pts)>=8 and len(sleeve_pts)>=4
print('ACTUAL_VISIBILITY_SAMPLE_COUNTS',len(housing_pts),len(teeth_pts),len(sleeve_pts),flush=True)
# Actual source arm/clipper target: source grid, normalized to current rendered Mom head geometry,
# not an absolute pixel fit that changes fixed source camera or body size. P02 different projection.
# Source f0–71 clipper top near temple left/above, grip by cheek slightly below head center;
# f72 reverse clipper projects further screen-left, same real pose. Source diagonal sleeve means
# projected shoulder→distal grip points up and right, not lying horizontally above Jax's crown.
# exact one scene root, no current source 3D inference; actual evaluated current world for contacts.
anchors=[0,24,38,48,52,71,72];vis_anchors=(0,38,71,72);C={};G={};VIS={};other_local={o.name:local(o,dg) for o in J+OM};obstatic=[(o.name,meshworld(o,dg)) for o in obs]
# Current early actors/props have real mesh geometry; hair/body obstacles checked before cutting.
hair=b.data.objects.get('Jax hair');gumb=b.data.objects.get('P-GUM blob only');extra=[]
if hair and hair.type=='MESH':extra.append(hair)
if gumb:extra.extend(o for o in gumb.children_recursive if o.type=='MESH')
for f in range(73):
 S.frame_set(f);S.camera=b.data.objects['Scene01 P01 native camera' if f<72 else 'Scene01 P02 native camera'];b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();root=mom.matrix_world.copy();cam=S.camera;ci=cam.matrix_world.inverted();lens=cam.data.lens
 # Same original full early pose quaternion (source static held stance), current R4b verified.
 assert min((arm.rotation_quaternion-qold).magnitude,(arm.rotation_quaternion+qold).magnitude)<1e-5,(f,arm.rotation_quaternion,qold)
 mp=mh.matrix_world.copy();hp=[world_to_camera_view(S,cam,mp@v) for v in other_local[mh.name][0]];hc=world_to_camera_view(S,cam,mp.translation);W=max(u.x for u in hp)-min(u.x for u in hp);H=max(u.y for u in hp)-min(u.y for u in hp);assert W>0 and H>0
 # Relative coordinate target manually measured from exact source f0/24/52/71/72 grid: early tip
 # x about -0.33 head width/y +0.27 head height; distal cuff x about -0.23/y -0.28;
 # reverse target x further left due view angle (not new movement). Preexisting V1 camera unchanged.
 tx,ty,gx,gy=(-.34,.27,-.23,-.28) if f<72 else (-.62,.27,-.58,-.25)
 c={'root':root,'ci':ci,'cm':cam.matrix_world.copy(),'lens':lens,'hc':hc,'W':W,'H':H,'tip_target':V((hc.x+tx*W,hc.y+ty*H)),'grip_target':V((hc.x+gx*W,hc.y+gy*H)),'old_tip':world_to_camera_view(S,cam,clip.matrix_world@tip),'old_grip':world_to_camera_view(S,cam,clip.matrix_world@grip),'old_clipmat':clip.matrix_world.copy(),'depth':-(ci@mp.translation).z,'shoulder':root@arm.location}
 C[f]=c
 jg=[(o.name,geom(other_local[o.name],o.matrix_world.copy())) for o in J];mg=[(o.name,geom(other_local[o.name],o.matrix_world.copy())) for o in OM];eg=[]
 for o in extra:
  if not o.hide_render:eg.append((o.name,meshworld(o,d)))
 hm=[(o.name,meshworld(o,d)) for o in mom_hair]
 # Actual grounded early Mom non-arm body must still clear every other native actor and room/stool.
 for n,g in mg:
  for on,gg in jg+obstatic:
   if 'foundation' in on and n.endswith(('Left Leg','Right Leg')):continue
   if overlap(g,gg):raise AssertionError(('bounded native Mom yaw stance body collision',yaw_delta,f,n,on))
  if n.endswith(('Left Leg','Right Leg')):assert abs(g[2].z)<1e-5,('native Mom sole not grounded',yaw_delta,f,n,g[2].z)
 G[f]={'arm':jg+[(n,q) for n,q in mg if n in {x.name for x in MArmOthers}]+obstatic,'clip':jg+mg+obstatic+eg+hm}
 if f in vis_anchors:
  # Actual render-visible evaluated geometry in both source cameras, including hair and kitchen.
  # Candidate moving native sleeve and same clipper children evaluated separately per pose below.
  pieces=[];seen_vis=[]
  for o in S.objects:
   if o.name in moving or o.hide_render or o.type not in ('MESH','CURVE','FONT'):continue
   if all(col.hide_render for col in o.users_collection):continue
   try:
    ev=o.evaluated_get(d);me=ev.to_mesh();vs=[ev.matrix_world@v.co for v in me.vertices];ps=[list(z.vertices) for z in me.polygons];ev.to_mesh_clear()
    if vs and ps:pieces.append((vs,ps));seen_vis.append(o.name)
   except Exception:continue
  assert all(o.name in seen_vis for o in mom_hair) and mh.name in seen_vis
  VIS[f]=combine(pieces);print('ACTUAL_CAMERA_RAY_OCCLUDER_MESH_COUNT',f,len(seen_vis),flush=True)
 if f in anchors:print('ACTUAL_SOURCE_RELATIVE_TARGET',f,list(c['old_tip'])[:2],list(c['old_grip'])[:2],list(c['tip_target']),list(c['grip_target']),flush=True)
# Camera mode from existing native portrait vertical sensor; exact evaluation projection formula
# self-check against original native measured points (no assumed camera scaling).
def proj(c,v):
 x=c['ci']@v;z=-x.z;return V((.5+x.x*c['lens']/(36*z),.5+x.y*c['lens']/(64*z)))
def joint(c,q):return c['root']@M.Translation(arm.location)@q.to_matrix().to_4x4()
for f in anchors:
 c=C[f];cm=joint(c,qold)@cliplt;assert (proj(c,cm@tip)-V(c['old_tip'][:2])).length<1e-4,(f,proj(c,cm@tip),c['old_tip'])
def targetcost(q):
 s=0.
 for f in anchors:
  c=C[f];cm=joint(c,q)@cliplt;pt=proj(c,cm@tip);pg=proj(c,cm@grip);sh=proj(c,c['shoulder']);W=c['W'];H=c['H'];v=c['tip_target'];u=c['grip_target'];w=.95 if f==72 else 1.
  s+=w*(1.1*((pt.x-v.x)/W)**2+1.2*((pt.y-v.y)/H)**2+1.4*((pg.x-u.x)/W)**2+1.6*((pg.y-u.y)/H)**2)
  # source sleeve projected up/right toward temple; physical grip above shoulder, not horizontal overhead.
  s+=w*(.6*max(0.,.12-(pg.x-sh.x)/W)**2+.35*max(0.,.10-(pg.y-sh.y)/H)**2+.6*max(0.,.22-(pt.y-pg.y)/H)**2)
 return s/len(anchors)
oldscore=targetcost(qold);print('R4b exact prior source relative cost',oldscore,flush=True)
def foreground(q):
 # Actual source 2D clipper appears beside temple. R5b's arbitrary WORLD y < root-.12
 # excluded 2351 candidates all colliding moving rigid arm. Permit near lateral head plane,
 # not the R5 deep behind-head solution. Actual camera-ray housing/teeth/sleeve visibility remains strict.
 for f in vis_anchors:
  c=C[f];cm=joint(c,q)@cliplt;g=cm@grip;t=cm@tip;head_depth=c['depth']
  gd=-(c['ci']@g).z;td=-(c['ci']@t).z
  if gd>head_depth+.35 or td>head_depth+.42:return False
  pg=proj(c,g);pt=proj(c,t);sh=proj(c,c['shoulder'])
  if not (.025<pt.x<.96 and .025<pg.x<.96 and .05<pt.y<.95 and .05<pg.y<.95):return False
  # Preserve visible diagonal toward Mom near temple (screen-right and raised above native shoulder).
  if f<72 and ((pg.x-sh.x)/c['W']<.015 or (pg.y-sh.y)/c['H']<.10):return False
 return True

def clear_ray(occs,origin,point):
 delta=point-origin;dist=delta.length
 if dist<1e-5:return False
 direction=delta.normalized()
 for tr in occs:
  h=tr.ray_cast(origin,direction,max(0.,dist-.008))
  if h[0] is not None:return False
 return True

def visible_fraction(c,tree_static,pts,tr_other):
 origin=c['cm'].translation;within=0;clear=0
 for point in pts:
  uv=proj(c,point)
  if not (.012<uv.x<.988 and .018<uv.y<.982):continue
  within+=1
  if clear_ray((tree_static,*tr_other),origin,point):clear+=1
 return {'visible_fraction_all_actual_samples':clear/len(pts),'inframe_samples':within,'clear_actual_samples':clear,'samples':len(pts)}

def visibilitycheck(q,frames=vis_anchors):
 results=[]
 for f in frames:
  c=C[f];mw=joint(c,q);cm=mw@cliplt;armg=geom(armgeo,mw@armchild);armtree=tree(armg)
  clip_piece=[];body_piece=[];teeth_piece=[]
  for nm,g,loc in clipgeos:
   v=[cm@loc@p for p in g[0]];piece=(v,g[1]);clip_piece.append(piece)
   if any(nm==n for n,_,_ in housing):body_piece.append(piece)
   elif not any(nm==n for n,_,_ in teeth):body_piece.append(piece)
   if any(nm==n for n,_,_ in teeth):teeth_piece.append(piece)
  propBVH=combine(clip_piece);bodyBVH=combine(body_piece)
  bh=visible_fraction(c,VIS[f],[cm@v for v in housing_pts],(armtree,));tt=visible_fraction(c,VIS[f],[cm@v for v in teeth_pts],(armtree,bodyBVH));sl=visible_fraction(c,VIS[f],[mw@v for v in sleeve_pts],(propBVH,));rg={'ordinal':f,'actual_camera_occluder_ray_housing':bh,'actual_camera_occluder_ray_silver_teeth':tt,'actual_camera_occluder_ray_diagonal_sleeve':sl,'actual_foreground_grip_world':list(cm@grip),'actual_foreground_teeth_world':list(cm@tip)}
  # Actual source body and near temple cutter must be visible; small silver teeth may show less
  # because source clipper dark housing/teeth orientation. Require real visible samples in both views.
  if bh['visible_fraction_all_actual_samples']<.24 or bh['clear_actual_samples']<5 or tt['visible_fraction_all_actual_samples']<.06 or tt['clear_actual_samples']<2 or sl['visible_fraction_all_actual_samples']<.24 or sl['clear_actual_samples']<3:return False,rg
  results.append(rg)
 return True,results

def candidatecheck(q,frames):
 for f in frames:
  c=C[f];g=G[f];mw=joint(c,q);ag=geom(armgeo,mw@armchild)
  for name,h in g['arm']:
   if overlap(ag,h):return False,(f,'MOM arm',name)
  cm=mw@cliplt
  for name,gx,loc in clipgeos:
   cg=geom(gx,cm@loc)
   for on,h in g['clip']:
    if overlap(cg,h):return False,(f,name,on)
 return True,None
# Candidate set: existing shoulder rotation relative offsets, plus direct actual camera grip target
# on native shoulder radius with twist to line up clipper vertically. No added native controls.
cand=[];seen=set()
def add(q):
 q=q.normalized();k=tuple(round(float(v),5) for v in (q if q.w>=0 else -q));
 if k in seen:return
 seen.add(k)
 if not foreground(q):return
 cand.append((targetcost(q),q))
# Moderate/broad offsets around actual prior; pure projection before expensive triangle tests.
for xyz in itertools.product(range(-80,81,10),range(-80,81,10),range(-80,81,10)):
 add(qold@E(tuple(math.radians(v) for v in xyz),'XYZ').to_quaternion())
for f in (0,52,72):
 c=C[f];W,H=c['W'],c['H'];g=c['grip_target'];rootQ=c['root'].to_quaternion()
 for dx,dy,dz in itertools.product((-.10,0,.10),(-.10,0,.10),(-1.2,-.8,-.4,0,.4,.8,1.2)):
  z=c['depth']+dz;u=(g.x+dx*W-.5)*36*z/c['lens'];v=(g.y+dy*H-.5)*64*z/c['lens'];target=c['cm']@V((u,v,-z));d=rootQ.inverted()@(target-c['shoulder']);
  if d.length<1e-4:continue
  q=actual_native_palm.normalized().rotation_difference(d.normalized())
  for tw in range(-180,181,15):add(Q(d.normalized(),math.radians(tw))@q)
cand.sort(key=lambda x:x[0]);assert cand,'No physically foreground in-frame native shoulder projection candidate; R4b unchanged.';print('ACTUAL_NATIVE_FOREGROUND_CANDIDATES_PROJECTION',len(cand),cand[0][0],flush=True)
viable=[];failures={}
best_collision_only=None
for price,q in cand:
 if price>=oldscore*.90:break
 ok,why=candidatecheck(q,(0,52,72))
 if ok:
  vv,vwhy=visibilitycheck(q)
  if best_collision_only is None:best_collision_only={'source_projection_cost':price,'first_visibility_diagnostic':vwhy,'actual_native_quaternion':list(q)}
  if vv:
   viable.append((price,q));
   if len(viable)>=18:break
  else:failures['camera_occlusion_f'+str(vwhy['ordinal'])]=failures.get('camera_occlusion_f'+str(vwhy['ordinal']),0)+1
 else:failures[str(why)]=failures.get(str(why),0)+1
print('ACTUAL_ANCHOR_BVH viable',len(viable),'best failures',sorted(failures.items(),key=lambda x:-x[1])[:8],'best_collision_only',best_collision_only,flush=True)
assert viable,'No safe source relative target; preserve current R4b; no invented controls or hidden collision.'
# Refine around top physical candidate, source target score first, actual full73 collision required.
refine=[]
for score,q in viable[:6]:
 for xyz in itertools.product((-6,-3,0,3,6),repeat=3):
  v=q@E(tuple(math.radians(k) for k in xyz),'XYZ').to_quaternion();
  if foreground(v):refine.append((targetcost(v),v))
refine+=viable;refine.sort(key=lambda x:x[0]);best=None;checked=0
for score,q in refine:
 if score>=oldscore*.90:break
 ok,why=candidatecheck(q,(0,24,38,48,52,71,72));checked+=1
 if not ok:continue
 ok,why=candidatecheck(q,range(73))
 if not ok:continue
 vv,vproof=visibilitycheck(q)
 if vv:best=(score,q,vproof);break
assert best,('No true visible/collision-safe source improvement of at least10%; original R4b untouched',oldscore,viable[0][0],checked)
score,q,vproof=best;print('ACTUAL_ALL73_BVH_CLEAR source cost',oldscore,'->',score,'q',list(q),flush=True)
# Snapshot native late action curve exact old keys and evaluated original late pose; copy only affected
# original existing shoulder quaternion keys f0–72. All other objects/animation data unchanged.
fc=[f for f in arm.animation_data.action.fcurves if f.data_path=='rotation_quaternion'];assert len(fc)==4
late={f.array_index:[(float(k.co.x),float(k.co.y),k.interpolation) for k in f.keyframe_points if k.co.x>=73] for f in fc}
lateposes={}
for f in range(73,130):S.frame_set(f);b.context.view_layer.update();lateposes[f]=list(arm.rotation_quaternion)
for f in range(73):
 S.frame_set(f);arm.rotation_quaternion=q;arm.keyframe_insert('rotation_quaternion',frame=f)
for f in fc:
 for k in f.keyframe_points:
  if k.co.x<=72:k.interpolation='LINEAR'
assert late=={f.array_index:[(float(k.co.x),float(k.co.y),k.interpolation) for k in f.keyframe_points if k.co.x>=73] for f in fc}
for f in range(73,130):
 S.frame_set(f);b.context.view_layer.update();assert min(max(abs(a-b) for a,b in zip(arm.rotation_quaternion,lateposes[f])),max(abs(a+b) for a,b in zip(arm.rotation_quaternion,lateposes[f])))<1e-6
# Exact actual new native candidate source projections and same grip. Existing camera, all source
# tail/release/hair expressions/actor rig/light set left untouched; late dependency equivalence audit separately.
proof=[]
for f in range(73):
 S.frame_set(f);S.camera=b.data.objects['Scene01 P01 native camera' if f<72 else 'Scene01 P02 native camera'];b.context.view_layer.update();cg=clip.matrix_world@grip;gp=arm.matrix_world@actual_native_palm;assert (cg-gp).length<1e-4
 if f in anchors:
  c=C[f];pt=world_to_camera_view(S,S.camera,clip.matrix_world@tip);gr=world_to_camera_view(S,S.camera,cg);proof.append({'ordinal':f,'source_pts':f*256,'old_tip_xy':list(c['old_tip'][:2]),'old_grip_xy':list(c['old_grip'][:2]),'source_relative_tip_target_xy':list(c['tip_target']),'source_relative_grip_target_xy':list(c['grip_target']),'actual_new_tip_xy':list(pt[:2]),'actual_new_grip_xy':list(gr[:2]),'actual_grip_gap':(cg-gp).length,'all73_actual_triangle_BVH_zero_unintended':True})
S.frame_set(0);S.camera=b.data.objects['Scene01 P01 native camera'];b.context.view_layer.update();out=O/f'scene01-native-{TAG}.blend';assert not out.exists();b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);p=O/f'{TAG}-native-solve.json';assert not p.exists();p.write_text(json.dumps({'same_original_R4b_base_sha256':sha(base),'actual_new_R5c_native_sha256':sha(out),'source_scope':'f0–72 bounded root-approved Mom yaw only fixed original XY/Z, original native Left Arm shoulder; f73 turn/rest unchanged. No Jax/camera/body/scale and source release79/hair preserved. No formal final approval','actual_Mom_early_yaw_delta_degrees':yaw_delta,'actual_Mom_root_XY_Z_unchanged':True,'actual_late_root_evaluated_values_identical':True,'actual_early_nonarm_body_BVH_zero_and_both_soles_grounded':True,'source_relative_objective':'actual source grid f0 24 52 71 72 target near Mom temple, diagonal upper hand/grip; current scene camera unchanged; no source 3D guessed','prior_projection_cost':oldscore,'actual_new_projection_cost':score,'old_native_quaternion':list(qold),'new_native_quaternion':list(q),'candidate_projection_count':len(cand),'actual_early_BVH_zero_unintended':True,'actual_late_arm_curve_keys_identical':True,'actual_late_arm_evaluated_quaternion_identical_all57':True,'native_fixed_clipper_parent_and_local_grip':True,'actual_anchor_projections':proof,'actual_both_camera_visibility_rays':vproof,'R5_prior_self_fail':'projection only behind own hair/head, clipper hidden; no full R5 render','R5b_world_foredepth_search':'2351 candidate projections, zero collision-free with arbitrary absolute world-y guard; this R5b2 permits near lateral camera head-plane, actual rays strict','actual_foreground_and_visibility_guard':True,'no_formal_scene_PASS':True},indent=2)+'\n');print('ACTUAL NATIVE R5c FIXEDROOT YAW VISIBLE CLIPPER SAVED',sha(out),sha(p),flush=True)

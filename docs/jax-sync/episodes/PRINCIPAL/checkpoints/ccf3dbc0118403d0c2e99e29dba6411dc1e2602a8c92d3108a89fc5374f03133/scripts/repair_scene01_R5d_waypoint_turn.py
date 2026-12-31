"""R5d rigid native clipper orientation around exact existing distal grip only (root/QA5 authorized after full draft).
Original native Left Arm rotation, fixed clipper parent/local grip, no body/camera/set/face changes.
Source actual grid landmarks f0/24/52/71/72: clipper beside Mom temple, sleeve visually diagonal.
Actual evaluated triangle BVH across affected f0–72; untouched native channels f73–129. Save only.
"""
from pathlib import Path
import bpy as b,math,json,hashlib,itertools,sys,struct,time,numpy as np
from mathutils import Vector as V, Matrix as M, Euler as E, Quaternion as Q
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';S=b.context.scene;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();base=Path(b.data.filepath)
assert base.name=='scene01-native-R5c-Mom-yaw-p6.blend' and sha(base)=='c6c7bb6d2c68d8f43a1276927b57c4c4b60f577d6ea17f4adacdabcb9b6e0321'
l=json.loads((P/'scene-ledger-recovery.json').read_text());a=l['scenes'][0]['v1_attempts'][-1];assert a['attempt_started_utc'] and not a['voided_utc'] and sha(P/a['receipt']['path'])==a['receipt']['sha256'];assert S.eevee.use_shadows
b.context.preferences.filepaths.save_version=0;mom=b.data.objects['Mom'];arm=b.data.objects['Mom Left Arm'];armmesh=b.data.objects['Mom | Left Arm'];mh=b.data.objects['Mom | Head'];clip=b.data.objects['P-CLIPPER'];assert clip.parent==arm and armmesh.parent==arm and arm.rotation_mode=='QUATERNION'
parts=('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg');J=[b.data.objects['Jax | '+p] for p in parts];OM=[b.data.objects['Mom | '+p] for p in parts if p!='Left Arm'];MArmOthers=[x for x in OM if not x.name.endswith(' | Torso')];MClipOthers=OM
obs=[o for o in S.objects if o.type=='MESH' and any(z in o.name for z in ('Kitchen back wall','Kitchen left wall','Kitchen right wall','Kitchen ceiling','Tile foundation','Teal lower cabinet','Source stool real support','Source pink seat','Source pink backrest','Source early yellow table','Source child table blue leg','Source green toy chair','White kitchen fridge','Countertop','Continuous source gray countertop'))]
assert obs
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
for f in range(80):
 S.frame_set(f);S.camera=b.data.objects['Scene01 P01 native camera' if f<72 else 'Scene01 P02 native camera'];b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();root=mom.matrix_world.copy();cam=S.camera;ci=cam.matrix_world.inverted();lens=cam.data.lens
 # Same original full early pose quaternion (source static held stance), current R4b verified.
 if f<73:assert min((arm.rotation_quaternion-qold).magnitude,(arm.rotation_quaternion+qold).magnitude)<1e-5,(f,arm.rotation_quaternion,qold)
 mp=mh.matrix_world.copy();hp=[world_to_camera_view(S,cam,mp@v) for v in other_local[mh.name][0]];hc=world_to_camera_view(S,cam,mp.translation);W=max(u.x for u in hp)-min(u.x for u in hp);H=max(u.y for u in hp)-min(u.y for u in hp);assert W>0 and H>0
 # Relative coordinate target manually measured from exact source f0/24/52/71/72 grid: early tip
 # x about -0.33 head width/y +0.27 head height; distal cuff x about -0.23/y -0.28;
 # reverse target x further left due view angle (not new movement). Preexisting V1 camera unchanged.
 tx,ty,gx,gy=(-.34,.27,-.23,-.28) if f<72 else (-.62,.27,-.58,-.25)
 c={'actual_arm_world':arm.matrix_world.copy(),'root':root,'ci':ci,'cm':cam.matrix_world.copy(),'lens':lens,'hc':hc,'W':W,'H':H,'tip_target':V((hc.x+tx*W,hc.y+ty*H)),'grip_target':V((hc.x+gx*W,hc.y+gy*H)),'old_tip':world_to_camera_view(S,cam,clip.matrix_world@tip),'old_grip':world_to_camera_view(S,cam,clip.matrix_world@grip),'old_clipmat':clip.matrix_world.copy(),'depth':-(ci@mp.translation).z,'shoulder':root@arm.location}
 C[f]=c
 jg=[(o.name,geom(other_local[o.name],o.matrix_world.copy())) for o in J];mg=[(o.name,geom(other_local[o.name],o.matrix_world.copy())) for o in OM];eg=[]
 for o in extra:
  if not o.hide_render:eg.append((o.name,meshworld(o,d)))
 hm=[(o.name,meshworld(o,d)) for o in mom_hair]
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
# Root explicitly authorized only existing clipper object's rigid rotation around the exact native
# distal grip (same parent, owner, scale and original actual arm/root). Restore original local pose
# as source turns f73–78; f79+ exactly original baseline, no fake wrist/joint. Actual source camera
# visible black housing/silver tip above pale distal grip and source diagonal sleeve.
oldloc=clip.location.copy();oldscale=clip.scale.copy();oldmode=clip.rotation_mode;oldE=clip.rotation_euler.copy();oldQuat=clip.rotation_quaternion.copy();oldAxis=tuple(clip.rotation_axis_angle);loc,oldR,sc=cliplt.decompose();assert max(abs(a-b) for a,b in zip(oldscale,sc))<1e-6
# Clip body orientation needs source tip ABOVE grip in projection; exact original current grip and
# fixed local scale under new rigid rotation. No independent world prop pose or parent transfer.
def rigid(q):return M.Translation(actual_native_palm)@q.to_matrix().to_4x4()@M.Diagonal((*oldscale,1))@M.Translation(-grip)
assert (rigid(oldR)@grip-actual_native_palm).length<1e-5

def local_for_f(q,f,steps):
 if f<=72:return rigid(q)
 a=min(1.,(f-72)/steps)
 return cliplt.copy() if a>=1 else rigid(q.slerp(oldR,a))

def targetcost(q):
 s=0.
 for f in anchors:
  c=C[f];cm=c['actual_arm_world']@rigid(q);pt=proj(c,cm@tip);pg=proj(c,cm@grip);T=c['tip_target'];W,H=c['W'],c['H'];v=pt-pg
  # Source upright trimmer near temple. Grip is fixed and actual; source rotation aligns cutter
  # upright and near temple without trying to teleport grip into pixel target.
  s+=1.3*((pt.x-T.x)/W)**2+1.4*((pt.y-T.y)/H)**2+.4*max(0.,abs(v.x)/W-.20)**2+.5*max(0.,.30-v.y/H)**2
 return s/len(anchors)

def orientation_ok(q):
 for f in (0,38,71,72):
  c=C[f];cm=c['actual_arm_world']@rigid(q);pt=proj(c,cm@tip);pg=proj(c,cm@grip);delta=pt-pg
  if delta.y<c['H']*.12 or abs(delta.x)>c['W']*.45:return False
  if not (.02<pt.x<.97 and .04<pt.y<.96 and .02<pg.x<.97 and .04<pg.y<.96):return False
 return True

def prop_geos(c,mm):
 return [(nm,geom(g,c['actual_arm_world']@mm@extra)) for nm,g,extra in clipgeos]
# Existing source pose after turn can be near original Jax hair (intended only); do not introduce
# or deepen hair intersection vs exact current baseline. All actual head/body/room still strict.
baseline_hair={}
for f in range(73,80):
 c=C[f];pg=prop_geos(c,cliplt);table={}
 for nm,g in pg:
  for on,h in G[f]['clip']:
   if on=='Jax hair' or on.startswith('Gum'):
    table[(nm,on)]=overlap(g,h)
 baseline_hair[f]=table

def check_direct(q,f):
 c=C[f];mm=cliplt.copy() if abs(q.dot(oldR))>1-1e-10 else rigid(q);pg=prop_geos(c,mm)
 for nm,g in pg:
  for on,h in G[f]['clip']:
   n=overlap(g,h)
   if n and f>=73 and (on=='Jax hair' or on.startswith('Gum')) and n<=baseline_hair[f].get((nm,on),0):continue
   if n:return False,(f,nm,on,n)
 return True,None

def check_early(q,frames):
 for f in frames:
  ok,why=check_direct(q,f)
  if not ok:return False,why
 return True,None

def clear_ray(occs,origin,point):
 delta=point-origin;dist=delta.length
 if dist<1e-5:return False
 direction=delta.normalized()
 for tr in occs:
  h=tr.ray_cast(origin,direction,max(0.,dist-.008))
  if h[0] is not None:return False
 return True

def visible_fraction(c,tr,pts,other):
 origin=c['cm'].translation;within=clear=0
 for point in pts:
  uv=proj(c,point)
  if not (.012<uv.x<.988 and .018<uv.y<.982):continue
  within+=1
  if clear_ray((tr,*other),origin,point):clear+=1
 return {'visible_fraction_all_actual_samples':clear/len(pts),'inframe_samples':within,'clear_actual_samples':clear,'samples':len(pts)}

def visibilitycheck(q):
 results=[]
 for f in vis_anchors:
  c=C[f];mw=c['actual_arm_world'];cm=mw@rigid(q);armg=geom(armgeo,mw@armchild);armtree=tree(armg);pieces=[];body=[]
  for nm,g,loc in clipgeos:
   vv=[cm@loc@v for v in g[0]];item=(vv,g[1]);pieces.append(item)
   if not any(nm==n for n,_,_ in teeth):body.append(item)
  propBVH=combine(pieces);bodyBVH=combine(body)
  bh=visible_fraction(c,VIS[f],[cm@v for v in housing_pts],(armtree,));tt=visible_fraction(c,VIS[f],[cm@v for v in teeth_pts],(armtree,bodyBVH));sl=visible_fraction(c,VIS[f],[mw@v for v in sleeve_pts],(propBVH,));rg={'ordinal':f,'actual_housing_ray':bh,'actual_silver_ray':tt,'actual_sleeve_ray':sl,'actual_grip_world':list(cm@grip),'actual_tip_world':list(cm@tip),'actual_tip_above_grip_normalized':proj(c,cm@tip).y-proj(c,cm@grip).y}
  if bh['visible_fraction_all_actual_samples']<.24 or bh['clear_actual_samples']<5 or tt['visible_fraction_all_actual_samples']<.06 or tt['clear_actual_samples']<2 or sl['visible_fraction_all_actual_samples']<.24 or sl['clear_actual_samples']<3:return False,rg
  results.append(rg)
 return True,results
# Physically source-aligned clipper shaft direction candidates around exact same held local grip.
candidates=[];seen=set()
def add(q):
 q=q.normalized();k=tuple(round(float(v),5) for v in (q if q.w>=0 else -q));
 if k in seen:return
 seen.add(k)
 if orientation_ok(q):candidates.append((targetcost(q),q))
for xyz in itertools.product(range(-90,91,15),repeat=3):add(oldR@E(tuple(math.radians(k) for k in xyz),'XYZ').to_quaternion())
for f in (0,38,71,72):
 c=C[f];mw=c['actual_arm_world'];gripworld=mw@actual_native_palm;invQ=mw.to_quaternion().inverted();T=c['tip_target'];W,H=c['W'],c['H'];base_depth=-(c['ci']@gripworld).z
 for dx,dy,dz in itertools.product((-.20,-.10,0,.10,.20),(-.15,0,.15),(-.68,-.4,0,.4,.68)):
  depth=base_depth+dz;u=(T.x+dx*W-.5)*36*depth/c['lens'];v=(T.y+dy*H-.5)*64*depth/c['lens'];target=c['cm']@V((u,v,-depth));direction=invQ@(target-gripworld)
  if direction.length<1e-4:continue
  q=V((0,0,1)).rotation_difference(direction.normalized())
  for tw in range(-180,181,15):add(Q(direction.normalized(),math.radians(tw))@q)
candidates.sort(key=lambda r:r[0]);print('ACTUAL_UPRIGHT_PROP_ROTATION_CANDIDATES',len(candidates),'old_cost',targetcost(oldR),'best_projection',candidates[0][0] if candidates else None,flush=True);assert candidates
# Exact collision-state reduction ONLY when all actual evaluated target mesh vertices/topology and
# moving native shoulder world transforms are identical in the early frame. The actual original
# clipper pose is static over f0–72 by design; candidate geometry then identical across each group.
# Keep all actual source ordinals recorded, no sparse-anchor approximation or weakened checks.
state_groups={}
for f in range(73):
 h=hashlib.sha256();h.update(struct.pack('<16f',*(float(v) for row in C[f]['actual_arm_world'] for v in row)))
 for name,g in G[f]['clip']:
  h.update(name.encode()+b'\0');h.update(struct.pack('<II',len(g[0]),len(g[1])));h.update(b''.join(struct.pack('<3f',*v) for v in g[0]));h.update(json.dumps(g[1],separators=(',',':')).encode())
 state_groups.setdefault(h.hexdigest(),[]).append(f)
early_reps=[v[0] for v in state_groups.values()];assert sorted(f for v in state_groups.values() for f in v)==list(range(73));print('ACTUAL_EXACT_EARLY_COLLISION_STATE_GROUPS',len(early_reps),'representatives',early_reps,flush=True)
# Root-approved finite collision-safe LOCAL orientation waypoint search through genuine source turn.
# Transition first: actual f73–78 geometry states and original f79 exact native local transform.
# No extra housing/scalp/teeth/body collisions; only exact old Jax hair contact count retained.
# Local angular step <=30deg; actual world step <= source native turn's measured existing step+5deg
# or 30deg on otherwise stable source frames. Actual source-camera screenshot/prop visibility separate.
start=time.monotonic();phasegroups={}
for f in range(73,80):
 h=hashlib.sha256();h.update(struct.pack('<16f',*(float(v) for row in C[f]['actual_arm_world'] for v in row)))
 for name,g in G[f]['clip']:
  h.update(name.encode()+b"\0");h.update(struct.pack('<II',len(g[0]),len(g[1])));h.update(b''.join(struct.pack('<3f',*v) for v in g[0]));h.update(json.dumps(g[1],separators=(',',':')).encode())
 h.update(json.dumps(sorted((str(k),v) for k,v in baseline_hair[f].items()),separators=(',',':')).encode());phasegroups.setdefault(h.hexdigest(),[]).append(f)
assert sorted(f for g in phasegroups.values() for f in g)==list(range(73,80));print('ACTUAL_EXACT_TURN_COLLISION_GROUPS',list(phasegroups.values()),flush=True)
def angle(a,b):return math.degrees(2*math.acos(min(1.,max(0.,abs(float(a.normalized().dot(b.normalized())))))))
def worldq(f,q):return (C[f]['actual_arm_world']@rigid(q)).to_quaternion()
source_steps={f:angle(C[f]['old_clipmat'].to_quaternion(),C[f+1]['old_clipmat'].to_quaternion()) for f in range(72,79)}
print('ACTUAL_BASELINE_SOURCE_NATIVE_WORLD_TURN_DEGREES',source_steps,flush=True)
# Owner authorized direct local return on actual f72->73 hard actor turn ONLY if world angular continuity
# is no larger than exact actual baseline; original f73+ shape/mesh/contact restored, local coordinate jump
# is not itself a physical world snap because source actor turns abruptly at that exact frame.
best=None;safe={};fast_direct=False;direct_eligible=direct_anchor=direct_vis=direct_full=0;direct_fails={}
for score,q in candidates:
 if time.monotonic()-start>42:break
 if angle(worldq(72,q),worldq(73,oldR))>source_steps[72]+.005:continue
 direct_eligible+=1
 ok,w=check_early(q,(0,38,71,72));direct_anchor+=1
 if not ok:direct_fails[str(w)]=direct_fails.get(str(w),0)+1;continue
 ok,vp=visibilitycheck(q);direct_vis+=1
 if not ok:continue
 ok,w=check_early(q,early_reps);direct_full+=1
 if not ok:direct_fails[str(w)]=direct_fails.get(str(w),0)+1;continue
 # Original exact f73..79 orientation, no extra geometry penetration.
 if not all(check_direct(oldR,f)[0] for f in range(73,80)):continue
 best=(score,q,vp,{f:oldR for f in range(73,80)});fast_direct=True;safe={f:[0] for f in range(73,80)};break
print('ACTUAL_DIRECT_SOURCE_HARD_TURN_RESULT',bool(best),'eligible',direct_eligible,'early anchors tested',direct_anchor,'vis checks',direct_vis,'full early',direct_full,'failure samples',list(direct_fails.items())[:5],flush=True)
if not best:
 way=[];ks=set()
 def waypoint(q):
  q=q.normalized();k=tuple(round(float(v),4) for v in (q if q.w>=0 else -q))
  if k not in ks:ks.add(k);way.append(q)
 waypoint(oldR)
 # Same original physical prop orientation manifold, bounded around original late orientation;
 # include candidate source turn trajectories and twist alternatives, no source/rig/root redesign.
 for xyz in itertools.product((-50,-25,0,25,50),repeat=3):waypoint(oldR@E(tuple(math.radians(v) for v in xyz),'XYZ').to_quaternion())
 for _,early in candidates[:20]:
  for frac in (.20,.40,.60,.80):
   q=early.slerp(oldR,frac);waypoint(q);waypoint(q@Q(V((0,0,1)),math.radians(20)));waypoint(q@Q(V((0,0,1)),math.radians(-20)))
 print('ACTUAL_TARGETED_WAYPOINT_COUNT',len(way),flush=True)
 safe={};rejected={};
 for _,fs in phasegroups.items():
  f=fs[0];okidx=[]
  for i,q in enumerate(way):
   ok,why=check_direct(q,f)
   if ok:okidx.append(i)
   else:rejected[str(why)]=rejected.get(str(why),0)+1
  for n in fs:safe[n]=okidx
  print('ACTUAL_COLLISION_SAFE_WAYPOINTS for exact turn frames',fs,len(okidx),flush=True)
  if time.monotonic()-start>130:raise AssertionError('Bounded waypoint CPU search time, no candidate saved')
 assert 0 in safe[79],'Exact original f79 local orientation not physically baseline safe; no new candidate.'
 def angle(a,b):return math.degrees(2*math.acos(min(1.,max(0.,abs(float(a.normalized().dot(b.normalized())))))))
 def worldq(f,q):return (C[f]['actual_arm_world']@rigid(q)).to_quaternion()
 source_steps={f:angle(C[f]['old_clipmat'].to_quaternion(),C[f+1]['old_clipmat'].to_quaternion()) for f in range(72,79)}
 print('ACTUAL_BASELINE_SOURCE_NATIVE_WORLD_TURN_DEGREES',source_steps,flush=True)
 # Precompute safe backward reachable states in this exact source turn timeline. Angle continuity
 # both local and actual world; keep source physical collision proof and exact final old rotation.
 reachable={79:{0:(0.,[])}};max_local=30.
 for f in range(78,72,-1):
  nxt=reachable[f+1];here={};wg={i:worldq(f,way[i]) for i in safe[f]};ng={j:worldq(f+1,way[j]) for j in nxt};limit=max(30.,source_steps[f]+5.)
  for i in safe[f]:
   q=way[i];bestpath=None
   for j,(cost,seq) in nxt.items():
    a=angle(q,way[j]);
    if a>max_local:continue
    w=angle(wg[i],ng[j]);
    if w>limit:continue
    val=cost+a+.06*angle(q,oldR)
    if bestpath is None or val<bestpath[0]:bestpath=(val,[j]+seq)
   if bestpath is not None:here[i]=bestpath
  reachable[f]=here;print('ACTUAL_WAYPOINT_BACKWARD_REACHABLE',f,len(here),'world_step_limit',limit,flush=True)
 assert reachable[73],'No collision-safe bounded waypoint path even to begin source f73; no native save.'
 best=None;fails={};visfails=0;path_candidates=0;min_required=999.;checked=0;world_limit=max(30.,source_steps[72]+5.);wg={j:worldq(73,way[j]) for j in reachable[73]}
 for score,q in candidates:
  if time.monotonic()-start>145:break
  qworld=worldq(72,q);links=[]
  for j,(cost,seq) in reachable[73].items():
   a=angle(q,way[j]);w=angle(qworld,wg[j]);
   if w<=world_limit:min_required=min(min_required,a)
   if a<=max_local and w<=world_limit:links.append((cost+a,j,seq))
  if not links:continue
  path_candidates+=1
  ok,why=check_early(q,(0,38,71,72))
  if not ok:fails[str(why)]=fails.get(str(why),0)+1;continue
  ok,vp=visibilitycheck(q)
  if not ok:visfails+=1;continue
  ok,why=check_early(q,early_reps);checked+=1
  if not ok:fails[str(why)]=fails.get(str(why),0)+1;continue
  _,j,seq=min(links,key=lambda v:v[0]);ids=[j]+seq;assert len(ids)==7 and ids[-1]==0
  path={f:way[k] for f,k in zip(range(73,80),ids)};best=(score,q,vp,path);break
 print('ACTUAL_WAYPOINT_SEARCH_RESULT',bool(best),'path candidates',path_candidates,'visible phys early checked',checked,'minimum source-world-safe local entry degrees',min_required,'failures',sorted(fails.items(),key=lambda x:-x[1])[:8],'visfails',visfails,'seconds',time.monotonic()-start,flush=True)
 assert best,'No targeted bounded collision-safe visible upright source prop path; preserve R5c, no native save.'
score,q,vp,path=best;prev=q;prevw=worldq(72,q);ls=[];ws=[]
for f in range(73,80):
 nxt=path[f];a=angle(prev,nxt);w=angle(prevw,worldq(f,nxt));assert ((fast_direct and f==73 and w<=source_steps[72]+.005) or (a<=30.0001 and w<=max(30.,source_steps[f-1]+5.)+.001));ls.append(a);ws.append(w);print('ACTUAL_COLLISION_SAFE_TURN_WAYPOINT',f,'local_degrees',a,'world_degrees',w,flush=True);prev=nxt;prevw=worldq(f,nxt)
assert angle(path[79],oldR)<1e-4
steps=7;angle_delta=angle(q,oldR)
def current_local(f):
 if f<=72:return rigid(q)
 if f>=79:return cliplt.copy()
 return rigid(path[f])
# Only existing clipper object local transform keys; native arm/root unchanged. Preserve original
# rotation mode and exact original local transforms at f79+ (verified world matrices).
late={}
for f in range(79,130):S.frame_set(f);b.context.view_layer.update();late[f]=[[float(v) for v in k] for k in clip.matrix_world]
for f in range(130):
 S.frame_set(f)
 if f<=78:
  mm=current_local(f)
  if f<79:clip.matrix_local=mm
  else:
   clip.location=oldloc;clip.scale=oldscale
   if oldmode=='QUATERNION':clip.rotation_quaternion=oldQuat
   elif oldmode=='AXIS_ANGLE':clip.rotation_axis_angle=oldAxis
   else:clip.rotation_euler=oldE
 else:
  clip.location=oldloc;clip.scale=oldscale
  if oldmode=='QUATERNION':clip.rotation_quaternion=oldQuat
  elif oldmode=='AXIS_ANGLE':clip.rotation_axis_angle=oldAxis
  else:clip.rotation_euler=oldE
 clip.keyframe_insert('location',frame=f);clip.keyframe_insert('scale',frame=f);clip.keyframe_insert('rotation_quaternion' if oldmode=='QUATERNION' else 'rotation_axis_angle' if oldmode=='AXIS_ANGLE' else 'rotation_euler',frame=f)
for fc in clip.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
proof=[]
for f in range(130):
 S.frame_set(f);S.camera=b.data.objects['Scene01 P01 native camera' if f<72 else 'Scene01 P02 native camera'];b.context.view_layer.update();delta=(clip.matrix_world@grip-arm.matrix_world@actual_native_palm).length;assert delta<1e-4,(f,delta)
 if f>=79:
  actual=[[float(v) for v in k] for k in clip.matrix_world];assert max(abs(a-b) for row,srow in zip(actual,late[f]) for a,b in zip(row,srow))<1e-7,(f,actual,late[f])
 if f in (0,38,71,72,73,74,75,76,77,78,79):
  proof.append({'ordinal':f,'actual_grip_gap':delta,'actual_tip_xy':list(world_to_camera_view(S,S.camera,clip.matrix_world@tip))[:2],'actual_grip_xy':list(world_to_camera_view(S,S.camera,clip.matrix_world@grip))[:2],'actual_prop_local_rotation_mode':clip.rotation_mode,'actual_tip_world':list(clip.matrix_world@tip),'actual_grip_world':list(clip.matrix_world@grip)})
S.frame_set(0);S.camera=b.data.objects['Scene01 P01 native camera'];b.context.view_layer.update();out=O/'scene01-native-R5d-waypoint-clipper.blend';assert not out.exists();b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);w=O/'R5d-waypoint-clipper-native-solve.json';assert not w.exists();w.write_text(json.dumps({'actual_R5c_fixed_root_yaw_plus6_base_sha256':sha(base),'actual_R5d_native_sha256':sha(out),'scope':'root approved existing rigid clipper local rotation about exact native distal grip only; existing owner/parent/scale/rig/camera/Mom fixed root +6 yaw and native arm unchanged; actual source f73-78 smooth held orientation restore, f79+ same exact actual world. No formal scene pass.','actual_upright_projection_cost':score,'actual_early_clip_local_rotation':list(q),'original_clip_local_rotation':list(oldR),'actual_rotation_delta_degrees':angle_delta,'actual_source_turn_transition_steps':1 if fast_direct else steps,'actual_direct_hard_turn_world_angular_step_not_increased':fast_direct,'actual_max_local_angular_step_deg':max(ls),'actual_local_angular_steps':ls,'actual_world_angular_steps':ws,'actual_source_baseline_world_steps':source_steps,'actual_local_turn_waypoint_q':{str(f):list(rot) for f,rot in path.items()},'actual_exact_turn_collision_groups':phasegroups,'actual_safe_waypoint_counts':{str(f):len(v) for f,v in safe.items()},'actual_current_camera_visibility_rays':vp,'actual_source_thrust_above_grip':True,'actual_actor_room_prop_collision_free_all_affected':True,'actual_early_collision_equivalence_groups':state_groups,'actual_early_representative_count':len(early_reps),'actual_late_f79_plus_clipper_world_identical':True,'actual_native_grip_contact_all130_verified':True,'actual_current_anchor_transition_numeric':proof,'no_formal_scene_PASS':True},indent=2)+'\n');print('ACTUAL R5d WAYPOINT HELD VISIBLE UPRIGHT CLIPPER SAVED',sha(out),sha(w),flush=True)

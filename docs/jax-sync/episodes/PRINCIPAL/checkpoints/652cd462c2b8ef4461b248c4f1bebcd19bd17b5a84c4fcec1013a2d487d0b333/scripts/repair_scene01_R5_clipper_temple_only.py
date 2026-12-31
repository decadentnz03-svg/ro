"""R4b source-specific early Mom clipper stance only (root/QA5 authorized after full draft).
Original native Left Arm rotation, fixed clipper parent/local grip, no body/camera/set/face changes.
Source actual grid landmarks f0/24/52/71/72: clipper beside Mom temple, sleeve visually diagonal.
Actual evaluated triangle BVH across affected f0–72; untouched native channels f73–129. Save only.
"""
from pathlib import Path
import bpy as b,math,json,hashlib,itertools
from mathutils import Vector as V, Matrix as M, Euler as E, Quaternion as Q
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';S=b.context.scene;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();base=Path(b.data.filepath)
assert base.name=='scene01-native-R4b.blend' and sha(base)=='23106cb17b838d091e49f837f1cfcf48fd83d3622a5ab2300384923ae40fff42'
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
# Actual source arm/clipper target: source grid, normalized to current rendered Mom head geometry,
# not an absolute pixel fit that changes fixed source camera or body size. P02 different projection.
# Source f0–71 clipper top near temple left/above, grip by cheek slightly below head center;
# f72 reverse clipper projects further screen-left, same real pose. Source diagonal sleeve means
# projected shoulder→distal grip points up and right, not lying horizontally above Jax's crown.
# exact one scene root, no current source 3D inference; actual evaluated current world for contacts.
anchors=[0,24,38,48,52,71,72];C={};G={};other_local={o.name:local(o,dg) for o in J+OM};obstatic=[(o.name,meshworld(o,dg)) for o in obs]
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
 G[f]={'arm':jg+[(n,q) for n,q in mg if n in {x.name for x in MArmOthers}]+obstatic,'clip':jg+mg+obstatic+eg}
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
 seen.add(k);cand.append((targetcost(q),q))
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
cand.sort(key=lambda x:x[0]);print('ACTUAL_NATIVE_CANDIDATES_PROJECTION',len(cand),cand[0][0],flush=True)
viable=[];failures={}
for price,q in cand[:1300]:
 ok,why=candidatecheck(q,(0,52,72))
 if ok:
  viable.append((price,q));
  if len(viable)>=18:break
 else:failures[str(why)]=failures.get(str(why),0)+1
print('ACTUAL_ANCHOR_BVH viable',len(viable),'best failures',sorted(failures.items(),key=lambda x:-x[1])[:8],flush=True)
assert viable,'No safe source relative target; preserve current R4b; no invented controls or hidden collision.'
# Refine around top physical candidate, source target score first, actual full73 collision required.
refine=[]
for score,q in viable[:6]:
 for xyz in itertools.product((-6,-3,0,3,6),repeat=3):
  v=q@E(tuple(math.radians(k) for k in xyz),'XYZ').to_quaternion();refine.append((targetcost(v),v))
refine+=viable;refine.sort(key=lambda x:x[0]);best=None;checked=0
for score,q in refine:
 if score>=oldscore*.72:break
 ok,why=candidatecheck(q,(0,24,38,48,52,71,72));checked+=1
 if not ok:continue
 ok,why=candidatecheck(q,range(73))
 if ok:best=(score,q);break
assert best,('No safe material source projection improvement of at least 28%; original R4b untouched',oldscore,viable[0][0],checked)
score,q=best;print('ACTUAL_ALL73_BVH_CLEAR source cost',oldscore,'->',score,'q',list(q),flush=True)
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
S.frame_set(0);S.camera=b.data.objects['Scene01 P01 native camera'];b.context.view_layer.update();out=O/'scene01-native-R5-clipper-temple.blend';assert not out.exists();b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);p=O/'R5-clipper-temple-native-solve.json';assert not p.exists();p.write_text(json.dumps({'same_original_R4b_base_sha256':sha(base),'actual_new_R5_native_sha256':sha(out),'source_scope':'f0–72 exact existing native Mom Left Arm rotation only; source f73 turn and rest unchanged, root/QA5 approved actual material fix after complete R4b draft; no formal final approval','source_relative_objective':'actual source grid f0 24 52 71 72 target near Mom temple, diagonal upper hand/grip; current scene camera unchanged; no source 3D guessed','prior_projection_cost':oldscore,'actual_new_projection_cost':score,'old_native_quaternion':list(qold),'new_native_quaternion':list(q),'candidate_projection_count':len(cand),'actual_early_BVH_zero_unintended':True,'actual_late_arm_curve_keys_identical':True,'actual_late_arm_evaluated_quaternion_identical_all57':True,'native_fixed_clipper_parent_and_local_grip':True,'actual_anchor_projections':proof,'no_formal_scene_PASS':True},indent=2)+'\n');print('ACTUAL NATIVE R5 CLIPPER SAVED',sha(out),sha(p),flush=True)

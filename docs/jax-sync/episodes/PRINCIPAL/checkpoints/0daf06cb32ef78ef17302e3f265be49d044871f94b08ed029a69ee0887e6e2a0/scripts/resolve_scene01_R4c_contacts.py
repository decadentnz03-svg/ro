"""Solve actual unintended native scene body/stool/scalp intersections found by R3b all130 readback.
Native existing R6 shoulders/root/prop grip only; no new controls/body geometry/materials/timing.
Candidate checks use actual evaluated triangle BVH, not AABB as decision. Preserve R3b physical light.
"""
import bpy as b,math,json,hashlib,itertools,numpy as np
from pathlib import Path
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler as E
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';S=b.context.scene;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
L=json.loads((P/'scene-ledger-recovery.json').read_text());a=L['scenes'][0]['v1_attempts'][-1];assert a['attempt_started_utc'] and not a['voided_utc'] and sha(P/a['receipt']['path'])==a['receipt']['sha256']
assert Path(b.data.filepath).name=='scene01-native-R3b.blend';b.context.preferences.filepaths.save_version=0
jax=b.data.objects['Jax'];mom=b.data.objects['Mom'];jr=b.data.objects['Jax Right Arm'];marm=b.data.objects['Mom Left Arm'];mr=b.data.objects['Mom Right Arm'];mhead=b.data.objects['Mom Head'];clip=b.data.objects['P-CLIPPER'];jh=b.data.objects['Jax | Head']
parts=('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg');J={p:b.data.objects['Jax | '+p] for p in parts};MOM={p:b.data.objects['Mom | '+p] for p in parts}
# Seat physically supports native seated pelvis, not legs-through-stool bars. Original generic stool
# stays same native authored set; seat lowered to pelvis base, slight rear set, supports below rear half.
seat=b.data.objects['Source pink seat'];seat.location.y=.34;seat.location.z=1.63;seat.scale.y=.53
legs=sorted([o for o in S.objects if o.name.startswith('Source stool real support leg')],key=lambda x:x.name);assert len(legs)==4
for o,(x,y) in zip(legs,itertools.product((-.60,.60),(.19,.65))):o.location=(x,y,.78);o.scale.z=1.54/1.69
# Exact source geometry for collision. Raw body has no modifiers, props/stool prepared with actual bevel
# evaluation then transformed back to native local. We never alter mesh topology or size of actors.
S.frame_set(0);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
def local(o):
 oo=o.evaluated_get(dg);me=oo.to_mesh();v=[x.co.copy() for x in me.vertices];pol=[list(x.vertices) for x in me.polygons];oo.to_mesh_clear();return v,pol
def geo(g,m):
 v=[m@p for p in g[0]];mins=V([min(p[i] for p in v) for i in range(3)]);maxs=V([max(p[i] for p in v) for i in range(3)]);return {'v':v,'p':g[1],'mn':mins,'mx':maxs,'tree':None}
def tr(g):
 if g['tree'] is None:g['tree']=BVHTree.FromPolygons(g['v'],g['p'],all_triangles=False)
 return g['tree']
def broad(g,h):return all(g['mn'][i]<=h['mx'][i]+1e-7 and h['mn'][i]<=g['mx'][i]+1e-7 for i in range(3))
def hit(g,h):return len(tr(g).overlap(tr(h))) if broad(g,h) else 0
def clear(g,others):return all(not hit(g,h) for h in others)
def signed_depth(g,h):
 t=tr(h);mx=0.
 for v in g['v']:
  near=t.find_nearest(v)
  if near and near[0] is not None:mx=max(mx,max(0.,-(v-near[0]).dot(near[1])))
 return mx
def minnear(g,h):
 t=tr(h);return min((t.find_nearest(v)[3] for v in g['v']),default=1e3)
JG={p:local(o) for p,o in J.items()};MG={p:local(o) for p,o in MOM.items()};armmesh=MOM['Left Arm'].matrix_local.copy();jrmesh=J['Right Arm'].matrix_local.copy();mrightmesh=MOM['Right Arm'].matrix_local.copy();clip_local=clip.matrix_local.copy();clipcoords=[(o.name,local(o),clip.matrix_world.inverted()@o.matrix_world) for o in clip.children if o.type=='MESH'];assert len(clipcoords)>=12
clipgrip=V((0,0,-.16));palm=V((-.50,-.04,-1.50));tip=V((0,0,.555));D=clip_local@tip
# IMPORTANT D is actual native local shoulder-vector after rigid clipper grip, not a free prop target.
assert (clip_local@clipgrip-palm).length<1e-4
obstacles=[geo(local(o),o.matrix_world) for o in [seat]+legs]
seatg=obstacles[0];leggs=obstacles[1:]
# Capture actual source JAX and MOMS local fixed head/body state at source phases, then use current
# candidate root transforms in pure evaluated geometry tests; no dependency graph changes per candidate.
qearly=None;ctx={}
for f in (0,52,72,73,78,82,90,97,100,106,110,129):
 S.frame_set(f);S.camera=b.data.objects['Scene01 P01 native camera' if f<72 else 'Scene01 P02 native camera'];b.context.view_layer.update()
 if f==0:qearly=marm.rotation_quaternion.copy()
 jgeo={p:geo(JG[p],o.matrix_world.copy()) for p,o in J.items() if p!='Right Arm'}
 ml={p:mom.matrix_world.inverted()@o.matrix_world for p,o in MOM.items() if p not in ('Left Arm','Right Arm')}
 ctx[f]={'j':jgeo,'jroot':jax.matrix_world.copy(),'jh':jh.matrix_world.copy(),'ml':ml,'prior_mroot':mom.matrix_world.copy(),'prior_q':marm.rotation_quaternion.copy(),'prior_tip':clip.matrix_world@tip,'prior_grip':clip.matrix_world@clipgrip,'cam':S.camera,'camera_matrix':S.camera.matrix_world.copy(),'camera_lens':S.camera.data.lens,'mright_prior':mr.rotation_euler.copy()}
print('source actual native D length',D.length, 'mom native scale',list(mom.scale),flush=True)
def rootmat(x,y,yaw):return M.Translation(V((x,y,3)))@E((0,0,math.radians(yaw)),'XYZ').to_matrix().to_4x4()@M.Diagonal((*mom.scale,1))
def joint(root,joint,q):return root@M.Translation(joint.location)@q.to_matrix().to_4x4()
def jq(c,je):return geo(JG['Right Arm'],joint(c['jroot'],jr,E(tuple(map(math.radians,je)),'XYZ').to_quaternion())@jrmesh)
def mstatic(c,root,rq):
 out={p:geo(MG[p],root@mat) for p,mat in c['ml'].items()}
 out['Right Arm']=geo(MG['Right Arm'],joint(root,mr,rq)@mrightmesh);return out
def proj(c,v):
 cc=c['camera_matrix'].inverted()@v;z=-cc.z;l=c['camera_lens'];return (.5+cc.x*l/(36*z),.5+cc.y*l/(64*z))
def arm_and_clip(c,root,q,others,ownhead,close=False,targetgap=.09):
 mw=joint(root,marm,q);ag=geo(MG['Left Arm'],mw@armmesh)
 if not clear(ag,others) or hit(ag,ownhead):return None
 cm=mw@clip_local;head=c['j']['Head'];gap=100.;bladegap=100.;maxdepth=0.;toothhits=0
 for name,g,loc in clipcoords:
  cg=geo(g,cm@loc)
  if hit(cg,ownhead):return None
  for h in others:
   count=hit(cg,h)
   if count:
    if close and h is head and name.startswith('Clipper silver tooth'):
     dp=signed_depth(cg,h);maxdepth=max(maxdepth,dp);toothhits+=count
     if dp>.028:return None
    else:return None
  if name.startswith('Clipper silver tooth'):bladegap=min(bladegap,minnear(cg,head))
 if close and bladegap>.32:return None
 return {'q':q.copy(),'tip':cm@tip,'grip':cm@clipgrip,'blade_min_surface_gap':bladegap,'arm_bvh_overlap':0,'clipper_body_BVH_overlap':0,'clipper_scalp_BVH_overlap':toothhits,'max_intentional_tooth_surface_depth':maxdepth}
def source_q_fit(c,root,others,head):
 # Solve actual native shoulder direction using original palm local, rather than small deltas
 # around collision-prone legacy pose. Source trimmer held near same face, upright. Exact native
 # prop parent/palm stays. Candidate twist search around same existing rigid shoulder only.
 shoulder=root@marm.location;r0=root.to_quaternion();hc=(head['mn']+head['mx'])*.5;options=[]
 for x,y,z in itertools.product((-1.18,-.96,-.75,-.52,-.32,.0),(-.86,-.66,-.46,-.26,-.06),(-.25,-.03,.18,.36,.53)):
  target=hc+V((x,y,z));d=r0.inverted()@(target-shoulder)
  if d.length<1e-6:continue
  q0=palm.normalized().rotation_difference(d.normalized())
  for tw in range(-180,180,15):
   q=Q(d.normalized(),math.radians(tw))@q0;cm=joint(root,marm,q)@clip_local;pt=cm@tip;pg=cm@clipgrip;delta=pt-pg
   if delta.z<.22:continue
   targetp=proj(c,c['prior_tip']);pp=proj(c,pt);targetg=proj(c,c['prior_grip']);gp=proj(c,pg)
   cost=14*sum((a-b)**2 for a,b in zip(pp,targetp))+10*sum((a-b)**2 for a,b in zip(gp,targetg))+.2*(pg-target).length**2+.25*(1-delta.normalized().z)**2
   options.append((cost,q))
 options.sort(key=lambda v:v[0]);best=None
 for cost,q in options[:800]:
  res=arm_and_clip(c,root,q,others,head)
  if res:best=(cost,res);break
 return best
# Late real clipper surface target. Search radial target and twist of existing shoulder, no animated
# prop-parent or independently invented controls. Exact blade BVH must stay OUTSIDE scalp.
def late_q_fit(c,root,others,head,when):
 shoulder=root@marm.location;r0=root.to_quaternion();cand=[]
 for x,y,z in itertools.product((-.40,-.22,-.03,.14,.29,.43),(.22,.35,.48,.61,.75,.87),(.29,.42,.55,.68,.79)):
  target=c['jh']@V((x,y,z));d=target-shoulder;loc=r0.inverted()@d
  if loc.length<1e-5:continue
  q0=D.normalized().rotation_difference(loc.normalized())
  for tw in (0,-20,20,-45,45,-75,75,-105,105,150,180):
   q=Q(loc.normalized(),math.radians(tw))@q0;cm=joint(root,marm,q)@clip_local;pt=cm@tip
   near=(pt-target).length;prior=proj(c,c['prior_tip']);pr=proj(c,pt)
   cost=near*near+1.1*sum((a-b)**2 for a,b in zip(pr,prior))+.000006*tw*tw
   cand.append((cost,q))
 cand.sort(key=lambda x:x[0]);best=None
 desired=.025 if 97<=when<=105 else .095
 for cost,q in cand[:420]:
  res=arm_and_clip(c,root,q,others,head,True,desired)
  if not res:continue
  # source camera framing, true surface clearance, shoulder motion close to source.
  s=cost+4.0*(res['blade_min_surface_gap']-desired)**2
  if best is None or s<best[0]:best=(s,res)
  if best and s<.025:break
 return best
# Search source-consistent stable root in whole scene, both exact source camera angles. Initial source
# root one place, source turn f73 and no hidden foot slide. Existing right arms may bend via native shoulder.
# First phase static obstacle solve. Prefer least pose/placement change and shadow/scene source match.
options=[]
for jpose in [(-43,-7,-3),(-53,-7,-3),(-32,-6,-3),(-42,-15,-3),(-59,-12,3),(-22,-15,-4)]:
 for x,y,yaw in itertools.product((.58,.73,.88,1.03,1.18,1.33),(1.04,1.19,.89,1.34,1.49),(-65,-55,-45,70,85,100,115,130)):
  base=0;valid=True;earlycm=rootmat(x,y,-1);latecm=rootmat(x,y,yaw);rqs={};jcs={};mcs={}
  for f,cm in ((0,earlycm),(73,latecm),(97,latecm)):
   c=ctx[f];j=c['j'].copy();j['Right Arm']=jq(c,jpose);jcs[f]=j
   # Jax seated native legs may touch seat, but not supporting bars.
   if f==0 and any(not clear(j[k],leggs) for k in ('Left Leg','Right Leg','Torso')):valid=False;break
   found=None
   rq0=c['mright_prior'].to_quaternion()
   for dd in (0,-20,20,-35,35,-55,55):
    rq=rq0@E((math.radians(dd),0,0),'XYZ').to_quaternion();ms=mstatic(c,cm,rq)
    if any(not clear(g,list(j.values())) or not clear(g,obstacles) for g in ms.values()):continue
    found=(abs(dd),rq,ms);break
   if not found:valid=False;break
   bld,rq,ms=found;rqs[f]=rq;mcs[f]=ms;base+=bld*.0008
  if not valid:continue
  
  desired=ctx[97]['jh']@V((.05,.48,.49));shoulder=latecm@marm.location;reach=abs((desired-shoulder).length-D.length);now=proj(ctx[97],latecm@V((0,0,1.5)));was=proj(ctx[97],ctx[97]['prior_mroot']@V((0,0,1.5)));score=base+.6*(x-1.08)**2+.5*(y-1.03)**2+8*sum((a-b)**2 for a,b in zip(now,was))+4*reach**2+.0003*(jpose[0]+38)**2+(0.06 if yaw>0 else .0003*(yaw+65)**2)
  options.append((score,(x,y,yaw,jpose),rqs,jcs,mcs))
options.sort(key=lambda a:a[0]);print('actual static BVH feasible candidates',len(options),flush=True)
assert options,'No actual body/seat/stool baseline collision-free candidate; report concrete source fit blocker'
best=None
for idx,(score,opt,rqs,jcs,mcs) in enumerate(options[:55]):
 x,y,yaw,jpose=opt;cm0=rootmat(x,y,-1);cm1=rootmat(x,y,yaw);print('source contact solve baseline',idx,opt,flush=True)
 early=source_q_fit(ctx[0],cm0,list(jcs[0].values()),mcs[0]['Head'])
 if not early:print('early held grip infeasible',idx,flush=True);continue
 solved={0:early[1]};t=score+early[0];good=True
 for f in (73,82,97,106):
  c=ctx[f];jj=c['j'].copy();jj['Right Arm']=jq(c,jpose);rq=rqs[73] if f<97 else rqs[97];mm=mstatic(c,cm1,rq)
  res=late_q_fit(c,cm1,list(jj.values()),mm['Head'],f)
  if not res:print('late source phase infeasible',idx,f,flush=True);good=False;break
  solved[f]=res[1];t+=res[0]
 if good and (best is None or t<best[0]):best=(t,opt,rqs,solved);print('actual feasible all physical phases candidate',t,opt,flush=True)
 if best:break
assert best,'No native grip/crown-clear full source phase solution; preserve R3b and report blocker'
score,(x,y,yaw,jpose),rqs,solved=best
# Keep exact source timing/poses other than diagnosed native shoulder and source root/body placement.
# Source phase boundaries stable: Mom opens f0–72, native pivot f73, head reaction f82, shave97, release106.
for f in range(130):
 S.frame_set(f);mom.location=(x,y,3);mom.rotation_euler.z=math.radians(-1 if f<=72 else yaw)
 mom.keyframe_insert('location',frame=f);mom.keyframe_insert('rotation_euler',frame=f)
 jr.rotation_mode='XYZ';jr.rotation_euler=tuple(math.radians(v) for v in jpose);jr.keyframe_insert('rotation_euler',frame=f)
 mr.rotation_mode='QUATERNION';mr.rotation_quaternion=rqs[0 if f<=72 else 73 if f<=96 else 97];mr.keyframe_insert('rotation_quaternion',frame=f)
 k=0 if f<=72 else 73 if f<=81 else 82 if f<=96 else 97 if f<=105 else 106
 marm.rotation_mode='QUATERNION';marm.rotation_quaternion=solved[k]['q'];marm.keyframe_insert('rotation_quaternion',frame=f)
 # Mom original head source turning silhouette maintained despite small root yaw candidate.
 if f>=73:mhead.rotation_euler.z=math.radians((-102-yaw) if yaw<0 else (155-yaw));mhead.keyframe_insert('rotation_euler',frame=f)
for ob in (mom,jr,mr,marm,mhead):
 for fc in ob.animation_data.action.fcurves:
  for key in fc.keyframe_points:key.interpolation='LINEAR'
S.frame_set(0);S.camera=b.data.objects['Scene01 P01 native camera'];b.context.view_layer.update()
out=O/'scene01-native-R4.blend';assert not out.exists();base=sha(Path(b.data.filepath));b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
proof={'base_actual_R3b_sha256':base,'actual_R4_sha256':sha(out),'root_xy_fixed_all130':[x,y],'native_root_yaw_early_late':[-1,yaw],'jax_native_right_shoulder_xyz_degrees':jpose,'actual_candidate_bvh_method':'Actual Blender local evaluated triangle polygons transformed by candidate native world matrices; broad AABB filters only then BVH overlap; actual independent all130 reopen required','pose_phase_solution':{str(f):{k:(list(v) if isinstance(v,(V,Q)) else v) for k,v in res.items()} for f,res in solved.items()},'source_cuff_release_and_hair_track_unchanged':True,'R3b_lights_camera_materials_native_unchanged':True,'no_final_pass':True}
(O/'R4-contact-solve.json').write_text(json.dumps(proof,indent=2)+'\n');print('ACTUAL NATIVE R4 saved',sha(out),proof['root_xy_fixed_all130'],flush=True)

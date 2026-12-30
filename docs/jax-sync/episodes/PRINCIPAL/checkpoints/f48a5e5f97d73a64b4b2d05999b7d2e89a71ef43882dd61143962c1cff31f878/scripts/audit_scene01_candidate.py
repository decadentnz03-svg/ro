"""Read-only evaluated native actual rig/contact/camera/source-state proof, no re-render.
Run in candidate native checkpoint after actual scene START, under shared flock.
No automatic visual approval; physical overlap candidates require direct source/render review."""
from pathlib import Path
import bpy as b,json,hashlib,sys,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1];L=json.loads((P/'scene-ledger-recovery.json').read_text());s=L['scenes'][0];a=s['v1_attempts'][-1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert a['attempt_started_utc'] and sha(P/a['receipt']['path'])==a['receipt']['sha256']
S=b.context.scene;assert S.eevee.use_shadows
jax=b.data.objects['Jax'];mom=b.data.objects['Mom'];jh=b.data.objects['Jax | Head'];mh=b.data.objects['Mom | Head'];arm=b.data.objects['Jax Left Arm'];marm=b.data.objects['Mom Left Arm']
clip=b.data.objects['P-CLIPPER'];tail=b.data.objects['P-GUM separate tapered strand'];gum=b.data.objects['P-GUM'];hair=b.data.objects['Jax original hair and blob tracked attachment']
attach=hair.constraints['Native Face attachment until actual source hair lift']
bodyparts={id:[b.data.objects[prefix+' | '+part] for part in ('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg')] for id,prefix in [('JAX','Jax'),('MOM','Mom')]}
teeth=[o for o in clip.children if o.name.startswith('Clipper silver tooth')]
assert len(teeth)==8
cuff=V((-.84,-.5,-1.1));palm=V((-.50,-.04,-1.50));clipgrip=V((0,0,-.16));cliptip=V((0,0,.555))
def vec(v):return [float(x) for x in v]
def evalgeom(o,deps):
 oo=o.evaluated_get(deps);me=oo.to_mesh();v=[oo.matrix_world@p.co for p in me.vertices];polys=[list(p.vertices) for p in me.polygons];oo.to_mesh_clear()
 if not v or not polys:return None
 mn=V([min(x[k] for x in v) for k in range(3)]);mx=V([max(x[k] for x in v) for k in range(3)]);return v,polys,mn,mx
def overlap(a,b,tol=0):
 if not a or not b:return False
 return all(a[2][j]<=b[3][j]+tol and b[2][j]<=a[3][j]+tol for j in range(3))
def tree(a):return BVHTree.FromPolygons(a[0],a[1],all_triangles=False)
def actual_overlap(a,b):return len(tree(a).overlap(tree(b))) if overlap(a,b) else 0
# Only approved physical source obstacles: no scene-wide irrelevant checks. Actor contact with stool/ground expected,
# other actual candidates reported rather than assumed all overlaps are failures.
obs=[o for o in S.objects if o.type=='MESH' and any(z in o.name for z in ('Kitchen back wall','Kitchen left wall','Kitchen right wall','Kitchen ceiling','Tile foundation','Teal lower cabinet','Source stool real support','Source pink seat','Source pink backrest','Source early yellow table','Source child table blue leg','Source green toy chair','White kitchen fridge','Countertop','Continuous source gray countertop'))]
S.frame_set(0);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();og={o.name:evalgeom(o,d) for o in obs};rows=[]
for f in range(130):
 S.frame_set(f);S.camera=b.data.objects['Scene01 P01 native camera' if f<72 else 'Scene01 P02 native camera'];b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
 mats={id:{o.name:evalgeom(o,dg) for o in ops} for id,ops in bodyparts.items()}
 cp=clip.matrix_world@cliptip;grip=clip.matrix_world@clipgrip;desired=marm.matrix_world@palm
 jtree=tree(mats['JAX'][jh.name]);hit=jtree.find_nearest(cp)
 wp=arm.matrix_world@cuff
 curvepoint=tail.matrix_world@V(tail.data.splines[0].points[-1].co[:3]) if f<79 else None
 source_head=jh.active_material.node_tree.nodes['Native Misc stepped index'].outputs[0].default_value
 idnow=int(jh['Misc ID'])
 expect=116 if f<38 else 77 if f<82 else 102
 row={'ordinal':f,'source_pts':f*256,'source_elapsed':str(f/60),'camera_id':S.camera.name,'camera_world':vec(S.camera.matrix_world.translation),'JAX_root':vec(jax.matrix_world.translation),'MOM_root':vec(mom.matrix_world.translation),'JAX_head_screen':vec(world_to_camera_view(S,S.camera,jh.matrix_world.translation)),'MOM_head_screen':vec(world_to_camera_view(S,S.camera,mh.matrix_world.translation)),'JAX_cuff_world':vec(wp),'actual_tail_endpoint_world':vec(curvepoint) if curvepoint is not None else None,'tail_endpoint_gap':(curvepoint-wp).length if curvepoint is not None else None,'tail_visible':not tail.hide_render,'hair_attachment_influence':float(attach.influence),'hair_parent_world':vec(hair.matrix_world.translation),'gum_blob_parent_world':vec(gum.matrix_world.translation),'MOM_clipper_grip':vec(grip),'MOM_native_distal_grip':vec(desired),'clipper_grip_gap':(grip-desired).length,'clipper_teeth_tip_world':vec(cp),'teeth_to_head_nearest_gap':hit[3] if hit else None,'teeth_head_BVH_overlap':sum(actual_overlap(evalgeom(o,dg),mats['JAX'][jh.name]) for o in teeth),'misc_current':idnow,'misc_expected':expect,'misc_selector':float(source_head),'misc_MOM':int(mh['Misc ID']),'rig_body_geometry_counts':{k:[(name,len(g[0]),len(g[1])) for name,g in vv.items()] for k,vv in mats.items()},'foot_sole_min_z':{k:{side:mats[k][prefix+' | '+side+' Leg'][2].z for side in ('Left','Right')} for k,prefix in [('JAX','Jax'),('MOM','Mom')]}}
 hits=[]
 for id,ma in mats.items():
  for n,ga in ma.items():
   for ob,bb in og.items():
    if not overlap(ga,bb):continue
    z=actual_overlap(ga,bb)
    if z:hits.append({'actor':id,'body':n,'obstacle':ob,'triangle_pairs':z,'source_support_candidate':'seat' if 'pink seat' in ob and id=='JAX' else 'ground' if 'foundation' in ob and 'Leg' in n else None})
 for na,ga in mats['JAX'].items():
  for nb,gb in mats['MOM'].items():
   if overlap(ga,gb):
    h=actual_overlap(ga,gb)
    if h:hits.append({'actor':'JAX-MOM','body':na,'obstacle':nb,'triangle_pairs':h,'source_support_candidate':None})
 row['overlap_candidates']=hits;row['native_contact_check_not_artistic_pass']=True
 rows.append(row)
O=P/'production/SCENE01';tag=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'candidate'
p=O/(tag+'-native-readback.json');assert not p.exists()
p.write_text(json.dumps({'native_checkpoint_sha256':sha(Path(b.data.filepath)),'source_sha256':L['source']['video']['sha256'],'actual_scene_start_receipt_sha256':a['receipt']['sha256'],'source_frames':130,'global_shadows':S.eevee.use_shadows,'actual_current_all_frames':rows,'not_approval':True},indent=2))
print('ACTUAL_NATIVE_READBACK',len(rows),sha(p),'max grip gap',max(r['clipper_grip_gap'] for r in rows),'max cuff gap',max(r['tail_endpoint_gap'] for r in rows if r['tail_endpoint_gap'] is not None),'misc wrong',sum(r['misc_current']!=r['misc_expected'] for r in rows),'total candidate overlaps',sum(len(r['overlap_candidates']) for r in rows),flush=True)

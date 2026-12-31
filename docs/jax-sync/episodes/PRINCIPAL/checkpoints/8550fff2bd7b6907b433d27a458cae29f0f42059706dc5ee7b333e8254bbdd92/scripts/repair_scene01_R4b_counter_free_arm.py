"""Narrow source material correction after actual R4 full native readback: generic kitchen rear
counter/cabinet depth, source JAX free right arm rests lower. Source illuminated set and held cuff/clipper
root/head/hair action unchanged. Exact actual triangle collision tests for all 130 candidate shoulder poses.
"""
import bpy as b,math,hashlib,json,itertools
from pathlib import Path
from mathutils import Vector as V, Matrix as M, Euler as E
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1];O=P/'production/SCENE01';S=b.context.scene;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
l=json.loads((P/'scene-ledger-recovery.json').read_text());a=l['scenes'][0]['v1_attempts'][-1];assert a['attempt_started_utc'] and not a['voided_utc'] and sha(P/a['receipt']['path'])==a['receipt']['sha256'];assert Path(b.data.filepath).name=='scene01-native-R4.blend'
b.context.preferences.filepaths.save_version=0
# Exact actual R4 collision: Mom left arm in old cabinet front/gray counter depth at f73–129.
# Counter depth from 1.29 -> .70, keeping same back wall, width, height and authored surfaces.
for o in S.objects:
 if o.name.startswith('Teal lower cabinet carcass'):o.location.y=3.32;o.scale.y=.54/1.10
 elif o.name.startswith('Teal lower cabinet inset panel'):o.location.y=3.044
 elif o.name.startswith('Teal lower cabinet front panel'):o.location.y=2.994
 elif o.name.startswith('Warm drawer fascia'):o.location.y=2.993
 elif o.name.startswith('Source cabinet handle'):o.location.y=2.930
 elif o.name.startswith('Continuous source gray countertop'):o.location.y=3.265;o.scale.y=.70/1.29
 # Physical tray, source licensed small fruit and actual cooktop/plate props remain resting on counter.
 elif o.name.startswith(('Source white fruit tray','P-FRUIT actual')):o.location.y+=.66
 elif o.name.startswith('Source flat black cooker'):o.location.y=3.265;o.scale.y*=.90
 elif o.name.startswith('Stove plain circular element'):o.location.y=3.265
 elif o.name.startswith('Stacked white source dish'):o.location.y=3.265;o.scale.x*=.80;o.scale.y*=.80
S.frame_set(0);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();jr=b.data.objects['Jax Right Arm'];jrbody=b.data.objects['Jax | Right Arm'];jax=b.data.objects['Jax'];assert jrbody.parent==jr
parts=('Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg');momparts=[b.data.objects['Mom | '+p] for p in parts]
obs=[o for o in S.objects if o.type=='MESH' and any(s in o.name for s in ('Kitchen back wall','Kitchen left wall','Kitchen right wall','Kitchen ceiling','Tile foundation','Teal lower cabinet','Source stool real support','Source pink seat','Source pink backrest','Source early yellow table','Source child table blue leg','Source green toy chair','White kitchen fridge','Continuous source gray countertop'))]
def geom(o,d):
 q=o.evaluated_get(d);me=q.to_mesh();v=[q.matrix_world@p.co for p in me.vertices];pol=[list(p.vertices) for p in me.polygons];q.to_mesh_clear();return gfrom(v,pol)
def gfrom(v,p):return (v,p,V([min(x[i] for x in v) for i in range(3)]),V([max(x[i] for x in v) for i in range(3)]),BVHTree.FromPolygons(v,p,all_triangles=False))
def hit(a,b):return len(a[4].overlap(b[4])) if all(a[2][k]<=b[3][k] and b[2][k]<=a[3][k] for k in range(3)) else 0
localverts=[p.co.copy() for p in jrbody.data.vertices];polys=[list(p.vertices) for p in jrbody.data.polygons];childmatrix=jrbody.matrix_local.copy();ob=[(o.name,geom(o,dg)) for o in obs]
ctx=[]
for i in range(130):
 S.frame_set(i);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();st=[(p.name,geom(p,dg)) for p in momparts]
 # Check exact current Mom held native arm against new authored lower depth in actual all130, preserve native action.
 m=b.data.objects['Mom | Left Arm'];g=geom(m,dg);collision=[(name,hit(g,z)) for name,z in ob if hit(g,z)];assert not collision,(i,collision)
 ctx.append((jax.matrix_world.copy(),st))
# Try most source-like downward rest first (small pitch out from torso), test actual full130 exact
# triangle collision against native Mom and same physical kitchen, no body scale or pivot changes.
sol=[]
for x,y,z in sorted(itertools.product((-5,-10,-15,-18,-22,-27,-32,-37,-42),(-5,-7,-10,-15),(-3,-4,0)),key=lambda r:(r[0]+8)**2+.35*(r[1]+9)**2+.1*(r[2]+3)**2):
 q=E(tuple(math.radians(k) for k in (x,y,z)),'XYZ').to_matrix().to_4x4();ok=True
 for root,ms in ctx:
  t=root@M.Translation(jr.location)@q@childmatrix;g=gfrom([t@v for v in localverts],polys)
  if any(hit(g,v) for _,v in ms+ob):ok=False;break
 if ok:sol.append((x,y,z));break
assert sol,'No source closer downward free shoulder with exact whole scene body/obstacle clearance. Prior R4 intact.'
choice=sol[0];print('actual source free native shoulder solution all130 zero unintended BVH',choice,flush=True)
for f in range(130):
 S.frame_set(f);jr.rotation_mode='XYZ';jr.rotation_euler=tuple(math.radians(v) for v in choice);jr.keyframe_insert('rotation_euler',frame=f)
for fc in jr.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
S.frame_set(0);S.camera=b.data.objects['Scene01 P01 native camera'];b.context.view_layer.update();assert S.eevee.use_shadows
out=O/'scene01-native-R4b.blend';assert not out.exists();base=sha(Path(b.data.filepath));b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
(O/'R4b-source-contact-record.json').write_text(json.dumps({'base_actual_R4_sha256':base,'actual_R4b_sha256':sha(out),'source_actual_R4_native_issue':'actual rear cabinet/counter arm BVH f73–129, max .23835 and source free right arm too forward','physical_counter_depth_new':.70,'physical_cabinet_depth_new':.54,'physical_prop_surface_preserved':True,'actual_candidate_all130_MOM_left_arm_obstacle_BVH':0,'actual_candidate_all130_JAX_right_arm_MOM_obstacle_BVH':0,'actual_native_free_right_shoulder_degrees':choice,'unchanged_source_cuff_held_clipper_root_head_hair_Misc_lights_camera':True,'no_final_approval':True},indent=2)+'\n')
print('ACTUAL NATIVE R4b saved',sha(out),flush=True)

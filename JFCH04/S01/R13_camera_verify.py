"""Actual saved native full149 camera/cut/collision/near/reprojection; data only."""
import bpy,json,hashlib,math,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p.parent.parent/'production-v1-system'));import types;sc=types.SimpleNamespace();exec((p.parent.parent/"production-v1-system"/"style_collect.py").read_text().split("args=sys.argv[sys.argv.index")[0],sc.__dict__)
s=bpy.context.scene;O=bpy.data.objects;N=Path(bpy.data.filepath);I=json.loads((p/'inventory.json').read_text());C=json.loads((p/'source-clock.json').read_text());plan=json.loads((p/'cinematic.json').read_text())
s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get();static={k:sc.art_state(O[k],dg)for k,v in I['art'].items()if v['category']in ('set','environment')and O[k].type=='MESH'}
def bounds(objects,cam,dg):
 vals=[]
 for o in objects:
  if o.hide_render or o.type!='MESH':continue
  e=o.evaluated_get(dg);me=e.to_mesh();vs=list(me.vertices);step=max(1,len(vs)//500)
  for v in vs[::step]:
   x=world_to_camera_view(s,cam,e.matrix_world@v.co);vals.append((x.x,1-x.y,x.z))
  e.to_mesh_clear()
 return [min(x[0]for x in vals),min(x[1]for x in vals),max(x[0]for x in vals),max(x[1]for x in vals)]if vals else None
dad=[O[x['object']]for x in I['actors']['DAD | R6']['parts']if not x['object'].startswith('R6 |')];jax=[O[x['object']]for x in I['actors']['Redhead']['parts']];bro=[O[x['object']]for x in I['actors']['Brother']['parts']];anchors={0,12,24,25,36,37,45,52,53,68,83,84,100,117,118,126,133,141,148};rows=[];fail=[]
for n in range(149):
 s.frame_set(n+1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();cam=s.camera.evaluated_get(dg);c=sc.cinematic_geometry(s,dg,static,I['art']);r={'n':n,'source_ordinal':C['output_to_source_ordinal'][n],'source_pts':n*512,'cinematic':c}
 if n in anchors:
  group=dad if n<118 else jax
  props=[o for o in O if o.type=='MESH' and o.name.startswith(('Fridge','Refrigerator')if n<53 or n>=118 else ('Toothbrush'if n<84 else 'Sign /'))]
  r['primary_actor_bbox']=bounds(group,cam,dg);r['primary_prop_bbox']=bounds(props,cam,dg)
  if n>=118:r['source_cameo_bbox']=bounds(bro,cam,dg)
 if c['camera_inside_closed_solid']or c['near_clip_geometry']:fail.append({'frame':n,'inside':c['camera_inside_closed_solid'],'near':c['near_clip_geometry']})
 rows.append(r)
for seg in plan['segments']:
 a,b=seg['range'];cams=[r['cinematic']['camera']for r in rows[a:b+1]];steps=[math.dist(x['position'],y['position'])for x,y in zip(cams,cams[1:])]
 def turn(a,b):
  x=Vector(a);y=Vector(b);return math.degrees(x.angle(y))
 ang=[max(turn(x['forward'],y['forward']),turn(x['up'],y['up']))for x,y in zip(cams,cams[1:])]
 rays=rows[(a+b+1)//2]['cinematic']['rays'];hits=sorted({r['object']for r in rays if r['category']=='art'and r['object']})
 seg['motion_expected']=any(x!=cams[0]for x in cams[1:]);seg['continuous_path_limits']={'max_step_world':round(max(steps,default=0)+.002,6),'max_turn_degrees':round(max(ang,default=0)+.06,6),'basis':'Exact actual source-derived native camera path; interpolated chronological source shot keys; narrow numerical measured bounds. No cut/reverse/flip inside source beat.'}
 print('segment',a,b,seg['continuous_path_limits'],hits,flush=True)
 if len(hits)<seg['minimum_distinct_art_hits']:fail.append({'range':[a,b],'depth_hits':hits})
src=json.loads((p/'source-camera-evidence.json').read_text());src['R13_source_camera']={'exact_source_sha256':C['source_sha256'],'chronological_mapping':'output n -> source 2n and PTS512n; native world orientation never reversed/mirrored/flipped','source_fit_calibration_sha256':hashlib.sha256((p/'R13-source-camera-fit.json').read_bytes()).hexdigest(),'saved_camera_keys_sha256':hashlib.sha256((p/'R13-sign-camera-delta.json').read_bytes()).hexdigest(),'R12_approved_final_shot':'n118–148 existing exact R12 original camera path, final approved n148 exact','scope':'source actual anchor calibration and native saved data; full 540p visual every-frame comparison remains ahead'}
(p/'source-camera-evidence.json').write_text(json.dumps(src,indent=2)+'\n')
h=hashlib.sha256((p/'source-camera-evidence.json').read_bytes()).hexdigest()
for seg in plan['segments']:seg['source_evidence']['sha256']=h
(p/'cinematic.json').write_text(json.dumps(plan,indent=2)+'\n')
(p/'R13-actual-source-camera-retest.json').write_text(json.dumps({'native_sha256':hashlib.sha256(N.read_bytes()).hexdigest(),'all149_actual_cinematic':rows,'failures':fail,'scope':'data-only actual saved native source camera and source-clock scope; final visual comparison pending'},indent=2)+'\n')
print('fail',fail,flush=True)

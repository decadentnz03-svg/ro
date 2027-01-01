import bpy,json,sys,math,hashlib
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;p=Path(sys.argv[sys.argv.index('--')+1]);plan=json.loads((p/'cinematic.json').read_text());inv=json.loads((p/'inventory.json').read_text());rows=[]
for seg in plan['segments']:
 lo,hi=seg['range'];n=lo+(hi-lo+1)//2;s.frame_set(n+1);d=bpy.context.evaluated_depsgraph_get();camera=s.camera.evaluated_get(d);world=camera.matrix_world;local=camera.data.view_frame(scene=s);mx=sum(v.x for v in local)/4;my=sum(v.y for v in local)/4;mz=sum(v.z for v in local)/4;dx=(max(v.x for v in local)-min(v.x for v in local))*.30;dy=(max(v.y for v in local)-min(v.y for v in local))*.30
 hits=[]
 for u,v in ((0,0),(1,1),(-1,1),(1,-1),(-1,-1)):
  co=Vector((mx+dx*u,my+dy*v,mz));direction=(world.to_quaternion()@co).normalized();hit,pt,_,_,o,_=s.ray_cast(d,world.translation,direction,distance=camera.data.clip_end);hits.append([o.name if hit else None,(pt-world.translation).length if hit else None])
 arts={x[0] for x in hits if x[0] in inv['art']};rows.append({'range':seg['range'],'n':n,'camera':camera.name,'actual_hits':hits,'distinct_art':len(arts),'declared_minimum':seg['minimum_distinct_art_hits'],'meets_bound':len(arts)>=seg['minimum_distinct_art_hits']})
(p/'camera-midpoint-precheck.json').write_text(json.dumps({'scope':'same exact saved native 5 center/corner projection rays, source-motivated depth precheck; whole stock native collection still required','native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'rows':rows},indent=2))
print('cinematic midpoints',[(r['range'],r['actual_hits'],r['distinct_art'],r['declared_minimum']) for r in rows if not r['meets_bound']])

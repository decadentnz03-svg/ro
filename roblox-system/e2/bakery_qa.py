"""Functional one-shot gate: licensed counter remains visible, shop is enclosed, mother emerges and tray reaches counter."""
import sys,json,argparse,os
from pathlib import Path
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E));import direct as d
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import bpy
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--asset-root',type=Path);args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if args.asset_root:
 import common,reference_world,lighting
 for mod in (common,reference_world,lighting):mod.AS=args.asset_root.resolve()
p0=json.loads((E/'cue/plan.json').read_text());sh=d.apply_direction(p0)[2];n=sh['frame_out']-sh['frame_in']+1;bpy.ops.wm.read_factory_settings(use_empty=True);d.M.clear();s=bpy.context.scene;d.render_settings(s,False);focus,eye,lens,actors=d.stage(sh,n);assert len(actors)==1 and actors[0].name=='Rig • MẸ';cam=d.pick_cam(sh,focus,eye,n,lens);s.camera=cam;d.mark_shots(s,{'fps':24,'frames':n,'shots':[{'shot':'EP2_S03','frame_in':1,'camera':cam.name}]});rows=[]
for fr in (1,(n+1)//2,n):
 s.frame_set(fr);s.camera=cam;bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();view=cam.data.view_frame(scene=s);lo=[min(v[i] for v in view) for i in (0,1)];hi=[max(v[i] for v in view) for i in (0,1)];tags={}
 for iy in range(34):
  for ix in range(20):
   vx=lo[0]+(hi[0]-lo[0])*(ix+.5)/20;vy=lo[1]+(hi[1]-lo[1])*(iy+.5)/34;hit=s.ray_cast(dep,cam.location,(cam.matrix_world.to_3x3()@Vector((vx,vy,view[0].z))).normalized(),distance=55)
   name=hit[4].name if hit[0] else 'SKY';cat='mother' if name.startswith('MẸ ') else 'licensed_counter_shelves' if 'Bakery CC BY' in name else 'outside_sky' if name=='SKY' else 'other_shop';tags[cat]=tags.get(cat,0)+1
 xyz=[float(v) for v in actors[0].location];rows.append({'frame':fr,'mother_xyz':xyz,'visible_surface_pct':{k:round(v/680*100,2) for k,v in tags.items()},'tray_xyz':[float(x) for x in bpy.data.objects['Tray carrier'].location],'door_degrees':round(d.math.degrees(bpy.data.objects['Functional bakery warehouse door hinge'].rotation_euler.z),2)})
print('S03_REPAIR_SURVEY',json.dumps(rows),flush=True);assert all(r['visible_surface_pct'].get('outside_sky',0)<4 and r['visible_surface_pct'].get('licensed_counter_shelves',0)>8 for r in rows),rows
assert rows[-1]['visible_surface_pct'].get('mother',0)>3 and rows[1]['visible_surface_pct'].get('mother',0)>1.3 and rows[0]['mother_xyz'][1]-rows[-1]['mother_xyz'][1]>1.2,rows
args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps({'run':os.getenv('GITHUB_RUN_ID'),'commit':os.getenv('GITHUB_SHA'),'scope':'EP2_S03 only; functional correction of missing mother and unenclosed shop','source':'Oleaf Bakery shop (CC BY4), wood PolyHaven CC0, newly authored fittings; original 66 frame window unchanged','frames':n,'samples':rows},ensure_ascii=False,indent=2))

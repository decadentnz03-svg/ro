import bpy,os,sys,json,argparse
from pathlib import Path
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E));import direct,common,reference_world,lighting
from bpy_extras.object_utils import world_to_camera_view
p=argparse.ArgumentParser();p.add_argument('--asset-root',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if a.asset_root:
 for mod in (common,reference_world,lighting):mod.AS=a.asset_root.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True);direct.M.clear();s=bpy.context.scene;direct.render_settings(s,False);p=json.loads((E/'cue/plan.json').read_text());sh=direct.apply_direction(p)[48];n=sh['frame_out']-sh['frame_in']+1;assert n==88 and sh['setup']=='rescue'
focus,eye,lens,_=direct.stage(sh,n);cam=direct.pick_cam(sh,focus,eye,n,lens);s.camera=cam;proof=json.loads(s['EP02_RESCUE_WHEEL_CONTACT']);assert s['EP02_RESCUE_STAND_REMOVED'];body=next(o for o in s.objects if o.name.endswith('Rescue car • Box002'));c=[]
for fr in [1,44,88]:
 s.frame_set(fr);wheel=[]
 for z in proof:
  v=world_to_camera_view(s,cam,direct.Vector((*z['xy'],z['tyre_contact_m'])));wheel.append([round(v.x,3),round(v.y,3)]);assert .01<v.x<.99 and .02<v.y<.98,(fr,wheel)
 # Area bounds use original real vertices, not axis-aligned box corners.
 uv=[world_to_camera_view(s,cam,body.matrix_world@v.co) for v in list(body.data.vertices)[::8]];box=[min(j.x for j in uv),max(j.x for j in uv),min(j.y for j in uv),max(j.y for j in uv)];assert max(box[1],box[3])<1.02 and min(box[0],box[2])>-.02,(fr,box)
 c.append({'frame':fr,'wheel_centers_uv':wheel,'vehicle_uv_bounds':list(box)})
a.out.parent.mkdir(exist_ok=True,parents=True);a.out.write_text(json.dumps({'stand_removed_whole_source_object':'platform (1751 source vertices)','retained_vehicle_body_source_vertices':7268,'height_m':1.53,'four_wheel_contact':proof,'three_original_camera_samples':c},indent=2));print('PHYSICAL_RESCUE',proof,c)

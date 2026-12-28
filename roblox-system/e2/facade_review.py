"""Single improved three-quarter setup using exactly the same human-scale corrections/sets/voice cue."""
import sys,argparse,hashlib,json
from pathlib import Path
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E))
from human_scale import *
def run():
 pa=argparse.ArgumentParser();pa.add_argument('--out',required=True,type=Path);pa.add_argument('--sky',type=Path,required=True);pa.add_argument('--check',action='store_true');a=pa.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(parents=True,exist_ok=True)
 assert hashlib.sha256(a.sky.read_bytes()).hexdigest()=='fd94c84997b8a3c353b62c2125a9b44e19509956986a126e472684432a02d798'
 bpy.ops.wm.read_factory_settings(use_empty=True);M.clear();s=bpy.context.scene;render_settings(s,True);s.render.use_overwrite=True;s.render.use_placeholder=False;s.render.resolution_percentage=50
 n=json.loads((E/'cue/scale-cue.json').read_text())['frames'];sta=scaled_station();look('bright');en=next(i for i in s.world.node_tree.nodes if i.type=='TEX_ENVIRONMENT');en.image=bpy.data.images.load(str(a.sky),check_existing=True);mo=next(i for i in s.world.node_tree.nodes if i.type=='MAPPING');mo.inputs['Rotation'].default_value[2]=RAD(-106)
 sun=next(x for x in bpy.data.objects if x.type=='LIGHT' and x.data.type=='SUN');sun.rotation_euler=Vector((10,20,-28)).to_track_quat('-Z','Y').to_euler();sun.data.energy=4.3;sun.data.color=(1,.86,.73);s.view_settings.exposure=.25
 for o in sta:
  for ma in o.data.materials:
   if ma and ma.use_nodes and ma.node_tree.nodes.get('Guide Look Saturation'):
    grade=ma.node_tree.nodes['Guide Look Saturation'];grade.inputs['Value'].default_value=1.24;grade.inputs['Saturation'].default_value=1.15
 # Previous clock coincided with the actor's hairline. Stand it between two canopy posts.
 for o in bpy.data.objects:
  if any(k in o.name.lower() for k in ['clock post','clock housing','clock cream face','hour mark','stopped at 4:20','clock arbor']):o.location.x-=.45;o.location.y+=1.30
 # Original framed timetable on a facade: used infrastructure, without over-dressing an abandoned place.
 opal=mat('Linen board','#f0e1bf');nav=mat('Ink board','#284e52');board=block('Enamel timetable',(1.82,.065,.93),(-2.7,9.35,2.20),nav,bev=.018)
 flat('GIỜ TÀU',(-2.7,9.306,2.48),.155,opal)
 for i,st in enumerate(['06:15   ĐỒI THÔNG','08:40   LÀNG BÊN','12:20   THUNG LŨNG']):flat(st,(-2.7,9.304,2.27-.166*i),.104,opal)
 arm=child_rig(n);z=ground(-5.96,3.50,z_start=.90,collection_name=G)
 eye=(-5.96,3.50,z+1.54);tar=(4.72,10.28,2.25);c=camera('EP02_STATION_3QUARTER',eye,tar,26);c.data.dof.use_dof=False;camera_path(c,[(1,eye,tar),(n,(-4.93,3.58,z+1.54),(5.76,10.39,2.29))]);mark_shots(s,{'frames':n,'fps':24,'shots':[{'shot':'SAME_CUE_ALTERNATIVE','frame_in':1,'camera':c.name}]});s.camera=c
 evidence=[];s.frame_set(1);s.camera=c;bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
 for f in (1,(n+1)//2,n):
  q=auditcam(s,c,arm,z,f);q['pixels_sample_grid']='23x38 world raycasts, before rendering';frame=c.data.view_frame(scene=s);lo=[min(v[i] for v in frame) for i in (0,1)];hi=[max(v[i] for v in frame) for i in (0,1)];count=0
  for iy in range(38):
   for ix in range(23):
    vx=lo[0]+(hi[0]-lo[0])*(ix+.5)/23;vy=lo[1]+(hi[1]-lo[1])*(iy+.5)/38;dr=(c.matrix_world.to_3x3()@Vector((vx,vy,frame[0].z))).normalized();hit=s.ray_cast(dep,c.location,dr,distance=130)
    if hit[0] and 'Nieborowice' in hit[4].name:count+=1
  q['visible_facade_percent']=round(100*count/(23*38),2);assert q['visible_facade_percent']>=12 and q['hero_visible_height_fraction']>=.43 and abs(q['feet_gap_m'])<.013,q;evidence.append(q)
  if not a.check:s.render.filepath=str(a.out/f'ga-goc-cheo-{f:03}.png');bpy.ops.render.render(write_still=True)
 (a.out/'facade-qa.json').write_text(json.dumps({'commit':os.getenv('GITHUB_SHA'),'run':os.getenv('GITHUB_RUN_ID'),'source':'e2/human_scale.scaled_station, child_rig, auditcam + same 67-frame cue','samples':evidence,'purpose':'Look toward the real brick facade from the platform at R6 eye height; not a full movie or new place.'},ensure_ascii=False,indent=2));print('FACADE_QA',[(q['frame'],q['visible_facade_percent'],q['hero_visible_height_fraction']) for q in evidence],flush=True)
if __name__=='__main__':run()

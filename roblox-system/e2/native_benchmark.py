"""One representative native-size STILL to measure the GitHub software runner. No later shots or film are rendered."""
import sys,json,time,argparse,os,hashlib
from pathlib import Path
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E));from golden_station import *
def run():
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--sky',type=Path,required=True);ap.add_argument('--preset',choices=['guide','native-fast'],required=True);a=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);assert os.getenv('GITHUB_ACTIONS')=='true';a.out.mkdir(parents=True,exist_ok=True)
 t0=time.monotonic();bpy.ops.wm.read_factory_settings(use_empty=True);M.clear();s=bpy.context.scene;render_settings(s,False);s.render.use_overwrite=True;s.render.use_placeholder=False;sta=scaled_station();illum(s,sta,a.sky);wood=details(a.out/'data');correction(wood)
 eye=(-5.80,3.645,1.89);tar=(5.825,9.575,2.2);s.camera=camera('EP2 native measured bench',eye,tar,26);s.camera.data.dof.use_dof=False
 if a.preset=='native-fast':
  s.eevee.taa_render_samples=4;s.eevee.use_raytracing=False;s.render.use_motion_blur=False
 s.render.filepath=str(a.out/(a.preset+'-1080.png'));t=time.monotonic();bpy.ops.render.render(write_still=True);end=time.monotonic();z={'preset':a.preset,'run':os.getenv('GITHUB_RUN_ID'),'commit':os.getenv('GITHUB_SHA'),'size':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'samples':s.eevee.taa_render_samples,'raytracing':s.eevee.use_raytracing,'motion_blur':s.render.use_motion_blur,'build_s':round(t-t0,3),'render_s':round(end-t,3),'sha256':hashlib.sha256(Path(s.render.filepath).read_bytes()).hexdigest(),'native_real_blender':True};(a.out/(a.preset+'-benchmark.json')).write_text(json.dumps(z,indent=2));print('EP02_NATIVE_BENCH',json.dumps(z))
if __name__=='__main__':run()

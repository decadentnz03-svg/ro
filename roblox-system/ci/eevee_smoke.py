"""GitHub runner readiness only. This is NOT an episode, a town preview, or a design."""
import bpy,sys,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'04_blender/scripts'))
from build_full import render_settings
from common import camera,material,cube
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;render_settings(s,True);assert s.render.engine=='BLENDER_EEVEE_NEXT'
cube('Runtime diagnostics object',(1,1,1),(0,0,.5),material('Diagnostic blue','#267ebe'))
cube('Runtime floor',(6,6,.1),(0,0,-.05),material('Diagnostic gray','#c9c9c9'))
s.camera=camera('Runtime camera',(3,-4,2.5),(0,0,.65),35)
d=bpy.data.lights.new('Runtime diagnostic sun','SUN');d.energy=3
o=bpy.data.objects.new('Runtime diagnostic sun',d);s.collection.objects.link(o);o.rotation_euler=(.4,-.5,.3)
out=root/'05_output'/'ci-runtime';out.mkdir(parents=True,exist_ok=True)
s.render.filepath=str(out/'runtime.png');bpy.ops.render.render(write_still=True)
p=out/'runtime.png';assert p.is_file() and p.read_bytes().startswith(b'\x89PNG')
report={'scope':'EEVEE renderer runtime diagnostic, NOT an episode or production preview','blender':bpy.app.version_string,'engine':s.render.engine,'fps':s.render.fps,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'samples':s.eevee.taa_render_samples,'png_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(out/'runtime.json').write_text(json.dumps(report,indent=2));print('RUNTIME_PASS',json.dumps(report),flush=True)

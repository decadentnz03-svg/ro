"""Render fresh public CI reconstructed native source recipe. Actual runner frames only, no user
source/media access or QA assertion. Temporary .blend never uploaded; output is render-only.
"""
from pathlib import Path
import bpy as b,os,sys,json,hashlib,time
P=Path(__file__).resolve().parents[1];ci=json.loads((P/'ci-public-job.json').read_text());assert os.environ.get('PRINCIPAL_PUBLIC_RECONSTRUCTION')=='1' and ci['purpose']=='PUBLIC_CI_RECONSTRUCTION_NOT_APPROVAL' and not ci['production_approval'];D=json.loads((P/'ci-data/SCENE01-R5d-numeric-native-recipe.json').read_text());x=json.loads((P/'ci-rebuild-actual.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(Path(b.data.filepath))==x['actual_reconstructed_native_sha256']
a=sys.argv[sys.argv.index('--')+1:];inds=list(range(130)) if a[0]=='full' else [int(x) for x in a[0].split(',')];assert inds and len(inds)==len(set(inds)) and all(0<=f<130 for f in inds)
O=P/'ci-results/actual-frames';O.mkdir(parents=True,exist_ok=True);S=b.context.scene;assert S.eevee.use_shadows and S.render.fps==60 and S.render.resolution_x==360 and S.render.resolution_y==640
rows=[]
for f in inds:
 S.frame_set(f);row=D['frames'][f];S.camera=b.data.objects[row['active_camera']];b.context.view_layer.update();assert int(b.data.objects['Jax | Head']['Misc ID'])==row['JAX_native_Misc_id'];assert int(b.data.objects['Mom | Head']['Misc ID'])==row['MOM_native_Misc_id'];p=O/f'f{f:04d}.png';assert not p.exists();S.render.filepath=str(p);tick=time.perf_counter();b.ops.render.render(write_still=True);elapsed=time.perf_counter()-tick;assert p.is_file();rows.append({'ordinal':f,'source_pts_numeric':row['source_pts_numeric'],'actual_render_sha256':sha(p),'actual_bytes':p.stat().st_size,'actual_native_render_wall_seconds':elapsed});print('ACTUAL_CI_NATIVE_RENDER',f,sha(p),flush=True)
(P/'ci-results/actual-runner-frames.json').write_text(json.dumps({'scope':'Fresh actual render-only public CI reconstruction. No original source media or formal production approval. Do not mix with cloud output.','actual_reconstructed_native_sha256':x['actual_reconstructed_native_sha256'],'cloud_native_reference_sha256':x['current_cloud_native_reference_sha256'],'source_sha256_metadata':D['source_reference_sha256'],'numeric_recipe_sha256':x['current_numeric_recipe_sha256'],'actual_frames':rows},indent=2)+'\n')

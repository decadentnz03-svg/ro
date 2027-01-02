'''Actual fresh hosted V2 creative native frame batch; output clock only, no source-video access or QA claim.'''
from pathlib import Path
import bpy as b,os,sys,json,hashlib,time
P=Path(__file__).resolve().parents[1];job=json.loads((P/'ci-data/ci-public-v2-job.json').read_text());assert os.environ.get('PRINCIPAL_PUBLIC_V2_RECONSTRUCTION')=='1' and job['purpose']=='PUBLIC_CREATIVE_V2_NUMERIC_RECONSTRUCTION_NOT_APPROVAL' and not job['actual_scene_approval'] and not job['source_media_available']
D=json.loads((P/job['numeric_relative_path']).read_text());x=json.loads((P/'actual_V2_public_fresh_native_reconstruction.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
native=Path(b.data.filepath);assert sha(native)==x['actual_fresh_native_sha256'] and sha(P/job['numeric_relative_path'])==job['exact_numeric_sha256']
inds=[int(v) for v in sys.argv[sys.argv.index('--')+1].split(',')];assert 1<=len(inds)<=12 and len(inds)==len(set(inds)) and all(0<=f<214 for f in inds)
O=P/'ci-results/actual-V2-frames';O.mkdir(parents=True,exist_ok=True);S=b.context.scene
assert S.eevee.use_shadows and S.eevee.taa_render_samples==20 and S.render.fps==60 and S.render.resolution_x==360 and S.render.resolution_y==640 and all(o.hide_render for o in S.objects if o.type=='FONT')
rows=[]
for f in inds:
 S.frame_set(f);r=D['frames'][f];S.camera=b.data.objects[r['active_camera']];b.context.view_layer.update()
 assert int(b.data.objects['Jax | Head']['Misc ID'])==r['native_JAX_Misc'] and int(b.data.objects['Mom | Head']['Misc ID'])==r['native_MOM_Misc'];assert bool(not b.data.objects['P-GUM separate tapered strand'].hide_render)==r['tail_visible']
 p=O/f'f{f:04d}.png';assert not p.exists();S.render.filepath=str(p);tick=time.perf_counter();b.ops.render.render(write_still=True);elapsed=time.perf_counter()-tick;assert p.is_file()
 rows.append({'ordinal':f,'creative_output_pts_numeric':f*1000,'creative_output_timebase':'1/60000','actual_render_sha256':sha(p),'actual_bytes':p.stat().st_size,'actual_native_render_wall_seconds':elapsed});print('ACTUAL_V2_CI_NATIVE_RENDER',f,sha(p),flush=True)
assert sha(native)==x['actual_fresh_native_sha256']
(P/'ci-results/actual-V2-runner-frames.json').write_text(json.dumps({'scope':'Fresh actual separate hosted V2 native output, no V1 pixels or source/cold approval.','actual_fresh_native_sha256':x['actual_fresh_native_sha256'],'reference_cloud_native_sha256':job['verified_reference_local_native_sha256'],'numeric_recipe_sha256':job['exact_numeric_sha256'],'actual_frames':rows},indent=2)+'\n')

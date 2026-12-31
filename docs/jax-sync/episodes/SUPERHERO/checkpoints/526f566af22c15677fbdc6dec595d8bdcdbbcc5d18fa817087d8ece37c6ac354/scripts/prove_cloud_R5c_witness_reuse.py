"""PUBLIC SAFE DOCS COPY: actual authorized private project, source and proof inputs must be supplied locally. No native/source/media or credentials included. No signature or formal PASS."""
"""Actual same-cloud witness check: only enable old raw reuse if current fresh native and all actual unchanged witness pixels are exact. No GH frames/old approvals."""
from pathlib import Path
from PIL import Image
import hashlib,json,sys,math,numpy as np
E=Path(__file__).resolve().parents[1];N=E/'scene001';O=N/'renders-R5b';D=N/'renders-R5c-cloud';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rgb=lambda p:Image.open(p).convert('RGB').tobytes();old='55665150591aa55ba83314c07757c81df401985bf60da5b52bbc5cbc52b6e963'
r=json.loads((N/'native-build-R5c-cloud-proof.json').read_text());native=N/'SCENE001-recovery-V1-native-R5c-cloud.blend';curr=sha(native);assert curr==r['native_scene_sha256'] and r['prior_native_r5b_sha256']==old
q=r['source_head_yaw_R5c'];assert q['actual_changed_ordinals']==list(range(59,64)) and q['same_cloud_static_dependencies_equal'] and q['all_other_frames_all_objects_unchanged'] and q['all_other_objects_transforms_and_visibility_unchanged_all102'] and q['only_euler_z_channel']
m=json.loads((N/'R5b-actual-cloud-restored-ledger.json').read_text());assert len(m['rows'])==96 and m['native_sha256']==old

def norm(x):
 return {k:(sorted(v,key=lambda y:y['name']) if k in ('actual_source_dust_world','source_paper_world') else v) for k,v in x.items() if k not in ('scene_native_sha256','native_raw_frame_sha256','caption','captioned_actual_render_sha256','raw_pixel_reuse_provenance')}
def diff(a,b,path='',out=None):
 if out is None:out=[]
 if isinstance(a,dict) and isinstance(b,dict):
  if set(a)!=set(b):out.append((path,'fields',sorted(set(a)^set(b))));return out
  for k in a:diff(a[k],b[k],path+'/'+k,out)
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):out.append((path,'listlen',len(a),len(b)));return out
  for i,(x,y) in enumerate(zip(a,b)):diff(x,y,path+'/'+str(i),out)
 elif isinstance(a,(int,float)) and isinstance(b,(int,float)) and not isinstance(a,bool) and not isinstance(b,bool):
  if not math.isclose(a,b,rel_tol=1e-7,abs_tol=1e-6):out.append((path,a,b))
 elif a!=b:out.append((path,a,b))
 return out
W=[0,19,41,58,64,77,93];rows=[]
for f in W:
 a=O/f'raw-f{f:04d}.png';b=D/f'raw-f{f:04d}.png';ow=O/f'world-f{f:04d}.json';nw=D/f'world-f{f:04d}.json';u=json.loads(ow.read_text());v=json.loads(nw.read_text());assert m['rows'][f]['old_actual_raw_sha256']==sha(a)==u['native_raw_frame_sha256'] and m['rows'][f]['old_actual_world_sha256']==sha(ow);assert v['scene_native_sha256']==curr and v['native_raw_frame_sha256']==sha(b) and v['ordinal']==u['ordinal']==f and v['pts']==u['pts']==f*512
 x=rgb(a);y=rgb(b);A=np.frombuffer(x,dtype=np.uint8).reshape(-1,3).astype(np.int16);B=np.frombuffer(y,dtype=np.uint8).reshape(-1,3).astype(np.int16);delta=np.abs(A-B);d=diff(norm(u),norm(v));rows.append({'ordinal':f,'source_pts':f*512,'before_actual_R5b_png_sha256':sha(a),'after_actual_R5c_png_sha256':sha(b),'before_actual_R5b_rgb24_sha256':hashlib.sha256(x).hexdigest(),'after_actual_R5c_rgb24_sha256':hashlib.sha256(y).hexdigest(),'exact_same_runtime_RGB':x==y,'exact_png_bytes':sha(a)==sha(b),'rgb_mae':float(delta.mean()),'same_pixel_fraction':float((delta.max(axis=1)==0).mean()),'world_comparison_material_differences':d[:50],'world_equivalent':not d})
ok=all(x['exact_same_runtime_RGB'] and x['world_equivalent'] for x in rows);out=N/'actual-R5c-cloud-witness-reuse-authorization.json';record={'type':'ACTUAL_SAME_CLOUD_INPUT_AND_WITNESS_REUSE_TEST_NOT_SCENE_PASS','old_native_sha256':old,'current_native_sha256':curr,'native_scope_proof_sha256':sha(N/'native-build-R5c-cloud-proof.json'),'old_actual_manifest_sha256':sha(N/'R5b-actual-cloud-restored-ledger.json'),'actual_witness_ordinals':W,'witness':rows,'all_exact_witness_RGB_and_current_world':ok,'reuse_allowed_by_technical_proof':ok,'eligible_old_raw_ordinals':[f for f in range(96) if f not in range(59,64)],'actual_current_fresh_ordinals_planned':sorted(W+list(range(59,64))+list(range(96,102))),'warning':'Current source/visual QA and final independent review still required; cannot reuse without actual exact RGB and dependency proof. Never includes GH pixels.'};out.write_text(json.dumps(record,indent=2)+'\n');print('ACTUAL witness scope',ok,sha(out),[(x['ordinal'],x['exact_same_runtime_RGB'],x['world_equivalent'],x['rgb_mae']) for x in rows],flush=True)
if not ok:sys.exit(87)

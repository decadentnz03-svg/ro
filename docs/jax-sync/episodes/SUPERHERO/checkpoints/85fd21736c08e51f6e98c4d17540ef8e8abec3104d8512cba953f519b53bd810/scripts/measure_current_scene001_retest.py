"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
from pathlib import Path
from PIL import Image
import sys,json,hashlib,numpy as np
E=Path(__file__).resolve().parents[1];rev=sys.argv[1];D=E/'scene001'/f'renders-{rev}';Q=E/'input/scene001-context/exact-native-rgb'
w=np.array([.2126,.7152,.0722])
def metric(f,roi):
 p=Q/f'f{f:04d}.png';r=D/f'raw-f{f:04d}.png';assert r.exists()
 s=np.asarray(Image.open(p).convert('RGB').resize((540,960),Image.Resampling.LANCZOS));a=np.asarray(Image.open(r).convert('RGB'));x,y,u,v=roi;out={}
 for name,img in [('source',s),('native',a)]:
  q=img[y:v,x:u].reshape(-1,3);out[name]=dict(rgb_median=np.median(q,axis=0).tolist(),Y_median=float(np.median(q@w)),Rclip_percent=float((q[:,0]>=254).mean()*100))
 return out
m={}
for f,roi in [(0,(180,815,360,930)),(19,(200,300,340,430)),(41,(200,390,340,600)),(55,(205,370,320,455)),(76,(370,100,460,200)),(77,(370,100,460,200))]:
 if (D/f'raw-f{f:04d}.png').exists():m[f]=metric(f,roi)
if 76 in m and 77 in m:
 m['shadow_ratio']={a:m[77][a]['Y_median']/m[76][a]['Y_median'] for a in ['source','native']}
samples={}
for f in [85,87,88,89,90,91,92,93,94,101]:
 p=D/f'world-f{f:04d}.json'
 if p.exists():
  q=json.loads(p.read_text());c=q['cash'];samples[f]=dict(native_cash_projected_bbox=c.get('actual_projected_bbox'),actual_native_upper_support_count=c.get('actual_close_upper_plane_ray_count'),actual_native_min_surface_gap=c.get('actual_min_abs_physical_surface_ray_gap'),actual_native_raw_sha256=q['native_raw_frame_sha256'])
out=E/'scene001'/f'actual-{rev}-material-contact-retest.json';out.write_text(json.dumps(dict(revision=rev,metrics=m,actual_contact_samples=samples,notes='Actual numeric source/current region diagnosis only; actual source/native visual whole scene QA pending. Local ROIs can be occlusion sensitive.'),indent=2));print(out,hashlib.sha256(out.read_bytes()).hexdigest(),json.dumps(m,indent=2),flush=True)

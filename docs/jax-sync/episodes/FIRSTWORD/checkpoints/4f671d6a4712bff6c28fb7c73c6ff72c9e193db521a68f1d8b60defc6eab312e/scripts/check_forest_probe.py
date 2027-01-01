"""Exact actual same-native full forest vs source-invisible exclusion, not visual auto-PASS."""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
import sys
R=Path(__file__).resolve().parents[1];P=R/'episode/SCENE01-recovery';v=sys.argv[1] if len(sys.argv)>1 else 'E'
a=P/f'native-raw-{v}';b=P/f'native-raw-{v}-cullprobe'
def ref(p):
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return {'path':str(p.relative_to(R)),'sha256':h}
rows=[]
for p in sorted(b.glob('f*.png')):
 q=a/p.name
 x=np.asarray(Image.open(q).convert('RGB')).astype(np.int16);y=np.asarray(Image.open(p).convert('RGB')).astype(np.int16);d=np.abs(x-y);mask=(d>3).any(2)
 row={'ordinal':int(p.stem[1:]),'actual_full':ref(q),'actual_forest_excluded_same_native':ref(p),'exact_RGB_equal':bool(np.array_equal(x,y)),'absolute_mean_RGB_difference':float(d.mean()),'maximum_difference':int(d.max()),'changed_pixels_any':int((d>0).any(2).sum()),'changed_pixels_gt3':int(mask.sum()),'total_pixels':int(mask.size),'material_candidate_equal':bool(np.array_equal(x,y))}
 if mask.any():
  yy,xx=np.where(mask);row['diff_bbox_gt3']=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]
 rows.append(row)
res={'native_checkpoint':ref(P/f'FIRSTWORD-SCENE01-native-{v}.blend'),'scope':'Actual saved native same exact source ordinal, only forest episode view-layer exclusion. Canonical original complete scene unchanged. Compare exact raw RGB, never assume source invisible without actual checks. Only use source ranges whose start/end and internal continuity prove no visual/shadow difference, independent review still required.','rows':rows}
(P/f'scene-{v}-forest-probe-pixel-proof.json').write_text(json.dumps(res,indent=2))
print([(x['ordinal'],x['exact_RGB_equal'],x['absolute_mean_RGB_difference'],x['changed_pixels_gt3']) for x in rows])

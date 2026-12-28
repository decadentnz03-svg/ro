"""Independent ROI measurements at the style team's common 270x480 display scale.
Usage: python ci/golden/check_roi.py beauty.png roi-boxes.json metrics.json
Input JSON contains named normalized x1,y1,x2,y2 boxes selected from visual inspection.
The only automated acceptance range is golden daylight road. Others require human review.
"""
import sys,json
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
im=Image.open(sys.argv[1]).convert('RGB').resize((270,480),Image.Resampling.LANCZOS)
ar=np.array(im,dtype=np.float64)/255
Y=ar@np.array([.2126,.7152,.0722])
ma=ar.max(axis=2);mi=ar.min(axis=2);S=(ma-mi)/np.maximum(ma,1e-9)
hp=np.abs(Y-gaussian_filter(Y,sigma=1.5))
rows={}
for name,box in json.loads(Path(sys.argv[2]).read_text()).items():
 x1,y1,x2,y2=[round(v*s) for v,s in zip(box,[270,480,270,480])]
 assert 0<=x1<x2<=270 and 0<=y1<y2<=480
 region=Y[y1:y2,x1:x2];l,m,h=np.quantile(region,[.1,.5,.9])
 row=dict(box=box,pixel_count=int(region.size),Y10=round(float(l),4),Y50=round(float(m),4),Y90=round(float(h),4),deltaY=round(float(h-l),4),S50=round(float(np.median(S[y1:y2,x1:x2])),4),HP90=round(float(np.quantile(hp[y1:y2,x1:x2],.9)),4))
 if name=='road':
  row['target']={'Y50':[.3915,.5515],'deltaY_max':.065}
  row['numeric_gate_pass']=bool(.3915<=m<=.5515 and h-l<=.065)
 rows[name]=row
Path(sys.argv[3]).write_text(json.dumps(rows,indent=2))
print(json.dumps(rows,indent=2))

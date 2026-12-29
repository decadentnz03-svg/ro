"""Actual post-assembly native movie measurement; no auto visual PASS or upload."""
import argparse,json
from gate import *
from media import actual_media
from captions import verify
p=argparse.ArgumentParser()
for k in ['manifest','words','movie','captions','out']:p.add_argument('--'+k,required=True)
a=p.parse_args();m=load(a.manifest);w=load(a.words);r=validate_plan(m,w)
if not verify(w,a.captions):r.bad('CAPTION_CLOCK','final','caption word count/timing differs')
actual_media(m,a.movie,r,evidence_dir=pathlib.Path(a.out)/'evidence',expected_resolution=(1080,1920))
write(pathlib.Path(a.out)/'final-report.json',{'scope':'actual native technical metrics only; watch full MP4 and visually review final frames before delivery',**r.obj()})
print(json.dumps(r.obj(),ensure_ascii=False));raise SystemExit(0 if not r.errors else 2)

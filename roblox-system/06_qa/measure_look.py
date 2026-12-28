"""Measure mean HSV saturation for style samples. Compare with reference ranges, do not fake pass."""
import json,sys
from pathlib import Path
from PIL import Image,ImageStat
RANGES={'bright':[.50,.75],'natural':[.40,.50],'film':None}
d=Path('05_output/selection/round-02');out={}
for k,r in RANGES.items():
 im=Image.open(d/f'look-{k}.png').convert('HSV');sat=round(ImageStat.Stat(im.split()[1]).mean[0]/255,4)
 out[k]={'mean_hsv_saturation':sat,'guide_range':r,'in_range':None if r is None else r[0]<=sat<=r[1],'note':'Ảnh toàn frame; sky/skin ảnh hưởng trung bình. Duyệt look bằng mắt và user; không tự chỉnh chỉ vì con số.'}
p=Path('06_qa/generated/colour-metrics.json');p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps(out,ensure_ascii=False))

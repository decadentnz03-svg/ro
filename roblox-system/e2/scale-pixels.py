from PIL import Image,ImageChops,ImageStat
from pathlib import Path
import sys,json
p=Path(sys.argv[1]);files=['01-mat-nguoi','03-di-doc-duong-ray','04-ngoai-lai','05-ben-mai-hien']
imgs=[Image.open(p/(v+'.png')).convert('RGB').resize((72,128)) for v in files];d=[round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,2) for a,b in zip(imgs,imgs[1:])];assert min(d)>3,(files,d);(p/'pixel-delta.json').write_text(json.dumps({'pairs':files,'RGB_mean_differences':d}))

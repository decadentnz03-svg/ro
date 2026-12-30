"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Build actual captioned preview frames and source|native inspection from actual rendered raw PNG only."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,json,hashlib
E=Path(__file__).resolve().parents[1];N=E/'scene001';r=sys.argv[1];D=N/f'renders-{r}';Q=E/'input/scene001-context/exact-native-rgb'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
caption_runs=[(0,0,''),(1,11,'EVERYONE'),(12,15,'IN'),(16,18,'MY'),(19,27,'CITY'),(28,32,'THINKS'),(33,35,"I'M"),(36,38,'A'),(39,56,'SUPERHERO'),(57,61,"I'M"),(62,69,'NOT'),(70,72,"I'M"),(73,76,'JUST'),(77,94,'INSANELY'),(95,101,'LUCKY')]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
frames=sorted(int(p.stem.split('f')[-1]) for p in D.glob('raw-f*.png'))
for f in frames:
 raw=D/f'raw-f{f:04d}.png';im=Image.open(raw).convert('RGB');assert im.size==(540,960);caption=next(t for a,b,t in caption_runs if a<=f<=b)
 if caption:ImageDraw.Draw(im).text((270,162),caption,font=font,anchor='mm',fill='white',stroke_width=3,stroke_fill=(13,13,16))
 final=D/f'f{f:04d}.png';im.save(final)
 orig=Image.open(Q/f'f{f:04d}.png').convert('RGB').resize((540,960),Image.Resampling.LANCZOS);pair=Image.new('RGB',(1080,960));pair.paste(orig,(0,0));pair.paste(im,(540,0));pair.save(D/f'pair-f{f:04d}.png')
 w=json.loads((D/f'world-f{f:04d}.json').read_text());w['caption']=caption;w['captioned_actual_render_sha256']=sha(final);(D/f'world-f{f:04d}.json').write_text(json.dumps(w,indent=2))
# actual selected source vs native, no fake renders; optional full-batch boards
for idx in range(0,len(frames),6):
 fs=frames[idx:idx+6];board=Image.new('RGB',(1080,2*342),(30,34,42));d=ImageDraw.Draw(board)
 for k,f in enumerate(fs):
  x=(k%3)*360;y=(k//3)*342;im=Image.open(D/f'pair-f{f:04d}.png').resize((360,320),Image.Resampling.LANCZOS);board.paste(im,(x,y+22));d.text((x+4,y+3),f'Source f{f:03} | actual native {r}',font=small,fill='white')
 board.save(D/f'actual-review-board-{idx//6+1:02d}.jpg',quality=93)
print('ACTUAL source-native pairs',len(frames),frames,flush=True)

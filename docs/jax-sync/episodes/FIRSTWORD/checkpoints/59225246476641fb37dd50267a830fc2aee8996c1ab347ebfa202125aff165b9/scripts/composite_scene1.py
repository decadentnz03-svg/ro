"""Compose only source-authored captions and speech bubble; raw native render retained."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys,hashlib
R=Path(__file__).resolve().parents[1];P=R/'episode/SCENE01-recovery'
v=sys.argv[1] if len(sys.argv)>1 else 'A'
raw=P/f'native-raw-{v}';render=P/f'actual-composited-{v}';render.mkdir(exist_ok=True);pair=P/f'paired-{v}';pair.mkdir(exist_ok=True)
CAP=[(0,14,'MY'),(15,26,'DAD'),(27,40,"HASN'T"),(41,45,'SAID'),(46,52,'A'),(53,71,'WORD'),(72,84,'IN'),(85,105,'40'),(106,132,'YEARS'),(133,156,'TODAY'),(157,164,'HE'),(165,178,'OPENED'),(179,185,'HIS'),(186,209,'MOUTH'),(210,221,'MOM'),(222,233,'DROPPED'),(234,243,'HER'),(244,251,'SLIPPER')]
bb={x['ordinal']:x['bbox_cream_body'] for x in json.load(open(R/'preflight/SCENE01-source-bubble-bounds.json'))['source_frames'] if 'bbox_cream_body' in x}
fontp='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
def ref(p):
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return {'path':str(p.relative_to(R)),'sha256':h}
# Optional incremental proof composition must use actual audited logged receipt ordinals only.
files=sorted(raw.glob('f*.png'))
if '--verified' in sys.argv:
 rec=json.load(open(sys.argv[sys.argv.index('--verified')+1]));assert v=='E' and rec['exact_native_checkpoint']['sha256']=='9302cc8da1236ad9e74e9a9ce075a5897e7fcc4b604fa8b929784c20ea2f4645'
 files=[]
 for a in rec['actual_frame_receipts']:
  p=R/a['actual_native_raw']['path'];assert p.parent==raw and ref(p)['sha256']==a['actual_native_raw']['sha256'];files.append(p)
for x in files:
 f=int(x.stem[1:]);a=Image.open(x).convert('RGB');w,h=a.size;d=ImageDraw.Draw(a)
 U=round(w*2/540,2);scale=w/540
 if f in bb:
  x0,y0,x1,y1=bb[f];x0*=w;x1*=w;y0*=h;y1*=h;bw=x1-x0;bh=y1-y0;stroke=max(2,round(3*scale))
  fill=(220,218,212);black=(6,6,9)
  tx=x0+bw*.22;ty=y1+bh*.17;d.polygon([(x0+bw*.14,y1-bh*.12),(x0+bw*.35,y1-bh*.12),(tx,ty)],fill=black)
  d.polygon([(x0+bw*.17,y1-bh*.13),(x0+bw*.32,y1-bh*.12),(tx,ty-stroke*1.2)],fill=fill)
  d.rounded_rectangle((x0-stroke*.5,y0-stroke*.5,x1+stroke*.5,y1+stroke*.5),radius=bh*.39,fill=fill,outline=black,width=stroke)
  r=bh*.067;cx=(x0+x1)/2;cy=(y0+y1)/2+bh*.10
  for m in [-1,0,1]:d.ellipse((cx+m*r*2.3-r,cy-r,cx+m*r*2.3+r,cy+r),fill=black)
 c=next(z for lo,hi,z in CAP if lo<=f<=hi)
 font=ImageFont.truetype(fontp,round(39*scale))
 d.text((w*.5,h*.150),c,font=font,fill='white',stroke_width=max(2,round(3*scale)),stroke_fill='black',anchor='mm')
 out=render/x.name;a.save(out)
 src=R/f'source/scene01-context/exact-sequence/f{f:04}.png';s=Image.open(src).convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
 b=Image.new('RGB',(w*2,h));b.paste(s,(0,0));b.paste(a,(w,0));b.save(pair/x.name)
 print('ACTUAL source/render pair',f,ref(out)['sha256'])
# Contact board for actual anchor review. Labels outside raw images, never burned into actual film.
fs=sorted(int(x.stem[1:]) for x in pair.glob('f*.png'))
if len(fs)>24:fs=[f for f in (0,30,60,61,92,114,115,133,157,158,164,170,176,182,186,191,192,211,212,222,228,230,251) if f in fs]
if fs:
 cols=3;cell=(540,480);hh=522;g=Image.new('RGB',(cols*cell[0],((len(fs)+cols-1)//cols)*hh),'#171c25');d=ImageDraw.Draw(g)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
 for i,f in enumerate(fs):
  u=(i%cols)*cell[0];q=(i//cols)*hh
  d.text((u+7,q+4),f'Agent3 FIRSTWORD scene1 | f{f:04} | PTS {f*256} | {v} candidate',font=font,fill='white')
  d.text((u+12,q+18),'Original                 | actual native render',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12),fill='#b6c9d9')
  im=Image.open(pair/f'f{f:04}.png').resize(cell,Image.Resampling.LANCZOS);g.paste(im,(u,q+40))
 g.save(P/f'Agent3-FIRSTWORD-scene1-{v}-actual-anchor-board.jpg',quality=94)
